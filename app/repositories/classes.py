# app/repositories/classes.py
import json
from dataclasses import dataclass
from pathlib import Path

from app.core.enums import ClassType, Weekday


@dataclass(frozen=True)
class GymClass:
    """One group class in the weekly timetable."""
    id: int
    class_type: ClassType
    coach: str
    day: Weekday
    time: str
    capacity: int


class ClassRepository:
    """Reads the gym's classes. For now from a JSON file; from Session 5, from PostgreSQL."""

    def __init__(self, path: Path):
        rows = json.loads(path.read_text(encoding="utf-8"))
        self._classes = [
            GymClass(
                id=row["id"],
                class_type=ClassType(row["class_type"]),
                coach=row["coach"],
                day=Weekday(row["day"]),
                time=row["time"],
                capacity=row["capacity"],
            )
            for row in rows
        ]

    def list(self, class_type: ClassType | None = None, day: Weekday | None = None) -> list[GymClass]:
        classes = self._classes
        if class_type is not None:
            classes = [c for c in classes if c.class_type == class_type]
        if day is not None:
            classes = [c for c in classes if c.day == day]
        return classes

    def get(self, class_id: int) -> GymClass | None:
        return next((c for c in self._classes if c.id == class_id), None)