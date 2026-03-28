from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.signal import Signal


def upsert_signal(
    db: Session,
    *,
    asset_id: int | None,
    wallet_id: int | None,
    signal_type: str,
    observed_at: datetime,
    title: str,
    description: str | None,
    severity: str,
    score: Decimal | None,
    metric_value: Decimal | None,
    details: dict | None,
) -> Signal:
    statement = (
        select(Signal)
        .where(Signal.asset_id == asset_id)
        .where(Signal.wallet_id == wallet_id)
        .where(Signal.signal_type == signal_type)
        .where(Signal.observed_at == observed_at)
    )
    signal = db.scalar(statement)

    if signal is None:
        signal = Signal(
            asset_id=asset_id,
            wallet_id=wallet_id,
            signal_type=signal_type,
            observed_at=observed_at,
            status="new",
        )
        db.add(signal)

    signal.title = title
    signal.description = description
    signal.severity = severity
    signal.score = score
    signal.metric_value = metric_value
    signal.details = details
    return signal


def list_asset_signals(db: Session, asset_id: int) -> list[Signal]:
    statement = (
        select(Signal)
        .where(Signal.asset_id == asset_id)
        .where(Signal.wallet_id.is_(None))
        .order_by(Signal.observed_at.desc(), Signal.created_at.desc())
    )
    return list(db.scalars(statement).all())


def list_wallet_signals(db: Session, wallet_id: int) -> list[Signal]:
    statement = (
        select(Signal)
        .where(Signal.wallet_id == wallet_id)
        .order_by(Signal.observed_at.desc(), Signal.created_at.desc())
    )
    return list(db.scalars(statement).all())


def list_recent_signals(db: Session, observed_after: datetime) -> list[Signal]:
    statement = (
        select(Signal)
        .where(Signal.observed_at >= observed_after)
        .order_by(Signal.observed_at.desc(), Signal.created_at.desc())
    )
    return list(db.scalars(statement).all())
