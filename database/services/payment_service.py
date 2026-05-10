# database/services/payment_service.py

from sqlalchemy.orm import Session

from database.models.payment import Payment


class PaymentService:

    @staticmethod
    def validate_payment(
        total_amount: float,
        payment_amount: float
    ) -> None:

        if payment_amount < total_amount:
            raise ValueError(
                "Payment amount is less than total amount"
            )

    @staticmethod
    def calculate_change(
        total_amount: float,
        payment_amount: float
    ) -> float:

        return payment_amount - total_amount

    @staticmethod
    def create_payment(
        db: Session,
        sale_id: int,
        amount: float,
        method: str,
        reference_no: str | None = None
    ) -> Payment:

        payment = Payment(
            sale_id=sale_id,
            amount=amount,
            payment_method=method,
            reference_no=reference_no
        )

        db.add(payment)

        return payment