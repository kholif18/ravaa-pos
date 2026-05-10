# database/services/sales_service.py

from sqlalchemy.orm import Session

from database.models.sale import Sale
from database.models.sale_item import SaleItem

from database.services.inventory_service import InventoryService
from database.services.payment_service import PaymentService
from database.services.ledger_service import LedgerService


class SalesService:

    @staticmethod
    def checkout(
        db: Session,
        cashier_id: int,
        cart_items: list,
        payment_amount: float,
        payment_method: str
    ) -> Sale:

        if not cart_items:
            raise ValueError("Cart is empty")

        with db.begin():

            total_amount = 0

            # =========================================
            # VALIDATE STOCK
            # =========================================

            for item in cart_items:

                InventoryService.validate_stock(
                    db=db,
                    product_id=item["product_id"],
                    qty=item["qty"]
                )

            # =========================================
            # CALCULATE TOTAL
            # =========================================

            for item in cart_items:

                subtotal = item["qty"] * item["price"]

                total_amount += subtotal

            # =========================================
            # VALIDATE PAYMENT
            # =========================================

            PaymentService.validate_payment(
                total_amount=total_amount,
                payment_amount=payment_amount
            )

            change_amount = PaymentService.calculate_change(
                total_amount=total_amount,
                payment_amount=payment_amount
            )

            # =========================================
            # CREATE SALE
            # =========================================

            sale = Sale(
                cashier_id=cashier_id,
                total_amount=total_amount,
                paid_amount=payment_amount,
                change_amount=change_amount,
                payment_status="PAID",
                sale_status="COMPLETED"
            )

            db.add(sale)

            db.flush()

            # =========================================
            # CREATE SALE ITEMS
            # =========================================

            for item in cart_items:

                subtotal = item["qty"] * item["price"]

                sale_item = SaleItem(
                    sale_id=sale.id,
                    product_id=item["product_id"],
                    qty=item["qty"],
                    price=item["price"],
                    subtotal=subtotal
                )

                db.add(sale_item)

                InventoryService.deduct_stock(
                    db=db,
                    product_id=item["product_id"],
                    qty=item["qty"],
                    reference_type="SALE",
                    reference_id=sale.id,
                    note=f"Sale #{sale.id}"
                )

            # =========================================
            # CREATE PAYMENT
            # =========================================

            PaymentService.create_payment(
                db=db,
                sale_id=sale.id,
                amount=payment_amount,
                method=payment_method
            )

            # =========================================
            # CREATE LEDGER
            # =========================================

            LedgerService.sale_income(
                db=db,
                sale_id=sale.id,
                amount=total_amount
            )

            return sale