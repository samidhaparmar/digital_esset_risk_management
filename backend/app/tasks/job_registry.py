class TaskName:
    REFRESH_MARKET_DATA = "app.tasks.jobs.refresh_market_data"
    REFRESH_WALLET_FLOW_DATA = "app.tasks.jobs.refresh_wallet_flow_data"
    REFRESH_MARKET_DEMO_DATA = REFRESH_MARKET_DATA
    REFRESH_WALLET_FLOW_DEMO_DATA = REFRESH_WALLET_FLOW_DATA
    COMPUTE_ANALYTICS_SIGNALS = "app.tasks.jobs.compute_analytics_signals"
    GENERATE_ALERTS = "app.tasks.jobs.generate_alerts"


REGISTERED_TASKS = (
    TaskName.REFRESH_MARKET_DATA,
    TaskName.REFRESH_WALLET_FLOW_DATA,
    TaskName.COMPUTE_ANALYTICS_SIGNALS,
    TaskName.GENERATE_ALERTS,
)
