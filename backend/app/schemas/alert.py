from decimal import Decimal
from typing import Literal

from app.schemas.common import ORMModel, TimestampedSchema
from app.schemas.asset import AssetRead
from app.schemas.investigation import (
    ActivityRead,
    InvestigationGeneratedSummaryRead,
    InvestigationSummaryRead,
)
from app.schemas.note import NoteRead
from app.schemas.signal import AlertSignalSummary
from app.schemas.wallet import WalletRead
from pydantic import BaseModel


class AlertRead(TimestampedSchema):
    id: int
    signal_id: int | None
    wallet_id: int | None
    asset_id: int | None
    title: str
    message: str
    severity: str
    status: str
    trigger_score: Decimal | None
    details: dict | None


class AlertStatusUpdate(BaseModel):
    status: Literal["new", "under_review", "closed"]


class AlertDetailRead(AlertRead):
    asset: AssetRead | None = None
    wallet: WalletRead | None = None
    signal: AlertSignalSummary | None
    investigation: InvestigationSummaryRead | None
    notes: list[NoteRead]
    activity: list[ActivityRead] = []
    investigation_summary: InvestigationGeneratedSummaryRead | None = None
