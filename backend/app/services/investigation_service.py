from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models.audit_log import AuditLog
from app.models.alert import Alert
from app.models.investigation import Investigation
from app.schemas.investigation import (
    ActivityRead,
    InvestigationDetailRead,
    InvestigationGeneratedSummaryRead,
)
from app.services.wallet_service import get_wallet_relationships


def get_investigation_details(db: Session, investigation_id: int) -> InvestigationDetailRead | None:
    statement = (
        select(Investigation)
        .options(selectinload(Investigation.notes), joinedload(Investigation.alert))
        .where(Investigation.id == investigation_id)
    )
    investigation = db.scalar(statement)
    if investigation is None:
        return None

    alert = investigation.alert
    activity: list[ActivityRead] = [
        ActivityRead(
            kind="investigation_opened",
            title="Investigation opened",
            description=investigation.title,
            occurred_at=investigation.opened_at,
            actor_user_id=investigation.owner_user_id,
            metadata={"priority": investigation.priority, "status": investigation.status},
        )
    ]

    for note in sorted(investigation.notes, key=lambda item: item.created_at):
        activity.append(
            ActivityRead(
                kind="note",
                title="Analyst note added",
                description=note.body,
                occurred_at=note.created_at,
                actor_user_id=note.user_id,
                metadata={"note_id": note.id},
            )
        )

    if alert is not None:
        logs = list(
            db.scalars(
                select(AuditLog)
                .where(AuditLog.entity_type == "alert")
                .where(AuditLog.entity_id == str(alert.id))
                .order_by(AuditLog.created_at.asc())
            ).all()
        )
        for log in logs:
            activity.append(
                ActivityRead(
                    kind="audit",
                    title=log.action.replace("_", " ").title(),
                    description=_describe_audit_log(log),
                    occurred_at=log.created_at,
                    actor_user_id=log.actor_user_id,
                    metadata=log.details,
                )
            )

    activity.sort(key=lambda item: item.occurred_at, reverse=True)

    return InvestigationDetailRead.model_validate(
        {
            "id": investigation.id,
            "alert_id": investigation.alert_id,
            "owner_user_id": investigation.owner_user_id,
            "title": investigation.title,
            "status": investigation.status,
            "priority": investigation.priority,
            "opened_at": investigation.opened_at,
            "closed_at": investigation.closed_at,
            "created_at": investigation.created_at,
            "updated_at": investigation.updated_at,
            "alert": alert,
            "notes": investigation.notes,
            "activity": activity,
            "summary": build_investigation_summary(db, alert, investigation.notes),
        }
    )


def _describe_audit_log(log: AuditLog) -> str:
    details = log.details or {}
    if log.action == "alert_status_updated":
        return f"Status changed from {details.get('from', 'unknown')} to {details.get('to', 'unknown')}."
    if log.action == "alert_note_created":
        return "A new note was attached to the investigation."
    return log.action.replace("_", " ")


def build_investigation_summary(
    db: Session,
    alert: Alert | None,
    notes: list | None = None,
) -> InvestigationGeneratedSummaryRead | None:
    if alert is None:
        return None

    note_items = notes or []
    relationship_snapshot = None
    if alert.wallet_id is not None:
        relationship_snapshot = get_wallet_relationships(db, alert.wallet_id, limit=4)

    signal_type = alert.signal.signal_type if alert.signal is not None else "unknown_signal"
    signal_score = float(alert.signal.score) if alert.signal is not None and alert.signal.score is not None else None
    merged_count = int((alert.details or {}).get("merged_signal_count", 1))
    repeated_count = int((alert.details or {}).get("repeated_trigger_count", merged_count))
    key_points = [
        f"Primary trigger: {signal_type.replace('_', ' ')}.",
        f"Alert severity is {alert.severity} with trigger score {float(alert.trigger_score or 0):.2f}.",
        f"{repeated_count} related trigger(s) were observed inside the current surveillance window.",
    ]
    if signal_score is not None:
        key_points.append(f"Linked signal score was {signal_score:.2f} at the latest observation.")
    if relationship_snapshot is not None and relationship_snapshot.top_related:
        key_points.append(
            f"Wallet context shows {len(relationship_snapshot.top_related)} high-signal counterparties in the current cluster snapshot."
        )

    latest_note = max(note_items, key=lambda item: item.created_at).body if note_items else None
    relationship_summary = relationship_snapshot.summary if relationship_snapshot is not None else None
    next_action = "Review linked counterparties and disposition the alert."
    if alert.status == "new":
        next_action = "Move the case into under_review and validate the strongest linked signals."
    elif alert.status == "under_review":
        next_action = "Confirm whether the observed behavior is expected, then close or escalate the case."
    elif alert.status == "closed":
        next_action = "Case is closed; keep monitoring for renewed repetition."

    return InvestigationGeneratedSummaryRead(
        headline=f"{alert.severity.title()} priority alert on {alert.asset.name if alert.asset is not None else 'tracked entity'}",
        risk_level=alert.severity,
        status_label=alert.status,
        key_points=key_points,
        relationship_summary=relationship_summary,
        latest_note=latest_note,
        next_action=next_action,
    )
