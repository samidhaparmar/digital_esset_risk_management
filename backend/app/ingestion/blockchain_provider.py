from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
from typing import Protocol

import httpx

from app.core.config import settings
from app.ingestion.exceptions import IngestionConfigurationError, IngestionProviderError
from app.ingestion.http import build_http_client
from app.ingestion.types import WalletFlowPayload
from app.models import Wallet

WEI_PER_ETH = Decimal("1000000000000000000")


class WalletFlowProvider(Protocol):
    name: str

    def fetch_wallet_flows(self, wallets: list[Wallet]) -> list[WalletFlowPayload]: ...


class EtherscanWalletFlowProvider:
    name = "etherscan"

    def fetch_wallet_flows(self, wallets: list[Wallet]) -> list[WalletFlowPayload]:
        if not settings.blockchain_api_key:
            raise IngestionConfigurationError(
                "BLOCKCHAIN_API_KEY is required for Etherscan wallet flow ingestion."
            )

        eligible_wallets = [wallet for wallet in wallets if _is_eligible_ethereum_wallet(wallet)]
        if not eligible_wallets:
            return []

        payloads: list[WalletFlowPayload] = []
        headers = {"X-API-KEY": settings.blockchain_api_key}

        with build_http_client(headers=headers) as client:
            for wallet in eligible_wallets:
                try:
                    response = client.get(
                        settings.blockchain_data_base_url,
                        params={
                            "chainid": settings.blockchain_chain_id,
                            "module": "account",
                            "action": "txlist",
                            "address": wallet.address,
                            "startblock": settings.blockchain_start_block,
                            "page": 1,
                            "offset": settings.blockchain_max_transactions_per_wallet,
                            "sort": "desc",
                            "apikey": settings.blockchain_api_key,
                        },
                    )
                    response.raise_for_status()
                except httpx.HTTPError as exc:
                    raise IngestionProviderError(
                        f"Etherscan request failed for wallet {wallet.address}: {exc}"
                    ) from exc

                body = response.json()
                if not isinstance(body, dict):
                    raise IngestionProviderError("Etherscan returned an unexpected response shape.")

                status = str(body.get("status", "")).strip()
                message = str(body.get("message", "")).strip()
                result = body.get("result", [])

                if isinstance(result, str):
                    if "No transactions found" in result:
                        continue
                    raise IngestionProviderError(f"Etherscan returned an unexpected result: {result}")

                if status == "0" and not result:
                    if message.lower() == "no transactions found":
                        continue
                    raise IngestionProviderError(
                        f"Etherscan returned an error for wallet {wallet.address}: {message or 'unknown error'}"
                    )

                wallet_address = wallet.address.lower()
                for tx in result:
                    tx_hash = tx.get("hash")
                    if not tx_hash:
                        continue

                    from_address = str(tx.get("from", "")).lower()
                    to_address = str(tx.get("to", "")).lower()
                    if wallet_address == to_address:
                        direction = "in"
                        counterparty_address = from_address or None
                    elif wallet_address == from_address:
                        direction = "out"
                        counterparty_address = to_address or None
                    else:
                        continue

                    amount = (
                        Decimal(str(tx.get("value", "0"))) / WEI_PER_ETH
                    ).quantize(Decimal("0.00000001"))
                    if amount <= 0:
                        continue

                    try:
                        occurred_at = datetime.fromtimestamp(int(tx["timeStamp"]), tz=UTC)
                    except (KeyError, TypeError, ValueError) as exc:
                        raise IngestionProviderError(
                            f"Etherscan returned an invalid timestamp for wallet {wallet.address}."
                        ) from exc

                    payloads.append(
                        WalletFlowPayload(
                            wallet_id=wallet.id,
                            asset_id=wallet.primary_asset_id,
                            direction=direction,
                            amount=amount,
                            tx_hash=tx_hash,
                            counterparty_address=counterparty_address,
                            occurred_at=occurred_at,
                        )
                    )

        return payloads


def get_wallet_flow_provider() -> WalletFlowProvider:
    if settings.blockchain_data_provider.lower() == "etherscan":
        return EtherscanWalletFlowProvider()
    raise IngestionProviderError(f"Unsupported blockchain data provider: {settings.blockchain_data_provider}")


def _is_eligible_ethereum_wallet(wallet: Wallet) -> bool:
    if not wallet.monitored or wallet.primary_asset_id is None or wallet.primary_asset is None:
        return False
    if wallet.primary_asset.symbol.upper() != "ETH":
        return False
    return _is_valid_ethereum_address(wallet.address)


def _is_valid_ethereum_address(address: str) -> bool:
    return address.startswith("0x") and len(address) == 42
