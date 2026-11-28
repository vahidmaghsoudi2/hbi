from __future__ import annotations

import hashlib

from app.domain.hair_catalog_provider import (
    EXPECTED_DATA_ROWS,
    _catalog_path,
    load_approved_hair_catalog_reference,
)


def test_approved_catalog_provider_loads_exact_88_row_artifact():
    path = _catalog_path()
    raw = path.read_bytes()
    reference = load_approved_hair_catalog_reference()

    assert reference is not None
    reference_id, metadata = reference
    digest = hashlib.sha256(raw).hexdigest()

    assert reference_id == metadata.snapshot_id
    assert reference_id.startswith("hbi-hair-catalog-snapshot-")
    assert metadata.content_sha256 == digest
    assert metadata.source_kind == "RAEAKA_BIJOURKA_CATALOG"
    assert metadata.approval_status == "PO_APPROVED"
    assert metadata.edition_label is None
    assert metadata.captured_at is None
    assert metadata.snapshot_captured_at == "2026-11-10T18:57:00Z"
    assert metadata.ingestion_id == "hbi-hair-catalog-ingestion-20261110-185700z-01"
    assert metadata.snapshot_validation_status == "VALIDATED_ON_LOAD"
    assert len(raw.decode("utf-8-sig").splitlines()) - 1 == EXPECTED_DATA_ROWS


def test_approved_catalog_provider_does_not_invent_version_metadata():
    reference = load_approved_hair_catalog_reference()

    assert reference is not None
    _, metadata = reference
    assert metadata.edition_label is None
    assert metadata.captured_at is None



def _normalize_catalog_display_text(value: str) -> str:
    """Normalize digits and display whitespace for catalog identity-only checks."""
    digit_map = str.maketrans(
        "۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩",
        "01234567890123456789",
    )
    return "".join(
        _normalize_catalog_display_text_part
        for _normalize_catalog_display_text_part in value.translate(digit_map).replace("\u200c", "").split()
    )


def test_catalog_descriptions_are_consistent_with_identity_columns():
    import csv

    path = _catalog_path()
    rows = list(csv.DictReader(path.read_text(encoding="utf-8-sig").splitlines()))

    assert len(rows) == EXPECTED_DATA_ROWS
    for line_number, row in enumerate(rows, start=2):
        description = _normalize_catalog_display_text(row["مشخصات قلم محصول"])
        for field in ("برند", "سری محصول", "شماره رنگ", "نام رنگ", "حجم محصول"):
            identity_value = _normalize_catalog_display_text(row[field])
            assert identity_value, f"empty {field} on CSV line {line_number}"
            assert identity_value in description, (
                f"{field} inconsistent with product-description on CSV line {line_number}"
            )
