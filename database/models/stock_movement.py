from decimal import Decimal

from sqlalchemy import (
    String,
    ForeignKey,
    Numeric,
    Text,
    Enum
)

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship
)

from database.base import Base
from database.enums import StockMovementType
from database.mixins import (
    UUIDMixin,
    TimestampMixin
)


class StockMovement(
    Base,
    UUIDMixin,
    TimestampMixin
):
    __tablename__ = "stock_movements"

    product_id: Mapped[str] = mapped_column(
        ForeignKey("products.id"),
        nullable=False,
        index=True
    )

    movement_type: Mapped[StockMovementType] = mapped_column(
        Enum(StockMovementType),
        nullable=False,
        index=True
    )

    qty: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        nullable=False
    )

    before_stock: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        nullable=False
    )

    after_stock: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        nullable=False
    )

    reference_type: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
        index=True
    )

    reference_id: Mapped[str | None] = mapped_column(
        String(36),
        nullable=True,
        index=True
    )

    note: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    created_by: Mapped[str | None] = mapped_column(
        ForeignKey("users.id"),
        nullable=True,
        index=True
    )

    product = relationship(
        "Product",
        back_populates="stock_movements"
    )

    user = relationship("User")

    def __repr__(self):
        return (
            f"<StockMovement("
            f"type={self.movement_type}, "
            f"qty={self.qty}"
            f")>"
        )