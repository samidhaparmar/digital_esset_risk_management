from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, StrictBool

from app.schemas.common import ORMModel, TimestampedSchema


class WalletRead(TimestampedSchema):
    id: int
    label: str
    address: str
    wallet_type: str
    risk_level: str
    monitored: bool
    jurisdiction: str | None
    description: str | None
    primary_asset_id: int | None


class WalletFlowRead(ORMModel):
    id: int
    wallet_id: int
    asset_id: int
    direction: str
    amount: Decimal
    tx_hash: str | None
    counterparty_address: str | None
    occurred_at: datetime


class WalletWatchlistUpdate(BaseModel):
    watched: StrictBool


class WalletRelationshipRead(BaseModel):
    wallet_id: int | None
    counterparty_address: str
    label: str | None
    monitored: bool
    relationship_type: str
    inbound_transfer_count: int
    outbound_transfer_count: int
    inbound_volume: Decimal
    outbound_volume: Decimal
    total_volume: Decimal
    last_seen_at: datetime


class WalletClusterHintRead(BaseModel):
    title: str
    confidence: str
    summary: str
    dominant_direction: str
    wallet_count: int
    supporting_counterparties: list[str]


class WalletRelationshipSnapshotRead(BaseModel):
    top_related: list[WalletRelationshipRead]
    recent_inbound: list[WalletRelationshipRead]
    recent_outbound: list[WalletRelationshipRead]
    cluster_label: str | None = None
    summary: str | None = None
    entity_hints: list[WalletClusterHintRead] = []
