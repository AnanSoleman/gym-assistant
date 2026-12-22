# app/repositories/bookings.py
from dataclasses import dataclass


@dataclass(frozen=True)
class Booking:
    """One class booking."""
    reference: str
    class_id: int
    member_name: str
    phone: str


class InMemoryBookingRepository:
    """Keeps bookings in a dictionary. A restart loses them all: Sessions 5-6 replace this."""

    def __init__(self):
        self._by_reference: dict[str, Booking] = {}

    def add(self, booking: Booking) -> None:
        self._by_reference[booking.reference] = booking

    def get(self, reference: str) -> Booking | None:
        return self._by_reference.get(reference)

    def delete(self, reference: str) -> None:
        self._by_reference.pop(reference, None)

    def count_for_class(self, class_id: int) -> int:
        return sum(1 for b in self._by_reference.values() if b.class_id == class_id)

    def member_has_booking(self, class_id: int, phone: str) -> bool:
        return any(b.class_id == class_id and b.phone == phone for b in self._by_reference.values())