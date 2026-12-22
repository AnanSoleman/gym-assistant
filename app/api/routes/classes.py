# app/api/routes/classes.py
from typing import Annotated

from fastapi import APIRouter, Path, Query

from app.api.dependencies import BookingServiceDep
from app.api.schemas.classes import AvailabilityOut, ClassOut
from app.api.schemas.errors import INVALID_INPUT, ErrorResponse
from app.core.enums import ClassType, Weekday
from app.repositories.classes import GymClass

router = APIRouter(
    prefix="/classes",
    tags=["classes"],
    responses={**INVALID_INPUT, 404: {"model": ErrorResponse, "description": "No class with this id"}},
)

ClassId = Annotated[int, Path(ge=1, description="The class id, from GET /classes")]


def to_out(gym_class: GymClass) -> ClassOut:
    return ClassOut(
        id=gym_class.id,
        class_type=gym_class.class_type,
        coach=gym_class.coach,
        day=gym_class.day,
        time=gym_class.time,
        capacity=gym_class.capacity,
    )


@router.get("")
def list_classes(
    service: BookingServiceDep,
    class_type: Annotated[ClassType | None, Query(alias="type")] = None,
    day: Weekday | None = None,
) -> list[ClassOut]:
    """List the gym's classes. Filter by type, by day, or both."""
    return [to_out(c) for c in service.list_classes(class_type=class_type, day=day)]


@router.get("/{class_id}")
def get_class(class_id: ClassId, service: BookingServiceDep) -> ClassOut:
    """One class, by id."""
    return to_out(service.get_class(class_id))


@router.get("/{class_id}/availability")
def availability(class_id: ClassId, service: BookingServiceDep) -> AvailabilityOut:
    """How many spots are still free in this class."""
    gym_class = service.get_class(class_id)
    return AvailabilityOut(
        class_id=class_id,
        capacity=gym_class.capacity,
        spots_left=service.spots_left(class_id),
    )