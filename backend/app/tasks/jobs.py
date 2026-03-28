from __future__ import annotations

from sqlalchemy import func, select

from app.db.session import SessionLocal
from app.models import Asset, Signal
from app.seed import seed_demo_data
from app.services.alert_service import generate_alerts_for_signals
from app.services.analytics_service import generate_signals
from app.services.ingestion_service import refresh_market_data as run_market_refresh
from app.services.ingestion_service import refresh_wallet_flow_data as run_wallet_flow_refresh


def refresh_market_data() -> dict[str, int | str]:
    _ensure_base_data()
    with _session_scope() as db:
        return run_market_refresh(db)


def refresh_wallet_flow_data() -> dict[str, int | str]:
    _ensure_base_data()
    with _session_scope() as db:
        return run_wallet_flow_refresh(db)


def refresh_market_demo_data() -> dict[str, int | str]:
    return refresh_market_data()


def refresh_wallet_flow_demo_data() -> dict[str, int | str]:
    return refresh_wallet_flow_data()


def compute_analytics_signals() -> dict[str, int]:
    _ensure_base_data()
    with _session_scope() as db:
        signals = generate_signals(db)
        db.commit()
        return {"signals_generated": len(signals)}


def generate_alerts() -> dict[str, int]:
    _ensure_base_data()
    with _session_scope() as db:
        signals = list(
            db.scalars(select(Signal).order_by(Signal.observed_at.desc(), Signal.id.desc())).all()
        )
        alerts = generate_alerts_for_signals(db, signals)
        db.commit()
        return {"alerts_generated": len(alerts)}


class _session_scope:
    def __enter__(self):
        self.db = SessionLocal()
        return self.db

    def __exit__(self, exc_type, exc, tb):
        if exc_type is not None:
            self.db.rollback()
        self.db.close()


def _ensure_base_data() -> None:
    with SessionLocal() as db:
        asset_count = db.scalar(select(func.count(Asset.id)))
    if asset_count == 0:
        seed_demo_data()
