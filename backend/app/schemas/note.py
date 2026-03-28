from pydantic import BaseModel, Field, field_validator

from app.schemas.common import TimestampedSchema


class NoteCreate(BaseModel):
    body: str = Field(min_length=1, max_length=4000)

    @field_validator("body")
    @classmethod
    def validate_body(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Note body cannot be empty")
        return cleaned


class NoteRead(TimestampedSchema):
    id: int
    investigation_id: int | None
    alert_id: int | None
    user_id: int | None
    body: str
