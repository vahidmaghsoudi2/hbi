import json

import pytest

from app.core.exceptions import ValidationError
from app.models.case import Case
from app.models.customer import Customer
from app.models.evidence import Evidence
from app.models.inventory import Inventory
from app.models.product import Product
from app.models.recommendation import Recommendation
from app.services.case_service import CaseService
from app.services.explainable_suitability_service import ExplainableSuitabilityService
from app.services.product_problem_link_service import ProductProblemLinkService
from app.domain import skin_problem_candidate_policy


@pytest.fixture(autouse=True)
def allow_p17_test_fixtures(monkeypatch):
    monkeypatch.setattr(
        skin_problem_candidate_policy, "PRODUCT_LINK_READY_PROBLEM_IDS",
        frozenset({"P17"}),
    )


def _seed_candidate(db, *, suffix="1", product_state="DRAFT", qa="PENDING",
                    identity="PARTIAL_IDENTITY", evidence_qa="PENDING",
                    variant="UNKNOWN"):
    product = Product(
        product_id=f"XS-PRODUCT-{suffix}",
        brand="Test Brand",
        product_name=f"Test Product {suffix}",
        identity_status=identity,
        qa_verdict=qa,
        status=product_state,
        market_region="MEXICO",
    )
    db.add(product)
    db.flush()
    evidence = Evidence(
        evidence_id=f"XS-EVIDENCE-{suffix}",
        product_id=product.product_id,
        claim_id=f"XS-CLAIM-{suffix}",
        source_type="MANUFACTURER",
        source_reference=f"test-source-{suffix}",
        claim="Manufacturer-reported visible dark-spot appearance claim.",
        field="claim",
        market_region="MEXICO",
        claim_type="MANUFACTURER_CLAIM",
        evidence_status="UNKNOWN",
        evidence_strength="UNVERIFIED",
        qa_status=evidence_qa,
        conflict_status="NONE",
    )
    db.add(evidence)
    db.flush()
    link = ProductProblemLinkService(db).create_link(
        product_id=product.product_id,
        evidence_id=evidence.evidence_id,
        claim_id=evidence.claim_id,
        problem_id="P17",
        problem_type="Problem/presentation",
        problem_definition_ref="SKIN_PROBLEM_SPACE_MAP_V0.1.md#P17",
        relationship_role="presentation",
        relationship_status="CANDIDATE",
        feature_basis="Exact selected manufacturer claim about visible dark spots.",
        outcome="Visible appearance endpoint only; no cause or diagnosis.",
        semantic_basis="Limited presentation-level candidate for P17 only.",
        limitations="Manufacturer claim; no clinical efficacy inference.",
        decision_basis="Human review only; no suitability or recommendation decision.",
        reason="Stage 13-14 explainability test.",
        idempotency_key=f"xs-retrieval-{suffix}-0001",
        problem_map_version="SKIN_PROBLEM_SPACE_MAP_V0.1",
        variant=variant,
        market_region="MEXICO",
        actor_id="test-reviewer",
        actor_role="REVIEWER_QA",
    )
    return product, evidence, link


def test_explainable_suitability_exposes_blockers_without_approving_candidate(db_session):
    product, evidence, link = _seed_candidate(db_session)
    result = ExplainableSuitabilityService(db_session).evaluate(
        "P17", market_region="MEXICO", variant="UNKNOWN"
    )

    assert result["evaluation_mode"] == "EXPLAINABLE_HUMAN_REVIEW_ONLY"
    assert result["computed_only"] is True
    assert result["market_scope_mode"] == "MARKET_NEUTRAL"
    assert result["market_filter_applied"] is False
    assert result["requested_market_region"] == "MEXICO"
    assert result["recommendation_eligible"] is False
    assert result["candidate_count"] == 1
    candidate = result["candidates"][0]
    assert candidate["link_id"] == link.link_id
    assert candidate["product_id"] == product.product_id
    assert candidate["evidence_id"] == evidence.evidence_id
    assert candidate["suitability_status"] == "BLOCKED"
    assert "PRODUCT_IDENTITY_NOT_VERIFIED" in candidate["product_gate_blockers"]
    assert candidate["recommendation_eligible"] is False


def test_candidate_with_clear_gates_still_requires_human_review(db_session):
    _seed_candidate(
        db_session,
        suffix="reviewable",
        product_state="ACTIVE",
        qa="VALID",
        identity="VERIFIED",
        evidence_qa="VERIFIED",
        variant="NON_COLOR",
    )
    result = ExplainableSuitabilityService(db_session).evaluate(
        "P17", market_region="MEXICO", variant="NON_COLOR"
    )

    candidate = result["candidates"][0]
    assert candidate["suitability_status"] == "HUMAN_REVIEW_REQUIRED"
    assert candidate["product_gate_blockers"] == []
    assert candidate["problem_gate_blockers"] == []
    assert candidate["problem_gate_status"] == "REVIEWABLE_NOT_APPROVED"
    assert candidate["relationship_status"] == "CANDIDATE"
    assert candidate["recommendation_eligible"] is False


def test_context_only_legacy_candidate_is_blocked_from_suitability(db_session):
    _product, _evidence, link = _seed_candidate(
        db_session,
        suffix="legacy-context",
        product_state="ACTIVE",
        qa="VALID",
        identity="VERIFIED",
        evidence_qa="VERIFIED",
        variant="NON_COLOR",
    )
    # Simulate a pre-policy row so the read-side gate is independently tested.
    link.problem_id = "P51"
    link.relationship_role = "context"
    db_session.flush()

    result = ExplainableSuitabilityService(db_session).evaluate("P51")

    candidate = result["candidates"][0]
    assert candidate["suitability_status"] == "BLOCKED"
    assert candidate["problem_gate_status"] == "BLOCKED"
    assert "PROBLEM_CONTEXT_NOT_NEED_ELIGIBLE" in candidate["problem_gate_blockers"]
    assert candidate["recommendation_eligible"] is False


def test_explainable_suitability_rejects_context_only_p22(db_session):
    with pytest.raises(ValidationError, match="P22 is Context/reference only"):
        ExplainableSuitabilityService(db_session).evaluate("P22")


def test_consultation_output_preserves_visit_context_and_hides_rejected_rows(db_session):
    customer = Customer(
        customer_id="XS-CUSTOMER",
        name="Test Customer",
        consent_to_store_data=1,
    )
    db_session.add(customer)
    case = Case(case_id="XS-CASE", customer_id=customer.customer_id, case_type="SKIN")
    db_session.add(case)

    eligible = Product(
        product_id="XS-ELIGIBLE",
        brand="Test Brand",
        product_name="Eligible Product",
        identity_status="VERIFIED",
        qa_verdict="VALID",
        status="ACTIVE",
    )
    rejected = Product(
        product_id="XS-REJECTED",
        brand="Test Brand",
        product_name="Rejected Product",
        identity_status="VERIFIED",
        qa_verdict="VALID",
        status="ACTIVE",
    )
    db_session.add_all([eligible, rejected])
    db_session.flush()
    db_session.add_all([
        Evidence(
            evidence_id="XS-ELIGIBLE-EVIDENCE",
            product_id=eligible.product_id,
            claim_id="XS-ELIGIBLE-CLAIM",
            source_type="MANUFACTURER",
            source_reference="test://eligible",
            claim="Approved test claim.",
            field="claimed_benefits",
            claim_type="BENEFIT",
            qa_status="APPROVED",
            conflict_status="NONE",
        ),
        Inventory(
            inventory_id="XS-ELIGIBLE-INVENTORY",
            product_id=eligible.product_id,
            quantity_available=5,
            quantity_reserved=0,
            quantity_damaged=0,
            stock_status="active",
        ),
    ])
    db_session.flush()
    db_session.add_all([
        Recommendation(
            recommendation_id="XS-REC-ELIGIBLE",
            case_id=case.case_id,
            product_id=eligible.product_id,
            eligibility_status="ELIGIBLE",
            need_match_score=0.8,
            evidence_score=0.9,
            ranking_score=0.85,
            evidence_refs=json.dumps([{
                "evidence_id": "XS-ELIGIBLE-EVIDENCE",
                "claim_id": "XS-ELIGIBLE-CLAIM",
                "claim_type": "BENEFIT",
                "qa_status": "APPROVED",
                "conflict_status": "NONE",
            }]),
            warnings=json.dumps(["اطلاعات مصرف ناقص است."], ensure_ascii=False),
        ),
        Recommendation(
            recommendation_id="XS-REC-REJECTED",
            case_id=case.case_id,
            product_id=rejected.product_id,
            eligibility_status="INELIGIBLE_PENDING_REVIEW",
            exclusion_reasons='["NO_APPROVED_EVIDENCE"]',
        ),
    ])
    db_session.flush()
    context = {
        "affected_areas": ["cheek"],
        "duration": "two weeks",
        "severity": 5,
        "aggravating_factors": ["sun exposure"],
        "current_products": ["cleanser"],
        "notes": None,
    }
    CaseService(db_session).save_consultation_context(case.case_id, context)

    result = ExplainableSuitabilityService(db_session).consultation_output(case.case_id)

    assert result["consultation_context"] == context
    assert result["consultation_context_status"] == "PRESENT"
    assert result["recommendation_status"] == "RECOMMENDATIONS_AVAILABLE"
    assert [row["product_id"] for row in result["recommendations"]] == [eligible.product_id]
    assert result["recommendations"][0]["eligibility_status"] == "ELIGIBLE"
    assert "exclusion_reasons" not in result["recommendations"][0]
    assert result["computed_only"] is True


def test_consultation_output_rejects_unrelated_approved_evidence_when_referenced_support_is_stale(db_session):
    customer = Customer(
        customer_id="XS-CUSTOMER-STALE-REF",
        name="Stale Evidence Reference Customer",
        consent_to_store_data=1,
    )
    case = Case(
        case_id="XS-CASE-STALE-REF",
        customer_id=customer.customer_id,
        case_type="SKIN",
    )
    db_session.add_all([customer, case])
    product = Product(
        product_id="XS-PRODUCT-STALE-REF",
        brand="Test Brand",
        product_name="Stale Evidence Reference Product",
        identity_status="VERIFIED",
        qa_verdict="VALID",
        status="ACTIVE",
    )
    db_session.add(product)
    db_session.flush()

    original = Evidence(
        evidence_id="XS-EVIDENCE-ORIGINAL-SUPPORT",
        product_id=product.product_id,
        claim_id="XS-CLAIM-ORIGINAL-SUPPORT",
        source_type="MANUFACTURER",
        source_reference="test://original-support",
        claim="Originally approved supporting claim.",
        field="claimed_benefits",
        claim_type="BENEFIT",
        qa_status="PENDING",
        conflict_status="NONE",
    )
    unrelated = Evidence(
        evidence_id="XS-EVIDENCE-UNRELATED-APPROVED",
        product_id=product.product_id,
        claim_id="XS-CLAIM-UNRELATED-APPROVED",
        source_type="MANUFACTURER",
        source_reference="test://unrelated-approved",
        claim="Unrelated approved claim.",
        field="ingredients",
        claim_type="FACT",
        qa_status="APPROVED",
        conflict_status="NONE",
    )
    db_session.add_all([original, unrelated])
    db_session.add(Inventory(
        inventory_id="XS-INVENTORY-STALE-REF",
        product_id=product.product_id,
        quantity_available=5,
        quantity_reserved=0,
        quantity_damaged=0,
        stock_status="active",
    ))
    db_session.flush()
    db_session.add(Recommendation(
        recommendation_id="XS-REC-STALE-REF",
        case_id=case.case_id,
        product_id=product.product_id,
        eligibility_status="ELIGIBLE",
        need_match_score=0.8,
        evidence_score=0.9,
        ranking_score=0.85,
        evidence_refs=json.dumps([{
            "evidence_id": original.evidence_id,
            "claim_id": original.claim_id,
            "claim_type": "BENEFIT",
            "qa_status": "APPROVED",
            "conflict_status": "NONE",
        }]),
    ))
    db_session.flush()

    result = ExplainableSuitabilityService(db_session).consultation_output(case.case_id)

    assert result["recommendation_status"] == "NO_ELIGIBLE_RECOMMENDATION"
    assert result["recommendation_count"] == 0
    assert result["excluded_stale_recommendation_count"] == 1


def test_consultation_output_rechecks_skin_safety_minimum_after_recommendation_persistence(db_session):
    customer = Customer(
        customer_id="XS-CUSTOMER-SKIN-SAFETY-READ",
        name="Skin Safety Read Gate Customer",
        consent_to_store_data=1,
    )
    case = Case(
        case_id="XS-CASE-SKIN-SAFETY-READ",
        customer_id=customer.customer_id,
        case_type="SKIN",
    )
    product = Product(
        product_id="XS-PRODUCT-SKIN-SAFETY-READ",
        brand="Test Brand",
        product_name="Skin Safety Read Gate Product",
        product_line="SKIN",
        identity_status="VERIFIED",
        qa_verdict="VALID",
        status="ACTIVE",
    )
    db_session.add_all([customer, case, product])
    db_session.flush()

    support = Evidence(
        evidence_id="XS-EVIDENCE-SKIN-SUPPORT",
        product_id=product.product_id,
        claim_id="XS-CLAIM-SKIN-SUPPORT",
        source_type="MANUFACTURER",
        source_reference="test://skin-support",
        claim="Approved support claim.",
        field="claimed_benefits",
        claim_type="BENEFIT",
        qa_status="APPROVED",
        conflict_status="NONE",
    )
    contraindications = Evidence(
        evidence_id="XS-EVIDENCE-SKIN-CONTRA",
        product_id=product.product_id,
        claim_id="XS-CLAIM-SKIN-CONTRA",
        source_type="MANUFACTURER",
        source_reference="test://skin-contraindications",
        claim="Avoid contact with eyes.",
        field="contraindications",
        claim_type="FACT",
        qa_status="VERIFIED",
        conflict_status="NONE",
    )
    db_session.add_all([support, contraindications])
    db_session.add(Inventory(
        inventory_id="XS-INVENTORY-SKIN-SAFETY-READ",
        product_id=product.product_id,
        quantity_available=5,
        quantity_reserved=0,
        quantity_damaged=0,
        stock_status="active",
    ))
    db_session.flush()
    db_session.add(Recommendation(
        recommendation_id="XS-REC-SKIN-SAFETY-READ",
        case_id=case.case_id,
        product_id=product.product_id,
        eligibility_status="ELIGIBLE",
        need_match_score=0.8,
        evidence_score=0.9,
        ranking_score=0.85,
        evidence_refs=json.dumps([{
            "evidence_id": support.evidence_id,
            "claim_id": support.claim_id,
            "claim_type": "BENEFIT",
            "qa_status": "APPROVED",
            "conflict_status": "NONE",
        }]),
    ))
    db_session.flush()

    service = ExplainableSuitabilityService(db_session)
    before = service.consultation_output(case.case_id)
    assert before["recommendation_count"] == 1

    contraindications.qa_status = "PENDING"
    db_session.flush()
    after = service.consultation_output(case.case_id)

    assert after["recommendation_status"] == "NO_ELIGIBLE_RECOMMENDATION"
    assert after["recommendation_count"] == 0
    assert after["excluded_stale_recommendation_count"] == 1


def test_consultation_output_reports_no_approved_recommendation(db_session):
    customer = Customer(
        customer_id="XS-CUSTOMER-EMPTY",
        name="Test Customer",
        consent_to_store_data=1,
    )
    db_session.add(customer)
    db_session.add(Case(
        case_id="XS-CASE-EMPTY",
        customer_id=customer.customer_id,
        case_type="SKIN",
    ))
    db_session.flush()

    result = ExplainableSuitabilityService(db_session).consultation_output("XS-CASE-EMPTY")

    assert result["consultation_context_status"] == "NOT_RECORDED"
    assert result["recommendation_status"] == "NO_ELIGIBLE_RECOMMENDATION"
    assert result["recommendation_count"] == 0
    assert result["recommendations"] == []



def test_consultation_output_excludes_recommendations_with_stale_live_gates(db_session):
    customer = Customer(
        customer_id="XS-CUSTOMER-STALE",
        name="Stale Recommendation Customer",
        consent_to_store_data=1,
    )
    case = Case(
        case_id="XS-CASE-STALE",
        customer_id=customer.customer_id,
        case_type="SKIN",
    )
    db_session.add_all([customer, case])
    db_session.flush()

    products = []
    for suffix in ("INACTIVE", "OUT", "CONFLICT"):
        product = Product(
            product_id=f"XS-STALE-{suffix}",
            brand="Test Brand",
            product_name=f"Stale {suffix} Product",
            identity_status="VERIFIED",
            qa_verdict="VALID",
            status="ACTIVE",
        )
        evidence = Evidence(
            evidence_id=f"XS-STALE-EVIDENCE-{suffix}",
            product_id=product.product_id,
            claim_id=f"XS-STALE-CLAIM-{suffix}",
            source_type="MANUFACTURER",
            source_reference=f"test://stale/{suffix}",
            claim=f"Approved claim {suffix}.",
            field="claimed_benefits",
            claim_type="BENEFIT",
            qa_status="APPROVED",
            conflict_status="NONE",
        )
        inventory = Inventory(
            inventory_id=f"XS-STALE-INVENTORY-{suffix}",
            product_id=product.product_id,
            quantity_available=5,
            quantity_reserved=0,
            quantity_damaged=0,
            stock_status="active",
        )
        # Persist the FK parent before Evidence and Inventory rows. The
        # models intentionally do not rely on relationship ordering here.
        db_session.add(product)
        db_session.flush()
        db_session.add_all([evidence, inventory])
        db_session.flush()
        db_session.add(Recommendation(
            recommendation_id=f"XS-STALE-REC-{suffix}",
            case_id=case.case_id,
            product_id=product.product_id,
            eligibility_status="ELIGIBLE",
            need_match_score=0.8,
            evidence_score=0.9,
            ranking_score=0.85,
        ))
        products.append((product, evidence, inventory, suffix))
    db_session.flush()

    for product, evidence, inventory, suffix in products:
        if suffix == "INACTIVE":
            product.status = "ARCHIVED"
        elif suffix == "OUT":
            inventory.quantity_available = 0
        else:
            evidence.conflict_status = "CONFLICT"
    db_session.flush()

    result = ExplainableSuitabilityService(db_session).consultation_output(case.case_id)

    assert result["recommendation_status"] == "NO_ELIGIBLE_RECOMMENDATION"
    assert result["recommendation_count"] == 0
    assert result["recommendations"] == []
    assert result["excluded_stale_recommendation_count"] == 3



def test_candidate_suitability_never_becomes_consultation_recommendation(db_session):
    customer = Customer(
        customer_id="XS-CUSTOMER-CANDIDATE-ONLY",
        name="Candidate Only Customer",
        consent_to_store_data=1,
    )
    case = Case(
        case_id="XS-CASE-CANDIDATE-ONLY",
        customer_id=customer.customer_id,
        case_type="SKIN",
    )
    db_session.add_all([customer, case])
    db_session.flush()
    _seed_candidate(
        db_session,
        suffix="candidate-only",
        product_state="ACTIVE",
        qa="VALID",
        identity="VERIFIED",
        evidence_qa="VERIFIED",
        variant="NON_COLOR",
    )

    suitability = ExplainableSuitabilityService(db_session).evaluate(
        "P17", market_region="MEXICO", variant="NON_COLOR"
    )
    output = ExplainableSuitabilityService(db_session).consultation_output(case.case_id)

    assert suitability["candidate_count"] == 1
    assert suitability["recommendation_eligible"] is False
    assert suitability["candidates"][0]["suitability_status"] == "HUMAN_REVIEW_REQUIRED"
    assert output["recommendation_status"] == "NO_ELIGIBLE_RECOMMENDATION"
    assert output["recommendation_count"] == 0
    assert output["recommendations"] == []
