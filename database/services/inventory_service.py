# database/services/inventory_service.py

from sqlalchemy.orm import Session
from sqlalchemy import select

from database.models.product import Product
from database.models.stock_movement import StockMovement


class InventoryService:

    @staticmethod
    def get_product_for_update(
        db: Session,
        product_id: int
    ) -> Product:
        stmt = (
            select(Product)
            .where(Product.id == product_id)
            .with_for_update()
        )

        product = db.execute(stmt).scalar_one_or_none()

        if not product:
            raise ValueError(f"Product ID {product_id} not found")

        return product

    @staticmethod
    def validate_stock(
        db: Session,
        product_id: int,
        qty: int
    ) -> None:

        product = InventoryService.get_product_for_update(
            db,
            product_id
        )

        if product.stock < qty:
            raise ValueError(
                f"Insufficient stock for {product.name}"
            )

    @staticmethod
    def deduct_stock(
        db: Session,
        product_id: int,
        qty: int,
        reference_type: str,
        reference_id: int,
        note: str | None = None
    ) -> None:

        product = InventoryService.get_product_for_update(
            db,
            product_id
        )

        if product.stock < qty:
            raise ValueError(
                f"Insufficient stock for {product.name}"
            )

        product.stock -= qty

        movement = StockMovement(
            product_id=product.id,
            movement_type="OUT",
            qty=qty,
            reference_type=reference_type,
            reference_id=reference_id,
            note=note
        )

        db.add(movement)

    @staticmethod
    def add_stock(
        db: Session,
        product_id: int,
        qty: int,
        reference_type: str,
        reference_id: int,
        note: str | None = None
    ) -> None:

        product = InventoryService.get_product_for_update(
            db,
            product_id
        )

        product.stock += qty

        movement = StockMovement(
            product_id=product.id,
            movement_type="IN",
            qty=qty,
            reference_type=reference_type,
            reference_id=reference_id,
            note=note
        )

        db.add(movement)

    @staticmethod
    def adjust_stock(
        db: Session,
        product_id: int,
        new_qty: int,
        note: str | None = None
    ) -> None:

        product = InventoryService.get_product_for_update(
            db,
            product_id
        )

        difference = new_qty - product.stock

        movement_type = "IN" if difference >= 0 else "OUT"

        movement = StockMovement(
            product_id=product.id,
            movement_type=movement_type,
            qty=abs(difference),
            reference_type="ADJUSTMENT",
            reference_id=0,
            note=note
        )

        product.stock = new_qty

        db.add(movement)