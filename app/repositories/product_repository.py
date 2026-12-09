from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.product import Product
from app.models.inventory import Inventory
from app.repositories.base import BaseRepository
from app.core.governance import PRODUCT_GOVERNANCE_KEYS
from app.core.exceptions import ValidationError


class ProductRepository(BaseRepository[Product]):
    def __init__(self, db: Session):
        super().__init__(Product, db)

    def update(self, id: str, **kwargs) -> Optional[Product]:
        blocked = set(kwargs.keys()) & PRODUCT_GOVERNANCE_KEYS
        if blocked:
            raise ValidationError(
                f"Governance fields cannot be updated via generic repository update: {sorted(blocked)}"
            )
        return super().update(id, **kwargs)

    def update_governance_privileged(self, id: str, **kwargs) -> Optional[Product]:
        return super().update(id, **kwargs)

    def find_by_barcode_gtin(self, barcode_gtin: str) -> Optional[Product]:
        """Exact Product Master match on stored barcode_gtin (unique column). Read-only."""
        if barcode_gtin is None:
            return None
        value = str(barcode_gtin).strip()
        if not value:
            return None
        return self.db.query(Product).filter(Product.barcode_gtin == value).first()

    def find_by_brand(self, brand: str) -> List[Product]:
        return self.db.query(Product).filter(Product.brand.ilike(f"%{brand}%")).all()

    def find_by_identity_status(self, status: str) -> List[Product]:
        return self.db.query(Product).filter(Product.identity_status == status).all()

    def find_verified_catalog_products(self) -> List[Product]:
        """Verified-identity catalog rows, excluding products retired from active use."""
        return self.db.query(Product).filter(
            Product.identity_status == "VERIFIED",
            Product.status != "ARCHIVED",
        ).order_by(Product.product_id.asc()).all()

    def find_by_qa_verdict(self, verdict: str) -> List[Product]:
        return self.db.query(Product).filter(Product.qa_verdict == verdict).all()

    def list_all(self) -> List[Product]:
        return self.db.query(Product).order_by(Product.product_id.asc()).all()

    def get_with_inventory(self, product_id: str):
        return self.db.query(Product).filter(Product.product_id == product_id).first()

    def find_by_identity_status_and_active(self, identity_status: str) -> List[Product]:
        return self.db.query(Product).join(
            Inventory, Product.product_id == Inventory.product_id
        ).filter(
            Product.identity_status == identity_status,
            Product.status == "ACTIVE",
            Product.qa_verdict == "VALID",
            Inventory.stock_status != "OUT_OF_STOCK",
            (Inventory.quantity_available - func.coalesce(Inventory.quantity_reserved, 0)) > 0
        ).all()
