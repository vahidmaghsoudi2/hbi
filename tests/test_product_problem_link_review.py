import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from app.core.auth import create_access_token
from app.models.evidence import Evidence
from app.models.product import Product
from app.models.product_problem_link import ProductProblemLink
from app.models.product_problem_link_review_decision import ProductProblemLinkReviewDecision
from app.models.product_problem_link_po_authorization import ProductProblemLinkPOAuthorization
from app.models.user_role import UserRole, ROLE_PO, ROLE_REVIEWER_QA
from app.services.product_problem_link_service import ProductProblemLinkService
from app.services.product_problem_link_review_service import ProductProblemLinkReviewService
from app.domain import skin_problem_candidate_policy


@pytest.fixture(autouse=True)
def allow_p17_test_fixtures(monkeypatch):
    monkeypatch.setattr(
        skin_problem_candidate_policy, "PRODUCT_LINK_READY_PROBLEM_IDS",
        frozenset({"P17"}),
    )


def _grant(db, subject, role):
    db.add(UserRole(user_role_id=f"REVIEW-{subject}-{role}", subject_id=subject, role=role))
    db.commit()


def _headers(subject):
    return {"Authorization": f"Bearer {create_access_token({'sub': subject})}"}


def _link(db, suffix="1", actor_id="po-fixture"):
    product = Product(
        product_id=f"REVIEW-PRODUCT-{suffix}", brand="Test",
        product_name="Review fixture skin product",
        identity_status="PARTIAL_IDENTITY", qa_verdict="PENDING", status="DRAFT",
    )
    db.add(product)
    db.flush()
    evidence = Evidence(
        evidence_id=f"REVIEW-EVIDENCE-{suffix}", product_id=product.product_id,
        claim_id=f"REVIEW-CLAIM-{suffix}", source_type="MANUFACTURER",
        source_reference="review-test-fixture",
        claim="A limited manufacturer-reported visible dark-spot claim.",
        claim_type="MANUFACTURER_CLAIM", evidence_status="UNKNOWN",
        evidence_strength="UNVERIFIED", qa_status="PENDING",
        conflict_status="NONE", market_region="MEXICO",
    )
    db.add(evidence)
    db.commit()
    link = ProductProblemLinkService(db).create_link(
        product_id=product.product_id, evidence_id=evidence.evidence_id,
        claim_id=evidence.claim_id, problem_id="P17",
        problem_type="Problem/presentation",
        problem_definition_ref="SKIN_PROBLEM_SPACE_MAP_V0.1.md#P17",
        relationship_role="presentation", relationship_status="CANDIDATE",
        feature_basis="Exact evidence-bound feature.",
        outcome="Visible presentation only; no diagnosis or causal inference.",
        semantic_basis="Limited candidate mapping for a presentation-level problem.",
        limitations="Evidence and product identity remain pending review.",
        decision_basis="Human review only; no recommendation eligibility.",
        reason="Create controlled review fixture.",
        idempotency_key=f"review-link-key-{suffix}-001",
        problem_map_version="SKIN_PROBLEM_SPACE_MAP_V0.1",
        variant="UNKNOWN", market_region="MEXICO",
        actor_id=actor_id, actor_role="PO",
    )
    db.commit()
    return link


def test_reviewer_decision_is_append_only_and_does_not_approve_link(client, db_session):
    link = _link(db_session)
    _grant(db_session, "reviewer-one", ROLE_REVIEWER_QA)
    payload = {
        "decision": "CONFIRM_ASSESSMENT",
        "reason": "Assessment is coherent for the next controlled review step.",
        "idempotency_key": "review-decision-key-001",
    }
    response = client.post(
        f"/api/v1/product-problem-links/{link.link_id}/review",
        json=payload, headers=_headers("reviewer-one"),
    )
    assert response.status_code == 201, response.text
    body = response.json()
    assert body["link_id"] == link.link_id
    assert body["revision_no"] == link.revision_no
    assert body["actor_id"] == "reviewer-one"
    assert body["actor_role"] == ROLE_REVIEWER_QA
    assert body["decision"] == "CONFIRM_ASSESSMENT"
    assert '"review_status": "PENDING"' in body["before_state"]
    assert '"review_status": "CONFIRM_ASSESSMENT"' in body["after_state"]

    db_session.refresh(link)
    assert link.relationship_status == "CANDIDATE"
    assert db_session.query(ProductProblemLinkReviewDecision).count() == 1
    history = client.get(
        f"/api/v1/product-problem-links/{link.link_id}/review-history",
        headers=_headers("reviewer-one"),
    )
    assert history.status_code == 200
    assert len(history.json()) == 1
    assert history.json()[0]["decision_id"] == body["decision_id"]


def test_review_requires_reviewer_or_admin_role(client, db_session):
    link = _link(db_session, "2")
    _grant(db_session, "review-po", ROLE_PO)
    response = client.post(
        f"/api/v1/product-problem-links/{link.link_id}/review",
        json={
            "decision": "REJECT_ASSESSMENT",
            "reason": "PO is not the independent QA reviewer.",
            "idempotency_key": "review-decision-key-002",
        },
        headers=_headers("review-po"),
    )
    assert response.status_code == 403
    assert db_session.query(ProductProblemLinkReviewDecision).count() == 0


def test_review_rejects_stale_assessment_revision(client, db_session):
    link = _link(db_session, "3")
    # Create a successor revision through the normal append-only assessment service.
    evidence = db_session.query(Evidence).filter(Evidence.evidence_id == link.evidence_id).one()
    successor = ProductProblemLinkService(db_session).reassess_link(
        link.link_id, expected_revision_no=1,
        actor_id="po-fixture", actor_role="PO",
        product_id=link.product_id, evidence_id=link.evidence_id,
        claim_id=link.claim_id, problem_id=link.problem_id,
        problem_type=link.problem_type,
        problem_definition_ref=link.problem_definition_ref,
        relationship_role=link.relationship_role, relationship_status="DEFERRED",
        feature_basis=link.feature_basis, outcome=link.outcome,
        semantic_basis=link.semantic_basis, limitations=link.limitations,
        decision_basis=link.decision_basis, reason="Create successor revision.",
        idempotency_key="review-successor-key-003",
        problem_map_version=link.problem_map_version,
        variant=link.variant, market_region=link.market_region,
    )
    db_session.commit()
    _grant(db_session, "reviewer-stale", ROLE_REVIEWER_QA)
    response = client.post(
        f"/api/v1/product-problem-links/{link.link_id}/review",
        json={
            "decision": "CONFIRM_ASSESSMENT",
            "reason": "Attempt to review predecessor.",
            "idempotency_key": "review-stale-key-003",
        },
        headers=_headers("reviewer-stale"),
    )
    assert response.status_code == 409
    assert db_session.query(ProductProblemLinkReviewDecision).count() == 0
    assert successor.supersedes_link_id == link.link_id


def test_review_idempotency_and_one_decision_per_revision(client, db_session):
    link = _link(db_session, "4")
    _grant(db_session, "reviewer-idempotent", ROLE_REVIEWER_QA)
    headers = _headers("reviewer-idempotent")
    payload = {
        "decision": "DEFER_ASSESSMENT",
        "reason": "Awaiting additional source-bound detail.",
        "idempotency_key": "review-idempotency-key-004",
    }
    first = client.post(f"/api/v1/product-problem-links/{link.link_id}/review", json=payload, headers=headers)
    retry = client.post(f"/api/v1/product-problem-links/{link.link_id}/review", json=payload, headers=headers)
    assert first.status_code == 201 and retry.status_code == 201
    assert retry.json()["decision_id"] == first.json()["decision_id"]

    mismatch = client.post(
        f"/api/v1/product-problem-links/{link.link_id}/review",
        json={**payload, "decision": "REJECT_ASSESSMENT"},
        headers=headers,
    )
    assert mismatch.status_code == 409

    second_key = client.post(
        f"/api/v1/product-problem-links/{link.link_id}/review",
        json={**payload, "idempotency_key": "review-idempotency-key-005"},
        headers=headers,
    )
    assert second_key.status_code == 409
    assert db_session.query(ProductProblemLinkReviewDecision).count() == 1


def test_review_payload_rejects_extra_fields(client, db_session):
    link = _link(db_session, "5")
    _grant(db_session, "reviewer-extra", ROLE_REVIEWER_QA)
    response = client.post(
        f"/api/v1/product-problem-links/{link.link_id}/review",
        json={
            "decision": "CONFIRM_ASSESSMENT",
            "reason": "No client-controlled approval flags.",
            "idempotency_key": "review-extra-key-005",
            "actor_role": "PO",
            "relationship_status": "SUPPORTED",
        },
        headers=_headers("reviewer-extra"),
    )
    assert response.status_code == 422
    assert db_session.query(ProductProblemLinkReviewDecision).count() == 0



def test_non_candidate_assessment_cannot_enter_human_review_queue(client, db_session):
    link = _link(db_session, "6")
    link.relationship_status = "DEFERRED"
    db_session.commit()
    _grant(db_session, "reviewer-noncandidate", ROLE_REVIEWER_QA)
    response = client.post(
        f"/api/v1/product-problem-links/{link.link_id}/review",
        json={
            "decision": "CONFIRM_ASSESSMENT",
            "reason": "Deferred assessment must be reassessed before review.",
            "idempotency_key": "review-noncandidate-key-006",
        },
        headers=_headers("reviewer-noncandidate"),
    )
    assert response.status_code == 422
    assert db_session.query(ProductProblemLinkReviewDecision).count() == 0



def test_review_decision_storage_rejects_update_and_delete(db_session):
    link = _link(db_session, "immutable")
    decision = ProductProblemLinkReviewService(db_session).submit(
        link_id=link.link_id,
        decision="CONFIRM_ASSESSMENT",
        reason="Immutable storage boundary regression.",
        idempotency_key="review-immutable-key-007",
        actor_id="reviewer-immutable",
        actor_roles={ROLE_REVIEWER_QA},
    )
    db_session.commit()

    with pytest.raises(IntegrityError):
        db_session.execute(
            text('UPDATE "ProductProblemLinkReviewDecision" SET reason = :reason WHERE decision_id = :decision_id'),
            {"reason": "tampered", "decision_id": decision.decision_id},
        )
    db_session.rollback()

    with pytest.raises(IntegrityError):
        db_session.execute(
            text('DELETE FROM "ProductProblemLinkReviewDecision" WHERE decision_id = :decision_id'),
            {"decision_id": decision.decision_id},
        )
    db_session.rollback()

    persisted = db_session.query(ProductProblemLinkReviewDecision).filter_by(
        decision_id=decision.decision_id
    ).one()
    assert persisted.reason == "Immutable storage boundary regression."


def test_po_authorization_requires_separate_role_and_confirmed_review(client, db_session):
    link = _link(db_session, "po-gate")
    _grant(db_session, "po-owner", ROLE_PO)
    payload = {
        "decision": "AUTHORIZE_PILOT_SIGNAL",
        "reason": "Owner authorization after independent QA review.",
        "idempotency_key": "po-auth-before-review-001",
    }
    response = client.post(
        f"/api/v1/product-problem-links/{link.link_id}/po-authorization",
        json=payload, headers=_headers("po-owner"),
    )
    assert response.status_code == 422
    assert db_session.query(ProductProblemLinkPOAuthorization).count() == 0


def test_po_authorization_is_separate_immutable_and_never_sets_supported(client, db_session):
    link = _link(db_session, "po-approved")
    product = db_session.query(Product).filter(Product.product_id == link.product_id).one()
    evidence = db_session.query(Evidence).filter(Evidence.evidence_id == link.evidence_id).one()
    product.identity_status = "VERIFIED"
    product.qa_verdict = "VALID"
    product.status = "ACTIVE"
    product.product_line = "OTHER"
    evidence.qa_status = "VERIFIED"
    link.variant = "NON_COLOR"
    db_session.commit()

    _grant(db_session, "qa-for-po", ROLE_REVIEWER_QA)
    review = client.post(
        f"/api/v1/product-problem-links/{link.link_id}/review",
        json={
            "decision": "CONFIRM_ASSESSMENT",
            "reason": "Independent assessment review completed.",
            "idempotency_key": "qa-confirm-for-po-001",
        },
        headers=_headers("qa-for-po"),
    )
    assert review.status_code == 201, review.text

    _grant(db_session, "po-authorizer", ROLE_PO)
    payload = {
        "decision": "AUTHORIZE_PILOT_SIGNAL",
        "reason": "PO authorizes controlled pilot signal evaluation only.",
        "idempotency_key": "po-authorize-pilot-001",
    }
    response = client.post(
        f"/api/v1/product-problem-links/{link.link_id}/po-authorization",
        json=payload, headers=_headers("po-authorizer"),
    )
    assert response.status_code == 201, response.text
    body = response.json()
    assert body["actor_id"] == "po-authorizer"
    assert body["actor_role"] == ROLE_PO
    assert body["decision"] == "AUTHORIZE_PILOT_SIGNAL"

    db_session.refresh(link)
    assert link.relationship_status == "CANDIDATE"
    assert db_session.query(ProductProblemLinkPOAuthorization).count() == 1

    queue = client.get(
        "/api/v1/product-problem-links/candidates?problem_id=P17",
        headers=_headers("po-authorizer"),
    )
    assert queue.status_code == 200, queue.text
    candidate = next(item for item in queue.json()["candidates"] if item["link_id"] == link.link_id)
    assert candidate["review_status"] == "REVIEW_CONFIRMED"
    assert candidate["po_authorization_status"] == "PILOT_SIGNAL_AUTHORIZED"
    assert queue.json()["recommendation_eligible"] is False

    history = client.get(
        f"/api/v1/product-problem-links/{link.link_id}/po-authorization-history",
        headers=_headers("po-authorizer"),
    )
    assert history.status_code == 200
    assert len(history.json()) == 1

    revoked = client.post(
        f"/api/v1/product-problem-links/{link.link_id}/po-authorization",
        json={
            "decision": "REVOKE_PILOT_SIGNAL",
            "reason": "Pilot signal permission is withdrawn pending renewed review.",
            "idempotency_key": "po-revoke-pilot-001",
        },
        headers=_headers("po-authorizer"),
    )
    assert revoked.status_code == 201, revoked.text
    queue_after_revoke = client.get(
        "/api/v1/product-problem-links/candidates?problem_id=P17",
        headers=_headers("po-authorizer"),
    )
    revoked_candidate = next(
        item for item in queue_after_revoke.json()["candidates"]
        if item["link_id"] == link.link_id
    )
    assert revoked_candidate["po_authorization_status"] == "PILOT_SIGNAL_REVOKED"
    assert queue_after_revoke.json()["recommendation_eligible"] is False
    history_after_revoke = client.get(
        f"/api/v1/product-problem-links/{link.link_id}/po-authorization-history",
        headers=_headers("po-authorizer"),
    )
    assert len(history_after_revoke.json()) == 2


def test_po_authorization_rejects_reviewer_only_actor(client, db_session):
    link = _link(db_session, "po-role")
    _grant(db_session, "qa-not-po", ROLE_REVIEWER_QA)
    response = client.post(
        f"/api/v1/product-problem-links/{link.link_id}/po-authorization",
        json={
            "decision": "DENY_PILOT_SIGNAL",
            "reason": "Reviewer cannot impersonate PO authorization.",
            "idempotency_key": "po-role-denial-001",
        },
        headers=_headers("qa-not-po"),
    )
    assert response.status_code == 403
    assert db_session.query(ProductProblemLinkPOAuthorization).count() == 0


def test_po_authorization_ledger_rejects_update_and_delete(db_session):
    from app.services.product_problem_link_po_authorization_service import ProductProblemLinkPOAuthorizationService

    link = _link(db_session, "po-immutable")
    row = ProductProblemLinkPOAuthorizationService(db_session).submit(
        link_id=link.link_id,
        decision="DENY_PILOT_SIGNAL",
        reason="Immutable PO ledger test.",
        idempotency_key="po-immutable-key-001",
        actor_id="po-immutable-actor",
        actor_roles={ROLE_PO},
    )
    db_session.commit()
    with pytest.raises(IntegrityError):
        db_session.execute(
            text('UPDATE "ProductProblemLinkPOAuthorization" SET reason = :reason WHERE authorization_id = :id'),
            {"reason": "tampered", "id": row.authorization_id},
        )
    db_session.rollback()
    with pytest.raises(IntegrityError):
        db_session.execute(
            text('DELETE FROM "ProductProblemLinkPOAuthorization" WHERE authorization_id = :id'),
            {"id": row.authorization_id},
        )
    db_session.rollback()


def test_po_authorization_requires_actor_independent_from_reviewer(client, db_session):
    link = _link(db_session, "po-sod")
    product = db_session.query(Product).filter(Product.product_id == link.product_id).one()
    evidence = db_session.query(Evidence).filter(Evidence.evidence_id == link.evidence_id).one()
    product.identity_status = "VERIFIED"
    product.qa_verdict = "VALID"
    product.status = "ACTIVE"
    product.product_line = "OTHER"
    evidence.qa_status = "VERIFIED"
    link.variant = "NON_COLOR"
    db_session.commit()

    _grant(db_session, "same-reviewer-po", ROLE_REVIEWER_QA)
    _grant(db_session, "same-reviewer-po", ROLE_PO)
    reviewed = client.post(
        f"/api/v1/product-problem-links/{link.link_id}/review",
        json={
            "decision": "CONFIRM_ASSESSMENT",
            "reason": "Reviewer confirms the current assessment.",
            "idempotency_key": "po-sod-review-001",
        },
        headers=_headers("same-reviewer-po"),
    )
    assert reviewed.status_code == 201, reviewed.text

    self_authorized = client.post(
        f"/api/v1/product-problem-links/{link.link_id}/po-authorization",
        json={
            "decision": "AUTHORIZE_PILOT_SIGNAL",
            "reason": "Attempt by reviewer to authorize their own reviewed assessment.",
            "idempotency_key": "po-sod-self-authorization-001",
        },
        headers=_headers("same-reviewer-po"),
    )
    assert self_authorized.status_code == 422
    assert db_session.query(ProductProblemLinkPOAuthorization).count() == 0

    _grant(db_session, "independent-po-sod", ROLE_PO)
    authorized = client.post(
        f"/api/v1/product-problem-links/{link.link_id}/po-authorization",
        json={
            "decision": "AUTHORIZE_PILOT_SIGNAL",
            "reason": "Independent PO authorizes only a bounded pilot signal review.",
            "idempotency_key": "po-sod-independent-authorization-001",
        },
        headers=_headers("independent-po-sod"),
    )
    assert authorized.status_code == 201, authorized.text


def test_po_pilot_authorization_is_blocked_until_source_problem_is_accepted(
    client, db_session, monkeypatch
):
    monkeypatch.setattr(
        skin_problem_candidate_policy, "PRODUCT_LINK_READY_PROBLEM_IDS", frozenset()
    )
    link = _link(db_session, "source-hold")
    product = db_session.query(Product).filter(Product.product_id == link.product_id).one()
    evidence = db_session.query(Evidence).filter(Evidence.evidence_id == link.evidence_id).one()
    product.identity_status = "VERIFIED"
    product.qa_verdict = "VALID"
    product.status = "ACTIVE"
    product.product_line = "OTHER"
    evidence.qa_status = "VERIFIED"
    link.variant = "NON_COLOR"
    db_session.commit()

    _grant(db_session, "source-hold-reviewer", ROLE_REVIEWER_QA)
    reviewed = client.post(
        f"/api/v1/product-problem-links/{link.link_id}/review",
        json={
            "decision": "CONFIRM_ASSESSMENT",
            "reason": "Assessment is reviewed but source Problem acceptance remains separate.",
            "idempotency_key": "source-hold-review-001",
        },
        headers=_headers("source-hold-reviewer"),
    )
    assert reviewed.status_code == 201, reviewed.text

    _grant(db_session, "source-hold-po", ROLE_PO)
    authorization = client.post(
        f"/api/v1/product-problem-links/{link.link_id}/po-authorization",
        json={
            "decision": "AUTHORIZE_PILOT_SIGNAL",
            "reason": "Attempt to authorize before source Problem Bank acceptance.",
            "idempotency_key": "source-hold-po-authorization-001",
        },
        headers=_headers("source-hold-po"),
    )
    assert authorization.status_code == 422
    assert "PROBLEM_SOURCE_NOT_ACCEPTED" in authorization.text
    assert db_session.query(ProductProblemLinkPOAuthorization).count() == 0


def test_assessment_creator_cannot_review_own_product_problem_link(client, db_session):
    link = _link(db_session, "self-review", actor_id="same-person")
    _grant(db_session, "same-person", ROLE_REVIEWER_QA)
    response = client.post(
        f"/api/v1/product-problem-links/{link.link_id}/review",
        json={
            "decision": "CONFIRM_ASSESSMENT",
            "reason": "Attempt by the assessment creator to self-review.",
            "idempotency_key": "review-self-owner-001",
        },
        headers=_headers("same-person"),
    )
    assert response.status_code == 422
    assert "creator cannot review their own assessment" in response.text
    assert db_session.query(ProductProblemLinkReviewDecision).count() == 0



def test_assessment_creator_event_storage_rejects_update_and_delete(db_session):
    from app.models.product_problem_link_assessment_event import ProductProblemLinkAssessmentEvent
    from app.database import _ensure_product_problem_link_assessment_event_immutable_triggers

    link = _link(db_session, "event-immutable")
    event = db_session.query(ProductProblemLinkAssessmentEvent).filter_by(
        link_id=link.link_id
    ).one()
    # Simulate an existing SQLite database whose table predates the trigger migration.
    db_session.execute(text('DROP TRIGGER IF EXISTS "trg_ppl_assessment_event_no_update"'))
    db_session.execute(text('DROP TRIGGER IF EXISTS "trg_ppl_assessment_event_no_delete"'))
    db_session.commit()
    _ensure_product_problem_link_assessment_event_immutable_triggers(db_session.connection())
    with pytest.raises(IntegrityError):
        db_session.execute(
            text(
                'UPDATE "ProductProblemLinkAssessmentEvent" '
                'SET actor_id = :actor WHERE event_id = :event_id'
            ),
            {"actor": "tampered-actor", "event_id": event.event_id},
        )
    db_session.rollback()
    with pytest.raises(IntegrityError):
        db_session.execute(
            text(
                'DELETE FROM "ProductProblemLinkAssessmentEvent" '
                'WHERE event_id = :event_id'
            ),
            {"event_id": event.event_id},
        )
    db_session.rollback()
    persisted = db_session.query(ProductProblemLinkAssessmentEvent).filter_by(
        event_id=event.event_id
    ).one()
    assert persisted.actor_id == "po-fixture"


def test_assessment_creator_cannot_po_authorize_own_product_problem_link(
    client, db_session
):
    link = _link(db_session, "creator-po", actor_id="creator-po")
    product = db_session.query(Product).filter(Product.product_id == link.product_id).one()
    evidence = db_session.query(Evidence).filter(Evidence.evidence_id == link.evidence_id).one()
    product.identity_status = "VERIFIED"
    product.qa_verdict = "VALID"
    product.status = "ACTIVE"
    product.product_line = "OTHER"
    evidence.qa_status = "VERIFIED"
    link.variant = "NON_COLOR"
    db_session.commit()

    _grant(db_session, "independent-reviewer-creator-po", ROLE_REVIEWER_QA)
    reviewed = client.post(
        f"/api/v1/product-problem-links/{link.link_id}/review",
        json={
            "decision": "CONFIRM_ASSESSMENT",
            "reason": "Independent reviewer confirms the assessment.",
            "idempotency_key": "creator-po-independent-review-001",
        },
        headers=_headers("independent-reviewer-creator-po"),
    )
    assert reviewed.status_code == 201, reviewed.text

    _grant(db_session, "creator-po", ROLE_PO)
    self_authorized = client.post(
        f"/api/v1/product-problem-links/{link.link_id}/po-authorization",
        json={
            "decision": "AUTHORIZE_PILOT_SIGNAL",
            "reason": "Attempt by assessment creator to authorize their own assessment.",
            "idempotency_key": "creator-po-self-authorization-001",
        },
        headers=_headers("creator-po"),
    )
    assert self_authorized.status_code == 422
    assert "creator cannot authorize their own assessment" in self_authorized.text
    assert db_session.query(ProductProblemLinkPOAuthorization).count() == 0
