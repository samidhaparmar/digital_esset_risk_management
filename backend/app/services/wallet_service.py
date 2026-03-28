from __future__ import annotations

from collections import defaultdict
from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy.orm import Session

from app.models.wallet import Wallet
from app.models.wallet_flow import WalletFlow
from app.schemas.wallet import WalletClusterHintRead, WalletRelationshipRead, WalletRelationshipSnapshotRead
from app.repositories.wallet_repository import (
    get_wallet_by_id,
    list_wallet_flows,
    list_wallet_flows_for_relationships,
    list_wallets,
)


def get_wallets(db: Session) -> list[Wallet]:
    return list_wallets(db)


def get_wallet(db: Session, wallet_id: int) -> Wallet | None:
    return get_wallet_by_id(db, wallet_id)


def get_wallet_flows(db: Session, wallet_id: int, limit: int = 48) -> list[WalletFlow] | None:
    if get_wallet_by_id(db, wallet_id) is None:
        return None
    return list_wallet_flows(db, wallet_id, limit=limit)


def update_wallet_watchlist(db: Session, wallet_id: int, watched: bool) -> Wallet | None:
    wallet = get_wallet_by_id(db, wallet_id)
    if wallet is None:
        return None

    wallet.monitored = watched
    db.flush()
    return wallet


def get_wallet_relationships(
    db: Session,
    wallet_id: int,
    limit: int = 8,
) -> WalletRelationshipSnapshotRead | None:
    wallet = get_wallet_by_id(db, wallet_id)
    if wallet is None:
        return None

    flows = list_wallet_flows_for_relationships(db, wallet_id, limit=200)
    related_wallets = {
        item.address.lower(): item
        for item in list_wallets(db)
        if item.id != wallet_id and item.address
    }

    grouped: dict[str, dict[str, object]] = defaultdict(
        lambda: {
            "wallet_id": None,
            "counterparty_address": "",
            "label": None,
            "monitored": False,
            "inbound_transfer_count": 0,
            "outbound_transfer_count": 0,
            "inbound_volume": Decimal("0"),
            "outbound_volume": Decimal("0"),
            "last_seen_at": None,
        }
    )

    for flow in flows:
        if not flow.counterparty_address:
            continue

        address = flow.counterparty_address.lower()
        summary = grouped[address]
        related = related_wallets.get(address)
        summary["wallet_id"] = related.id if related is not None else None
        summary["counterparty_address"] = flow.counterparty_address
        summary["label"] = related.label if related is not None else None
        summary["monitored"] = related.monitored if related is not None else False
        summary["last_seen_at"] = _latest_datetime(summary["last_seen_at"], flow.occurred_at)

        if flow.direction == "in":
            summary["inbound_transfer_count"] = int(summary["inbound_transfer_count"]) + 1
            summary["inbound_volume"] = Decimal(summary["inbound_volume"]) + Decimal(flow.amount)
        else:
            summary["outbound_transfer_count"] = int(summary["outbound_transfer_count"]) + 1
            summary["outbound_volume"] = Decimal(summary["outbound_volume"]) + Decimal(flow.amount)

    relationships = [_build_relationship_read(item) for item in grouped.values()]
    relationships.sort(key=lambda item: (item.total_volume, item.last_seen_at), reverse=True)

    inbound = sorted(
        [item for item in relationships if item.inbound_transfer_count > 0],
        key=lambda item: item.last_seen_at,
        reverse=True,
    )
    outbound = sorted(
        [item for item in relationships if item.outbound_transfer_count > 0],
        key=lambda item: item.last_seen_at,
        reverse=True,
    )

    return WalletRelationshipSnapshotRead(
        top_related=relationships[:limit],
        recent_inbound=inbound[:limit],
        recent_outbound=outbound[:limit],
        cluster_label=_cluster_label(relationships),
        summary=_cluster_summary(wallet.label, relationships),
        entity_hints=_build_entity_hints(relationships),
    )


def _build_relationship_read(item: dict[str, object]) -> WalletRelationshipRead:
    inbound_count = int(item["inbound_transfer_count"])
    outbound_count = int(item["outbound_transfer_count"])
    inbound_volume = Decimal(item["inbound_volume"])
    outbound_volume = Decimal(item["outbound_volume"])
    if inbound_count > 0 and outbound_count > 0:
        relationship_type = "bidirectional"
    elif inbound_count > 0:
        relationship_type = "inbound"
    else:
        relationship_type = "outbound"

    return WalletRelationshipRead(
        wallet_id=item["wallet_id"],
        counterparty_address=str(item["counterparty_address"]),
        label=item["label"],
        monitored=bool(item["monitored"]),
        relationship_type=relationship_type,
        inbound_transfer_count=inbound_count,
        outbound_transfer_count=outbound_count,
        inbound_volume=inbound_volume,
        outbound_volume=outbound_volume,
        total_volume=inbound_volume + outbound_volume,
        last_seen_at=item["last_seen_at"] or datetime.now(UTC),
    )


def _latest_datetime(current: object, candidate: datetime) -> datetime:
    if isinstance(current, datetime) and current >= candidate:
        return current
    return candidate


def _cluster_label(relationships: list[WalletRelationshipRead]) -> str | None:
    if not relationships:
        return None

    bidirectional_count = len([item for item in relationships if item.relationship_type == "bidirectional"])
    if bidirectional_count >= 2:
        return "Recurrent interaction cluster"

    inbound = sum(item.inbound_volume for item in relationships)
    outbound = sum(item.outbound_volume for item in relationships)
    if outbound > inbound * Decimal("1.5"):
        return "Distribution cluster"
    if inbound > outbound * Decimal("1.5"):
        return "Aggregation cluster"
    return "Mixed counterparty cluster"


def _cluster_summary(wallet_label: str, relationships: list[WalletRelationshipRead]) -> str | None:
    if not relationships:
        return None

    top = relationships[:3]
    total_volume = sum(item.total_volume for item in relationships)
    top_volume = sum(item.total_volume for item in top)
    concentration = (top_volume / total_volume) if total_volume > 0 else Decimal("0")
    return (
        f"{wallet_label} interacted with {len(relationships)} distinct counterparties. "
        f"The top {len(top)} counterparties account for {(concentration * Decimal('100')).quantize(Decimal('0.1'))}% "
        "of observed transfer volume."
    )


def _build_entity_hints(relationships: list[WalletRelationshipRead]) -> list[WalletClusterHintRead]:
    hints: list[WalletClusterHintRead] = []
    if not relationships:
        return hints

    bidirectional = [item for item in relationships if item.relationship_type == "bidirectional"]
    monitored = [item for item in relationships if item.monitored]
    top_three = relationships[:3]
    total_volume = sum(item.total_volume for item in relationships)
    concentrated_volume = sum(item.total_volume for item in top_three)
    concentration_ratio = concentrated_volume / total_volume if total_volume > 0 else Decimal("0")

    if concentration_ratio >= Decimal("0.70"):
        hints.append(
            WalletClusterHintRead(
                title="Concentrated counterparty group",
                confidence="high",
                summary="Most observed transfer volume is concentrated in a small set of repeated counterparties.",
                dominant_direction=_dominant_direction(top_three),
                wallet_count=len(top_three),
                supporting_counterparties=[item.label or item.counterparty_address for item in top_three],
            )
        )

    if len(bidirectional) >= 2:
        hints.append(
            WalletClusterHintRead(
                title="Recycling / two-way interaction hint",
                confidence="medium",
                summary="Multiple counterparties show repeated inbound and outbound transfers, which can indicate coordinated movement or settlement loops.",
                dominant_direction="bidirectional",
                wallet_count=len(bidirectional),
                supporting_counterparties=[item.label or item.counterparty_address for item in bidirectional[:4]],
            )
        )

    if monitored:
        hints.append(
            WalletClusterHintRead(
                title="Linked monitored exposure",
                confidence="medium",
                summary="The wallet is connected to other monitored addresses, raising the likelihood of a shared operating context.",
                dominant_direction=_dominant_direction(monitored),
                wallet_count=len(monitored),
                supporting_counterparties=[item.label or item.counterparty_address for item in monitored[:4]],
            )
        )

    return hints[:3]


def _dominant_direction(items: list[WalletRelationshipRead]) -> str:
    inbound = sum(item.inbound_volume for item in items)
    outbound = sum(item.outbound_volume for item in items)
    if inbound > outbound * Decimal("1.25"):
        return "inbound"
    if outbound > inbound * Decimal("1.25"):
        return "outbound"
    return "balanced"
