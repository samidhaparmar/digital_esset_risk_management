from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal


@dataclass(slots=True)
class MarketTickPayload:
    asset_id: int
    price_usd: Decimal
    volume_24h_usd: Decimal | None
    market_cap_usd: Decimal | None
    recorded_at: datetime


@dataclass(slots=True)
class WalletFlowPayload:
    wallet_id: int
    asset_id: int
    direction: str
    amount: Decimal
    tx_hash: str
    counterparty_address: str | None
    occurred_at: datetime
