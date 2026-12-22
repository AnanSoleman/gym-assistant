# app/api/schemas/classes.py
from pydantic import BaseModel

from app.core.enums import ClassType, Weekday


class ClassOut(BaseModel):
    id: int
    class_type: ClassType
    coach: str
    day: Weekday
    time: str
    capacity: int


class AvailabilityOut(BaseModel):
    class_id: int
    capacity: int
    spots_left: int