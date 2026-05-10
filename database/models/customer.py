from decimal import Decimal

from sqlalchemy import (
    String,
    Numeric,
    Text
)

from sqlalchemy.orm import (
    Mapped,
    mapped_column
)

from database.base import Base
from database.mixins import (
    UUIDMixin,
    TimestampMixin,
    SoftDeleteMixin
)


class Customer(
    Base,
    UUIDMixin,
    TimestampMixin,
    SoftDeleteMixin
):
    __tablename__ = "customers"

    code: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False,
        index=True
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
        index=True
    )

    phone: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True,
        index=True
    )

    email: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True
    )

    address: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    points: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        default=0
    )

    def __repr__(self):
        return f"<Customer(name={self.name})>"