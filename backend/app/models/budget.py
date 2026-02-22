"""
budget.py — Monthly spending targets per category.

Budgets let you set a target spend for a category in a given month,
then compare it against actual spending from the journal lines.
"""
from sqlalchemy import ForeignKey, Integer, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Budget(Base):
    __tablename__ = "budgets"
    __table_args__ = (
        UniqueConstraint("category_id", "year", "month"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"), nullable=False)
    year: Mapped[int] = mapped_column(Integer, nullable=False)
    # 1–12 for a monthly budget; NULL could represent an annual budget
    month: Mapped[int] = mapped_column(Integer, nullable=False)
    amount_ntd: Mapped[float] = mapped_column(Numeric(15, 2), nullable=False)
    notes: Mapped[str | None] = mapped_column(String(500))

    category: Mapped["Category"] = relationship("Category", back_populates="budgets")  # type: ignore[name-defined]

    def __repr__(self) -> str:
        return f"<Budget {self.year}-{self.month:02d} cat={self.category_id} {self.amount_ntd}>"
