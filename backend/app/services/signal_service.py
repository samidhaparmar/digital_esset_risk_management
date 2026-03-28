from sqlalchemy.orm import Session

from app.models.signal import Signal
from app.repositories.asset_repository import get_asset_by_id
from app.repositories.signal_repository import list_asset_signals, list_wallet_signals
from app.repositories.wallet_repository import get_wallet_by_id


def get_asset_signals(db: Session, asset_id: int) -> list[Signal] | None:
    if get_asset_by_id(db, asset_id) is None:
        return None
    return list_asset_signals(db, asset_id)


def get_wallet_signals(db: Session, wallet_id: int) -> list[Signal] | None:
    if get_wallet_by_id(db, wallet_id) is None:
        return None
    return list_wallet_signals(db, wallet_id)
