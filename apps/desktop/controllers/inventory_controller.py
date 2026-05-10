# apps/desktop/controllers/inventory_controller.py

from database.session import SessionLocal

from database.services.inventory_service import InventoryService


class InventoryController:

    def add_stock(
        self,
        product_id: int,
        qty: int,
        reference_type: str = "MANUAL",
        reference_id: int = 0,
        note: str | None = None
    ) -> dict:

        db = SessionLocal()

        try:

            InventoryService.add_stock(
                db=db,
                product_id=product_id,
                qty=qty,
                reference_type=reference_type,
                reference_id=reference_id,
                note=note
            )

            db.commit()

            return {
                "success": True,
                "message": "Stock added successfully"
            }

        except Exception as e:

            db.rollback()

            return {
                "success": False,
                "message": str(e)
            }

        finally:
            db.close()

    def deduct_stock(
        self,
        product_id: int,
        qty: int,
        reference_type: str = "MANUAL",
        reference_id: int = 0,
        note: str | None = None
    ) -> dict:

        db = SessionLocal()

        try:

            InventoryService.deduct_stock(
                db=db,
                product_id=product_id,
                qty=qty,
                reference_type=reference_type,
                reference_id=reference_id,
                note=note
            )

            db.commit()

            return {
                "success": True,
                "message": "Stock deducted successfully"
            }

        except Exception as e:

            db.rollback()

            return {
                "success": False,
                "message": str(e)
            }

        finally:
            db.close()

    def adjust_stock(
        self,
        product_id: int,
        new_qty: int,
        note: str | None = None
    ) -> dict:

        db = SessionLocal()

        try:

            InventoryService.adjust_stock(
                db=db,
                product_id=product_id,
                new_qty=new_qty,
                note=note
            )

            db.commit()

            return {
                "success": True,
                "message": "Stock adjusted successfully"
            }

        except Exception as e:

            db.rollback()

            return {
                "success": False,
                "message": str(e)
            }

        finally:
            db.close()