from sqlalchemy import String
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


class Category(
    Base,
    UUIDMixin,
    TimestampMixin
):
    __tablename__ = "categories"

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        unique=True,
        index=True
    )

    slug: Mapped[str] = mapped_column(
        String(120),
        nullable=False,
        unique=True,
        index=True
    )

    products = relationship(
        "Product",
        back_populates="category"
    )

    def __repr__(self):
        return f"<Category(name={self.name})>"