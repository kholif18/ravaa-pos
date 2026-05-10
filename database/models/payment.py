from decimal import Decimal

from sqlalchemy import (
    ForeignKey,
    Numeric,
    Enum,
    String
)

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship
)

from database.base import Base
from database.enums import PaymentMethod
from database.mixins import (
    UUIDMixin,
    TimestampMixin
)


class Payment(
    Base,
    UUIDMixin,
    TimestampMixin
):
    __tablename__ = "payments"

    sale_id: Mapped[str] = mapped_column(
        ForeignKey("sales.id"),
        nullable=False,
        index=True
    )

    payment_method: Mapped[PaymentMethod] = mapped_column(
        Enum(PaymentMethod),
        nullable=False,
        index=True
    )

    amount: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        nullable=False
    )

    reference_number: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )

    sale = relationship(
        "Sale",
        back_populates="payments"
    )

    def __repr__(self):
        return (
            f"<Payment("
            f"method={self.payment_method}, "
            f"amount={self.amount}"
            f")>"
        )