from decimal import Decimal

from sqlalchemy import (
    ForeignKey,
    Numeric,
    Enum
)

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship
)

from database.base import Base
from database.enums import ShiftStatus
from database.mixins import (
    UUIDMixin,
    TimestampMixin
)


class Shift(
    Base,
    UUIDMixin,
    TimestampMixin
):
    __tablename__ = "shifts"

    cashier_id: Mapped[str] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    opening_cash: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        default=0
    )

    closing_cash: Mapped[Decimal | None] = mapped_column(
        Numeric(14, 2),
        nullable=True
    )

    expected_cash: Mapped[Decimal | None] = mapped_column(
        Numeric(14, 2),
        nullable=True
    )

    difference_cash: Mapped[Decimal | None] = mapped_column(
        Numeric(14, 2),
        nullable=True
    )

    status: Mapped[ShiftStatus] = mapped_column(
        Enum(ShiftStatus),
        default=ShiftStatus.OPEN
    )

    cashier = relationship("User")

    def __repr__(self):
        return f"<Shift(id={self.id})>"