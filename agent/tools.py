"""
Tool wrappers used by the LangGraph agent.

This module exposes:
 - KB search tool
 - Google Calendar appointment booking tool
 - Human escalation tool

Each tool logs its activity in English and returns simple Python data
structures that can be serialized in API responses.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional

from agent.vector_store import kb_search
from integrations.google_calendar_client import create_appointment_with_optional_attachment


logger = logging.getLogger(__name__)


@dataclass
class AppointmentInfo:
    """Structured representation of an appointment booking request."""

    service_type: Optional[str] = None
    clinic: Optional[str] = None
    date: Optional[str] = None  # ISO date string, e.g. "2025-06-12"
    time: Optional[str] = None  # HH:MM (24h)
    patient_name: Optional[str] = None
    contact: Optional[str] = None  # email or phone
    notes: Optional[str] = None
    attachment_file_id: Optional[str] = None


def kb_search_tool(query: str, top_k: int = 3) -> List[Dict[str, Any]]:
    """
    High-level KB search tool function.

    This is what the agent will call to retrieve relevant KB snippets.
    """

    logger.info("KB search tool called with query: %s", query)
    results = kb_search(query, top_k=top_k)
    logger.info("KB search tool returning %d results.", len(results))
    return results


def _parse_datetime_from_appointment(info: AppointmentInfo) -> Optional[datetime]:
    """
    Attempt to parse a combined datetime from the appointment info.

    For demo purposes, this method expects `date` as YYYY-MM-DD and `time`
    as HH:MM (24-hour). In real systems, you would use proper NLU and
    timezone handling.
    """

    if not info.date or not info.time:
        logger.warning("Cannot parse datetime: missing date or time in appointment info.")
        return None

    try:
        combined_str = f"{info.date} {info.time}"
        dt = datetime.strptime(combined_str, "%Y-%m-%d %H:%M")
        logger.info("Parsed appointment datetime: %s", dt.isoformat())
        return dt
    except ValueError:
        logger.error("Failed to parse datetime from '%s %s'.", info.date, info.time)
        return None


def calendar_booking_tool(appointment_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Book an appointment in Google Calendar based on structured data.

    Expects a dict that can be unpacked into AppointmentInfo. Returns a dict
    with event details suitable for API responses.
    """

    logger.info("Calendar booking tool called with data: %s", appointment_data)

    info = AppointmentInfo(**appointment_data)
    start_dt = _parse_datetime_from_appointment(info)

    if start_dt is None:
        logger.warning("Calendar booking aborted: invalid or missing datetime.")
        return {
            "success": False,
            "error": "INVALID_DATETIME",
            "message": "Appointment date or time is missing or invalid.",
        }

    summary = f"COB Appointment - {info.service_type or 'General Consultation'}"
    description_lines = [
        f"Service type: {info.service_type or 'N/A'}",
        f"Clinic: {info.clinic or 'COB Main Clinic'}",
        f"Patient name: {info.patient_name or 'N/A'}",
        f"Contact: {info.contact or 'N/A'}",
    ]
    if info.notes:
        description_lines.append(f"Notes: {info.notes}")

    description = "\n".join(description_lines)

    try:
        event = create_appointment_with_optional_attachment(
            summary=summary,
            description=description,
            start_datetime=start_dt,
            duration_minutes=30,
            patient_email=info.contact if info.contact and "@" in info.contact else None,
            location=info.clinic or "COB Main Clinic",
            attachment_file_id=info.attachment_file_id,
        )
    except FileNotFoundError as exc:
        # Special handling for missing credentials file
        error_msg = str(exc)
        if "credentials.json" in error_msg or "credentials" in error_msg.lower():
            user_friendly_msg = (
                "Google Calendar credentials file not found. "
                "Please download credentials.json from Google Cloud Console and place it in the project directory. "
                "See GOOGLE_CALENDAR_SETUP.md for detailed instructions."
            )
        else:
            user_friendly_msg = f"Required file not found: {error_msg}"
        logger.error("Error while creating Google Calendar event: %s", error_msg, exc_info=True)
        return {
            "success": False,
            "error": "CALENDAR_CREDENTIALS_MISSING",
            "message": user_friendly_msg,
        }
    except Exception as exc:  # pragma: no cover - external API failure path
        logger.error("Error while creating Google Calendar event.", exc_info=True)
        return {
            "success": False,
            "error": "CALENDAR_API_ERROR",
            "message": str(exc),
        }

    result = {
        "success": True,
        "event_id": event.get("id"),
        "html_link": event.get("htmlLink"),
        "start": event.get("start"),
        "end": event.get("end"),
        "summary": event.get("summary"),
        "location": event.get("location"),
    }

    logger.info("Calendar booking tool successfully created event: %s", result["event_id"])
    return result


def human_escalation_tool(
    conversation_history: List[Dict[str, str]],
    reason: str,
) -> Dict[str, Any]:
    """
    Human escalation tool.

    Summarizes the conversation and returns a payload that can be logged or
    sent to a human agent. For this demo, we simply return it to the API.
    """

    logger.warning("Human escalation tool triggered. Reason: %s", reason)

    summary_lines: List[str] = []
    for msg in conversation_history[-10:]:
        role = msg.get("role", "user").upper()
        content = msg.get("content", "")
        summary_lines.append(f"{role}: {content}")

    summary = "\n".join(summary_lines)

    escalation_payload = {
        "needs_human": True,
        "escalation_reason": reason,
        "conversation_summary": summary,
    }

    logger.info("Human escalation payload prepared.")
    return escalation_payload


