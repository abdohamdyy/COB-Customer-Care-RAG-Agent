# Mock Data Usage Guide (Egyptian Arabic)

This file contains mock data in Egyptian Arabic for all data types used in the RAG system.

## Available Files

### `mock_data_egyptian.py`
Python file containing all mock data organized in variables.

## Available Data Types

### 1. Knowledge Base Documents (KB Documents)
```python
from agent.mock_data_egyptian import KB_DOCUMENTS_MOCK

# Using knowledge base data
for doc in KB_DOCUMENTS_MOCK:
    print(doc["title"])
    print(doc["content"])
```

### 2. API Responses
```python
from agent.mock_data_egyptian import API_RESPONSES_MOCK

# Using mock API response
response = API_RESPONSES_MOCK[0]
print(response["reply"])
```

### 3. Appointment Information
```python
from agent.mock_data_egyptian import APPOINTMENT_INFO_MOCK

# Using mock appointment information
appointment = APPOINTMENT_INFO_MOCK[0]
print(appointment["patient_name"])
```

### 4. Calendar Results
```python
from agent.mock_data_egyptian import CALENDAR_RESULT_MOCK

# Using mock calendar result
calendar_result = CALENDAR_RESULT_MOCK[0]
if calendar_result["success"]:
    print(calendar_result["html_link"])
```

### 5. Escalation Reasons
```python
from agent.mock_data_egyptian import ESCALATION_REASONS_MOCK

# Using mock escalation reason
reason = ESCALATION_REASONS_MOCK[0]
```

### 6. Escalation Summaries
```python
from agent.mock_data_egyptian import ESCALATION_SUMMARIES_MOCK

# Using mock escalation summary
summary = ESCALATION_SUMMARIES_MOCK[0]
```

### 7. Replies
```python
from agent.mock_data_egyptian import REPLIES_MOCK

# Using mock reply
reply = REPLIES_MOCK[0]
```

## Helper Functions

### Getting Random Data

```python
from agent.mock_data_egyptian import (
    get_random_api_response,
    get_random_appointment_info,
    get_random_kb_document,
    get_all_kb_documents
)

# Get random API response
random_response = get_random_api_response()

# Get random appointment information
random_appointment = get_random_appointment_info()

# Get random knowledge base document
random_doc = get_random_kb_document()

# Get all knowledge base documents
all_docs = get_all_kb_documents()
```

## Usage Examples

### Example 1: Using Knowledge Base Data in Tests

```python
from agent.mock_data_egyptian import KB_DOCUMENTS_MOCK
from agent.vector_store import get_vector_store

# Add mock data to knowledge base
store = get_vector_store()
# ... use data in tests
```

### Example 2: Simulating API Response

```python
from agent.mock_data_egyptian import get_random_api_response

# Simulate API response
mock_response = get_random_api_response()
print(f"Intent: {mock_response['intent']}")
print(f"Reply: {mock_response['reply']}")
```

### Example 3: Testing Appointment Information

```python
from agent.mock_data_egyptian import APPOINTMENT_INFO_MOCK
from agent.tools import AppointmentInfo

# Convert mock data to AppointmentInfo
for appt_data in APPOINTMENT_INFO_MOCK:
    if appt_data["patient_name"]:  # Skip empty data
        appt = AppointmentInfo(**appt_data)
        print(f"Patient: {appt.patient_name}")
```

## Notes

- All data is in Egyptian Arabic (Egyptian dialect)
- Mock data is intended for testing and development only
- You can add more data according to your needs
- Data is organized for easy use in tests and mocking

## Future Updates

Can add:
- More response examples
- Mock data for different scenarios
- Mock data for error handling
- Mock data for special cases
