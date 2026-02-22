"""
category.py — Hierarchical spending/income categories.

Categories allow fine-grained tagging of journal lines beyond just the account.
For example, a single "Food" expense account can have categories:
  Level 0: Essential Expenses
  Level 1: Food
  Level 2: Coffee
  Level 3: Louisa Coffee Da'an

This mirrors the 3-level category structure in the Excel spreadsheet's List sheet.
"""
from sqlalchemy import Boolean, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Category(Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    parent_id: Mapped[int | None] = mapped_column(ForeignKey("categories.id"))
    # 0 = top-level type, 1 = category, 2 = subcategory, 3 = item
    level: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    description: Mapped[str | None] = mapped_column(String(500))
    # Hex colour for charts, e.g. "#FF5733"
    color_hex: Mapped[str | None] = mapped_column(String(7))
    # Icon name for the UI (uses lucide-react icon names)
    icon: Mapped[str | None] = mapped_column(String(50))
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    parent: Mapped["Category | None"] = relationship(
        "Category", remote_side="Category.id", foreign_keys=[parent_id], back_populates="children"
    )
    children: Mapped[list["Category"]] = relationship(
        "Category", foreign_keys=[parent_id], back_populates="parent"
    )
    journal_lines: Mapped[list["JournalLine"]] = relationship("JournalLine", back_populates="category")  # type: ignore[name-defined]
    budgets: Mapped[list["Budget"]] = relationship("Budget", back_populates="category")  # type: ignore[name-defined]

    def __repr__(self) -> str:
        return f"<Category {self.name} (level {self.level})>"
