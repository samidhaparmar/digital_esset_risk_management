from __future__ import annotations

from rq.job import Job

from app.tasks.job_registry import TaskName
from app.tasks.queue import get_queue


def enqueue_refresh_market_data() -> Job:
    return get_queue().enqueue(TaskName.REFRESH_MARKET_DATA)


def enqueue_refresh_wallet_flow_data() -> Job:
    return get_queue().enqueue(TaskName.REFRESH_WALLET_FLOW_DATA)


def enqueue_refresh_market_demo_data() -> Job:
    return enqueue_refresh_market_data()


def enqueue_refresh_wallet_flow_demo_data() -> Job:
    return enqueue_refresh_wallet_flow_data()


def enqueue_compute_analytics_signals(depends_on: Job | None = None) -> Job:
    return get_queue().enqueue(TaskName.COMPUTE_ANALYTICS_SIGNALS, depends_on=depends_on)


def enqueue_generate_alerts(depends_on: Job | None = None) -> Job:
    return get_queue().enqueue(TaskName.GENERATE_ALERTS, depends_on=depends_on)


def enqueue_refresh_pipeline() -> dict[str, str]:
    market_job = enqueue_refresh_market_data()
    wallet_job = get_queue().enqueue(TaskName.REFRESH_WALLET_FLOW_DATA, depends_on=market_job)
    signal_job = enqueue_compute_analytics_signals(depends_on=wallet_job)
    alert_job = enqueue_generate_alerts(depends_on=signal_job)
    return {
        "market_job_id": market_job.id,
        "wallet_job_id": wallet_job.id,
        "signal_job_id": signal_job.id,
        "alert_job_id": alert_job.id,
    }
