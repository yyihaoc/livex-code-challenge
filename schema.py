from pydantic import BaseModel, Field

class BookInput(BaseModel):
    name: str = Field(description="name of the user")
    email: str = Field(description="email of the user")
    timezone: str = Field(description="timezone the user is in")
    start_time: str = Field(description="starting time of the booking in ISO 8601 format in UTC timezone")
    reason: str = Field(description="reason for booking")
    duration: int = Field(description="duration of meeting in minutes")
    
class ListInput(BaseModel):
    email: str = Field(description="user's email used for bookings")

class CancelInput(BaseModel):
    email: str = Field(description="email of the user")
    start_time: str = Field(description="ISO8601 start time to identify the meeting (e.g., 2025-09-12T07:00:00.000Z)")

class RescheduleInput(BaseModel):
    new_start_time: str = Field(description="starting time of the new booking in ISO 8601 format in UTC timezone (e.g., 2025-09-12T07:00:00.000Z)")
    email: str = Field(default=None, description="email of the user")
    old_start_time: str = Field(default=None, description="ISO8601 start time to identify the old meeting (e.g., 2025-09-12T07:00:00.000Z)")
    
