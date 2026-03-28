from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
from math import log, sqrt
from statistics import mean, pstdev


ZERO = Decimal("0")
ONE = Decimal("1")
HUNDRED = Decimal("100")


def quantize_score(value: float | Decimal) -> Decimal:
    decimal_value = value if isinstance(value, Decimal) else Decimal(str(value))
    return decimal_value.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)


def clamp_decimal(value: Decimal, minimum: Decimal, maximum: Decimal) -> Decimal:
    return max(minimum, min(value, maximum))


def score_to_severity(score: Decimal) -> str:
    if score >= Decimal("85"):
        return "critical"
    if score >= Decimal("65"):
        return "high"
    if score >= Decimal("40"):
        return "medium"
    return "low"


def zscore(latest_value: float, history: list[float]) -> Decimal:
    if not history:
        return ZERO

    baseline_mean = mean(history)
    baseline_std = pstdev(history) if len(history) > 1 else 0.0
    fallback_std = abs(baseline_mean) * 0.10
    denominator = baseline_std if baseline_std > 0 else fallback_std
    if denominator <= 0:
        denominator = 1.0

    value = max(0.0, (latest_value - baseline_mean) / denominator)
    return quantize_score(value)


def realized_volatility(prices: list[float]) -> float:
    if len(prices) < 2:
        return 0.0

    returns = [log(current / previous) for previous, current in zip(prices[:-1], prices[1:]) if previous > 0 and current > 0]
    if len(returns) < 2:
        return 0.0

    return pstdev(returns) * sqrt(len(returns))
