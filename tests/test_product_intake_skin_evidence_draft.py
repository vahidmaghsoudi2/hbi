"""Disposable API integration test for source-attributed SKIN evidence on a new Product Draft.

Uses the shared in-memory test database; no seed or production data is modified.
"""
from app.models.evidence import Evidence
from app.models.product import Product


PRODUCT_ID = "TEST-SKIN-EVIDENCE-INTAKE-20261215"


def test_new_skin_product_accepts_independent_source_attributed_evidence_and_reads_it_back(
    client, db_session
):
    token_response = client.post("/api/v1/auth/pilot-operator-token")
    assert token_response.status_code == 200, token_response.text
    token = token_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    identity = {
        "product_id": PRODUCT_ID,
        "brand": "Fixture Brand",
        "product_name": "Fixture SKIN Evidence Intake",
        "product_line": "SKIN",
        "variant": None,
        "size_value": None,
        "size_unit": None,
        "barcode_gtin": None,
        "packaging_version": None,
    }

    duplicate = client.post(
        "/api/v1/products/duplicate-check/",
        json=identity,
        headers=headers,
    )
    assert duplicate.status_code == 200, duplicate.text
    assert duplicate.json()["result"] == "NEW"

    created = client.post("/api/v1/products/", json=identity, headers=headers)
    assert created.status_code == 201, created.text

    product = db_session.query(Product).filter_by(product_id=PRODUCT_ID).one()
    assert product.product_line == "SKIN"
    assert product.status == "DRAFT"
    assert product.identity_status == "NEEDS_REVIEW"
    assert product.qa_verdict == "PENDING"

    assertions = [
        {
            "claim": "The manufacturer identifies the product for the stated use case.",
            "source_type": "MANUFACTURER",
            "source_reference": "https://manufacturer.example/product",
            "claim_type": "MANUFACTURER_CLAIM",
            "field": "known_use_cases",
            "notes": "Manufacturer statement only; not independently verified.",
        },
        {
            "claim": "A peer-reviewed source reports the specified caution for the relevant ingredient.",
            "source_type": "PEER_REVIEWED",
            "source_reference": "https://doi.org/10.0000/fixture",
            "claim_type": "EVIDENCE",
            "field": "contraindications",
            "notes": "Source-bound research assertion; interpretation remains subject to QA.",
        },
    ]

    saved = client.post(
        f"/api/v1/products/{PRODUCT_ID}/research-draft",
        headers=headers,
        json={"assertions": assertions},
    )
    assert saved.status_code == 200, saved.text
    assert len(saved.json()) == 2

    readback = client.get(
        "/api/v1/evidence/",
        params={"product_id": PRODUCT_ID},
        headers=headers,
    )
    assert readback.status_code == 200, readback.text
    rows = readback.json()
    assert len(rows) == 2

    by_field = {row["field"]: row for row in rows}
    assert set(by_field) == {"known_use_cases", "contraindications"}
    assert by_field["known_use_cases"]["source_type"] == "MANUFACTURER"
    assert by_field["known_use_cases"]["source_reference"] == "https://manufacturer.example/product"
    assert by_field["known_use_cases"]["claim_type"] == "MANUFACTURER_CLAIM"
    assert by_field["contraindications"]["source_type"] == "PEER_REVIEWED"
    assert by_field["contraindications"]["source_reference"] == "https://doi.org/10.0000/fixture"
    assert by_field["contraindications"]["claim_type"] == "EVIDENCE"
    assert all(row["product_id"] == PRODUCT_ID for row in rows)
    assert all(row.get("qa_status") == "PENDING" for row in rows)
    assert db_session.query(Evidence).filter_by(product_id=PRODUCT_ID).count() == 2

    # Pending assertions must not be represented as approved ProductKnowledge.
    # The test deliberately does not invoke QA or lifecycle transitions.
