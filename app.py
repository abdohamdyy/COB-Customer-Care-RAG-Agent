import logging
import uuid
from typing import Any, Dict, Optional

from flask import Flask, jsonify, request

from agent.graph import run_agent_turn, AgentState
from config import setup_logging


# Configure logging as early as possible.
setup_logging()
logger = logging.getLogger(__name__)


app = Flask(__name__)


# In-memory conversation store for demo purposes.
CONVERSATIONS: Dict[str, AgentState] = {}


@app.route("/health", methods=["GET"])
def health() -> Any:
    """
    Simple health check endpoint.
    """

    logger.info("Health check requested.")
    return jsonify({"status": "ok"}), 200


def _get_or_create_conversation_id(payload: Dict[str, Any]) -> str:
    """
    Extract or generate a conversation_id from the request payload.
    """

    conv_id = payload.get("conversation_id")
    if not conv_id:
        conv_id = str(uuid.uuid4())
        logger.info("Generated new conversation_id: %s", conv_id)
    else:
        logger.info("Using provided conversation_id: %s", conv_id)

    return conv_id


@app.route("/chat", methods=["POST"])
def chat() -> Any:
    """
    Main chat endpoint.

    Expects JSON:
        {
          "conversation_id": "optional-id",
          "message": "user message text"
        }
    """

    payload = request.get_json(force=True, silent=True) or {}
    logger.info("Received /chat request with payload: %s", payload)

    message = payload.get("message")
    if not message:
        logger.warning("Missing 'message' field in /chat request.")
        return jsonify({"error": "Missing 'message' field."}), 400

    conversation_id = _get_or_create_conversation_id(payload)

    existing_state: Optional[AgentState] = CONVERSATIONS.get(conversation_id)
    logger.info("Loaded existing state for conversation_id=%s: %s", conversation_id, bool(existing_state))

    try:
        new_state = run_agent_turn(user_message=message, existing_state=existing_state)
    except Exception as exc:  # pragma: no cover - unexpected runtime failure
        logger.error("Error while running agent turn.", exc_info=True)
        return (
            jsonify(
                {
                    "conversation_id": conversation_id,
                    "error": "AGENT_ERROR",
                    "message": str(exc),
                }
            ),
            500,
        )

    # Persist updated state in memory for subsequent turns.
    CONVERSATIONS[conversation_id] = new_state

    # Extract latest assistant reply and metadata.
    messages = new_state.get("messages", [])
    reply_text = ""
    if messages:
        # Last message should be from assistant.
        reply_text = messages[-1].get("content", "")

    response_body: Dict[str, Any] = {
        "conversation_id": conversation_id,
        "reply": reply_text,
        "intent": new_state.get("intent"),
        "tool_used": new_state.get("tool_used"),
        "appointment_info": new_state.get("appointment_info"),
        "needs_human": new_state.get("needs_human", False),
        "escalation_reason": new_state.get("escalation_reason"),
        "escalation_summary": new_state.get("escalation_summary"),
        "calendar_result": new_state.get("last_calendar_result"),
    }

    logger.info(
        "Responding to /chat for conversation_id=%s with intent=%s, needs_human=%s, tool_used=%s",
        conversation_id,
        response_body["intent"],
        response_body["needs_human"],
        response_body["tool_used"],
    )

    return jsonify(response_body), 200


if __name__ == "__main__":
    # This allows running the Flask app directly for local testing.
    logger.info("Starting Flask app on http://127.0.0.1:5000")
    app.run(host="0.0.0.0", port=5000, debug=False)


