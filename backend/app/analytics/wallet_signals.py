from __future__ import annotations

from collections import defaultdict
from datetime import UTC, timedelta
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.analytics.constants import BURST_TRANSFER_THRESHOLD, FLOW_IMBALANCE_THRESHOLD, WALLET_CONCENTRATION_THRESHOLD
from app.analytics.scoring import quantize_score, score_to_severity
from app.models.wallet import Wallet
from app.models.wallet_flow import WalletFlow


def compute_wallet_signal_payloads(db: Session) -> list[dict]:
    payloads: list[dict] = []
    wallets = list(db.scalars(select(Wallet).order_by(Wallet.id.asc())).all())

    for wallet in wallets:
        flows = list(
            db.scalars(
                select(WalletFlow)
                .where(WalletFlow.wallet_id == wallet.id)
                .order_by(WalletFlow.occurred_at.asc())
            ).all()
        )
        if not flows:
            continue

        latest_flow_time = flows[-1].occurred_at
        primary_asset_id = wallet.primary_asset_id or flows[-1].asset_id
        comparable_flows = list(
            db.scalars(
                select(WalletFlow)
                .where(WalletFlow.asset_id == primary_asset_id)
                .order_by(WalletFlow.occurred_at.asc())
            ).all()
        )

        wallet_total = sum(abs(float(flow.amount)) for flow in flows)
        network_total = sum(abs(float(flow.amount)) for flow in comparable_flows)
        concentration_ratio = wallet_total / network_total if network_total > 0 else 0.0
        concentration_score = quantize_score(concentration_ratio)
        payloads.append(
            {
                "asset_id": primary_asset_id,
                "wallet_id": wallet.id,
                "signal_type": "wallet_concentration_ratio",
                "score": concentration_score,
                "metric_value": concentration_score,
                "severity": score_to_severity(concentration_score * Decimal("100")),
                "title": f"{wallet.label} wallet concentration ratio",
                "description": "Wallet share of tracked flow volume for the primary asset.",
                "details": {
                    "wallet_flow_total": wallet_total,
                    "network_flow_total": network_total,
                    "threshold": float(WALLET_CONCENTRATION_THRESHOLD),
                },
                "observed_at": latest_flow_time,
            }
        )

        inflow = sum(float(flow.amount) for flow in flows if flow.direction == "in")
        outflow = sum(float(flow.amount) for flow in flows if flow.direction == "out")
        total_flow = inflow + outflow
        imbalance_ratio = abs(inflow - outflow) / total_flow if total_flow > 0 else 0.0
        imbalance_score = quantize_score(imbalance_ratio)
        payloads.append(
            {
                "asset_id": primary_asset_id,
                "wallet_id": wallet.id,
                "signal_type": "flow_imbalance_score",
                "score": imbalance_score,
                "metric_value": imbalance_score,
                "severity": score_to_severity(imbalance_score * Decimal("100")),
                "title": f"{wallet.label} flow imbalance score",
                "description": "Absolute imbalance between incoming and outgoing tracked transfers.",
                "details": {
                    "inflow_total": inflow,
                    "outflow_total": outflow,
                    "threshold": float(FLOW_IMBALANCE_THRESHOLD),
                },
                "observed_at": latest_flow_time,
            }
        )

        recent_window_start = latest_flow_time.astimezone(UTC) - timedelta(hours=24)
        recent_count = sum(1 for flow in flows if flow.occurred_at.astimezone(UTC) >= recent_window_start)
        daily_buckets: dict[str, int] = defaultdict(int)
        for flow in flows:
            bucket = flow.occurred_at.astimezone(UTC).date().isoformat()
            daily_buckets[bucket] += 1
        historical_counts = list(daily_buckets.values())
        baseline_daily_count = sum(historical_counts[:-1]) / len(historical_counts[:-1]) if len(historical_counts) > 1 else 0.0
        burst_ratio = recent_count / baseline_daily_count if baseline_daily_count > 0 else 0.0
        burst_score = quantize_score(max(0.0, burst_ratio - 1.0))
        payloads.append(
            {
                "asset_id": primary_asset_id,
                "wallet_id": wallet.id,
                "signal_type": "burst_transfer_anomaly_score",
                "score": burst_score,
                "metric_value": quantize_score(burst_ratio),
                "severity": score_to_severity(burst_score * Decimal("25")),
                "title": f"{wallet.label} burst transfer anomaly",
                "description": "Recent transfer count versus historical average transfer count.",
                "details": {
                    "recent_transfer_count": recent_count,
                    "baseline_daily_transfer_count": baseline_daily_count,
                    "threshold": float(BURST_TRANSFER_THRESHOLD),
                },
                "observed_at": latest_flow_time,
            }
        )

    return payloads
