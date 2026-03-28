from sqlalchemy import Boolean, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import TimestampMixin


class Wallet(TimestampMixin, Base):
    __tablename__ = "wallets"

    id: Mapped[int] = mapped_column(primary_key=True)
    label: Mapped[str] = mapped_column(String(255), nullable=False)
    address: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    wallet_type: Mapped[str] = mapped_column(String(50), nullable=False, default="exchange")
    risk_level: Mapped[str] = mapped_column(String(50), nullable=False, default="medium")
    monitored: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    jurisdiction: Mapped[str | None] = mapped_column(String(100))
    description: Mapped[str | None] = mapped_column(Text())
    primary_asset_id: Mapped[int | None] = mapped_column(ForeignKey("assets.id"))

    primary_asset: Mapped["Asset | None"] = relationship(back_populates="wallets")
    flows: Mapped[list["WalletFlow"]] = relationship(back_populates="wallet")
    signals: Mapped[list["Signal"]] = relationship(back_populates="wallet")
    alerts: Mapped[list["Alert"]] = relationship(back_populates="wallet")
