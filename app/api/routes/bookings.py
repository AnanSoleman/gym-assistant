# app/api/routes/bookings.py
from typing import Annotated

from fastapi import APIRouter, Header, Path, status

from app.api.dependencies import BookingServiceDep
from app.api.schemas.bookings import PHONE_PATTERN, REFERENCE_PATTERN, BookingCreate, BookingOut
from app.api.schemas.errors import INVALID_INPUT, ErrorResponse
from app.repositories.bookings import Booking
from app.services.booking import BookingService

router = APIRouter(
    prefix="/bookings",
    tags=["bookings"],
    responses={**INVALID_INPUT, 404: {"model": ErrorResponse, "description": "No such class or booking"}},
)

Reference = Annotated[str, Path(pattern=REFERENCE_PATTERN, description="The booking reference, like PFC-3F9A1C")]
# The phone travels in a header, not in the URL: URLs end up in server logs (constraint C-4)
MemberPhone = Annotated[str, Header(alias="X-Member-Phone", pattern=PHONE_PATTERN)]


def to_out(booking: Booking, service: BookingService) -> BookingOut:
    gym_class = service.get_class(booking.class_id)
    return BookingOut(
        reference=booking.reference,
        class_id=booking.class_id,
        class_type=gym_class.class_type,
        coach=gym_class.coach,
        day=gym_class.day,
        time=gym_class.time,
        member_name=booking.member_name,
    )


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    responses={409: {"model": ErrorResponse, "description": "The class is full, or you are already booked in it"}},
)
def book_class(request: BookingCreate, service: BookingServiceDep) -> BookingOut:
    """Book a spot in a class. The member has already confirmed the details."""
    booking = service.book(
        class_id=request.class_id,
        member_name=request.member_name,
        phone=request.phone,
    )
    return to_out(booking, service)


@router.get("/{reference}")
def get_booking(reference: Reference, phone: MemberPhone, service: BookingServiceDep) -> BookingOut:
    """Look up a booking. Only the phone number that booked it can see it."""
    return to_out(service.get_booking(reference, phone), service)


@router.delete("/{reference}", status_code=status.HTTP_204_NO_CONTENT)
def cancel_booking(reference: Reference, phone: MemberPhone, service: BookingServiceDep) -> None:
    """Cancel a booking and free its spot."""
    service.cancel(reference, phone)