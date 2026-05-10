from decimal import Decimal

from sqlalchemy import (
    String,
    ForeignKey,
    Numeric,
    Enum,
    Text
)

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship
)

from database.base import Base
from database.enums import SaleStatus
from database.mixins import (
    UUIDMixin,
    TimestampMixin
)


class Sale(
    Base,
    UUIDMixin,
    TimestampMixin
):
    __tablename__ = "sales"

    invoice_number: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False,
        index=True
    )

    customer_id: Mapped[str | None] = mapped_column(
        ForeignKey("customers.id"),
        nullable=True,
        index=True
    )

    cashier_id: Mapped[str] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    shift_id: Mapped[str | None] = mapped_column(
        ForeignKey("shifts.id"),
        nullable=True,
        index=True
    )

    subtotal: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        default=0
    )

    discount_amount: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        default=0
    )

    tax_amount: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        default=0
    )

    grand_total: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        default=0
    )

    paid_amount: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        default=0
    )

    change_amount: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        default=0
    )

    status: Mapped[SaleStatus] = mapped_column(
        Enum(SaleStatus),
        default=SaleStatus.COMPLETED,
        index=True
    )

    notes: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    customer = relationship("Customer")

    cashier = relationship("User")

    shift = relationship("Shift")

    items = relationship(
        "SaleItem",
        back_populates="sale",
        cascade="all, delete-orphan"
    )

    payments = relationship(
        "Payment",
        back_populates="sale",
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Sale(invoice={self.invoice_number})>"