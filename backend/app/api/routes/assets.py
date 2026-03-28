from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.schemas.asset import AssetRead, AssetWatchlistUpdate, MarketTickRead
from app.services.asset_service import get_assets, get_market_ticks, update_asset_watchlist


router = APIRouter(prefix="/markets", tags=["markets"])


@router.get("/assets", response_model=list[AssetRead])
def list_assets_endpoint(db: Session = Depends(get_db)) -> list[AssetRead]:
    return get_assets(db)


@router.get("/assets/{asset_id}/ticks", response_model=list[MarketTickRead])
def list_market_ticks_endpoint(
    asset_id: int,
    limit: int = Query(default=48, ge=1, le=240),
    db: Session = Depends(get_db),
) -> list[MarketTickRead]:
    ticks = get_market_ticks(db, asset_id, limit=limit)
    if ticks is None:
        raise HTTPException(status_code=404, detail="Asset not found")
    return ticks


@router.patch("/assets/{asset_id}/watchlist", response_model=AssetRead)
def update_asset_watchlist_endpoint(
    asset_id: int,
    payload: AssetWatchlistUpdate,
    db: Session = Depends(get_db),
) -> AssetRead:
    asset = update_asset_watchlist(db, asset_id, payload.watched)
    if asset is None:
        raise HTTPException(status_code=404, detail="Asset not found")

    db.commit()
    return asset
