from decimal import Decimal

from sqlalchemy import (
    ForeignKey,
    Numeric,
    String
)

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship
)

from database.base import Base
from database.mixins import (
    UUIDMixin,
    TimestampMixin
)


class SaleItem(
    Base,
    UUIDMixin,
    TimestampMixin
):
    __tablename__ = "sale_items"

    sale_id: Mapped[str] = mapped_column(
        ForeignKey("sales.id"),
        nullable=False,
        index=True
    )

    product_id: Mapped[str] = mapped_column(
        ForeignKey("products.id"),
        nullable=False,
        index=True
    )

    product_name: Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )

    sku: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    qty: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        nullable=False
    )

    price: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        nullable=False
    )

    discount_amount: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        default=0
    )

    subtotal: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        nullable=False
    )

    sale = relationship(
        "Sale",
        back_populates="items"
    )

    product = relationship("Product")

    def __repr__(self):
        return (
            f"<SaleItem("
            f"product={self.product_name}, "
            f"qty={self.qty}"
            f")>"
        )