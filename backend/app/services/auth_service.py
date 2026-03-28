from sqlalchemy.orm import Session

from app.core.security import create_access_token, verify_password
from app.models.audit_log import AuditLog
from app.models.user import User
from app.repositories.user_repository import get_user_by_email, get_user_by_id


def authenticate_user(db: Session, email: str, password: str) -> tuple[User | None, str | None]:
    user = get_user_by_email(db, email)
    if user is None:
        _log_auth_event(
            db,
            entity_type="auth",
            entity_id=email,
            action="login_failed",
            actor_user_id=None,
            details={"reason": "user_not_found"},
        )
        db.flush()
        return None, None

    if not verify_password(password, user.password_hash):
        _log_auth_event(
            db,
            entity_type="auth",
            entity_id=str(user.id),
            action="login_failed",
            actor_user_id=user.id,
            details={"reason": "invalid_password"},
        )
        db.flush()
        return None, None

    token = create_access_token(str(user.id))
    _log_auth_event(
        db,
        entity_type="user",
        entity_id=str(user.id),
        action="login_succeeded",
        actor_user_id=user.id,
        details={"email": user.email},
    )
    db.flush()
    return user, token


def get_current_user_record(db: Session, user_id: int) -> User | None:
    return get_user_by_id(db, user_id)


def log_logout(db: Session, user: User) -> None:
    _log_auth_event(
        db,
        entity_type="user",
        entity_id=str(user.id),
        action="logout",
        actor_user_id=user.id,
        details={"email": user.email},
    )
    db.flush()


def _log_auth_event(
    db: Session,
    *,
    entity_type: str,
    entity_id: str,
    action: str,
    actor_user_id: int | None,
    details: dict | None,
) -> None:
    db.add(
        AuditLog(
            entity_type=entity_type,
            entity_id=entity_id,
            action=action,
            actor_user_id=actor_user_id,
            details=details,
        )
    )
