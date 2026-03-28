from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.schemas.wallet import (
    WalletFlowRead,
    WalletRead,
    WalletRelationshipSnapshotRead,
    WalletWatchlistUpdate,
)
from app.services.wallet_service import (
    get_wallet_flows,
    get_wallet_relationships,
    get_wallets,
    update_wallet_watchlist,
)


router = APIRouter(tags=["wallets"])


@router.get("/wallets", response_model=list[WalletRead])
def list_wallets_endpoint(db: Session = Depends(get_db)) -> list[WalletRead]:
    return get_wallets(db)


@router.get("/wallets/{wallet_id}/flows", response_model=list[WalletFlowRead])
def list_wallet_flows_endpoint(
    wallet_id: int,
    limit: int = Query(default=48, ge=1, le=240),
    db: Session = Depends(get_db),
) -> list[WalletFlowRead]:
    flows = get_wallet_flows(db, wallet_id, limit=limit)
    if flows is None:
        raise HTTPException(status_code=404, detail="Wallet not found")
    return flows


@router.get("/wallets/{wallet_id}/relationships", response_model=WalletRelationshipSnapshotRead)
def list_wallet_relationships_endpoint(
    wallet_id: int,
    limit: int = Query(default=8, ge=1, le=24),
    db: Session = Depends(get_db),
) -> WalletRelationshipSnapshotRead:
    relationships = get_wallet_relationships(db, wallet_id, limit=limit)
    if relationships is None:
        raise HTTPException(status_code=404, detail="Wallet not found")
    return relationships


@router.patch("/wallets/{wallet_id}/watchlist", response_model=WalletRead)
def update_wallet_watchlist_endpoint(
    wallet_id: int,
    payload: WalletWatchlistUpdate,
    db: Session = Depends(get_db),
) -> WalletRead:
    wallet = update_wallet_watchlist(db, wallet_id, payload.watched)
    if wallet is None:
        raise HTTPException(status_code=404, detail="Wallet not found")

    db.commit()
    return wallet
