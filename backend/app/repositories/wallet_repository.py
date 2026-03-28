from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.wallet import Wallet
from app.models.wallet_flow import WalletFlow


def list_wallets(db: Session) -> list[Wallet]:
    statement = select(Wallet).order_by(Wallet.created_at.desc())
    return list(db.scalars(statement).all())


def list_wallet_flows(db: Session, wallet_id: int, limit: int = 48) -> list[WalletFlow]:
    statement = (
        select(WalletFlow)
        .where(WalletFlow.wallet_id == wallet_id)
        .order_by(WalletFlow.occurred_at.desc(), WalletFlow.id.desc())
        .limit(limit)
    )
    return list(reversed(list(db.scalars(statement).all())))


def get_wallet_by_id(db: Session, wallet_id: int) -> Wallet | None:
    return db.scalar(select(Wallet).where(Wallet.id == wallet_id))


def list_wallet_flows_for_relationships(db: Session, wallet_id: int, limit: int = 200) -> list[WalletFlow]:
    statement = (
        select(WalletFlow)
        .where(WalletFlow.wallet_id == wallet_id)
        .order_by(WalletFlow.occurred_at.desc(), WalletFlow.id.desc())
        .limit(limit)
    )
    return list(db.scalars(statement).all())
