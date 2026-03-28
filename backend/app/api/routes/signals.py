from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.schemas.signal import SignalRead
from app.services.signal_service import get_asset_signals, get_wallet_signals


router = APIRouter(tags=["signals"])


@router.get("/markets/assets/{asset_id}/signals", response_model=list[SignalRead])
def list_asset_signals_endpoint(asset_id: int, db: Session = Depends(get_db)) -> list[SignalRead]:
    signals = get_asset_signals(db, asset_id)
    if signals is None:
        raise HTTPException(status_code=404, detail="Asset not found")
    return signals


@router.get("/wallets/{wallet_id}/signals", response_model=list[SignalRead])
def list_wallet_signals_endpoint(wallet_id: int, db: Session = Depends(get_db)) -> list[SignalRead]:
    signals = get_wallet_signals(db, wallet_id)
    if signals is None:
        raise HTTPException(status_code=404, detail="Wallet not found")
    return signals
