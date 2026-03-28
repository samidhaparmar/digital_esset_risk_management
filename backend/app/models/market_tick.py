from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, ForeignKey, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class MarketTick(Base):
    __tablename__ = "market_ticks"

    id: Mapped[int] = mapped_column(primary_key=True)
    asset_id: Mapped[int] = mapped_column(ForeignKey("assets.id"), nullable=False, index=True)
    price_usd: Mapped[Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    volume_24h_usd: Mapped[Decimal | None] = mapped_column(Numeric(20, 2))
    market_cap_usd: Mapped[Decimal | None] = mapped_column(Numeric(20, 2))
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)

    asset: Mapped["Asset"] = relationship(back_populates="market_ticks")
