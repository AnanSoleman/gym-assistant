# app/api/schemas/bookings.py
from pydantic import BaseModel, Field

from app.core.enums import ClassType, Weekday

# An Egyptian mobile number: 010, 011, 012 or 015, then 8 digits
PHONE_PATTERN = r"^01[0125][0-9]{8}$"
# A booking reference like PFC-3F9A1C
REFERENCE_PATTERN = r"^PFC-[0-9A-F]{6}$"


class BookingCreate(BaseModel):
    class_id: int = Field(ge=1, examples=[5])
    member_name: str = Field(min_length=2, max_length=80, examples=["Ahmed Hassan"])
    phone: str = Field(pattern=PHONE_PATTERN, examples=["01012345678"])


class BookingOut(BaseModel):
    """What the member gets back. The phone number is never sent back."""
    reference: str
    class_id: int
    class_type: ClassType
    coach: str
    day: Weekday
    time: str
    member_name: str