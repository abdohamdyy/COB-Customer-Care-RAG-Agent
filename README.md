## COB Customer Care RAG Agent – Gemini + LangGraph + Flask API

This project implements a demo customer care chatbot for COB using:

- Flask REST API (tested via Postman)
- Gemini (via `google-genai`) as the main LLM
- A simple RAG pipeline over a synthetic knowledge base
- LangGraph to orchestrate dialog and tool usage
- Google Calendar (and Google Drive attachments) for appointment booking

### 1. Prerequisites

- Python 3.10+ recommended
- A valid Gemini API key exported as environment variable:
  - `GEMINI_API_KEY=...`
- Google Cloud / Workspace credentials for Calendar and Drive APIs following
  the official Python quickstarts.

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Google Calendar / Drive setup

Follow the Google Calendar Python quickstart (and Drive if you want attachments):

- Calendar quickstart: `https://developers.google.com/workspace/calendar/quickstart/python`
- Use the scope `https://www.googleapis.com/auth/calendar` (and optionally
  `https://www.googleapis.com/auth/drive.file` for attachments).
- Place your `credentials.json` in the project root or point to it via:
  - `GOOGLE_CREDENTIALS_FILE=/path/to/credentials.json`
- First run will create a `token.json` after consent.
- Optional environment variables:
  - `GOOGLE_TOKEN_FILE` (defaults to `token.json`)
  - `GOOGLE_CALENDAR_ID` (defaults to `primary`)

### 4. Configuration and logging

- Global configuration is defined in `config.py`.
- Logging is configured via `config.setup_logging()`. All logs are in English.
- You can control log level via:

```bash
export LOG_LEVEL=DEBUG
```

### 5. Running the Flask API

```bash
export GEMINI_API_KEY=your_api_key_here
python app.py
```

The server will start on `http://127.0.0.1:5000`.

### 6. API endpoints

- `GET /health` – simple health check.
- `POST /chat` – main chat endpoint.

Example request body for `/chat`:

```json
{
  "conversation_id": "optional-conversation-id",
  "message": "I want to book a dermatology appointment next Tuesday afternoon."
}
```

Example response (simplified):

```json
{
  "conversation_id": "generated-or-provided-id",
  "reply": "I have booked your dermatology appointment on 2025-06-12 at 15:00.",
  "intent": "schedule_appointment",
  "tool_used": "calendar_booking",
  "appointment_info": {
    "service_type": "Dermatology consultation",
    "date": "2025-06-12",
    "time": "15:00",
    "clinic": "COB Main Clinic"
  },
  "needs_human": false,
  "escalation_summary": null,
  "calendar_event_link": "https://www.google.com/calendar/event?..."
}
```

### 7. Synthetic knowledge base

The demo uses a synthetic knowledge base representing COB services, clinics,
and policies. It is defined in `agent/kb_data.py` and indexed into a simple
vector store defined in `agent/vector_store.py`.

### 8. LangGraph workflow

The LangGraph workflow and dialog logic live in `agent/graph.py`. It:

- Classifies intents (KB query, appointment scheduling, human escalation, etc.)
- Routes to KB RAG handling, appointment flow, or escalation
- Calls tools defined in `agent/tools.py`

### 9. Human escalation

When the agent is not confident or has failed multiple times, it will:

- Mark the state as `needs_human = true`
- Return an escalation summary in the API response that you can use to hand
  over to a human agent.

### 10. Testing

You can test the API using the provided test script:

```bash
python test_conversation.py
```

Or use Postman with the examples in `postman_examples.json`.

### 11. Project Structure

```
cob/
├── agent/              # Agent logic and LangGraph workflow
│   ├── graph.py        # LangGraph workflow definition
│   ├── llm_client.py   # Gemini client wrapper
│   ├── tools.py        # Tool wrappers (KB search, calendar, escalation)
│   ├── vector_store.py # Vector store for RAG
│   └── kb_data.py      # Synthetic knowledge base
├── integrations/       # External service integrations
│   └── google_calendar_client.py
├── app.py              # Flask API application
├── config.py           # Configuration and environment variables
├── test_conversation.py # Test script for conversations
└── requirements.txt    # Python dependencies
```

### 12. Additional Documentation

- `GOOGLE_CALENDAR_SETUP.md` - Detailed guide for Google Calendar setup
- `postman_examples.json` - Postman collection examples

### 13. Environment Variables

Create a `.env` file (or export environment variables) with:

```bash
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL_NAME=gemini-flash-latest
LOG_LEVEL=INFO
GOOGLE_CREDENTIALS_FILE=credentials.json
GOOGLE_TOKEN_FILE=token.json
GOOGLE_CALENDAR_ID=primary
```

### 14. Language Support

The agent supports **Egyptian Arabic** (اللهجة المصرية) for natural conversation. The knowledge base and responses are in Arabic, while code comments and logs are in English.

---

## 📝 Notes

- This is a demo project for interview purposes
- Conversation state is stored in-memory (not suitable for production)

