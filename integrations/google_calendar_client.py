"""
Google Calendar and Drive integration helpers for appointment booking.

This module provides thin wrappers around the Google Calendar and Drive APIs
to create appointment events and optionally attach files to them.

Environment variables and file paths are configured in `config.py`. The
authentication flow follows the official Google Python quickstarts.
"""

from __future__ import annotations

import logging
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, Optional

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from config import (
    GOOGLE_SCOPES,
    GOOGLE_CREDENTIALS_FILE,
    GOOGLE_TOKEN_FILE,
    GOOGLE_CALENDAR_ID,
)


logger = logging.getLogger(__name__)


def _get_credentials() -> Credentials:
    """
    Load or create OAuth2 credentials for Google APIs.

    This function closely follows the Google Python quickstart patterns.
    
    Raises:
        FileNotFoundError: If credentials.json file is not found.
        Exception: For other authentication errors.
    """

    creds: Optional[Credentials] = None

    # Check if credentials file exists before attempting OAuth flow
    credentials_path = Path(GOOGLE_CREDENTIALS_FILE)
    if not credentials_path.exists():
        error_msg = (
            f"Google Calendar credentials file not found: {GOOGLE_CREDENTIALS_FILE}\n"
            f"Please download credentials.json from Google Cloud Console and place it in the project root.\n"
            f"See GOOGLE_CALENDAR_SETUP.md for detailed instructions.\n"
            f"You can also set GOOGLE_CREDENTIALS_FILE environment variable to point to the credentials file."
        )
        logger.error(error_msg)
        raise FileNotFoundError(error_msg)

    try:
        creds = Credentials.from_authorized_user_file(GOOGLE_TOKEN_FILE, GOOGLE_SCOPES)
        logger.info("Loaded Google credentials from token file: %s", GOOGLE_TOKEN_FILE)
    except FileNotFoundError:
        logger.warning("Could not load existing token file; a new auth flow will be required.")
    except Exception as e:
        logger.warning("Error loading token file: %s. A new auth flow may be required.", e)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            logger.info("Refreshing expired Google credentials.")
            try:
                creds.refresh(Request())
            except Exception as e:
                logger.warning("Failed to refresh credentials: %s. Starting new OAuth flow.", e)
                creds = None
        
        if not creds:
            logger.info("Running OAuth flow to obtain new Google credentials.")
            try:
                flow = InstalledAppFlow.from_client_secrets_file(GOOGLE_CREDENTIALS_FILE, GOOGLE_SCOPES)
                creds = flow.run_local_server(port=0)
            except FileNotFoundError:
                # This should not happen since we checked above, but handle it anyway
                raise FileNotFoundError(
                    f"Credentials file not found: {GOOGLE_CREDENTIALS_FILE}. "
                    "Please ensure credentials.json exists in the project root."
                )
            except Exception as e:
                logger.error("OAuth flow failed: %s", e)
                raise

        # Save the credentials for the next run.
        try:
            with open(GOOGLE_TOKEN_FILE, "w", encoding="utf-8") as token:
                token.write(creds.to_json())
                logger.info("Saved new Google token file to: %s", GOOGLE_TOKEN_FILE)
        except Exception as e:
            logger.warning("Failed to save token file: %s", e)

    return creds


def get_calendar_service():
    """
    Build a Google Calendar service client.
    """

    creds = _get_credentials()
    service = build("calendar", "v3", credentials=creds)
    logger.info("Google Calendar service client created.")
    return service


def get_drive_service():
    """
    Build a Google Drive service client.
    """

    creds = _get_credentials()
    service = build("drive", "v3", credentials=creds)
    logger.info("Google Drive service client created.")
    return service


def add_attachment(calendar_service, drive_service, calendar_id: str, event_id: str, file_id: str) -> None:
    """
    Attach a Drive file to an existing Calendar event.

    This implementation is based on the snippet you provided.
    """

    logger.info(
        "Adding attachment to calendar event. calendar_id=%s, event_id=%s, file_id=%s",
        calendar_id,
        event_id,
        file_id,
    )

    file = drive_service.files().get(fileId=file_id).execute()
    event = calendar_service.events().get(calendarId=calendar_id, eventId=event_id).execute()
    attachments = event.get("attachments", [])

    attachments.append(
        {
            "fileUrl": file.get("alternateLink"),
            "mimeType": file.get("mimeType"),
            "title": file.get("title"),
        }
    )

    changes = {"attachments": attachments}

    calendar_service.events().patch(
        calendarId=calendar_id,
        eventId=event_id,
        body=changes,
        supportsAttachments=True,
    ).execute()

    logger.info("Attachment added successfully to event %s.", event_id)


def create_appointment_event(
    summary: str,
    description: str,
    start_datetime: datetime,
    end_datetime: datetime,
    patient_email: Optional[str] = None,
    location: Optional[str] = None,
    calendar_id: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Create a Calendar event for a COB clinic appointment.

    The default calendar is defined in config (`GOOGLE_CALENDAR_ID`).
    """

    calendar_id = calendar_id or GOOGLE_CALENDAR_ID
    logger.info("Creating appointment event in Google Calendar: %s", calendar_id)

    event_body: Dict[str, Any] = {
        "summary": summary,
        "location": location or "COB Main Clinic",
        "description": description,
        "start": {
            "dateTime": start_datetime.isoformat(),
            "timeZone": "UTC",
        },
        "end": {
            "dateTime": end_datetime.isoformat(),
            "timeZone": "UTC",
        },
        "reminders": {
            "useDefault": False,
            "overrides": [
                {"method": "email", "minutes": 24 * 60},
                {"method": "popup", "minutes": 10},
            ],
        },
    }

    if patient_email:
        event_body["attendees"] = [{"email": patient_email}]

    calendar_service = get_calendar_service()
    event = (
        calendar_service.events()
        .insert(calendarId=calendar_id, body=event_body, supportsAttachments=True)
        .execute()
    )

    logger.info("Appointment event created. event_id=%s", event.get("id"))
    return event


def create_appointment_with_optional_attachment(
    summary: str,
    description: str,
    start_datetime: datetime,
    duration_minutes: int,
    patient_email: Optional[str] = None,
    location: Optional[str] = None,
    attachment_file_id: Optional[str] = None,
    calendar_id: Optional[str] = None,
) -> Dict[str, Any]:
    """
    High-level helper to create an appointment event and optionally attach a file.

    Returns the full event resource from Google Calendar.
    """

    end_datetime = start_datetime + timedelta(minutes=duration_minutes)

    event = create_appointment_event(
        summary=summary,
        description=description,
        start_datetime=start_datetime,
        end_datetime=end_datetime,
        patient_email=patient_email,
        location=location,
        calendar_id=calendar_id,
    )

    if attachment_file_id:
        logger.info("Attachment file ID provided; attempting to attach to event.")
        calendar_service = get_calendar_service()
        drive_service = get_drive_service()
        add_attachment(
            calendar_service,
            drive_service,
            calendar_id or GOOGLE_CALENDAR_ID,
            event_id=event.get("id"),
            file_id=attachment_file_id,
        )
    else:
        logger.info("No attachment file ID provided; skipping attachment step.")

    return event


