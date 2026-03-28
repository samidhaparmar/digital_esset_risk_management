from datetime import datetime

from pydantic import BaseModel

from app.schemas.common import ORMModel, TimestampedSchema
from app.schemas.note import NoteRead


class InvestigationSummaryRead(TimestampedSchema):
    id: int
    alert_id: int | None
    owner_user_id: int | None
    title: str
    status: str
    priority: str
    opened_at: datetime
    closed_at: datetime | None


class ActivityRead(BaseModel):
    kind: str
    title: str
    description: str
    occurred_at: datetime
    actor_user_id: int | None
    metadata: dict | None = None


class InvestigationGeneratedSummaryRead(BaseModel):
    headline: str
    risk_level: str
    status_label: str
    key_points: list[str]
    relationship_summary: str | None = None
    latest_note: str | None = None
    next_action: str | None = None


class AlertCaseSummaryRead(ORMModel):
    id: int
    signal_id: int | None
    wallet_id: int | None
    asset_id: int | None
    title: str
    message: str
    severity: str
    status: str
    trigger_score: float | None
    created_at: datetime
    updated_at: datetime


class InvestigationDetailRead(InvestigationSummaryRead):
    alert: AlertCaseSummaryRead | None = None
    notes: list[NoteRead]
    activity: list[ActivityRead] = []
    summary: InvestigationGeneratedSummaryRead | None = None
