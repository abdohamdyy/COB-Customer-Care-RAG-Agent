"""
LangGraph workflow definition for the COB Customer Care RAG Agent.

This graph orchestrates:
 - intent classification
 - KB RAG answering
 - appointment info collection
 - calendar booking
 - human escalation
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field, asdict
from typing import Any, Dict, List, Optional, TypedDict

from langgraph.graph import StateGraph, END

from agent.llm_client import get_gemini_client
from agent.tools import (
    kb_search_tool,
    calendar_booking_tool,
    human_escalation_tool,
    AppointmentInfo,
)


logger = logging.getLogger(__name__)


class AgentState(TypedDict, total=False):
    """
    Shared state that flows through the LangGraph workflow.
    """

    messages: List[Dict[str, str]]
    intent: str
    appointment_info: Dict[str, Any]
    appointment_ready: bool
    frustration_counter: int
    needs_human: bool
    escalation_reason: str
    escalation_summary: str
    tool_used: Optional[str]
    last_kb_results: List[Dict[str, Any]]
    last_calendar_result: Dict[str, Any]


def _append_assistant_message(state: AgentState, content: str) -> None:
    """Append an assistant message to the state messages in-place."""

    messages = state.get("messages", [])
    messages.append({"role": "assistant", "content": content})
    state["messages"] = messages


def classify_intent_node(state: AgentState) -> AgentState:
    """
    Node that classifies the user's intent using Gemini.
    """

    logger.info("Entering classify_intent_node.")
    gemini = get_gemini_client()

    messages = state.get("messages", [])
    if not messages:
        logger.warning("No messages present in state for classification; setting intent to 'unknown'.")
        state["intent"] = "unknown"
        return state

    user_message = messages[-1].get("content", "")
    history = messages[:-1]
    intent = gemini.classify_intent(user_message=user_message, history=history)

    state["intent"] = intent
    logger.info("Intent classified as '%s'.", intent)
    return state


def route_from_intent(state: AgentState) -> str:
    """
    Routing function used by LangGraph to decide next node based on intent.
    """

    intent = state.get("intent", "unknown")
    logger.info("Routing based on intent: %s", intent)

    if intent == "schedule_appointment":
        return "schedule_appointment"
    if intent == "kb_query":
        return "kb_query"
    if intent == "human_escalation":
        return "human_escalation"
    if intent == "small_talk":
        return "small_talk"

    # Unknown intents are treated as KB queries by default.
    return "kb_query"


def kb_handler_node(state: AgentState) -> AgentState:
    """
    Node that handles knowledge base queries via RAG.
    """

    logger.info("Entering kb_handler_node.")

    messages = state.get("messages", [])
    user_message = messages[-1].get("content", "") if messages else ""

    kb_results = kb_search_tool(user_message, top_k=3)
    state["last_kb_results"] = kb_results

    gemini = get_gemini_client()
    answer = gemini.rag_answer(question=user_message, kb_results=kb_results)
    _append_assistant_message(state, answer)

    state["tool_used"] = "kb_search"
    logger.info("kb_handler_node completed.")
    return state


def small_talk_node(state: AgentState) -> AgentState:
    """
    Node to handle simple small talk with Gemini directly.
    """

    logger.info("Entering small_talk_node.")
    gemini = get_gemini_client()

    messages = state.get("messages", [])
    system_instruction = (
        "You are a friendly, concise assistant for COB. Respond in natural Arabic. "
        "If the user starts asking about COB services or appointments, you can "
        "briefly answer and guide them to ask specific questions."
    )

    reply = gemini.generate_response(messages, system_instruction=system_instruction, temperature=0.7)
    _append_assistant_message(state, reply)

    state["tool_used"] = "none"
    logger.info("small_talk_node completed.")
    return state


def appointment_collect_info_node(state: AgentState) -> AgentState:
    """
    Node that asks Gemini to extract or complete appointment info.
    """

    logger.info("Entering appointment_collect_info_node.")

    gemini = get_gemini_client()
    messages = state.get("messages", [])
    current_info = state.get("appointment_info") or {}

    extraction = gemini.extract_appointment_info(history=messages, current_info=current_info)
    logger.debug("Appointment extraction result: %s", extraction)

    new_info_dict = extraction.get("appointment_info") or {}
    assistant_reply = extraction.get("assistant_reply", "")
    appointment_ready = bool(extraction.get("appointment_ready", False))

    state["appointment_info"] = new_info_dict
    state["appointment_ready"] = appointment_ready

    if assistant_reply:
        _append_assistant_message(state, assistant_reply)
    else:
        logger.warning("No assistant_reply provided by extraction; using generic prompt.")
        _append_assistant_message(
            state,
            "Please specify the type of service required, preferred day and time, and your name and contact information.",
        )

    state["tool_used"] = "appointment_info_extraction"
    logger.info(
        "appointment_collect_info_node completed. appointment_ready=%s", appointment_ready
    )
    return state


def route_after_appointment_info(state: AgentState) -> str:
    """
    Decide what to do after collecting appointment information.
    """

    ready = bool(state.get("appointment_ready"))
    logger.info("Routing after appointment info collection. ready=%s", ready)
    return "book" if ready else "wait"


def calendar_booking_node(state: AgentState) -> AgentState:
    """
    Node that books the appointment in Google Calendar.
    """

    logger.info("Entering calendar_booking_node.")

    info_dict = state.get("appointment_info") or {}
    booking_result = calendar_booking_tool(info_dict)
    state["last_calendar_result"] = booking_result
    state["tool_used"] = "calendar_booking"

    if booking_result.get("success"):
        html_link = booking_result.get("html_link")
        start = booking_result.get("start", {})
        end = booking_result.get("end", {})

        reply = (
            "تم حجز موعدك بنجاح.\n"
            f"من: {start.get('dateTime', '')}\n"
            f"إلى: {end.get('dateTime', '')}\n"
            f"رابط الموعد: {html_link}"
        )
        _append_assistant_message(state, reply)
        logger.info("calendar_booking_node booked successfully. event_id=%s", booking_result.get("event_id"))
    else:
        error_msg = booking_result.get("message", "حدث خطأ أثناء حجز الموعد.")
        _append_assistant_message(
            state,
            f"عذراً، لم أستطع إكمال حجز الموعد: {error_msg}",
        )
        logger.warning("calendar_booking_node failed with error: %s", error_msg)

    return state


def human_escalation_node(state: AgentState) -> AgentState:
    """
    Node that triggers human escalation.
    """

    logger.info("Entering human_escalation_node.")

    messages = state.get("messages", [])
    reason = state.get("escalation_reason", "Agent is not confident or user requested a human.")

    escalation = human_escalation_tool(messages, reason=reason)
    state["needs_human"] = escalation["needs_human"]
    state["escalation_reason"] = escalation["escalation_reason"]
    state["escalation_summary"] = escalation["conversation_summary"]
    state["tool_used"] = "human_escalation"

    _append_assistant_message(
        state,
        "سأقوم الآن بتحويل طلبك إلى ممثل خدمة العملاء لمساعدتك بشكل أفضل.",
    )

    logger.info("human_escalation_node completed.")
    return state


def frustration_check_node(state: AgentState) -> AgentState:
    """
    Node that checks and increments the frustration counter.

    If the agent keeps failing, this will eventually trigger escalation.
    """

    logger.info("Entering frustration_check_node.")

    counter = int(state.get("frustration_counter", 0)) + 1
    state["frustration_counter"] = counter
    logger.info("Frustration counter updated to %d.", counter)

    if counter >= 3 and not state.get("needs_human"):
        logger.warning("Frustration threshold reached; marking for escalation.")
        state["escalation_reason"] = "Multiple failed attempts to help the user."
        state["needs_human"] = True

    return state


def route_after_frustration(state: AgentState) -> str:
    """
    Route either to human escalation or end the graph based on frustration.
    """

    needs_human = bool(state.get("needs_human"))
    logger.info("Routing after frustration check. needs_human=%s", needs_human)
    return "escalate" if needs_human else "done"


def build_agent_graph() -> StateGraph:
    """
    Build and compile the LangGraph workflow for the agent.
    """

    logger.info("Building LangGraph workflow for COB agent.")

    workflow = StateGraph(AgentState)

    # Core nodes
    workflow.add_node("classify_intent", classify_intent_node)
    workflow.add_node("kb_query", kb_handler_node)
    workflow.add_node("small_talk", small_talk_node)
    workflow.add_node("schedule_appointment", appointment_collect_info_node)
    workflow.add_node("calendar_booking", calendar_booking_node)
    workflow.add_node("human_escalation", human_escalation_node)
    workflow.add_node("frustration_check", frustration_check_node)

    # Entry point
    workflow.set_entry_point("classify_intent")

    # Routing based on intent
    workflow.add_conditional_edges(
        "classify_intent",
        route_from_intent,
        {
            "kb_query": "kb_query",
            "schedule_appointment": "schedule_appointment",
            "human_escalation": "human_escalation",
            "small_talk": "small_talk",
        },
    )

    # KB and small talk flows go directly to frustration check.
    workflow.add_edge("kb_query", "frustration_check")
    workflow.add_edge("small_talk", "frustration_check")

    # Appointment flow: decide whether to book or ask for more details.
    workflow.add_conditional_edges(
        "schedule_appointment",
        route_after_appointment_info,
        {
            "book": "calendar_booking",
            "wait": END,
        },
    )

    # Booking terminates via frustration check (to track repeated failures if any).
    workflow.add_edge("calendar_booking", "frustration_check")

    # Human escalation goes straight to END.
    workflow.add_edge("human_escalation", END)

    # After frustration check, either escalate or end.
    workflow.add_conditional_edges(
        "frustration_check",
        route_after_frustration,
        {
            "escalate": "human_escalation",
            "done": END,
        },
    )

    compiled = workflow.compile()
    logger.info("LangGraph workflow compiled successfully.")
    return compiled


# Build a single shared graph instance.
AGENT_GRAPH = build_agent_graph()


def prepare_initial_state(
    user_message: str,
    existing_state: Optional[AgentState] = None,
) -> AgentState:
    """
    Prepare initial or updated state for a new user message.

    This function appends the latest user message to the history while
    preserving previously stored state such as appointment info.
    """

    logger.info("Preparing initial state for new user message.")

    state: AgentState = existing_state.copy() if existing_state else {}

    messages = state.get("messages", [])
    messages.append({"role": "user", "content": user_message})
    state["messages"] = messages

    # Ensure required keys exist with sensible defaults.
    state.setdefault("frustration_counter", 0)
    state.setdefault("needs_human", False)
    state.setdefault("appointment_info", {})

    return state


def run_agent_turn(
    user_message: str,
    existing_state: Optional[AgentState] = None,
) -> AgentState:
    """
    Run a single turn of the agent given the latest user message and
    optional existing state.
    """

    logger.info("Running agent turn.")
    state = prepare_initial_state(user_message=user_message, existing_state=existing_state)
    new_state: AgentState = AGENT_GRAPH.invoke(state)  # type: ignore[arg-type]
    logger.info("Agent turn completed.")
    return new_state


