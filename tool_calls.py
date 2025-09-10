import requests
import os
from langchain_core.tools import tool
from schema import BookInput, ListInput, CancelInput, RescheduleInput
from dotenv import load_dotenv

load_dotenv()

eventType_15 = int(os.getenv("CAL_EVENT_TYPE_ID_15"))
eventType_30 = int(os.getenv("CAL_EVENT_TYPE_ID_30"))

@tool("add-bookings-tool", args_schema=BookInput, return_direct=True)
def add_bookings(name: str, email: str, timezone: str, start_time: str, reason: str, duration: int) -> dict:
    """List the bookings for the associated user's email"""
    url = "https://api.cal.com/v2/bookings"

    if duration == 30:
        eventTypeID = eventType_30
    elif duration == 15:
        eventTypeID = eventType_15

    payload = {
        "attendee": {
            "language": "en",
            "name": name,
            "timeZone": timezone,
            "email": email
        },
        "start": start_time,
        "bookingFieldsResponses": { "reason": reason },
        "eventTypeId": eventTypeID
    }
    headers = {
        "Authorization": os.getenv("CAL_API_KEY"),
        "cal-api-version": "2024-08-13",
        "Content-Type": "application/json"
    }

    response = requests.post(url, json=payload, headers=headers)

    return response.json()

@tool("list-bookings-tool", args_schema=ListInput, return_direct=True)
def list_bookings(email: str) -> dict:
    """List the bookings for the associated user's email"""
    url = "https://api.cal.com/v2/bookings"
    querystring = {"take":"100","attendeeEmail": email}
    headers = {
        "Authorization": os.getenv("CAL_API_KEY"),
        "cal-api-version": "2024-08-13"
    }

    response = requests.get(url, headers=headers, params=querystring)

    return response.json()

@tool("cancel-bookings-tool", args_schema=CancelInput, return_direct=True)
def cancel_bookings(email: str, start_time: str) -> dict:
    """Cancel the booking with the associated booking id or email and start_time"""
    # To find out the associated booking uid
    headers = {
        "Authorization": os.getenv("CAL_API_KEY"),
        "cal-api-version": "2024-08-13"
    }
    r = requests.get(
        "https://api.cal.com/v2/bookings",
        headers=headers,
        params={"take":"100","attendeeEmail": email}
    )

    if r.status_code >= 400:
        return {"error": "Failed to fetch bookings", "status_code": r.status_code, "body": r.text}
    
    items = (r.json() or {}).get("data", [])

    match = next((b for b in items if b.get("start") == start_time), None)
    if not match:
        return {"error": "No booking found for that email and time", "email": email, "start_time": start_time}
    booking_uid = match.get("uid")

    url = f"https://api.cal.com/v2/bookings/{booking_uid}/cancel"

    # Cancellation step
    payload = {
        "cancellationReason": "User requested cancellation"
    }
    headers = {
        "Authorization": os.getenv("CAL_API_KEY"),
        "cal-api-version": "2024-08-13",
        "Content-Type": "application/json"
    }

    response = requests.post(url, json=payload, headers=headers)
    return response.json()

@tool("reschedule-bookings-tool", args_schema=RescheduleInput, return_direct=True)
def reschedule_bookings(new_start_time: str, email: str, old_start_time: str) -> dict:
    """Reschedule the booking with the associated booking id to the new start time"""
    if not (email and old_start_time and new_start_time):
        return {"error": "Need either booking_id OR (email AND old_start_time)"}
    
    headers = {
        "Authorization": os.getenv("CAL_API_KEY"),
        "cal-api-version": "2024-08-13"
    }
    r = requests.get(
        "https://api.cal.com/v2/bookings",
        headers=headers,
        params={"take":"100","attendeeEmail": email}
    )

    if r.status_code >= 400:
        return {"error": "Failed to fetch bookings", "status_code": r.status_code, "body": r.text}

    items = (r.json() or {}).get("data", [])
    match = next((b for b in items if b.get("start") == old_start_time), None)
    if not match:
        return {"error": "No booking found for that email and time", "email": email, "start_time": old_start_time}
    id = match.get("uid")

    url = f"https://api.cal.com/v2/bookings/{id}/reschedule"

    payload = { "start": new_start_time }
    headers = {
        "Authorization": os.getenv("CAL_API_KEY"),
        "cal-api-version": "2024-08-13",
        "Content-Type": "application/json"
    }

    response = requests.post(url, json=payload, headers=headers)
    return response.json()
