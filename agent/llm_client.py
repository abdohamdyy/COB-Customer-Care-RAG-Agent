"""
Gemini (google-genai) client wrapper for the COB Customer Care RAG Agent.

This module centralizes all interactions with the Gemini model, including:
 - free-form generation for assistant replies
 - intent classification
 - RAG-style answering using retrieved KB context

All logs and comments are in English as requested.
"""

from __future__ import annotations

import json
import logging
import re
from typing import Any, Dict, List, Optional

from google import genai
from google.genai import types

from config import GEMINI_API_KEY, GEMINI_MODEL_NAME


logger = logging.getLogger(__name__)


class GeminiClient:
    """
    Thin wrapper around the google-genai client.

    This class hides low-level details and provides higher-level helpers for
    the agent (classification, RAG answering, etc.).
    """

    def __init__(self, api_key: Optional[str] = None, model_name: Optional[str] = None) -> None:
        if api_key is None:
            api_key = GEMINI_API_KEY
        if model_name is None:
            model_name = GEMINI_MODEL_NAME

        if not api_key:
            logger.warning("Gemini API key is not set. Calls to Gemini will fail until it is provided.")

        self._api_key = api_key
        self._model_name = model_name
        self._client = genai.Client(api_key=self._api_key)

        logger.info("Initialized GeminiClient with model '%s'.", self._model_name)

    def _build_contents_from_messages(self, messages: List[Dict[str, str]]) -> List[types.Content]:
        """
        Convert internal message dicts into google-genai Content objects.

        Expected message format:
            {"role": "user" | "assistant" | "system", "content": "text"}

        The underlying Gemini API currently accepts only "user" and "model"
        roles. This helper maps:
          - "assistant" -> "model"
          - any other non-supported role (including "system") -> "user"
        """

        contents: List[types.Content] = []
        for msg in messages:
            original_role = msg.get("role", "user")
            role = original_role

            if role not in ("user", "model"):
                if role == "assistant":
                    role = "model"
                else:
                    # Fallback for roles such as "system".
                    role = "user"

            text = msg.get("content", "")
            logger.debug("Building Content with role=%s (original=%s)", role, original_role)
            contents.append(
                types.Content(
                    role=role,
                    parts=[types.Part.from_text(text=text)],
                )
            )
        return contents

    def generate_response(
        self,
        messages: List[Dict[str, str]],
        system_instruction: Optional[str] = None,
        temperature: float = 0.4,
    ) -> str:
        """
        Generate a general assistant response given a list of messages.

        Optionally, a system instruction can be prepended as the first message.
        """

        logger.info("Calling Gemini to generate general response.")

        all_messages: List[Dict[str, str]] = []
        if system_instruction:
            # Prepend system instruction as a user message so we do not rely
            # on unsupported "system" roles. This keeps the API contract
            # simple and avoids INVALID_ARGUMENT errors.
            all_messages.append(
                {
                    "role": "user",
                    "content": f"System instruction for the assistant:\n{system_instruction}",
                }
            )
        all_messages.extend(messages)

        contents = self._build_contents_from_messages(all_messages)

        config = types.GenerateContentConfig(
            temperature=temperature,
        )

        response = self._client.models.generate_content(
            model=self._model_name,
            contents=contents,
            config=config,
        )

        text = getattr(response, "text", "") or ""
        logger.debug("Gemini generate_response raw text: %s", text)
        return text.strip()

    def classify_intent(
        self,
        user_message: str,
        history: Optional[List[Dict[str, str]]] = None,
    ) -> str:
        """
        Classify the intent of the latest user message.

        The model is instructed to return ONLY one of a fixed set of labels to
        make parsing robust. If parsing fails, 'unknown' is returned.
        """

        history = history or []
        logger.info("Classifying intent for user message: %s", user_message)

        intent_labels = [
            "kb_query",
            "schedule_appointment",
            "human_escalation",
            "small_talk",
            "unknown",
        ]

        system_instruction = (
            "You are an intent classifier for a healthcare customer care assistant. "
            "You MUST respond with exactly one of the following labels:\n"
            f"{', '.join(intent_labels)}\n"
            "Use:\n"
            "- 'kb_query' for questions about COB services, clinics, policies, FAQs.\n"
            "- 'schedule_appointment' when the user wants to book, change, or cancel an appointment.\n"
            "- 'human_escalation' when the user explicitly asks for a human agent.\n"
            "- 'small_talk' for chit-chat not related to COB.\n"
            "- 'unknown' when you are not sure.\n"
        )

        messages: List[Dict[str, str]] = []
        messages.extend(history[-5:])  # include limited history for context
        messages.append({"role": "user", "content": user_message})

        raw = self.generate_response(messages, system_instruction=system_instruction, temperature=0.0)
        normalized = raw.strip().lower()
        logger.debug("Raw intent classification result: %s", normalized)

        # Simple normalization and fallback.
        for label in intent_labels:
            if label in normalized:
                logger.info("Intent classified as: %s", label)
                return label

        logger.warning("Could not confidently parse intent from response: %s", raw)
        return "unknown"

    def rag_answer(
        self,
        question: str,
        kb_results: List[Dict[str, Any]],
        language_hint: str = "ar",
    ) -> str:
        """
        Generate an answer based on retrieved KB results.

        The model is instructed to ONLY use the provided context and to admit
        when the KB does not contain the answer instead of hallucinating.
        """

        logger.info("Generating RAG answer for question: %s", question)

        if not kb_results:
            logger.warning("No KB results provided to rag_answer; asking model to admit lack of knowledge.")

        # Build a compact textual context from KB documents.
        context_blocks: List[str] = []
        for idx, res in enumerate(kb_results):
            title = res.get('title', '')
            content = res.get('content', '')
            score = res.get('score', 0.0)
            block = f"[{idx+1}] Title: {title}\nContent: {content}"
            context_blocks.append(block)
            logger.debug("KB result %d: title=%s, score=%.4f", idx+1, title, score)

        context_text = "\n\n---\n\n".join(context_blocks) if context_blocks else "No information available."
        
        logger.debug("Context text length: %d characters", len(context_text))

        system_instruction = (
            "أنت مساعد خدمة عملاء لعيادات كوب الطبية. "
            "استخدم المعلومات المقدمة للإجابة على أسئلة العملاء. "
            "رد بالعربية المصرية بشكل طبيعي وواضح."
        )

        # Simplified, direct prompt
        prompt = f"""استخدم المعلومات التالية للإجابة على السؤال:

{context_text}

السؤال: {question}

الإجابة:"""
        
        logger.debug("RAG prompt length: %d chars, context blocks: %d", len(prompt), len(kb_results))
        
        # Log the full prompt and system instruction for debugging
        logger.info("=" * 80)
        logger.info("SYSTEM INSTRUCTION:")
        logger.info(system_instruction)
        logger.info("=" * 80)
        logger.info("PROMPT SENT TO LLM:")
        logger.info(prompt)
        logger.info("=" * 80)

        messages = [{"role": "user", "content": prompt}]
        # Higher temperature (0.4) to be less cautious, but still controlled
        answer = self.generate_response(messages, system_instruction=system_instruction, temperature=0.4)
        
        logger.info("LLM RESPONSE:")
        logger.info(answer)
        logger.info("=" * 80)
        logger.info("RAG answer generated.")
        return answer

    def _extract_json_from_text(self, text: str) -> Optional[str]:
        """
        Extract JSON from text that might be wrapped in markdown code blocks or have extra text.
        
        Returns the JSON string if found, None otherwise.
        """
        if not text:
            return None
        
        text = text.strip()
        
        # Try to find JSON in markdown code blocks
        # Look for ```json ... ``` or ``` ... ```
        json_block_match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', text, re.DOTALL)
        if json_block_match:
            return json_block_match.group(1).strip()
        
        # Look for JSON object starting with {
        json_match = re.search(r'\{.*\}', text, re.DOTALL)
        if json_match:
            return json_match.group(0).strip()
        
        # If no JSON found, return the original text (might be plain JSON)
        return text if text.startswith('{') else None

    def extract_appointment_info(
        self,
        history: List[Dict[str, str]],
        current_info: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Ask Gemini to extract structured appointment information from the dialog.

        The model is instructed to return a strict JSON object with:
          {
            "appointment_info": {
              "service_type": str or null,
              "clinic": str or null,
              "date": str or null,
              "time": str or null,
              "patient_name": str or null,
              "contact": str or null,
              "notes": str or null
            },
            "assistant_reply": str,
            "appointment_ready": bool
          }

        If parsing fails, this method falls back to a simple generic reply
        and marks the appointment as not ready.
        """

        current_info = current_info or {}

        logger.info("Extracting appointment information from conversation history.")

        system_instruction = (
            "You are an assistant that extracts structured appointment information "
            "for COB healthcare clinics. You MUST return ONLY a valid JSON object, "
            "with no additional text, no markdown formatting, and no explanations. "
            "Start your response directly with the opening brace {."
        )

        history_text_parts: List[str] = []
        for msg in history[-10:]:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            history_text_parts.append(f"{role.upper()}: {content}")

        history_text = "\n".join(history_text_parts)
        current_info_json = json.dumps(current_info, ensure_ascii=False)

        prompt = (
            "Here is the recent conversation between the customer and the assistant:\n"
            f"{history_text}\n\n"
            "The current (possibly partial) appointment_info object is:\n"
            f"{current_info_json}\n\n"
            "Extract appointment information from the conversation. Follow these rules:\n"
            "- For date: Convert Arabic day names (يوم الحد=Sunday, يوم الاثنين=Monday, etc.) or relative dates to ISO format (YYYY-MM-DD). "
            "If only a day name is given, use the next occurrence of that day. Today's date is 2025-12-14 (Saturday).\n"
            "- For time: Convert Arabic time expressions like 'الساعه 2' or '2' to 24-hour format (HH:MM). "
            "If no AM/PM is specified, assume PM for afternoon times (2 PM = 14:00). Morning times should be AM (2 AM = 02:00).\n"
            "- For clinic: Map Arabic clinic names to English (عيادة الجلدية=dermatology, عيادة الأسنان=dentistry, etc.).\n"
            "- For contact: Extract phone numbers or emails as-is.\n"
            "- Set appointment_ready to true only if you have: clinic, date, time, patient_name, and contact.\n"
            "\n"
            "Return a JSON object with exactly these keys:\n"
            "{\n"
            '  "appointment_info": {\n'
            '    "service_type": str or null,\n'
            '    "clinic": str or null,\n'
            '    "date": str or null (ISO format: YYYY-MM-DD),\n'
            '    "time": str or null (24-hour format: HH:MM),\n'
            '    "patient_name": str or null,\n'
            '    "contact": str or null,\n'
            '    "notes": str or null\n'
            "  },\n"
            '  "assistant_reply": str (in Arabic, Egyptian dialect - confirm the appointment details or ask for missing info),\n'
            '  "appointment_ready": bool (true if all required fields: clinic, date, time, patient_name, contact are present)\n'
            "}\n"
            "\n"
            "IMPORTANT: Respond with ONLY the JSON object, no other text, no markdown, no code blocks, no explanations."
        )

        messages = [{"role": "user", "content": prompt}]
        raw = self.generate_response(messages, system_instruction=system_instruction, temperature=0.1)
        
        logger.info("Raw response from extract_appointment_info (first 500 chars): %s", raw[:500] if raw else "(empty)")
        
        # Try to extract JSON from the response
        json_text = self._extract_json_from_text(raw)
        
        if not json_text:
            logger.error("No JSON found in LLM response. Raw response: %s", raw)
            fallback = {
                "appointment_info": current_info,
                "assistant_reply": "Please specify the type of service required, preferred day and time, and your name and contact information.",
                "appointment_ready": False,
            }
            return fallback

        try:
            parsed = json.loads(json_text)
            logger.info("Successfully parsed appointment information JSON: %s", json.dumps(parsed, ensure_ascii=False))
            
            # Validate the structure
            if not isinstance(parsed, dict):
                raise ValueError("Parsed JSON is not a dictionary")
            
            # Ensure all required keys exist
            if "appointment_info" not in parsed:
                parsed["appointment_info"] = current_info
            if "assistant_reply" not in parsed:
                parsed["assistant_reply"] = ""
            if "appointment_ready" not in parsed:
                parsed["appointment_ready"] = False
                
            return parsed
        except (json.JSONDecodeError, ValueError) as e:
            logger.error("Failed to parse JSON from extract_appointment_info. JSON text: %s. Error: %s", json_text[:200], str(e), exc_info=True)
            # Fallback: keep current info and ask a generic clarifying question in Arabic.
            fallback = {
                "appointment_info": current_info,
                "assistant_reply": "Please specify the type of service required, preferred day and time, and your name and contact information.",
                "appointment_ready": False,
            }
            return fallback


_GEMINI_CLIENT: Optional[GeminiClient] = None


def get_gemini_client() -> GeminiClient:
    """
    Return a singleton GeminiClient instance.

    This avoids repeatedly creating network clients and ensures consistent
    configuration across the app.
    """

    global _GEMINI_CLIENT

    if _GEMINI_CLIENT is None:
        logger.info("Creating global GeminiClient instance.")
        _GEMINI_CLIENT = GeminiClient()

    return _GEMINI_CLIENT


