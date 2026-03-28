from __future__ import annotations

from datetime import UTC, datetime, timedelta

from sqlalchemy.orm import Session

from app.analytics.composite import build_composite_signal_payloads
from app.analytics.market_signals import compute_market_signal_payloads
from app.analytics.wallet_signals import compute_wallet_signal_payloads
from app.models.signal import Signal
from app.repositories.signal_repository import list_recent_signals, upsert_signal


def generate_signals(db: Session) -> list[Signal]:
    signal_payloads = compute_market_signal_payloads(db) + compute_wallet_signal_payloads(db)
    recent_signals = list_recent_signals(db, datetime.now(UTC) - timedelta(hours=24))
    signal_payloads.extend(build_composite_signal_payloads(signal_payloads, recent_signals))

    stored_signals: list[Signal] = []
    for payload in signal_payloads:
        signal = upsert_signal(
            db,
            asset_id=payload["asset_id"],
            wallet_id=payload["wallet_id"],
            signal_type=payload["signal_type"],
            observed_at=payload["observed_at"],
            title=payload["title"],
            description=payload["description"],
            severity=payload["severity"],
            score=payload["score"],
            metric_value=payload["metric_value"],
            details=payload["details"],
        )
        stored_signals.append(signal)

    db.flush()
    return stored_signals
