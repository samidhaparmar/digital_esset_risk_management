from app.schemas.common import TimestampedSchema


class RoleSummaryRead(TimestampedSchema):
    id: int
    name: str
    description: str | None


class UserRead(TimestampedSchema):
    id: int
    email: str
    full_name: str
    status: str
    role: RoleSummaryRead | None
