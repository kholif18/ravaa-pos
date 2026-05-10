# database/models/ledger.py

from sqlalchemy import Column, Integer, String, Float, DateTime
from datetime import datetime

from database.base import Base


class Ledger(Base):
    __tablename__ = "ledgers"

    id = Column(Integer, primary_key=True, index=True)

    entry_type = Column(String, nullable=False)        # INCOME / EXPENSE
    amount = Column(Float, nullable=False)

    reference_type = Column(String, nullable=False)    # SALE / EXPENSE
    reference_id = Column(Integer, nullable=False)

    description = Column(String, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)