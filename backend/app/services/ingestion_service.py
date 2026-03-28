from __future__ import annotations

from datetime import timedelta
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.config import settings
from app.ingestion import (
    IngestionConfigurationError,
    IngestionProviderError,
    get_market_data_provider,
    get_wallet_flow_provider,
)
from app.models import Asset, Wallet, WalletFlow
from app.models.market_tick import MarketTick


def refresh_market_data(db: Session) -> dict[str, int | str]:
    assets = list(db.scalars(select(Asset).where(Asset.is_active.is_(True)).order_by(Asset.id.asc())).all())
    if not assets:
        return {"market_ticks_created": 0, "provider": "none", "mode": "empty"}

    if settings.ingestion_mode.lower() == "demo":
        return _refresh_market_demo_data(db)

    try:
        provider = get_market_data_provider()
        payloads = provider.fetch_market_ticks(assets)
        latest_ticks = _latest_tick_by_asset(db, [asset.id for asset in assets])
        created = 0

        for payload in payloads:
            latest_tick = latest_ticks.get(payload.asset_id)
            if latest_tick is not None and latest_tick.recorded_at >= payload.recorded_at:
                continue

            db.add(
                MarketTick(
                    asset_id=payload.asset_id,
                    price_usd=payload.price_usd,
                    volume_24h_usd=payload.volume_24h_usd,
                    market_cap_usd=payload.market_cap_usd,
                    recorded_at=payload.recorded_at,
                )
            )
            created += 1

        if created == 0 and _should_fallback_to_demo(db):
            return _refresh_market_demo_data(db, reason="market provider returned no usable ticks")

        db.commit()
        return {"market_ticks_created": created, "provider": provider.name, "mode": "real"}
    except (IngestionConfigurationError, IngestionProviderError) as exc:
        if not _can_fallback_to_demo():
            raise
        return _refresh_market_demo_data(db, reason=str(exc))


def refresh_wallet_flow_data(db: Session) -> dict[str, int | str]:
    wallets = list(
        db.scalars(
            select(Wallet)
            .options(selectinload(Wallet.primary_asset))
            .where(Wallet.monitored.is_(True))
            .order_by(Wallet.id.asc())
        ).all()
    )
    if not wallets:
        return {"wallet_flows_created": 0, "provider": "none", "mode": "empty"}

    if settings.ingestion_mode.lower() == "demo":
        return _refresh_wallet_flow_demo_data(db)

    try:
        provider = get_wallet_flow_provider()
        payloads = provider.fetch_wallet_flows(wallets)
        tx_hashes = [payload.tx_hash for payload in payloads]
        existing_hashes = set()
        if tx_hashes:
            existing_hashes = {
                value
                for value in db.scalars(
                    select(WalletFlow.tx_hash).where(WalletFlow.tx_hash.in_(tx_hashes))
                ).all()
                if value
            }

        created = 0
        for payload in payloads:
            if payload.tx_hash in existing_hashes:
                continue

            db.add(
                WalletFlow(
                    wallet_id=payload.wallet_id,
                    asset_id=payload.asset_id,
                    direction=payload.direction,
                    amount=payload.amount,
                    tx_hash=payload.tx_hash,
                    counterparty_address=payload.counterparty_address,
                    occurred_at=payload.occurred_at,
                )
            )
            created += 1

        if created == 0 and _should_fallback_to_demo(db, flow_check=True):
            return _refresh_wallet_flow_demo_data(db, reason="wallet provider returned no new flows")

        db.commit()
        return {"wallet_flows_created": created, "provider": provider.name, "mode": "real"}
    except (IngestionConfigurationError, IngestionProviderError) as exc:
        if not _can_fallback_to_demo():
            raise
        return _refresh_wallet_flow_demo_data(db, reason=str(exc))


def _refresh_market_demo_data(db: Session, reason: str | None = None) -> dict[str, int | str]:
    assets = list(db.scalars(select(Asset).order_by(Asset.id.asc())).all())
    created = 0

    for asset in assets:
        latest_tick = db.scalar(
            select(MarketTick)
            .where(MarketTick.asset_id == asset.id)
            .order_by(MarketTick.recorded_at.desc())
        )
        if latest_tick is None:
            continue

        multiplier = _market_multiplier(asset.symbol, _count_ticks(db, asset.id))
        next_timestamp = latest_tick.recorded_at + timedelta(hours=6)
        next_price = (Decimal(latest_tick.price_usd) * multiplier).quantize(Decimal("0.00000001"))
        next_volume = None
        if latest_tick.volume_24h_usd is not None:
            next_volume = (
                Decimal(latest_tick.volume_24h_usd)
                * (Decimal("1.00") + (multiplier - Decimal("1.00")) * Decimal("3.00"))
            ).quantize(Decimal("0.01"))
        next_market_cap = None
        if latest_tick.market_cap_usd is not None:
            next_market_cap = (Decimal(latest_tick.market_cap_usd) * multiplier).quantize(Decimal("0.01"))

        db.add(
            MarketTick(
                asset_id=asset.id,
                price_usd=next_price,
                volume_24h_usd=next_volume,
                market_cap_usd=next_market_cap,
                recorded_at=next_timestamp,
            )
        )
        created += 1

    db.commit()
    result: dict[str, int | str] = {
        "market_ticks_created": created,
        "provider": "demo",
        "mode": "demo",
    }
    if reason:
        result["fallback_reason"] = reason
    return result


def _refresh_wallet_flow_demo_data(db: Session, reason: str | None = None) -> dict[str, int | str]:
    wallets = list(db.scalars(select(Wallet).where(Wallet.monitored.is_(True)).order_by(Wallet.id.asc())).all())
    created = 0

    for wallet in wallets:
        latest_flow = db.scalar(
            select(WalletFlow)
            .where(WalletFlow.wallet_id == wallet.id)
            .order_by(WalletFlow.occurred_at.desc())
        )
        if latest_flow is None:
            continue

        flow_count = _count_wallet_flows(db, wallet.id)
        direction = "in" if flow_count % 3 != 0 else "out"
        multiplier = Decimal("1.18") if wallet.risk_level == "high" else Decimal("1.06")
        next_amount = (Decimal(latest_flow.amount) * multiplier).quantize(Decimal("0.00000001"))
        next_timestamp = latest_flow.occurred_at + timedelta(hours=4)

        db.add(
            WalletFlow(
                wallet_id=wallet.id,
                asset_id=wallet.primary_asset_id or latest_flow.asset_id,
                direction=direction,
                amount=next_amount,
                tx_hash=f"0xjob{wallet.id:02d}{flow_count + 1:06d}",
                counterparty_address=f"0x{wallet.id:02d}{flow_count + 1:038d}",
                occurred_at=next_timestamp,
            )
        )
        created += 1

    db.commit()
    result: dict[str, int | str] = {
        "wallet_flows_created": created,
        "provider": "demo",
        "mode": "demo",
    }
    if reason:
        result["fallback_reason"] = reason
    return result


def _can_fallback_to_demo() -> bool:
    return settings.ingestion_mode.lower() == "auto" and settings.ingestion_enable_demo_fallback


def _should_fallback_to_demo(db: Session, flow_check: bool = False) -> bool:
    if not _can_fallback_to_demo():
        return False
    if flow_check:
        existing_count = db.scalar(select(func.count(WalletFlow.id)))
    else:
        existing_count = db.scalar(select(func.count(MarketTick.id)))
    return int(existing_count or 0) == 0


def _count_ticks(db: Session, asset_id: int) -> int:
    return int(db.scalar(select(func.count(MarketTick.id)).where(MarketTick.asset_id == asset_id)) or 0)


def _count_wallet_flows(db: Session, wallet_id: int) -> int:
    return int(db.scalar(select(func.count(WalletFlow.id)).where(WalletFlow.wallet_id == wallet_id)) or 0)


def _latest_tick_by_asset(db: Session, asset_ids: list[int]) -> dict[int, MarketTick]:
    if not asset_ids:
        return {}

    ticks = list(
        db.scalars(
            select(MarketTick)
            .where(MarketTick.asset_id.in_(asset_ids))
            .order_by(MarketTick.asset_id.asc(), MarketTick.recorded_at.desc(), MarketTick.id.desc())
        ).all()
    )
    latest_by_asset: dict[int, MarketTick] = {}
    for tick in ticks:
        latest_by_asset.setdefault(tick.asset_id, tick)
    return latest_by_asset


def _market_multiplier(symbol: str, tick_count: int) -> Decimal:
    if symbol == "BTC":
        sequence = [Decimal("1.0120"), Decimal("0.9960"), Decimal("1.0250"), Decimal("1.0080")]
    else:
        sequence = [Decimal("1.0180"), Decimal("1.0060"), Decimal("1.0310"), Decimal("0.9920")]
    return sequence[tick_count % len(sequence)]
