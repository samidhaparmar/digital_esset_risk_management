from sqlalchemy.orm import Session

from app.models.asset import Asset
from app.models.market_tick import MarketTick
from app.repositories.asset_repository import get_asset_by_id, list_assets, list_market_ticks


def get_assets(db: Session) -> list[Asset]:
    return list_assets(db)


def get_asset(db: Session, asset_id: int) -> Asset | None:
    return get_asset_by_id(db, asset_id)


def get_market_ticks(db: Session, asset_id: int, limit: int = 48) -> list[MarketTick] | None:
    if get_asset_by_id(db, asset_id) is None:
        return None
    return list_market_ticks(db, asset_id, limit=limit)


def update_asset_watchlist(db: Session, asset_id: int, watched: bool) -> Asset | None:
    asset = get_asset_by_id(db, asset_id)
    if asset is None:
        return None

    asset.is_active = watched
    db.flush()
    return asset
