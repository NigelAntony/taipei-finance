"""
exchange_rate.py — Historical USD/NTD exchange rate records.

When you record a USD transaction, the rate on that day is stored here so the
NTD equivalent can be calculated accurately. We store the NTD equivalent on the
journal line itself so that future rate changes don't alter historical records.
"""
from datetime import date, datetime
from sqlalchemy import Date, DateTime, Numeric, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class ExchangeRate(Base):
    __tablename__ = "exchange_rates"
    __table_args__ = (
        UniqueConstraint("rate_date", "from_currency", "to_currency"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    rate_date: Mapped[date] = mapped_column(Date, nullable=False)
    from_currency: Mapped[str] = mapped_column(String(3), nullable=False)  # e.g. "USD"
    to_currency: Mapped[str] = mapped_column(String(3), nullable=False)   # e.g. "NTD"
    # 1 USD = rate NTD.  Stored with 6 decimal places for accuracy.
    rate: Mapped[float] = mapped_column(Numeric(12, 6), nullable=False)
    # Where did this rate come from?
    source: Mapped[str | None] = mapped_column(String(50))  # "manual", "BOT", "FEIB"
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    def __repr__(self) -> str:
        return f"<ExchangeRate {self.rate_date} {self.from_currency}/{self.to_currency}={self.rate}>"
