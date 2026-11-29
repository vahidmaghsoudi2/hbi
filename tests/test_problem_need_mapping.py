import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from app.core.auth import create_access_token
from app.models.problem_need_mapping import ProblemNeedMapping
from app.models.problem_need_mapping_decision import ProblemNeedMappingDecision
from app.models.user_role import UserRole, ROLE_EDITOR, ROLE_PO, ROLE_REVIEWER_QA

from app.services.problem_need_mapping_service import ProblemNeedMappingService


@pytest.fixture(autouse=True)
def allow_explicit_mapping_fixtures(monkeypatch):
    # Tests opt into ready states; production defaults remain closed.
    monkeypatch.setattr(
        ProblemNeedMappingService, "EVIDENCE_PACKET_READY_REFERENCES",
        {
            "P01": "Map V0.1 §S02 P03; supporting source review remains required.",
            "P02": "Map V0.1 §S02 P03; supporting source review remains required.",
            "P03": "Map V0.1 §S02 P03; supporting source review remains required.",
        },
    )
    monkeypatch.setattr(
        ProblemNeedMappingService, "PO_ACCEPTANCE_READY_PROBLEM_IDS",
        frozenset({"P03"}),
    )


def _grant(db, subject, role):
    db.add(UserRole(user_role_id=f"PNM-{subject}-{role}", subject_id=subject, role=role))
    db.commit()


def _headers(subject):
    return {"Authorization": f"Bearer {create_access_token({'sub': subject})}"}


def _payload(key="problem-need-map-001"):
    return {
        "problem_id": "P03",
        "problem_definition_ref": "SKIN_PROBLEM_SPACE_MAP_V0.1.md#P03",
        "canonical_need_id": "oil_control",
        "source_problem_map_version": "SKIN_PROBLEM_SPACE_MAP_V0.1",
        "owner": "Skin Consultation Product Owner",
        "rationale": "Proposed mapping for human review only; no Need or recommendation authorization is implied.",
        "evidence_reference": "Map V0.1 §S02 P03; supporting source review remains required.",
        "idempotency_key": key,
    }


def test_mapping_requires_reviewer_confirmation_then_separate_po_acceptance(client, db_session):
    _grant(db_session, "mapping-editor", ROLE_EDITOR)
    created = client.post(
        "/api/v1/product-problem-links/problem-need-mappings/",
        json=_payload(), headers=_headers("mapping-editor"),
    )
    assert created.status_code == 201, created.text
    body = created.json()
    assert body["mapping_version"] == 1
    assert body["mapping_status"] == "PENDING_REVIEW"

    _grant(db_session, "mapping-po", ROLE_PO)
    premature = client.post(
        f"/api/v1/product-problem-links/problem-need-mappings/{body['mapping_id']}/decisions",
        json={
            "decision": "ACCEPT_MAPPING",
            "reason": "Attempted acceptance before independent review.",
            "idempotency_key": "mapping-po-premature-001",
        },
        headers=_headers("mapping-po"),
    )
    assert premature.status_code == 422

    _grant(db_session, "mapping-reviewer", ROLE_REVIEWER_QA)
    reviewed = client.post(
        f"/api/v1/product-problem-links/problem-need-mappings/{body['mapping_id']}/decisions",
        json={
            "decision": "CONFIRM_MAPPING",
            "reason": "The proposed relation is coherent for the controlled mapping review.",
            "idempotency_key": "mapping-review-confirm-001",
        },
        headers=_headers("mapping-reviewer"),
    )
    assert reviewed.status_code == 201, reviewed.text

    accepted = client.post(
        f"/api/v1/product-problem-links/problem-need-mappings/{body['mapping_id']}/decisions",
        json={
            "decision": "ACCEPT_MAPPING",
            "reason": "PO accepts this exact mapping version for the governed mapping registry only.",
            "idempotency_key": "mapping-po-accept-001",
        },
        headers=_headers("mapping-po"),
    )
    assert accepted.status_code == 201, accepted.text
    projection = client.get(
        f"/api/v1/product-problem-links/problem-need-mappings/{body['mapping_id']}",
        headers=_headers("mapping-po"),
    )
    assert projection.status_code == 200
    assert projection.json()["mapping_status"] == "PO_ACCEPTED"
    assert projection.json()["canonical_need_id"] == "oil_control"

    # Acceptance is not a recommendation gate or a mutation of the Need vocabulary.
    assert "SUPPORTED" not in projection.json()
    assert db_session.query(ProblemNeedMapping).count() == 1
    assert db_session.query(ProblemNeedMappingDecision).count() == 2


def test_mapping_rejects_non_po_acceptance_and_structural_exclusions(client, db_session):
    _grant(db_session, "mapping-editor-2", ROLE_EDITOR)
    for problem_id in ("P04", "P22", "P51", "P06", "P49", "P61"):
        response = client.post(
            "/api/v1/product-problem-links/problem-need-mappings/",
            json={**_payload(f"mapping-block-{problem_id}-001"), "problem_id": problem_id},
            headers=_headers("mapping-editor-2"),
        )
        assert response.status_code == 422, (problem_id, response.text)

    created = client.post(
        "/api/v1/product-problem-links/problem-need-mappings/",
        json=_payload("mapping-role-check-001"),
        headers=_headers("mapping-editor-2"),
    )
    assert created.status_code == 201
    _grant(db_session, "mapping-not-po", ROLE_REVIEWER_QA)
    denied = client.post(
        f"/api/v1/product-problem-links/problem-need-mappings/{created.json()['mapping_id']}/decisions",
        json={
            "decision": "ACCEPT_MAPPING",
            "reason": "Reviewer cannot act as PO.",
            "idempotency_key": "mapping-not-po-accept-001",
        },
        headers=_headers("mapping-not-po"),
    )
    assert denied.status_code == 422


def test_mapping_requires_exact_problem_definition_reference(client, db_session):
    _grant(db_session, "mapping-editor-source-ref", ROLE_EDITOR)
    for source_ref in (
        "SKIN_PROBLEM_SPACE_MAP_V0.1.md#P08",
        "some-other-source.md#P03",
        "SKIN_PROBLEM_SPACE_MAP_V0.1.md",
    ):
        response = client.post(
            "/api/v1/product-problem-links/problem-need-mappings/",
            json={
                **_payload(f"mapping-source-ref-{len(source_ref)}-001"),
                "problem_definition_ref": source_ref,
            },
            headers=_headers("mapping-editor-source-ref"),
        )
        assert response.status_code == 422, (source_ref, response.text)


def test_mapping_revisions_are_versioned_and_old_revision_cannot_be_decided(client, db_session):
    _grant(db_session, "mapping-editor-3", ROLE_EDITOR)
    first = client.post(
        "/api/v1/product-problem-links/problem-need-mappings/",
        json=_payload("mapping-version-001"), headers=_headers("mapping-editor-3"),
    )
    assert first.status_code == 201, first.text
    second = client.post(
        "/api/v1/product-problem-links/problem-need-mappings/",
        json={**_payload("mapping-version-002"), "rationale": "Revised rationale with additional source-bound distinctions for a new mapping revision."},
        headers=_headers("mapping-editor-3"),
    )
    assert second.status_code == 201, second.text
    assert second.json()["mapping_version"] == 2

    _grant(db_session, "mapping-reviewer-3", ROLE_REVIEWER_QA)
    stale = client.post(
        f"/api/v1/product-problem-links/problem-need-mappings/{first.json()['mapping_id']}/decisions",
        json={
            "decision": "CONFIRM_MAPPING",
            "reason": "Attempt to confirm an obsolete mapping version.",
            "idempotency_key": "mapping-stale-review-001",
        },
        headers=_headers("mapping-reviewer-3"),
    )
    assert stale.status_code == 409


def test_terminal_po_disposition_cannot_be_overridden_on_same_mapping_version(client, db_session):
    _grant(db_session, "mapping-editor-terminal", ROLE_EDITOR)
    _grant(db_session, "mapping-reviewer-terminal", ROLE_REVIEWER_QA)
    _grant(db_session, "mapping-po-terminal", ROLE_PO)
    created = client.post(
        "/api/v1/product-problem-links/problem-need-mappings/",
        json=_payload("mapping-terminal-po-001"),
        headers=_headers("mapping-editor-terminal"),
    )
    assert created.status_code == 201, created.text
    mapping_id = created.json()["mapping_id"]

    reviewed = client.post(
        f"/api/v1/product-problem-links/problem-need-mappings/{mapping_id}/decisions",
        json={
            "decision": "CONFIRM_MAPPING",
            "reason": "Reviewer confirms this version for the PO disposition step.",
            "idempotency_key": "mapping-terminal-review-001",
        },
        headers=_headers("mapping-reviewer-terminal"),
    )
    assert reviewed.status_code == 201, reviewed.text

    rejected = client.post(
        f"/api/v1/product-problem-links/problem-need-mappings/{mapping_id}/decisions",
        json={
            "decision": "PO_REJECT_MAPPING",
            "reason": "PO rejects this exact mapping version.",
            "idempotency_key": "mapping-terminal-po-reject-001",
        },
        headers=_headers("mapping-po-terminal"),
    )
    assert rejected.status_code == 201, rejected.text

    attempted_override = client.post(
        f"/api/v1/product-problem-links/problem-need-mappings/{mapping_id}/decisions",
        json={
            "decision": "CONFIRM_MAPPING",
            "reason": "Attempt to override the terminal PO rejection without a new version.",
            "idempotency_key": "mapping-terminal-review-override-001",
        },
        headers=_headers("mapping-reviewer-terminal"),
    )
    assert attempted_override.status_code == 422, attempted_override.text


def test_mapping_and_decision_ledgers_are_append_only(db_session):
    from app.services.problem_need_mapping_service import ProblemNeedMappingService
    from app.models.user_role import ROLE_EDITOR

    service = ProblemNeedMappingService(db_session)
    mapping = service.create(**{
        **_payload("mapping-immutable-001"),
        "actor_id": "mapping-owner",
        "actor_roles": {ROLE_EDITOR},
    })
    mapping_id = mapping["mapping_id"]
    db_session.commit()

    with pytest.raises(IntegrityError):
        db_session.execute(
            text('UPDATE "ProblemNeedMapping" SET rationale = :r WHERE mapping_id = :id'),
            {"r": "tampered", "id": mapping_id},
        )
    db_session.rollback()
    with pytest.raises(IntegrityError):
        db_session.execute(
            text('DELETE FROM "ProblemNeedMapping" WHERE mapping_id = :id'),
            {"id": mapping_id},
        )
    db_session.rollback()

    row = db_session.query(ProblemNeedMapping).filter_by(mapping_id=mapping_id).one()
    db_session.add(ProblemNeedMappingDecision(
        decision_id="PNMD-test", mapping_id=mapping_id, mapping_key=row.mapping_key,
        mapping_version=1, actor_id="reviewer", actor_role=ROLE_REVIEWER_QA,
        decision="CONFIRM_MAPPING", reason="Immutable decision test reason.",
        idempotency_key="mapping-decision-immutable-001",
        request_fingerprint="fingerprint", correlation_id="mapping-decision-immutable-001",
    ))
    db_session.commit()
    with pytest.raises(IntegrityError):
        db_session.execute(
            text('UPDATE "ProblemNeedMappingDecision" SET reason = :r WHERE decision_id = :id'),
            {"r": "tampered", "id": "PNMD-test"},
        )
    db_session.rollback()
    with pytest.raises(IntegrityError):
        db_session.execute(
            text('DELETE FROM "ProblemNeedMappingDecision" WHERE decision_id = :id'),
            {"id": "PNMD-test"},
        )
    db_session.rollback()


def test_p01_p02_mapping_cannot_be_po_accepted_while_source_status_is_deferred(client, db_session):
    _grant(db_session, "mapping-editor-p01", ROLE_EDITOR)
    _grant(db_session, "mapping-reviewer-p01", ROLE_REVIEWER_QA)
    _grant(db_session, "mapping-po-p01", ROLE_PO)
    for problem_id, need_id in (("P01", "dry_skin"), ("P02", "dry_skin")):
        created = client.post(
            "/api/v1/product-problem-links/problem-need-mappings/",
            json={
                **_payload(f"mapping-{problem_id}-deferred-001"),
                "problem_id": problem_id,
                "canonical_need_id": need_id,
                "problem_definition_ref": f"SKIN_PROBLEM_SPACE_MAP_V0.1.md#{problem_id}",
            },
            headers=_headers("mapping-editor-p01"),
        )
        assert created.status_code == 201, created.text
        mapping_id = created.json()["mapping_id"]
        reviewed = client.post(
            f"/api/v1/product-problem-links/problem-need-mappings/{mapping_id}/decisions",
            json={
                "decision": "CONFIRM_MAPPING",
                "reason": "Reviewer confirms only the wording and evidence package, not Need eligibility.",
                "idempotency_key": f"mapping-{problem_id}-review-001",
            },
            headers=_headers("mapping-reviewer-p01"),
        )
        assert reviewed.status_code == 201
        accepted = client.post(
            f"/api/v1/product-problem-links/problem-need-mappings/{mapping_id}/decisions",
            json={
                "decision": "ACCEPT_MAPPING",
                "reason": "Attempt to accept a deferred source Problem mapping.",
                "idempotency_key": f"mapping-{problem_id}-po-accept-001",
            },
            headers=_headers("mapping-po-p01"),
        )
        assert accepted.status_code == 422


def test_mapping_proposer_cannot_review_and_reviewer_cannot_po_accept(client, db_session):
    _grant(db_session, "mapping-sod-proposer", ROLE_EDITOR)
    _grant(db_session, "mapping-sod-proposer", ROLE_REVIEWER_QA)
    _grant(db_session, "mapping-sod-reviewer", ROLE_REVIEWER_QA)
    _grant(db_session, "mapping-sod-reviewer", ROLE_PO)
    _grant(db_session, "mapping-sod-po", ROLE_PO)

    created = client.post(
        "/api/v1/product-problem-links/problem-need-mappings/",
        json=_payload("mapping-sod-001"),
        headers=_headers("mapping-sod-proposer"),
    )
    assert created.status_code == 201, created.text
    mapping_id = created.json()["mapping_id"]

    self_review = client.post(
        f"/api/v1/product-problem-links/problem-need-mappings/{mapping_id}/decisions",
        json={
            "decision": "CONFIRM_MAPPING",
            "reason": "Attempt by the mapping proposer to review their own proposal.",
            "idempotency_key": "mapping-sod-self-review-001",
        },
        headers=_headers("mapping-sod-proposer"),
    )
    assert self_review.status_code == 422

    reviewed = client.post(
        f"/api/v1/product-problem-links/problem-need-mappings/{mapping_id}/decisions",
        json={
            "decision": "CONFIRM_MAPPING",
            "reason": "Independent reviewer confirms the exact mapping version.",
            "idempotency_key": "mapping-sod-review-001",
        },
        headers=_headers("mapping-sod-reviewer"),
    )
    assert reviewed.status_code == 201, reviewed.text

    same_actor_po = client.post(
        f"/api/v1/product-problem-links/problem-need-mappings/{mapping_id}/decisions",
        json={
            "decision": "ACCEPT_MAPPING",
            "reason": "Attempt by the reviewer to approve their own review outcome.",
            "idempotency_key": "mapping-sod-reviewer-po-001",
        },
        headers=_headers("mapping-sod-reviewer"),
    )
    assert same_actor_po.status_code == 422

    independent_po = client.post(
        f"/api/v1/product-problem-links/problem-need-mappings/{mapping_id}/decisions",
        json={
            "decision": "ACCEPT_MAPPING",
            "reason": "Separate Product Owner accepts the reviewed mapping version only.",
            "idempotency_key": "mapping-sod-independent-po-001",
        },
        headers=_headers("mapping-sod-po"),
    )
    assert independent_po.status_code == 201, independent_po.text


def test_mapping_proposal_is_blocked_without_independently_reviewed_evidence_packet(
    client, db_session, monkeypatch
):
    monkeypatch.setattr(
        ProblemNeedMappingService, "EVIDENCE_PACKET_READY_REFERENCES", {}
    )
    _grant(db_session, "mapping-no-packet", ROLE_EDITOR)
    response = client.post(
        "/api/v1/product-problem-links/problem-need-mappings/",
        json=_payload("mapping-no-packet-001"),
        headers=_headers("mapping-no-packet"),
    )
    assert response.status_code == 422
    assert "no completed, independently reviewed evidence packet" in response.text
    assert db_session.query(ProblemNeedMapping).count() == 0


def test_po_mapping_acceptance_is_blocked_until_source_problem_is_accepted(
    client, db_session, monkeypatch
):
    monkeypatch.setattr(
        ProblemNeedMappingService, "PO_ACCEPTANCE_READY_PROBLEM_IDS", frozenset()
    )
    _grant(db_session, "mapping-source-hold-editor", ROLE_EDITOR)
    _grant(db_session, "mapping-source-hold-reviewer", ROLE_REVIEWER_QA)
    _grant(db_session, "mapping-source-hold-po", ROLE_PO)
    created = client.post(
        "/api/v1/product-problem-links/problem-need-mappings/",
        json=_payload("mapping-source-hold-001"),
        headers=_headers("mapping-source-hold-editor"),
    )
    assert created.status_code == 201, created.text
    mapping_id = created.json()["mapping_id"]
    reviewed = client.post(
        f"/api/v1/product-problem-links/problem-need-mappings/{mapping_id}/decisions",
        json={
            "decision": "CONFIRM_MAPPING",
            "reason": "Reviewer confirms the proposal fixture for source-hold testing.",
            "idempotency_key": "mapping-source-hold-review-001",
        },
        headers=_headers("mapping-source-hold-reviewer"),
    )
    assert reviewed.status_code == 201, reviewed.text
    accepted = client.post(
        f"/api/v1/product-problem-links/problem-need-mappings/{mapping_id}/decisions",
        json={
            "decision": "ACCEPT_MAPPING",
            "reason": "Attempt to accept a mapping whose source Problem remains unaccepted.",
            "idempotency_key": "mapping-source-hold-po-001",
        },
        headers=_headers("mapping-source-hold-po"),
    )
    assert accepted.status_code == 422
    assert "no recorded source-level PO acceptance" in accepted.text


def test_mapping_requires_exact_registered_evidence_packet_reference(client, db_session):
    _grant(db_session, "mapping-evidence-reference", ROLE_EDITOR)
    payload = _payload("mapping-evidence-reference-001")
    payload["evidence_reference"] = "invented-or-unreviewed-source-reference"
    response = client.post(
        "/api/v1/product-problem-links/problem-need-mappings/",
        json=payload,
        headers=_headers("mapping-evidence-reference"),
    )
    assert response.status_code == 422
    assert "must exactly match the independently reviewed packet" in response.text
    assert db_session.query(ProblemNeedMapping).count() == 0
