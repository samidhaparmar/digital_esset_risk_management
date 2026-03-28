from datetime import datetime
from decimal import Decimal

from app.schemas.common import ORMModel, TimestampedSchema


class SignalRead(TimestampedSchema):
    id: int
    asset_id: int | None
    wallet_id: int | None
    signal_type: str
    severity: str
    status: str
    title: str
    description: str | None
    score: Decimal | None
    metric_value: Decimal | None
    details: dict | None
    observed_at: datetime


class AlertSignalSummary(ORMModel):
    id: int
    signal_type: str
    severity: str
    title: str
    score: Decimal | None
    metric_value: Decimal | None
    observed_at: datetime
