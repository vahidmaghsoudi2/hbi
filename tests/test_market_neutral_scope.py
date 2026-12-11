from app.services.product_knowledge_service import version_scope_key
from app.domain.product_knowledge_fields import IDENTITY_FIELDS


def test_market_region_is_not_a_product_identity_field():
    assert "market_region" not in IDENTITY_FIELDS


def test_geographic_market_does_not_partition_product_knowledge_scope():
    eu = version_scope_key(
        evidence_market="EU",
        product_market="US",
        packaging_version="V1",
    )
    apac = version_scope_key(
        evidence_market="APAC",
        product_market="US",
        packaging_version="V1",
    )
    assert eu == apac


def test_packaging_version_remains_a_knowledge_scope_dimension():
    v1 = version_scope_key(
        evidence_market="EU",
        product_market="US",
        packaging_version="V1",
    )
    v2 = version_scope_key(
        evidence_market="EU",
        product_market="US",
        packaging_version="V2",
    )
    assert v1 != v2
