# database/repositories/product_repository.py
from sqlalchemy.orm import Session
from database.models.product import Product


class ProductRepository:
    
    @staticmethod
    def get_all(db: Session):
        """Get all active products"""
        return db.query(Product).filter(Product.is_active == True).all()
    
    @staticmethod
    def get_all_including_inactive(db: Session):
        """Get all products including inactive"""
        return db.query(Product).all()
    
    @staticmethod
    def get_by_id(db: Session, product_id: str):
        """Get product by ID"""
        return db.query(Product).filter(Product.id == product_id).first()
    
    @staticmethod
    def get_by_sku(db: Session, sku: str):
        """Get product by SKU"""
        if not sku:
            return None
        return db.query(Product).filter(Product.sku == sku).first()
    
    @staticmethod
    def get_by_barcode(db: Session, barcode: str):
        """Get product by barcode"""
        if not barcode:
            return None
        return db.query(Product).filter(Product.barcode == barcode).first()
    
    @staticmethod
    def get_last_sku(db: Session):
        """Get last SKU for sequential generation"""
        product = db.query(Product).order_by(Product.created_at.desc()).first()
        return product.sku if product else None
    
    @staticmethod
    def search(db: Session, search_term: str):
        """Search products by name or barcode"""
        if not search_term:
            return ProductRepository.get_all(db)
        
        search_pattern = f"%{search_term}%"
        return db.query(Product).filter(
            Product.is_active == True,
            (Product.name.ilike(search_pattern) | 
             Product.barcode.ilike(search_pattern) |
             Product.sku.ilike(search_pattern))
        ).all()