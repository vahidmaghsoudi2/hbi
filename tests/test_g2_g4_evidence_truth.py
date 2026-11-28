import pytest
from app.core.auth import create_access_token
from app.models.product import Product
from app.models.customer import Customer
from app.models.case import Case
from app.models.inventory import Inventory
from app.models.user_role import UserRole, ROLE_REVIEWER_QA
from app.models.evidence import Evidence
from app.models.evidence_mutation_log import EvidenceMutationLog
from app.services.research_draft_service import ResearchDraftService
from app.services.evidence_service import EvidenceService
from app.services.product_knowledge_service import ProductKnowledgeService
from app.services.recommendation_service import RecommendationService
from app.services.skin_next_question_service import SkinNextQuestionService


def _auth(db_session, subject="evidence_operator"):
    db_session.add(
        UserRole(
            user_role_id=f"UR-{subject}",
            subject_id=subject,
            role=ROLE_REVIEWER_QA,
        )
    )
    db_session.commit()
    return {"Authorization": f"Bearer {create_access_token({'sub': subject})}"}


def _product(db_session, product_id="G2-G4-001"):
    product = Product(
        product_id=product_id,
        brand="TestBrand",
        product_name="Evidence Truth Test",
        identity_status="VERIFIED",
        qa_verdict="VALID",
        status="ACTIVE",
        product_line="SKIN",
    )
    db_session.add(product)
    db_session.commit()

    db_session.add(
        Inventory(
            inventory_id=f"INV-{product_id}",
            product_id=product_id,
            quantity_available=10,
            quantity_reserved=0,
            quantity_damaged=0,
            stock_status="active",
        )
    )
    db_session.commit()
    return product


def test_research_draft_is_source_traceable_and_stays_pending(db_session):
    _product(db_session)
    rows = ResearchDraftService(db_session).create_draft(
        "G2-G4-001",
        [{
            "claim": "Supports hydration",
            "source_type": "MANUFACTURER",
            "source_reference": "label:hydration",
            "claim_type": "MANUFACTURER_CLAIM",
            "field": "known_use_cases",
        }],
        actor_id="researcher-1",
        actor_role=ROLE_REVIEWER_QA,
    )

    assert len(rows) == 1
    evidence = rows[0]
    assert evidence.product_id == "G2-G4-001"
    assert evidence.qa_status == "PENDING"
    assert evidence.evidence_status == "UNKNOWN"
    assert evidence.source_reference == "label:hydration"

    knowledge = ProductKnowledgeService(db_session).get_or_create("G2-G4-001")
    assert knowledge.known_use_cases is None
    # A PENDING research draft must not evaluate or initialize Knowledge status.
    assert knowledge.evidence_status is None
    assert knowledge.knowledge_confidence is None


def test_research_draft_rejects_missing_source(db_session):
    _product(db_session)
    with pytest.raises(Exception):
        ResearchDraftService(db_session).create_draft(
            "G2-G4-001",
            [{
                "claim": "Supports hydration",
                "source_type": "MANUFACTURER",
                "source_reference": "",
                "claim_type": "MANUFACTURER_CLAIM",
            }],
            actor_id="researcher-1",
            actor_role=ROLE_REVIEWER_QA,
        )


def test_evidence_mutations_create_actor_bound_audit_rows(db_session):
    _product(db_session)
    service = EvidenceService(db_session)
    evidence = service.add_evidence(
        {
            "product_id": "G2-G4-001",
            "source_type": "MANUFACTURER",
            "source_reference": "ref-1",
            "claim": "Supports hydration",
            "claim_type": "MANUFACTURER_CLAIM",
            "field": "known_use_cases",
        },
        actor_id="qa-1",
        actor_role=ROLE_REVIEWER_QA,
    )
    service.verify_evidence(
        evidence.evidence_id,
        "VERIFIED",
        actor_id="qa-1",
        actor_role=ROLE_REVIEWER_QA,
        reason="Reviewed source",
    )
    logs = (
        db_session.query(EvidenceMutationLog)
        .filter(EvidenceMutationLog.target_id == evidence.evidence_id)
        .order_by(EvidenceMutationLog.timestamp.asc())
        .all()
    )

    assert [log.action for log in logs] == ["CREATE", "VERIFY"]
    assert all(log.actor_id == "qa-1" for log in logs)
    assert all(log.actor_role == ROLE_REVIEWER_QA for log in logs)
    assert logs[1].before_state is not None
    assert logs[1].after_state is not None
    assert logs[1].reason == "Reviewed source"


def test_conflict_resolution_closes_pair_and_propagates_to_knowledge_and_recommendation(db_session):
    product_id = "G2-G4-CONFLICT"
    _product(db_session, product_id)
    db_session.add(Customer(customer_id="C-G2-G4", name="Conflict Test"))
    case = Case(case_id="CASE-G2-G4", customer_id="C-G2-G4", case_type="SKIN")
    db_session.add(case)
    db_session.commit()
    SkinNextQuestionService(db_session).capture_answer(
        case, "skin.primary_need.v1", "hydration"
    )

    service = EvidenceService(db_session)
    winner = service.add_evidence(
        {
            "product_id": product_id,
            "source_type": "MANUFACTURER",
            "source_reference": "source:winner",
            "claim": "hydration",
            "claim_type": "MANUFACTURER_CLAIM",
            "field": "known_use_cases",
            "evidence_strength": "STRONG",
        },
        actor_id="qa-1",
        actor_role=ROLE_REVIEWER_QA,
    )
    loser = service.add_evidence(
        {
            "product_id": product_id,
            "source_type": "MANUFACTURER",
            "source_reference": "source:loser",
            "claim": "dry_skin_only",
            "claim_type": "MANUFACTURER_CLAIM",
            "field": "known_use_cases",
            "evidence_strength": "WEAK",
        },
        actor_id="qa-1",
        actor_role=ROLE_REVIEWER_QA,
    )

    assert winner.conflict_status == "CONFLICT"
    assert loser.conflict_status == "CONFLICT"

    service.verify_evidence(winner.evidence_id, "VERIFIED", actor_id="qa-1", actor_role=ROLE_REVIEWER_QA, reason="Winner reviewed")
    service.verify_evidence(loser.evidence_id, "VERIFIED", actor_id="qa-1", actor_role=ROLE_REVIEWER_QA, reason="Loser reviewed")

    blocked_knowledge = ProductKnowledgeService(db_session).get_or_create(product_id)
    assert blocked_knowledge.known_use_cases is None

    before = RecommendationService(db_session).generate_recommendations(
        "CASE-G2-G4",
        {"customer_id": "C-G2-G4", "concerns": "hydration"},
    )
    assert before == []

    resolved = service.resolve_conflict(
        winner.evidence_id,
        "Selected after source review",
        actor_id="qa-1",
        actor_role=ROLE_REVIEWER_QA,
    )
    assert resolved.conflict_status == "NONE"

    db_session.refresh(loser)
    assert loser.conflict_status == "NONE"
    assert loser.qa_status == "REJECTED"

    knowledge = ProductKnowledgeService(db_session).get_or_create(product_id)
    assert knowledge.known_use_cases == "hydration"
    assert knowledge.evidence_refs == winner.claim_id

    # Add verified contraindications only after the historical Knowledge
    # reference assertion; the recommendation safety gate is tested separately.
    db_session.add(Evidence(
        evidence_id="EV-G2-G4-CONTRA",
        product_id=product_id,
        claim_id="CL-G2-G4-CONTRA",
        source_type="MANUFACTURER",
        source_reference="test://g2-g4/contraindications",
        claim="Avoid contact with eyes.",
        field="contraindications",
        claim_type="FACT",
        evidence_strength="VERIFIED",
        qa_status="VERIFIED",
        conflict_status="NONE",
    ))
    db_session.commit()

    after = RecommendationService(db_session).generate_recommendations(
        "CASE-G2-G4",
        {"customer_id": "C-G2-G4", "concerns": "hydration"},
    )
    assert len(after) == 1
    assert after[0].product_id == product_id
    assert after[0].eligibility_status == "ELIGIBLE"
    assert after[0].evidence_refs


def test_evidence_api_requires_role_for_mutation_and_exposes_audit(client, db_session):
    _product(db_session)
    headers = _auth(db_session)
    payload = {
        "product_id": "G2-G4-001",
        "claim": "Supports hydration",
        "source_type": "MANUFACTURER",
        "source_reference": "ref-api",
        "claim_type": "MANUFACTURER_CLAIM",
        "field": "known_use_cases",
    }
    response = client.post("/api/v1/evidence/", json=payload, headers=headers)
    assert response.status_code == 201
    evidence_id = response.json()["evidence_id"]

    audit = client.get(f"/api/v1/evidence/{evidence_id}/audit", headers=headers)
    assert audit.status_code == 200
    assert len(audit.json()) == 1
    assert audit.json()[0]["actor_id"] == "evidence_operator"


def test_resolved_rejected_loser_does_not_reopen_conflict_on_new_evidence(db_session):
    """Team1 finding: after resolve, REJECTED loser must not re-trigger detect_conflicts."""
    product_id = "G2-G4-CONFLICT-REGRESS"
    _product(db_session, product_id=product_id)
    service = EvidenceService(db_session)

    first = service.add_evidence({
        "product_id": product_id,
        "claim": "old claim A",
        "source_type": "MANUFACTURER",
        "source_reference": "ref-a",
        "claim_type": "MANUFACTURER_CLAIM",
        "field": "known_use_cases",
    }, actor_id="op", actor_role="ROLE_REVIEWER_QA")
    second = service.add_evidence({
        "product_id": product_id,
        "claim": "old claim B",
        "source_type": "MANUFACTURER",
        "source_reference": "ref-b",
        "claim_type": "MANUFACTURER_CLAIM",
        "field": "known_use_cases",
    }, actor_id="op", actor_role="ROLE_REVIEWER_QA")

    # Force conflict status as add path may mark them
    conflicts = service.detect_conflicts(product_id)
    assert conflicts, "setup requires two competing claims"
    for ev in (first, second):
        db_session.refresh(ev)
        if (ev.conflict_status or "").upper() != "CONFLICT":
            service.repository.update(ev.evidence_id, conflict_status="CONFLICT")
            db_session.refresh(ev)

    resolved = service.resolve_conflict(
        second.evidence_id,
        "Keep B as winner",
        actor_id="op",
        actor_role="ROLE_REVIEWER_QA",
    )
    assert resolved is not None
    assert resolved.conflict_status == "NONE"
    db_session.refresh(first)
    assert first.qa_status == "REJECTED"

    # New evidence on same field with a third claim must not conflict with REJECTED loser
    third = service.add_evidence({
        "product_id": product_id,
        "claim": "new post-resolution claim C",
        "source_type": "PEER_REVIEWED",
        "source_reference": "ref-c",
        "claim_type": "FACT",
        "field": "known_use_cases",
    }, actor_id="op", actor_role="ROLE_REVIEWER_QA")

    remaining = service.detect_conflicts(product_id)
    for c in remaining:
        assert first.evidence_id not in c.get("evidence_ids", []), (
            f"REJECTED loser re-entered conflict set: {c}"
        )
    assert first.evidence_id not in {
        eid for c in remaining for eid in c.get("evidence_ids", [])
    }
