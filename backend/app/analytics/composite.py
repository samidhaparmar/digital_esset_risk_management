from __future__ import annotations

from collections import defaultdict
from decimal import Decimal

from app.analytics.constants import WALLET_CONCENTRATION_THRESHOLD
from app.analytics.scoring import clamp_decimal, quantize_score, score_to_severity
from app.models.signal import Signal


def build_composite_signal_payloads(
    base_payloads: list[dict],
    recent_signals: list[Signal],
) -> list[dict]:
    grouped: dict[tuple[int | None, int | None], list[dict]] = defaultdict(list)
    for payload in base_payloads:
        grouped[(payload.get("asset_id"), payload.get("wallet_id"))].append(payload)

    composite_payloads: list[dict] = []
    for (asset_id, wallet_id), payloads in grouped.items():
        normalized_components: list[Decimal] = []
        latest_payload = max(payloads, key=lambda item: item["observed_at"])
        matching_recent = [
            signal
            for signal in recent_signals
            if signal.asset_id == asset_id
            and signal.wallet_id == wallet_id
            and signal.signal_type != "composite_alert_severity_score"
        ]

        for payload in payloads:
            signal_type = payload["signal_type"]
            score = Decimal(str(payload["score"] or 0))
            if signal_type in {"wallet_concentration_ratio", "flow_imbalance_score"}:
                normalized = score * Decimal("100")
            elif signal_type in {"abnormal_volume_score", "realized_volatility_spike", "burst_transfer_anomaly_score"}:
                normalized = score * Decimal("20")
            else:
                normalized = score
            normalized_components.append(clamp_decimal(normalized, Decimal("0"), Decimal("100")))

        base_score = sum(normalized_components) / len(normalized_components)
        active_signal_count = len(payloads)
        repeated_recent_count = len(
            [
                signal
                for signal in matching_recent
                if signal.severity in {"high", "critical"}
                or Decimal(str(signal.score or 0)) >= Decimal("65")
            ]
        )
        persistence_bonus = min(Decimal(repeated_recent_count) * Decimal("4"), Decimal("16"))
        repetition_bonus = min(Decimal(max(active_signal_count - 1, 0)) * Decimal("5"), Decimal("15"))
        concentration_bonus = _concentration_bonus(payloads)
        linked_context_bonus = Decimal("6") if asset_id is not None and wallet_id is not None else Decimal("2")
        composite_score = quantize_score(
            clamp_decimal(
                base_score + persistence_bonus + repetition_bonus + concentration_bonus + linked_context_bonus,
                Decimal("0"),
                Decimal("100"),
            )
        )
        reasons = [
            f"{active_signal_count} current risk signals contributed to the score.",
            f"{repeated_recent_count} recent high-signal observations increased persistence pressure.",
        ]
        if concentration_bonus > 0:
            reasons.append("Elevated wallet concentration added triage weight.")
        if asset_id is not None and wallet_id is not None:
            reasons.append("Linked asset and wallet context increased analyst priority.")
        entity_name = f"asset {asset_id}" if wallet_id is None else f"wallet {wallet_id}"
        composite_payloads.append(
            {
                "asset_id": asset_id,
                "wallet_id": wallet_id,
                "signal_type": "composite_alert_severity_score",
                "score": composite_score,
                "metric_value": composite_score,
                "severity": score_to_severity(composite_score),
                "title": f"{entity_name} composite alert severity",
                "description": "Normalized entity risk score using live signals, persistence, repetition, and linked context.",
                "details": {
                    "component_signal_types": [payload["signal_type"] for payload in payloads],
                    "component_scores": {payload["signal_type"]: float(payload["score"] or 0) for payload in payloads},
                    "base_score": float(base_score),
                    "persistence_bonus": float(persistence_bonus),
                    "repetition_bonus": float(repetition_bonus),
                    "concentration_bonus": float(concentration_bonus),
                    "linked_context_bonus": float(linked_context_bonus),
                    "repeated_recent_count": repeated_recent_count,
                    "reasons": reasons,
                },
                "observed_at": latest_payload["observed_at"],
            }
        )

    return composite_payloads


def _concentration_bonus(payloads: list[dict]) -> Decimal:
    for payload in payloads:
        if payload["signal_type"] != "wallet_concentration_ratio":
            continue
        metric = Decimal(str(payload.get("metric_value") or 0))
        if metric >= WALLET_CONCENTRATION_THRESHOLD * Decimal("1.5"):
            return Decimal("12")
        if metric >= WALLET_CONCENTRATION_THRESHOLD:
            return Decimal("6")
    return Decimal("0")
