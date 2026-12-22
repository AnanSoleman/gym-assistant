import logging 
import secrets

from app.core.enums import ClassType, Weekday
from app.core.errors import NotFoundError
from app.repositories.classes import ClassRepository, GymClass


class BookingService:
    """Classes, free spots and bookings: the gym's booking rules live here."""

    def __init__(self, classes: ClassRepository):
        self.classes = classes

    def list_classes(self, class_type: ClassType | None = None, day: Weekday | None = None) -> list[GymClass]:
        return self.classes.list(class_type=class_type, day=day)

    def get_class(self, class_id: int) -> GymClass:
        gym_class = self.classes.get(class_id)
        if gym_class is None:
            raise NotFoundError(f"There is no class with id {class_id}.")
        return gym_class

    def spots_left(self, class_id: int) -> int:
        # No bookings yet: every class has all its spots free (Step 6 changes this)
        return self.get_class(class_id).capacity