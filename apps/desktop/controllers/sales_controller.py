# apps/desktop/controllers/sales_controller.py

from database.session import SessionLocal

from database.services.sales_service import SalesService


class SalesController:

    def checkout(
        self,
        cashier_id: int,
        cart_items: list,
        payment_amount: float,
        payment_method: str
    ) -> dict:

        db = SessionLocal()

        try:

            sale = SalesService.checkout(
                db=db,
                cashier_id=cashier_id,
                cart_items=cart_items,
                payment_amount=payment_amount,
                payment_method=payment_method
            )

            return {
                "success": True,
                "message": "Checkout successful",
                "data": {
                    "sale_id": sale.id,
                    "invoice_no": getattr(sale, "invoice_no", None),
                    "total_amount": sale.total_amount,
                    "paid_amount": sale.paid_amount,
                    "change_amount": sale.change_amount,
                    "sale_status": sale.sale_status
                }
            }

        except Exception as e:

            return {
                "success": False,
                "message": str(e),
                "data": None
            }

        finally:
            db.close()

    def get_sale_by_id(
        self,
        sale_id: int
    ) -> dict:

        db = SessionLocal()

        try:

            sale = SalesService.get_sale_by_id(
                db=db,
                sale_id=sale_id
            )

            if not sale:
                return {
                    "success": False,
                    "message": "Sale not found",
                    "data": None
                }

            items = []

            for item in sale.items:

                items.append({
                    "product_id": item.product_id,
                    "product_name": item.product.name,
                    "qty": item.qty,
                    "price": item.price,
                    "subtotal": item.subtotal
                })

            return {
                "success": True,
                "message": "Sale fetched successfully",
                "data": {
                    "sale_id": sale.id,
                    "invoice_no": getattr(sale, "invoice_no", None),
                    "cashier_id": sale.cashier_id,
                    "total_amount": sale.total_amount,
                    "paid_amount": sale.paid_amount,
                    "change_amount": sale.change_amount,
                    "sale_status": sale.sale_status,
                    "payment_status": sale.payment_status,
                    "created_at": str(sale.created_at),
                    "items": items
                }
            }

        except Exception as e:

            return {
                "success": False,
                "message": str(e),
                "data": None
            }

        finally:
            db.close()

    def cancel_sale(
        self,
        sale_id: int
    ) -> dict:

        db = SessionLocal()

        try:

            sale = SalesService.cancel_sale(
                db=db,
                sale_id=sale_id
            )

            return {
                "success": True,
                "message": "Sale cancelled successfully",
                "data": {
                    "sale_id": sale.id,
                    "sale_status": sale.sale_status
                }
            }

        except Exception as e:

            return {
                "success": False,
                "message": str(e),
                "data": None
            }

        finally:
            db.close()