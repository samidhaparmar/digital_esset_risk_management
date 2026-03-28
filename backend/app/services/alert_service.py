from datetime import UTC, datetime, timedelta
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.alert import Alert
from app.models.audit_log import AuditLog
from app.models.investigation import Investigation
from app.models.note import Note
from app.models.signal import Signal
from app.models.user import User
from app.repositories.alert_repository import (
    create_alert_if_missing,
    dedupe_bucket,
    find_similar_alert,
    get_alert_by_id,
    list_alerts,
)
from app.schemas.alert import AlertDetailRead
from app.schemas.investigation import ActivityRead
from app.analytics.constants import (
    ABNORMAL_VOLUME_THRESHOLD,
    BURST_TRANSFER_THRESHOLD,
    COMPOSITE_ALERT_THRESHOLD,
    FLOW_IMBALANCE_THRESHOLD,
    REALIZED_VOLATILITY_THRESHOLD,
    WALLET_CONCENTRATION_THRESHOLD,
)
from app.services.investigation_service import build_investigation_summary


def get_alerts(db: Session) -> list[Alert]:
    return list_alerts(db)


def get_alert_details(db: Session, alert_id: int) -> AlertDetailRead | None:
    alert = get_alert_by_id(db, alert_id)
    if alert is None:
        return None
    return _build_alert_detail(db, alert)


def update_alert_status(db: Session, alert_id: int, status: str) -> AlertDetailRead | None:
    if status not in _VALID_STATUSES:
        raise ValueError("Invalid alert status")

    alert = get_alert_by_id(db, alert_id)
    if alert is None:
        return None

    previous_status = alert.status
    alert.status = status

    investigation = _get_or_create_investigation(db, alert)
    investigation.status = status
    investigation.closed_at = datetime.now(UTC) if status == "closed" else None

    if previous_status != status:
        _create_audit_log(
            db,
            entity_type="alert",
            entity_id=str(alert.id),
            action="alert_status_updated",
            details={"from": previous_status, "to": status},
        )

    db.flush()
    refreshed_alert = get_alert_by_id(db, alert_id)
    if refreshed_alert is None:
        return None
    return _build_alert_detail(db, refreshed_alert)


def create_alert_note(db: Session, alert_id: int, body: str) -> Note | None:
    alert = get_alert_by_id(db, alert_id)
    if alert is None:
        return None

    cleaned_body = body.strip()
    if not cleaned_body:
        raise ValueError("Note body cannot be empty")

    investigation = _get_or_create_investigation(db, alert)
    note = Note(
        investigation_id=investigation.id,
        alert_id=alert.id,
        user_id=_get_actor_user_id(db),
        body=cleaned_body,
    )
    db.add(note)
    db.flush()

    _create_audit_log(
        db,
        entity_type="alert",
        entity_id=str(alert.id),
        action="alert_note_created",
        details={"note_id": note.id, "investigation_id": investigation.id},
    )
    return note


def generate_alerts_for_signals(db: Session, signals: list[Signal]) -> list[Alert]:
    alerts: list[Alert] = []
    for signal in signals:
        if not _should_alert(signal):
            continue

        dedupe_window = datetime.now(UTC) - timedelta(hours=6)
        existing = find_similar_alert(
            db,
            asset_id=signal.asset_id,
            wallet_id=signal.wallet_id,
            signal_type_bucket=dedupe_bucket(signal.signal_type),
            observed_after=dedupe_window,
        )
        if existing is not None:
            alert = _merge_into_existing_alert(db, existing, signal)
            alerts.append(alert)
            continue

        alert = create_alert_if_missing(
            db,
            signal_id=signal.id,
            asset_id=signal.asset_id,
            wallet_id=signal.wallet_id,
            title=signal.title,
            message=_build_alert_message(signal),
            severity=_rank_alert_severity(signal, repetition_count=1),
            trigger_score=_rank_alert_score(signal, repetition_count=1),
            details={
                "signal_type": signal.signal_type,
                "signal_family": dedupe_bucket(signal.signal_type),
                "metric_value": float(signal.metric_value) if signal.metric_value is not None else None,
                "threshold": float(_threshold_for_signal(signal.signal_type)),
                "merged_signal_count": 1,
                "repeated_trigger_count": 1,
                "dedupe_window_minutes": 360,
                "triage_rank": _triage_rank(_rank_alert_score(signal, repetition_count=1)),
                "triage_reasons": _triage_reasons(signal, repetition_count=1),
            },
        )
        alerts.append(alert)

    db.flush()
    return alerts


def _should_alert(signal: Signal) -> bool:
    threshold = _threshold_for_signal(signal.signal_type)
    metric = Decimal(str(signal.metric_value)) if signal.metric_value is not None else Decimal("0")
    score = Decimal(str(signal.score)) if signal.score is not None else Decimal("0")

    if signal.signal_type in {"abnormal_volume_score", "realized_volatility_spike", "burst_transfer_anomaly_score"}:
        return metric >= threshold
    if signal.signal_type in {"wallet_concentration_ratio", "flow_imbalance_score"}:
        return metric >= threshold
    if signal.signal_type == "composite_alert_severity_score":
        return score >= threshold
    return False


def _threshold_for_signal(signal_type: str) -> Decimal:
    thresholds = {
        "abnormal_volume_score": ABNORMAL_VOLUME_THRESHOLD,
        "realized_volatility_spike": REALIZED_VOLATILITY_THRESHOLD,
        "wallet_concentration_ratio": WALLET_CONCENTRATION_THRESHOLD,
        "flow_imbalance_score": FLOW_IMBALANCE_THRESHOLD,
        "burst_transfer_anomaly_score": BURST_TRANSFER_THRESHOLD,
        "composite_alert_severity_score": COMPOSITE_ALERT_THRESHOLD,
    }
    return thresholds[signal_type]


def _build_alert_message(signal: Signal) -> str:
    observed_metric = signal.metric_value if signal.metric_value is not None else signal.score
    return (
        f"{signal.title} crossed its configured MVP threshold. "
        f"Observed value: {observed_metric}. Threshold: {_threshold_for_signal(signal.signal_type)}."
    )


def _merge_into_existing_alert(db: Session, alert: Alert, signal: Signal) -> Alert:
    repetition_count = int((alert.details or {}).get("repeated_trigger_count", 1)) + 1
    previous_merged_count = int((alert.details or {}).get("merged_signal_count", 1))
    merged_signal_ids = list(dict.fromkeys([*(alert.details or {}).get("merged_signal_ids", []), signal.id]))
    merged_signal_types = list(
        dict.fromkeys([*(alert.details or {}).get("merged_signal_types", []), signal.signal_type])
    )
    merged_signal_count = max(previous_merged_count + 1, len(merged_signal_ids))
    ranked_score = _rank_alert_score(signal, repetition_count=repetition_count)
    ranked_severity = _rank_alert_severity(signal, repetition_count=repetition_count)

    alert.signal_id = signal.id
    alert.title = _merged_alert_title(signal)
    alert.message = _merged_alert_message(signal, repetition_count)
    alert.trigger_score = ranked_score
    alert.severity = _higher_severity(alert.severity, ranked_severity)
    alert.details = {
        **(alert.details or {}),
        "signal_type": signal.signal_type,
        "signal_family": dedupe_bucket(signal.signal_type),
        "metric_value": float(signal.metric_value) if signal.metric_value is not None else None,
        "threshold": float(_threshold_for_signal(signal.signal_type)),
        "merged_signal_count": merged_signal_count,
        "merged_signal_ids": merged_signal_ids,
        "merged_signal_types": merged_signal_types,
        "repeated_trigger_count": repetition_count,
        "dedupe_window_minutes": 360,
        "last_triggered_at": signal.observed_at.isoformat(),
        "triage_rank": _triage_rank(ranked_score),
        "triage_reasons": _triage_reasons(signal, repetition_count=repetition_count),
    }
    _create_audit_log(
        db,
        entity_type="alert",
        entity_id=str(alert.id),
        action="alert_deduplicated",
        details={
            "signal_id": signal.id,
            "signal_type": signal.signal_type,
            "repeated_trigger_count": repetition_count,
        },
    )
    return alert


def _rank_alert_score(signal: Signal, *, repetition_count: int) -> Decimal:
    base = Decimal(str(signal.score or signal.metric_value or 0))
    persistence_bonus = min(Decimal(max(repetition_count - 1, 0)) * Decimal("4"), Decimal("16"))
    linked_context_bonus = Decimal("6") if signal.asset_id is not None and signal.wallet_id is not None else Decimal("2")
    concentration_bonus = Decimal("0")
    if signal.signal_type == "wallet_concentration_ratio" and signal.metric_value is not None:
        metric = Decimal(str(signal.metric_value))
        if metric >= WALLET_CONCENTRATION_THRESHOLD * Decimal("1.5"):
            concentration_bonus = Decimal("10")
        elif metric >= WALLET_CONCENTRATION_THRESHOLD:
            concentration_bonus = Decimal("5")
    return min(base + persistence_bonus + linked_context_bonus + concentration_bonus, Decimal("100")).quantize(
        Decimal("0.0001")
    )


def _rank_alert_severity(signal: Signal, *, repetition_count: int) -> str:
    score = _rank_alert_score(signal, repetition_count=repetition_count)
    if score >= Decimal("85"):
        return "critical"
    if score >= Decimal("65"):
        return "high"
    if score >= Decimal("40"):
        return "medium"
    return "low"


def _triage_rank(score: Decimal) -> str:
    if score >= Decimal("85"):
        return "Immediate review"
    if score >= Decimal("65"):
        return "Priority review"
    if score >= Decimal("40"):
        return "Standard review"
    return "Monitor"


def _triage_reasons(signal: Signal, *, repetition_count: int) -> list[str]:
    reasons = [f"Signal family: {dedupe_bucket(signal.signal_type).replace('_', ' ')}."]
    if repetition_count > 1:
        reasons.append(f"{repetition_count} similar triggers were merged into the same alert window.")
    if signal.asset_id is not None and signal.wallet_id is not None:
        reasons.append("The trigger links both asset and wallet context.")
    if signal.signal_type == "wallet_concentration_ratio":
        reasons.append("Concentration elevated analyst priority.")
    return reasons


def _merged_alert_title(signal: Signal) -> str:
    family = dedupe_bucket(signal.signal_type)
    if family == "market_stress":
        return "Market stress conditions detected"
    if family == "wallet_stress":
        return "Wallet stress conditions detected"
    return signal.title


def _merged_alert_message(signal: Signal, repetition_count: int) -> str:
    return (
        f"{_merged_alert_title(signal)}. "
        f"{repetition_count} similar signal event(s) were observed inside the active deduplication window."
    )


def _higher_severity(current: str, candidate: str) -> str:
    order = {"low": 0, "medium": 1, "high": 2, "critical": 3}
    return candidate if order.get(candidate, 0) >= order.get(current, 0) else current


def _get_or_create_investigation(db: Session, alert: Alert) -> Investigation:
    existing = next(iter(alert.investigations), None)
    if existing is not None:
        return existing

    investigation = Investigation(
        alert_id=alert.id,
        owner_user_id=_get_actor_user_id(db),
        title=f"Investigation for alert #{alert.id}",
        status=alert.status if alert.status in _VALID_STATUSES else "new",
        priority="high" if alert.severity in {"high", "critical"} else "medium",
        opened_at=datetime.now(UTC),
    )
    db.add(investigation)
    db.flush()
    return investigation


def _get_actor_user_id(db: Session) -> int | None:
    user = db.scalar(select(User).order_by(User.id.asc()))
    return user.id if user is not None else None


def _create_audit_log(
    db: Session,
    *,
    entity_type: str,
    entity_id: str,
    action: str,
    details: dict | None,
) -> None:
    db.add(
        AuditLog(
            entity_type=entity_type,
            entity_id=entity_id,
            action=action,
            actor_user_id=_get_actor_user_id(db),
            details=details,
        )
    )


_VALID_STATUSES = {"new", "under_review", "closed"}


def _build_alert_detail(db: Session, alert: Alert) -> AlertDetailRead:
    return AlertDetailRead.model_validate(
        {
            "id": alert.id,
            "signal_id": alert.signal_id,
            "wallet_id": alert.wallet_id,
            "asset_id": alert.asset_id,
            "title": alert.title,
            "message": alert.message,
            "severity": alert.severity,
            "status": alert.status,
            "trigger_score": alert.trigger_score,
            "details": _normalized_alert_details(alert),
            "created_at": alert.created_at,
            "updated_at": alert.updated_at,
            "asset": alert.asset,
            "wallet": alert.wallet,
            "signal": alert.signal,
            "investigation": alert.investigation,
            "notes": alert.notes,
            "activity": _build_alert_activity(db, alert),
            "investigation_summary": build_investigation_summary(db, alert, alert.notes),
        }
    )


def _build_alert_activity(db: Session, alert: Alert) -> list[ActivityRead]:
    items: list[ActivityRead] = [
        ActivityRead(
            kind="alert_created",
            title="Alert generated",
            description=alert.message,
            occurred_at=alert.created_at,
            actor_user_id=None,
            metadata={
                "severity": alert.severity,
                "status": alert.status,
                "trigger_score": float(alert.trigger_score) if alert.trigger_score is not None else None,
            },
        )
    ]

    if alert.investigation is not None:
        items.append(
            ActivityRead(
                kind="investigation_opened",
                title="Investigation opened",
                description=alert.investigation.title,
                occurred_at=alert.investigation.opened_at,
                actor_user_id=alert.investigation.owner_user_id,
                metadata={
                    "priority": alert.investigation.priority,
                    "status": alert.investigation.status,
                },
            )
        )

    logs = list(
        db.scalars(
            select(AuditLog)
            .where(AuditLog.entity_type == "alert")
            .where(AuditLog.entity_id == str(alert.id))
            .order_by(AuditLog.created_at.asc())
        ).all()
    )
    for log in logs:
        items.append(
            ActivityRead(
                kind="audit",
                title=log.action.replace("_", " ").title(),
                description=_describe_audit_log(log),
                occurred_at=log.created_at,
                actor_user_id=log.actor_user_id,
                metadata=log.details,
            )
        )

    for note in sorted(alert.notes, key=lambda item: item.created_at):
        items.append(
            ActivityRead(
                kind="note",
                title="Analyst note added",
                description=note.body,
                occurred_at=note.created_at,
                actor_user_id=note.user_id,
                metadata={"note_id": note.id},
            )
        )

    items.sort(key=lambda item: item.occurred_at, reverse=True)
    return items


def _describe_audit_log(log: AuditLog) -> str:
    details = log.details or {}
    if log.action == "alert_status_updated":
        previous = details.get("from", "unknown")
        current = details.get("to", "unknown")
        return f"Status changed from {previous} to {current}."
    if log.action == "alert_note_created":
        return "A new note was attached to the alert case file."
    if log.action == "alert_deduplicated":
        count = (log.details or {}).get("repeated_trigger_count", "unknown")
        return f"A similar trigger was merged into the active alert window. Total related triggers: {count}."
    return log.action.replace("_", " ")


def _normalized_alert_details(alert: Alert) -> dict | None:
    if alert.details is None:
        return None

    details = dict(alert.details)
    repetition_count = int(details.get("repeated_trigger_count", details.get("merged_signal_count", 1)))
    ranked_score = alert.trigger_score or Decimal("0")
    details.setdefault("merged_signal_count", repetition_count)
    details.setdefault("repeated_trigger_count", repetition_count)
    details.setdefault("triage_rank", _triage_rank(Decimal(str(ranked_score))))
    if alert.signal is not None:
        details.setdefault("signal_family", dedupe_bucket(alert.signal.signal_type))
        details.setdefault("triage_reasons", _triage_reasons(alert.signal, repetition_count=repetition_count))
    return details
