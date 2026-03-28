from decimal import Decimal

from sqlalchemy import JSON, ForeignKey, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import TimestampMixin


class Alert(TimestampMixin, Base):
    __tablename__ = "alerts"

    id: Mapped[int] = mapped_column(primary_key=True)
    signal_id: Mapped[int | None] = mapped_column(ForeignKey("signals.id"), index=True)
    wallet_id: Mapped[int | None] = mapped_column(ForeignKey("wallets.id"), index=True)
    asset_id: Mapped[int | None] = mapped_column(ForeignKey("assets.id"), index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    message: Mapped[str] = mapped_column(Text(), nullable=False)
    severity: Mapped[str] = mapped_column(String(50), nullable=False, default="medium")
    status: Mapped[str] = mapped_column(String(50), nullable=False, default="new")
    trigger_score: Mapped[Decimal | None] = mapped_column(Numeric(12, 4))
    details: Mapped[dict | None] = mapped_column(JSON)

    signal: Mapped["Signal | None"] = relationship(back_populates="alerts")
    wallet: Mapped["Wallet | None"] = relationship(back_populates="alerts")
    asset: Mapped["Asset | None"] = relationship(back_populates="alerts")
    investigations: Mapped[list["Investigation"]] = relationship(back_populates="alert")
    notes: Mapped[list["Note"]] = relationship(back_populates="alert")

    @property
    def investigation(self):
        return self.investigations[0] if self.investigations else None
