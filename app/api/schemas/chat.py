
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=2000,
        examples=["Is Coach Sara teaching Yoga on Thursday, and how much is the monthly plan?"],
    )


class ChatResponse(BaseModel):
    answer: str