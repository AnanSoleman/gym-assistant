
import logging
import secrets

from app.core.enums import ClassType, Weekday
from app.core.errors import ConflictError, NotFoundError
from app.repositories.bookings import Booking, InMemoryBookingRepository
from app.repositories.classes import ClassRepository, GymClass

logger = logging.getLogger(__name__)


class BookingService:
    """Classes, free spots and bookings: the gym's booking rules live here."""

    def __init__(self, classes: ClassRepository, bookings: InMemoryBookingRepository):
        self.classes = classes
        self.bookings = bookings

    def list_classes(self, class_type: ClassType | None = None, day: Weekday | None = None) -> list[GymClass]:
        return self.classes.list(class_type=class_type, day=day)

    def get_class(self, class_id: int) -> GymClass:
        gym_class = self.classes.get(class_id)
        if gym_class is None:
            raise NotFoundError(f"There is no class with id {class_id}.")
        return gym_class

    def spots_left(self, class_id: int) -> int:
        gym_class = self.get_class(class_id)
        return gym_class.capacity - self.bookings.count_for_class(class_id)

    def book(self, class_id: int, member_name: str, phone: str) -> Booking:
        gym_class = self.get_class(class_id)
        label = f"{gym_class.class_type.title()} with Coach {gym_class.coach} on {gym_class.day.title()} at {gym_class.time}"

        if self.spots_left(class_id) <= 0:
            raise ConflictError(f"{label} is full.")
        if self.bookings.member_has_booking(class_id, phone):
            raise ConflictError(f"You are already booked in {label}.")

        booking = Booking(
            reference=f"PFC-{secrets.token_hex(3).upper()}",
            class_id=class_id,
            member_name=member_name,
            phone=phone,
        )
        self.bookings.add(booking)
        # Log the reference only: never the member's name or phone (constraint C-4)
        logger.info("Booking %s created", booking.reference)
        return booking

    def get_booking(self, reference: str, phone: str) -> Booking:
        booking = self.bookings.get(reference)
        # Same answer for "doesn't exist" and "not yours", so nobody can guess references
        if booking is None or booking.phone != phone:
            raise NotFoundError(f"There is no booking {reference} for this phone number.")
        return booking

    def cancel(self, reference: str, phone: str) -> None:
        booking = self.get_booking(reference, phone)
        self.bookings.delete(booking.reference)
        logger.info("Booking %s cancelled", reference)