from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.models import Base
from app.models.product import Product
from app.services.product_service import ProductService


def test_verified_catalog_excludes_archived_products_but_preserves_non_archived_rows():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    db = sessionmaker(bind=engine)()
    try:
        for pid, status in (
            ("P-ACTIVE", "ACTIVE"),
            ("P-DRAFT-VERIFIED", "DRAFT"),
            ("P-ARCHIVED", "ARCHIVED"),
        ):
            db.add(Product(
                product_id=pid,
                brand="HBI",
                product_name=pid,
                identity_status="VERIFIED",
                qa_verdict="VALID",
                status=status,
            ))
        db.commit()

        products = ProductService(db).get_verified_products()
        assert [product.product_id for product in products] == [
            "P-ACTIVE",
            "P-DRAFT-VERIFIED",
        ]
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)
