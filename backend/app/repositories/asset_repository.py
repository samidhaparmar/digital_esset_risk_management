from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.asset import Asset
from app.models.market_tick import MarketTick


def list_assets(db: Session) -> list[Asset]:
    statement = select(Asset).order_by(Asset.symbol.asc())
    return list(db.scalars(statement).all())


def list_market_ticks(db: Session, asset_id: int, limit: int = 48) -> list[MarketTick]:
    statement = (
        select(MarketTick)
        .where(MarketTick.asset_id == asset_id)
        .order_by(MarketTick.recorded_at.desc(), MarketTick.id.desc())
        .limit(limit)
    )
    return list(reversed(list(db.scalars(statement).all())))


def get_asset_by_id(db: Session, asset_id: int) -> Asset | None:
    return db.scalar(select(Asset).where(Asset.id == asset_id))
