from __future__ import annotations

from datetime import UTC, datetime, timedelta
from decimal import Decimal
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.api.dependencies import get_db
from app.core.security import get_password_hash
from app.db.base import Base
from app.main import app
from app.models import Alert, Asset, MarketTick, Role, Signal, User, Wallet, WalletFlow


@pytest.fixture()
def db_session(tmp_path: Path) -> Session:
    database_path = tmp_path / "test.db"
    engine = create_engine(
        f"sqlite:///{database_path}",
        connect_args={"check_same_thread": False},
        future=True,
    )
    TestingSessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, class_=Session)
    Base.metadata.create_all(bind=engine)

    session = TestingSessionLocal()
    _seed_database(session)
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture()
def client(db_session: Session) -> TestClient:
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def auth_headers(client: TestClient) -> dict[str, str]:
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "analyst@example.com",
            "password": "DemoPassword123!",
        },
    )
    payload = response.json()
    return {"Authorization": f"Bearer {payload['access_token']}"}


def _seed_database(db: Session) -> None:
    role = Role(name="analyst", description="Test analyst role")
    db.add(role)
    db.flush()

    user = User(
        email="analyst@example.com",
        full_name="Demo Analyst",
        password_hash=get_password_hash("DemoPassword123!"),
        status="active",
        role_id=role.id,
    )
    db.add(user)
    db.flush()

    asset = Asset(
        symbol="BTC",
        name="Bitcoin",
        asset_type="token",
        network="bitcoin",
        is_active=True,
    )
    counterparty_asset = Asset(
        symbol="ETH",
        name="Ethereum",
        asset_type="token",
        network="ethereum",
        is_active=True,
    )
    db.add_all([asset, counterparty_asset])
    db.flush()

    wallet = Wallet(
        label="Primary Monitored Wallet",
        address="0x1111111111111111111111111111111111111111",
        wallet_type="institutional",
        risk_level="high",
        monitored=True,
        primary_asset_id=asset.id,
    )
    related_wallet = Wallet(
        label="Related Counterparty",
        address="0x2222222222222222222222222222222222222222",
        wallet_type="counterparty",
        risk_level="medium",
        monitored=False,
        primary_asset_id=asset.id,
    )
    db.add_all([wallet, related_wallet])
    db.flush()

    now = datetime.now(UTC)
    db.add(
        MarketTick(
            asset_id=asset.id,
            price_usd=Decimal("67450.12"),
            volume_24h_usd=Decimal("1550000000.00"),
            market_cap_usd=Decimal("1320000000000.00"),
            recorded_at=now - timedelta(minutes=5),
        )
    )

    db.add_all(
        [
            WalletFlow(
                wallet_id=wallet.id,
                asset_id=asset.id,
                direction="in",
                amount=Decimal("12.50000000"),
                tx_hash="0xinboundhash",
                counterparty_address=related_wallet.address,
                occurred_at=now - timedelta(hours=2),
            ),
            WalletFlow(
                wallet_id=wallet.id,
                asset_id=asset.id,
                direction="out",
                amount=Decimal("5.25000000"),
                tx_hash="0xoutboundhash",
                counterparty_address=related_wallet.address,
                occurred_at=now - timedelta(hours=1),
            ),
        ]
    )
    db.flush()

    signal = Signal(
        asset_id=asset.id,
        wallet_id=wallet.id,
        signal_type="flow_imbalance_score",
        severity="high",
        status="new",
        title="Flow imbalance detected",
        description="Outbound activity materially deviated from baseline.",
        score=Decimal("8.70"),
        metric_value=Decimal("0.82"),
        details={"threshold": 0.7, "metric_value": 0.82},
        observed_at=now - timedelta(minutes=30),
    )
    db.add(signal)
    db.flush()

    alert = Alert(
        signal_id=signal.id,
        wallet_id=wallet.id,
        asset_id=asset.id,
        title="Flow imbalance detected",
        message="Observed transfer imbalance crossed the configured threshold.",
        severity="high",
        status="new",
        trigger_score=Decimal("8.70"),
        details={"threshold": 0.7, "metric_value": 0.82},
    )
    db.add(alert)
    db.commit()
