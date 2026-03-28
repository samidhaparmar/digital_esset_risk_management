from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, StrictBool

from app.schemas.common import ORMModel, TimestampedSchema


class AssetRead(TimestampedSchema):
    id: int
    symbol: str
    name: str
    asset_type: str
    network: str | None
    is_active: bool


class MarketTickRead(ORMModel):
    id: int
    asset_id: int
    price_usd: Decimal
    volume_24h_usd: Decimal | None
    market_cap_usd: Decimal | None
    recorded_at: datetime


class AssetWatchlistUpdate(BaseModel):
    watched: StrictBool
