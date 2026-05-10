# apps/desktop/controllers/product_controller.py
from database.session import SessionLocal
from database.repositories.product_repository import ProductRepository


class ProductController:

    def get_all_products(self, search_term: str = "") -> dict:
        """Get all products with optional search"""
        db = SessionLocal()
        try:
            if search_term:
                products = ProductRepository.search(db, search_term)
            else:
                products = ProductRepository.get_all(db)
            
            data = []
            for product in products:
                data.append({
                    "id": product.id,
                    "sku": product.sku,
                    "barcode": product.barcode or "-",
                    "name": product.name,
                    "sell_price": float(product.sell_price),
                    "cost_price": float(product.cost_price),
                    "stock": float(product.stock),
                    "min_stock": float(product.min_stock),
                    "unit": product.unit,
                    "category_id": product.category_id
                })
            
            return {
                "success": True,
                "message": "Products fetched successfully",
                "data": data,
                "count": len(data)
            }
        except Exception as e:
            return {
                "success": False,
                "message": str(e),
                "data": [],
                "count": 0
            }
        finally:
            db.close()

    def get_product_by_id(self, product_id: str) -> dict:
        db = SessionLocal()
        try:
            product = ProductRepository.get_by_id(db, product_id)
            if not product:
                return {
                    "success": False,
                    "message": "Product not found",
                    "data": None
                }
            
            return {
                "success": True,
                "message": "Product found",
                "data": {
                    "id": product.id,
                    "sku": product.sku,
                    "barcode": product.barcode,
                    "name": product.name,
                    "sell_price": float(product.sell_price),
                    "cost_price": float(product.cost_price),
                    "stock": float(product.stock),
                    "min_stock": float(product.min_stock),
                    "unit": product.unit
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

    def search_by_barcode(self, barcode: str) -> dict:
        """Search product by barcode for POS scanning"""
        if not barcode:
            return {
                "success": False,
                "message": "Barcode is required",
                "data": None
            }
        
        db = SessionLocal()
        try:
            product = ProductRepository.get_by_barcode(db, barcode)
            if not product:
                return {
                    "success": False,
                    "message": f"Product with barcode '{barcode}' not found",
                    "data": None
                }
            
            return {
                "success": True,
                "message": "Product found",
                "data": {
                    "id": product.id,
                    "sku": product.sku,
                    "barcode": product.barcode,
                    "name": product.name,
                    "sell_price": float(product.sell_price),
                    "stock": float(product.stock)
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

    def create_product(self, name: str, sell_price: float, 
                       sku: str = None, barcode: str = None, 
                       cost_price: float = 0, stock: float = 0,
                       min_stock: float = 0, unit: str = "pcs", 
                       category_id: str = None) -> dict:
        """Create new product with auto SKU if not provided"""
        from database.models.product import Product
        from core.utils.sku_generator import SKUGenerator
        
        db = SessionLocal()
        try:
            # Handle SKU: auto generate if empty
            if not sku or not sku.strip():
                # Try sequential first
                last_sku = ProductRepository.get_last_sku(db)
                sku = SKUGenerator.generate_sequential_sku(last_sku)
                
                # Check collision
                existing = ProductRepository.get_by_sku(db, sku)
                if existing:
                    # Fallback to UUID
                    sku = SKUGenerator.generate_uuid_sku()
            else:
                sku = sku.strip().upper()
                # Check if SKU already exists
                existing = ProductRepository.get_by_sku(db, sku)
                if existing:
                    db.close()
                    return {
                        "success": False,
                        "message": f"SKU '{sku}' already exists. Please use a different SKU.",
                        "data": None
                    }
            
            # Create product
            product = Product(
                sku=sku,
                name=name.strip(),
                barcode=barcode.strip() if barcode else None,
                sell_price=float(sell_price),
                cost_price=float(cost_price),
                stock=float(stock),
                min_stock=float(min_stock),
                unit=unit,
                category_id=category_id,
                is_active=True
            )
            db.add(product)
            db.commit()
            db.refresh(product)
            
            return {
                "success": True,
                "message": "Product created successfully",
                "data": {
                    "id": product.id,
                    "sku": product.sku,
                    "name": product.name,
                    "sell_price": float(product.sell_price),
                    "stock": float(product.stock)
                }
            }
        except Exception as e:
            db.rollback()
            return {
                "success": False,
                "message": str(e),
                "data": None
            }
        finally:
            db.close()

    def update_product(self, product_id: str, **kwargs) -> dict:
        """Update existing product"""
        db = SessionLocal()
        try:
            product = ProductRepository.get_by_id(db, product_id)
            if not product:
                return {
                    "success": False,
                    "message": "Product not found",
                    "data": None
                }
            
            # Allowed fields to update
            allowed_fields = ['name', 'barcode', 'sell_price', 'cost_price', 
                            'stock', 'min_stock', 'unit', 'category_id', 'is_active']
            
            updated = False
            for field in allowed_fields:
                if field in kwargs and kwargs[field] is not None:
                    setattr(product, field, kwargs[field])
                    updated = True
            
            if not updated:
                return {
                    "success": False,
                    "message": "No valid fields to update",
                    "data": None
                }
            
            db.commit()
            db.refresh(product)
            
            return {
                "success": True,
                "message": "Product updated successfully",
                "data": {
                    "id": product.id,
                    "name": product.name,
                    "sell_price": float(product.sell_price),
                    "stock": float(product.stock)
                }
            }
        except Exception as e:
            db.rollback()
            return {
                "success": False,
                "message": str(e),
                "data": None
            }
        finally:
            db.close()

    def delete_product(self, product_id: str, soft_delete: bool = True) -> dict:
        """Delete product (soft delete by default)"""
        db = SessionLocal()
        try:
            product = ProductRepository.get_by_id(db, product_id)
            if not product:
                return {
                    "success": False,
                    "message": "Product not found",
                    "data": None
                }
            
            if soft_delete:
                product.is_active = False
                message = "Product deactivated successfully"
            else:
                db.delete(product)
                message = "Product deleted successfully"
            
            db.commit()
            
            return {
                "success": True,
                "message": message,
                "data": None
            }
        except Exception as e:
            db.rollback()
            return {
                "success": False,
                "message": str(e),
                "data": None
            }
        finally:
            db.close()

    def adjust_stock(self, product_id: str, new_stock: float, note: str = None) -> dict:
        """Adjust product stock"""
        from database.services.inventory_service import InventoryService
        
        db = SessionLocal()
        try:
            InventoryService.adjust_stock(
                db=db,
                product_id=product_id,
                new_qty=new_stock,
                note=note
            )
            db.commit()
            
            return {
                "success": True,
                "message": f"Stock adjusted to {new_stock}",
                "data": {"new_stock": new_stock}
            }
        except Exception as e:
            db.rollback()
            return {
                "success": False,
                "message": str(e),
                "data": None
            }
        finally:
            db.close()