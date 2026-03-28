from datetime import datetime
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models.alert import Alert
from app.models.investigation import Investigation
from app.models.signal import Signal


def list_alerts(db: Session) -> list[Alert]:
    statement = select(Alert).order_by(Alert.trigger_score.desc().nullslast(), Alert.updated_at.desc(), Alert.id.desc())
    return list(db.scalars(statement).all())


def get_alert_by_id(db: Session, alert_id: int) -> Alert | None:
    statement = (
        select(Alert)
        .execution_options(populate_existing=True)
        .options(
            joinedload(Alert.signal),
            joinedload(Alert.asset),
            joinedload(Alert.wallet),
            selectinload(Alert.notes),
            selectinload(Alert.investigations).selectinload(Investigation.notes),
        )
        .where(Alert.id == alert_id)
    )
    return db.scalar(statement)


def create_alert_if_missing(
    db: Session,
    *,
    signal_id: int,
    asset_id: int | None,
    wallet_id: int | None,
    title: str,
    message: str,
    severity: str,
    trigger_score: Decimal | None,
    details: dict | None,
) -> Alert:
    existing = db.scalar(select(Alert).where(Alert.signal_id == signal_id))
    if existing is not None:
        existing.title = title
        existing.message = message
        existing.severity = severity
        existing.trigger_score = trigger_score
        existing.details = details
        return existing

    alert = Alert(
        signal_id=signal_id,
        asset_id=asset_id,
        wallet_id=wallet_id,
        title=title,
        message=message,
        severity=severity,
        status="new",
        trigger_score=trigger_score,
        details=details,
    )
    db.add(alert)
    return alert


def find_similar_alert(
    db: Session,
    *,
    asset_id: int | None,
    wallet_id: int | None,
    signal_type_bucket: str,
    observed_after: datetime,
) -> Alert | None:
    statement = (
        select(Alert)
        .join(Signal, Alert.signal_id == Signal.id)
        .execution_options(populate_existing=True)
        .options(
            joinedload(Alert.signal),
            joinedload(Alert.asset),
            joinedload(Alert.wallet),
            selectinload(Alert.notes),
            selectinload(Alert.investigations).selectinload(Investigation.notes),
        )
        .where(Alert.asset_id == asset_id)
        .where(Alert.wallet_id == wallet_id)
        .where(Alert.status != "closed")
        .where(Alert.updated_at >= observed_after)
        .order_by(Alert.updated_at.desc(), Alert.id.desc())
    )
    alerts = list(db.scalars(statement).all())
    for alert in alerts:
        if alert.signal is None:
            continue
        if dedupe_bucket(alert.signal.signal_type) == signal_type_bucket:
            return alert
    return None


def dedupe_bucket(signal_type: str) -> str:
    if signal_type in {"abnormal_volume_score", "realized_volatility_spike", "composite_alert_severity_score"}:
        return "market_stress"
    if signal_type in {"wallet_concentration_ratio", "flow_imbalance_score", "burst_transfer_anomaly_score"}:
        return "wallet_stress"
    return signal_type
