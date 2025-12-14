"""
Test script to continue a conversation and test appointment booking.

This script:
1. Continues the existing conversation to verify state persistence
2. Tests appointment booking functionality
"""

import requests
import json
import sys
from datetime import datetime, timedelta

# Fix encoding for Windows console
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# The conversation ID from your previous interaction
CONVERSATION_ID = "6af551c5-7b6e-4394-afb7-c40a49e9ae52"
BASE_URL = "http://127.0.0.1:5000"


def send_message(message: str, conversation_id: str = None) -> dict:
    """Send a message to the chat endpoint."""
    url = f"{BASE_URL}/chat"
    payload = {
        "message": message
    }
    if conversation_id:
        payload["conversation_id"] = conversation_id
    
    print(f"\n{'='*60}")
    print(f"Sending: {message}")
    print(f"Conversation ID: {conversation_id or 'NEW'}")
    print(f"{'='*60}")
    
    response = requests.post(url, json=payload)
    
    # Better error handling
    if response.status_code != 200:
        print(f"\n❌ Error: {response.status_code} {response.reason}")
        try:
            error_data = response.json()
            print(f"Error details: {json.dumps(error_data, indent=2, ensure_ascii=False)}")
        except:
            print(f"Response text: {response.text[:500]}")
        response.raise_for_status()
    
    result = response.json()
    
    print(f"\nResponse:")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    print(f"\nReply: {result.get('reply', 'N/A')}")
    print(f"Intent: {result.get('intent', 'N/A')}")
    print(f"Tool Used: {result.get('tool_used', 'N/A')}")
    print(f"Appointment Info: {result.get('appointment_info', {})}")
    print(f"Calendar Result: {result.get('calendar_result', None)}")
    
    return result


def main():
    """Test conversation continuation and appointment booking."""
    
    print("="*60)
    print("Testing Conversation State Persistence & Appointment Booking")
    print("="*60)
    
    # Step 1: Continue the conversation to verify state is stored
    print("\n[STEP 1] Continuing conversation to verify state persistence...")
    try:
        result1 = send_message(
            "شكراً! عايز أعرف تفاصيل أكتر عن جلسات الليزر",
            conversation_id=CONVERSATION_ID
        )
        if result1.get("needs_human"):
            print("\n⚠️  Previous conversation was escalated. Starting fresh conversation for appointment test...")
            # Use a new conversation ID for appointment booking
            appointment_conv_id = None
        else:
            appointment_conv_id = CONVERSATION_ID
    except Exception as e:
        print(f"\n⚠️  Error continuing conversation: {e}")
        print("Starting fresh conversation for appointment test...")
        appointment_conv_id = None
    
    # Step 2: Request an appointment booking with clear information
    print("\n[STEP 2] Requesting appointment booking...")
    
    # Calculate a date in the future (e.g., 3 days from now)
    future_date = (datetime.now() + timedelta(days=3)).strftime("%Y-%m-%d")
    # Use 24-hour format for time
    booking_time = "14:00"  # 2 PM in 24-hour format
    
    # Try booking an appointment with clear information
    booking_message = (
        f"عايز أحجز موعد لجلسة ليزر. "
        f"التاريخ: {future_date} "
        f"الوقت: {booking_time} "
        f"الاسم: أحمد محمد "
        f"رقم الهاتف: 01234567890 "
        f"العيادة: كوب العيادة الرئيسية"
    )
    
    result2 = send_message(
        booking_message,
        conversation_id=appointment_conv_id
    )
    
    # Get the conversation ID from the response (important for continuing)
    current_conv_id = result2.get("conversation_id") or appointment_conv_id
    
    # Step 3: Check if we need to provide more details or if booking succeeded
    appointment_info = result2.get("appointment_info", {})
    calendar_result = result2.get("calendar_result")
    
    if calendar_result:
        print("\n✅ Appointment booking completed successfully!")
        print(f"Calendar Result: {json.dumps(calendar_result, indent=2, ensure_ascii=False)}")
    elif appointment_info and (appointment_info.get("date") and appointment_info.get("time")):
        print(f"\n[STEP 3] Appointment info collected: {appointment_info}")
        print("Info seems complete but booking didn't happen. Checking...")
        # If info is collected but not booked yet, try confirming
        result3 = send_message(
            "نعم، كل المعلومات صحيحة. ممكن تحجز الموعد؟",
            conversation_id=current_conv_id
        )
        if result3.get("calendar_result"):
            print("\n✅ Appointment booking completed after confirmation!")
    else:
        print("\n[STEP 3] Agent is asking for more information. Providing details in structured format...")
        # Provide information in response to agent's question - use more explicit format
        result3 = send_message(
            f"الخدمة: جلسة ليزر للبشرة، التاريخ: {future_date}، الوقت: {booking_time}، "
            f"اسم المريض: أحمد محمد، رقم الهاتف: 01234567890، "
            f"العيادة: كوب العيادة الرئيسية",
            conversation_id=current_conv_id
        )
        
        # Update conversation ID
        current_conv_id = result3.get("conversation_id") or current_conv_id
        
        # Check if booking completed after providing details
        if result3.get("calendar_result"):
            print("\n✅ Appointment booking completed after providing details!")
        else:
            appointment_info_after = result3.get("appointment_info", {})
            print(f"\nAppointment info after step 3: {appointment_info_after}")
            
            # If still not booked, try one more time with even more explicit format
            if not appointment_info_after.get("date") or not appointment_info_after.get("time"):
                print("\n[STEP 4] Trying one more time with very explicit format...")
                result4 = send_message(
                    f"service_type: جلسة ليزر, date: {future_date}, time: {booking_time}, "
                    f"patient_name: أحمد محمد, contact: 01234567890, clinic: كوب العيادة الرئيسية",
                    conversation_id=current_conv_id
                )
                if result4.get("calendar_result"):
                    print("\n✅ Appointment booking completed!")
                else:
                    print(f"\nFinal appointment info: {result4.get('appointment_info', {})}")
                    print("\n⚠️  Appointment info extraction seems to have issues. Check server logs.")
    
    print("\n" + "="*60)
    print("Test completed!")
    print("="*60)


if __name__ == "__main__":
    try:
        main()
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to the server.")
        print("Make sure the Flask app is running on http://127.0.0.1:5000")
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

