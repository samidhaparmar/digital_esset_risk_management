from __future__ import annotations

from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.analytics.constants import ABNORMAL_VOLUME_THRESHOLD, REALIZED_VOLATILITY_THRESHOLD
from app.analytics.scoring import quantize_score, score_to_severity, zscore, realized_volatility
from app.models.asset import Asset
from app.models.market_tick import MarketTick


def compute_market_signal_payloads(db: Session) -> list[dict]:
    payloads: list[dict] = []
    assets = list(db.scalars(select(Asset).order_by(Asset.id.asc())).all())

    for asset in assets:
        ticks = list(
            db.scalars(
                select(MarketTick)
                .where(MarketTick.asset_id == asset.id)
                .order_by(MarketTick.recorded_at.asc())
            ).all()
        )
        if len(ticks) < 2:
            continue

        latest_tick = ticks[-1]
        previous_ticks = ticks[:-1]

        historical_volumes = [
            float(tick.volume_24h_usd)
            for tick in previous_ticks
            if tick.volume_24h_usd is not None
        ]
        latest_volume = float(latest_tick.volume_24h_usd or 0)
        abnormal_volume = zscore(latest_volume, historical_volumes)
        payloads.append(
            {
                "asset_id": asset.id,
                "wallet_id": None,
                "signal_type": "abnormal_volume_score",
                "score": abnormal_volume,
                # The score is a simple z-score: how many baseline standard deviations
                # the latest 24h volume sits above its own recent history.
                "metric_value": abnormal_volume,
                "severity": score_to_severity(abnormal_volume * Decimal("20")),
                "title": f"{asset.symbol} abnormal volume score",
                "description": "Latest 24h volume compared with its historical baseline.",
                "details": {
                    "latest_volume_24h_usd": latest_volume,
                    "baseline_sample_size": len(historical_volumes),
                    "threshold": float(ABNORMAL_VOLUME_THRESHOLD),
                },
                "observed_at": latest_tick.recorded_at,
            }
        )

        prices = [float(tick.price_usd) for tick in ticks]
        recent_vol = realized_volatility(prices[-5:])
        baseline_vol = realized_volatility(prices[:-1])
        vol_ratio = recent_vol / baseline_vol if baseline_vol > 0 else 0.0
        vol_spike = quantize_score(max(0.0, vol_ratio - 1.0))
        payloads.append(
            {
                "asset_id": asset.id,
                "wallet_id": None,
                "signal_type": "realized_volatility_spike",
                "score": vol_spike,
                # A ratio above 1.0 means the recent realized volatility exceeds
                # the baseline realized volatility for the same asset.
                "metric_value": quantize_score(vol_ratio),
                "severity": score_to_severity(vol_spike * Decimal("25")),
                "title": f"{asset.symbol} realized volatility spike",
                "description": "Recent realized volatility relative to its baseline realized volatility.",
                "details": {
                    "recent_realized_volatility": recent_vol,
                    "baseline_realized_volatility": baseline_vol,
                    "volatility_ratio": vol_ratio,
                    "threshold": float(REALIZED_VOLATILITY_THRESHOLD),
                },
                "observed_at": latest_tick.recorded_at,
            }
        )

    return payloads
