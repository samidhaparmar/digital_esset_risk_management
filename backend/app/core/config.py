from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = Field(
        default="Institutional Digital Asset Surveillance & Risk Terminal API",
        alias="BACKEND_APP_NAME",
    )
    environment: str = Field(default="development", alias="BACKEND_ENV")
    api_v1_prefix: str = Field(default="/api/v1", alias="BACKEND_API_V1_PREFIX")
    postgres_host: str = Field(default="postgres", alias="POSTGRES_HOST")
    postgres_port: int = Field(default=5432, alias="POSTGRES_PORT")
    postgres_db: str = Field(default="digital_asset_risk", alias="POSTGRES_DB")
    postgres_user: str = Field(default="postgres", alias="POSTGRES_USER")
    postgres_password: str = Field(default="postgres", alias="POSTGRES_PASSWORD")
    postgres_echo: bool = Field(default=False, alias="POSTGRES_ECHO")
    redis_url: str = Field(default="redis://redis:6379/0", alias="REDIS_URL")
    rq_queue_name: str = Field(default="default", alias="RQ_QUEUE_NAME")
    rq_job_timeout: int = Field(default=300, alias="RQ_JOB_TIMEOUT")
    jwt_secret_key: str = Field(
        default="change-this-in-production",
        alias="BACKEND_JWT_SECRET_KEY",
    )
    jwt_algorithm: str = Field(default="HS256", alias="BACKEND_JWT_ALGORITHM")
    jwt_access_token_expire_minutes: int = Field(
        default=60,
        alias="BACKEND_JWT_ACCESS_TOKEN_EXPIRE_MINUTES",
    )
    ingestion_mode: str = Field(default="auto", alias="INGESTION_MODE")
    ingestion_enable_demo_fallback: bool = Field(default=True, alias="INGESTION_ENABLE_DEMO_FALLBACK")
    ingestion_http_timeout_seconds: float = Field(default=20.0, alias="INGESTION_HTTP_TIMEOUT_SECONDS")
    ingestion_http_user_agent: str = Field(
        default="digital-asset-risk-terminal/0.1",
        alias="INGESTION_HTTP_USER_AGENT",
    )
    market_data_provider: str = Field(default="coingecko", alias="MARKET_DATA_PROVIDER")
    market_data_base_url: str = Field(default="https://api.coingecko.com/api/v3", alias="MARKET_DATA_BASE_URL")
    market_data_api_key: str | None = Field(default=None, alias="MARKET_DATA_API_KEY")
    market_data_asset_map: str = Field(default="BTC:bitcoin,ETH:ethereum", alias="MARKET_DATA_ASSET_MAP")
    blockchain_data_provider: str = Field(default="etherscan", alias="BLOCKCHAIN_DATA_PROVIDER")
    blockchain_data_base_url: str = Field(default="https://api.etherscan.io/v2/api", alias="BLOCKCHAIN_DATA_BASE_URL")
    blockchain_api_key: str | None = Field(default=None, alias="BLOCKCHAIN_API_KEY")
    blockchain_chain_id: int = Field(default=1, alias="BLOCKCHAIN_CHAIN_ID")
    blockchain_start_block: int = Field(default=0, alias="BLOCKCHAIN_START_BLOCK")
    blockchain_max_transactions_per_wallet: int = Field(default=25, alias="BLOCKCHAIN_MAX_TRANSACTIONS_PER_WALLET")

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
        extra="ignore",
    )

    @property
    def database_url(self) -> str:
        return (
            "postgresql+psycopg://"
            f"{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @property
    def parsed_market_data_asset_map(self) -> dict[str, str]:
        mapping: dict[str, str] = {}
        for entry in self.market_data_asset_map.split(","):
            entry = entry.strip()
            if not entry or ":" not in entry:
                continue
            symbol, provider_id = entry.split(":", 1)
            symbol = symbol.strip().upper()
            provider_id = provider_id.strip()
            if symbol and provider_id:
                mapping[symbol] = provider_id
        return mapping


settings = Settings()
