import logging
import os
from pathlib import Path


"""
Global configuration for the COB Customer Care RAG Agent.

All environment variables and high-level settings are defined here so that
the rest of the codebase can import them without depending directly on
os.environ.
"""


BASE_DIR = Path(__file__).resolve().parent


# Gemini / Google GenAI settings
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL_NAME = os.getenv("GEMINI_MODEL_NAME", "gemini-flash-latest")


# Google Calendar / Drive settings
GOOGLE_SCOPES = [
    "https://www.googleapis.com/auth/calendar",
    "https://www.googleapis.com/auth/drive.file",
]

# Path to OAuth2 credentials and token as used in Google Python quickstart.
GOOGLE_CREDENTIALS_FILE = os.getenv("GOOGLE_CREDENTIALS_FILE", "credentials.json")
GOOGLE_TOKEN_FILE = os.getenv("GOOGLE_TOKEN_FILE", "token.json")

# Calendar ID to use for appointments (can be 'primary' or a specific calendar).
GOOGLE_CALENDAR_ID = os.getenv("GOOGLE_CALENDAR_ID", "primary")


def setup_logging() -> None:
    """
    Configure root logging for the whole application.

    Logs are in English and use a simple, informative format. This function
    should be called once at application startup (for example from Flask app).
    """

    log_level = os.getenv("LOG_LEVEL", "INFO").upper()

    logging.basicConfig(
        level=getattr(logging, log_level, logging.INFO),
        format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
    )


