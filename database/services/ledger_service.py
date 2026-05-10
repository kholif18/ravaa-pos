# database/services/ledger_service.py

from sqlalchemy.orm import Session

from database.models.ledger import Ledger


class LedgerService:

    @staticmethod
    def create_entry(
        db: Session,
        entry_type: str,
        amount: float,
        reference_type: str,
        reference_id: int,
        description: str
    ) -> Ledger:

        ledger = Ledger(
            entry_type=entry_type,
            amount=amount,
            reference_type=reference_type,
            reference_id=reference_id,
            description=description
        )

        db.add(ledger)

        return ledger

    @staticmethod
    def sale_income(
        db: Session,
        sale_id: int,
        amount: float
    ) -> None:

        LedgerService.create_entry(
            db=db,
            entry_type="INCOME",
            amount=amount,
            reference_type="SALE",
            reference_id=sale_id,
            description=f"Sale income #{sale_id}"
        )

    @staticmethod
    def expense(
        db: Session,
        amount: float,
        description: str
    ) -> None:

        LedgerService.create_entry(
            db=db,
            entry_type="EXPENSE",
            amount=amount,
            reference_type="EXPENSE",
            reference_id=0,
            description=description
        )