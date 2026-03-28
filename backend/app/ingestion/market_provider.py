from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
from typing import Protocol

import httpx

from app.core.config import settings
from app.ingestion.exceptions import IngestionProviderError
from app.ingestion.http import build_http_client
from app.ingestion.types import MarketTickPayload
from app.models import Asset


class MarketDataProvider(Protocol):
    name: str

    def fetch_market_ticks(self, assets: list[Asset]) -> list[MarketTickPayload]: ...


class CoinGeckoMarketDataProvider:
    name = "coingecko"

    def fetch_market_ticks(self, assets: list[Asset]) -> list[MarketTickPayload]:
        asset_map = settings.parsed_market_data_asset_map
        tracked_assets = [(asset, asset_map.get(asset.symbol.upper())) for asset in assets]
        tracked_assets = [(asset, provider_id) for asset, provider_id in tracked_assets if provider_id]

        if not tracked_assets:
            return []

        headers: dict[str, str] = {}
        if settings.market_data_api_key:
            key_header = (
                "x-cg-pro-api-key"
                if "pro-api.coingecko.com" in settings.market_data_base_url.lower()
                else "x-cg-demo-api-key"
            )
            headers[key_header] = settings.market_data_api_key

        try:
            with build_http_client(headers=headers) as client:
                response = client.get(
                    f"{settings.market_data_base_url.rstrip('/')}/coins/markets",
                    params={
                        "vs_currency": "usd",
                        "ids": ",".join(provider_id for _, provider_id in tracked_assets),
                        "order": "market_cap_desc",
                        "per_page": len(tracked_assets),
                        "page": 1,
                        "sparkline": "false",
                    },
                )
                response.raise_for_status()
        except httpx.HTTPError as exc:
            raise IngestionProviderError(f"CoinGecko request failed: {exc}") from exc

        body = response.json()
        if isinstance(body, dict):
            status = body.get("status")
            if isinstance(status, dict) and status.get("error_message"):
                raise IngestionProviderError(f"CoinGecko returned an error: {status['error_message']}")
        if not isinstance(body, list):
            raise IngestionProviderError("CoinGecko returned an unexpected response shape.")

        payload_by_id = {item["id"]: item for item in body if isinstance(item, dict) and item.get("id")}
        results: list[MarketTickPayload] = []

        for asset, provider_id in tracked_assets:
            item = payload_by_id.get(provider_id)
            if item is None or item.get("current_price") is None:
                continue

            recorded_at = datetime.now(UTC)
            if item.get("last_updated"):
                try:
                    recorded_at = datetime.fromisoformat(item["last_updated"].replace("Z", "+00:00"))
                except ValueError:
                    recorded_at = datetime.now(UTC)

            results.append(
                MarketTickPayload(
                    asset_id=asset.id,
                    price_usd=Decimal(str(item["current_price"])),
                    volume_24h_usd=_decimal_or_none(item.get("total_volume")),
                    market_cap_usd=_decimal_or_none(item.get("market_cap")),
                    recorded_at=recorded_at,
                )
            )

        return results


def get_market_data_provider() -> MarketDataProvider:
    if settings.market_data_provider.lower() == "coingecko":
        return CoinGeckoMarketDataProvider()
    raise IngestionProviderError(f"Unsupported market data provider: {settings.market_data_provider}")


def _decimal_or_none(value: object) -> Decimal | None:
    if value in (None, ""):
        return None
    return Decimal(str(value))
