# core/utils/sku_generator.py
import uuid
from datetime import datetime

class SKUGenerator:
    """SKU Generator dengan berbagai format"""
    
    @staticmethod
    def generate_uuid_sku() -> str:
        """Generate SKU dari UUID (8 karakter)"""
        return uuid.uuid4().hex[:8].upper()
    
    @staticmethod
    def generate_timestamp_sku() -> str:
        """Generate SKU dari timestamp"""
        return f"SKU{datetime.now().strftime('%Y%m%d%H%M%S')}"
    
    @staticmethod
    def generate_sequential_sku(last_sku: str = None) -> str:
        """Generate SKU sequential: PRD0001, PRD0002, etc"""
        if last_sku and last_sku.startswith("PRD"):
            try:
                last_num = int(last_sku[3:])
                return f"PRD{last_num + 1:04d}"
            except:
                pass
        return "PRD0001"
    
    @staticmethod
    def generate_from_name(name: str, max_length: int = 10) -> str:
        """Generate SKU dari nama produk"""
        # Ambil 3 huruf pertama + random
        prefix = ''.join([c for c in name[:3] if c.isalpha()]).upper()
        if not prefix:
            prefix = "PRD"
        suffix = uuid.uuid4().hex[:4].upper()
        sku = f"{prefix}{suffix}"
        return sku[:max_length]