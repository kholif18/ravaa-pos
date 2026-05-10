from decimal import Decimal

from sqlalchemy import (
    String,
    ForeignKey,
    Boolean,
    Numeric
)

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship
)

from database.base import Base
from database.mixins import (
    UUIDMixin,
    TimestampMixin,
    SoftDeleteMixin
)


class Product(
    Base,
    UUIDMixin,
    TimestampMixin,
    SoftDeleteMixin
):
    __tablename__ = "products"

    sku: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        unique=True,
        index=True
    )

    barcode: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
        index=True
    )

    name: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
        index=True
    )

    category_id: Mapped[str | None] = mapped_column(
        ForeignKey("categories.id"),
        nullable=True,
        index=True
    )

    cost_price: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        default=0
    )

    sell_price: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        nullable=False
    )

    stock: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        default=0
    )

    min_stock: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        default=0
    )

    unit: Mapped[str] = mapped_column(
        String(20),
        default="pcs"
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True
    )

    category = relationship(
        "Category",
        back_populates="products"
    )

    stock_movements = relationship(
        "StockMovement",
        back_populates="product",
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Product(name={self.name})>"