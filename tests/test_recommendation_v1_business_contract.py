"""Acceptance tests for the approved Recommendation V1 business contract."""

import json

from app.models.case import Case
from app.models.customer import Customer
from app.models.evidence import Evidence
from app.models.inventory import Inventory
from app.models.product import Product
from app.models.product_knowledge import ProductKnowledge
from app.models.recommendation import Recommendation
from app.services.recommendation_service import RecommendationService
from app.repositories.product_repository import ProductRepository


def _seed_product(db_session, *, product_id, known_use_cases, quantity, reserved=0, stock_status="active"):
    product = Product(
        product_id=product_id,
        brand="HBI Contract Test",
        product_name=product_id,
        identity_status="VERIFIED",
        identity_confidence=1.0,
        qa_verdict="VALID",
        status="ACTIVE",
    )
    knowledge = ProductKnowledge(
        product_knowledge_id=f"PK-{product_id}",
        product_id=product_id,
        known_use_cases=known_use_cases,
        claimed_benefits="contract test support",
        evidence_status="SUPPORTED",
        knowledge_confidence=1.0,
    )
    evidence = Evidence(
        evidence_id=f"EV-{product_id}",
        product_id=product_id,
        claim_id=f"EV-{product_id}-1",
        source_type="PEER_REVIEWED",
        source_reference=f"test://{product_id}",
        claim="contract test support",
        field="claimed_benefits",
        claim_type="BENEFIT",
        evidence_strength="HIGH",
        qa_status="APPROVED",
        conflict_status="NONE",
    )
    inventory = Inventory(
        inventory_id=f"INV-{product_id}",
        product_id=product_id,
        quantity_available=quantity,
        quantity_reserved=reserved,
        quantity_damaged=0,
        stock_status=stock_status,
        sale_price_usd=10.0,
    )
    db_session.add_all([product, knowledge, evidence])
    db_session.commit()
    db_session.add(inventory)
    db_session.commit()


def _record_skin_consultation_answer(db_session, case, value="sun_protection"):
    case.evidence_gaps = json.dumps(
        {
            "version": "1",
            "gaps": [
                {
                    "gap_id": f"{case.case_id}:skin.primary_need.v1",
                    "factor": "concerns",
                    "status": "RESOLVED",
                    "resolution": "CURRENT_CASE_ANSWER",
                    "question_id": "skin.primary_need.v1",
                }
            ],
            "answers": [
                {
                    "question_id": "skin.primary_need.v1",
                    "factor": "concerns",
                    "value": value,
                    "source": "CURRENT_CASE_CONSULTATION",
                    "value_state": "KNOWN",
                }
            ],
        },
        ensure_ascii=False,
        sort_keys=True,
    )
    db_session.add(case)
    db_session.commit()


def test_low_need_match_does_not_exclude_an_eligible_product(db_session):
    customer = Customer(customer_id="CUST-RV1-001", name="Contract Customer")
    case = Case(case_id="CASE-RV1-001", customer_id=customer.customer_id)
    db_session.add_all([customer, case])
    db_session.commit()
    _record_skin_consultation_answer(db_session, case)

    # Product passes the four entry gates and has approved Evidence, but its
    # known use case does not match the customer's declared Need.
    _seed_product(
        db_session,
        product_id="PROD-RV1-LOW-MATCH",
        known_use_cases="hydration",
        quantity=10,
    )

    recs = RecommendationService(db_session).generate_recommendations(
        case.case_id,
        {"concerns": "ضدآفتاب"},
    )

    assert len(recs) == 1
    assert recs[0].eligibility_status == "ELIGIBLE"
    assert recs[0].need_match_score == 0.0


def test_skin_recommendation_requires_verified_contraindications_evidence(db_session):
    customer = Customer(customer_id="CUST-SKIN-SAFETY-001", name="Skin Safety Customer")
    case = Case(
        case_id="CASE-SKIN-SAFETY-001",
        customer_id=customer.customer_id,
        case_type="SKIN",
    )
    product = Product(
        product_id="PROD-SKIN-SAFETY-001",
        brand="HBI Safety Test",
        product_name="Skin Safety Test Product",
        product_line="SKIN",
        identity_status="VERIFIED",
        identity_confidence=1.0,
        qa_verdict="VALID",
        status="ACTIVE",
    )
    knowledge = ProductKnowledge(
        product_knowledge_id="PK-PROD-SKIN-SAFETY-001",
        product_id=product.product_id,
        known_use_cases="sun protection",
        evidence_status="SUPPORTED",
        knowledge_confidence=1.0,
    )
    use_case_evidence = Evidence(
        evidence_id="EV-SKIN-SAFETY-USE-001",
        product_id=product.product_id,
        claim_id="CLM-SKIN-SAFETY-USE-001",
        source_type="OFFICIAL_MANUFACTURER",
        source_reference="test://skin-safety/use-case",
        claim="Manufacturer-stated sun protection use case.",
        field="known_use_cases",
        claim_type="MANUFACTURER_CLAIM",
        evidence_strength="HIGH",
        qa_status="APPROVED",
        conflict_status="NONE",
    )
    inventory = Inventory(
        inventory_id="INV-SKIN-SAFETY-001",
        product_id=product.product_id,
        quantity_available=10,
        quantity_reserved=0,
        quantity_damaged=0,
        stock_status="active",
        sale_price_usd=10.0,
    )
    db_session.add_all([customer, case, product])
    db_session.flush()
    db_session.add_all([knowledge, use_case_evidence, inventory])
    db_session.commit()
    _record_skin_consultation_answer(db_session, case)

    service = RecommendationService(db_session)
    assert service.generate_recommendations(
        case.case_id, {"concerns": "ضدآفتاب"}
    ) == []
    persisted = db_session.query(Recommendation).filter_by(
        case_id=case.case_id, product_id=product.product_id
    ).one()
    assert persisted.eligibility_status == "INELIGIBLE_PENDING_REVIEW"
    assert "SKIN_SAFETY_MINIMUM_NOT_SATISFIED" in persisted.exclusion_reasons

    db_session.add(Evidence(
        evidence_id="EV-SKIN-SAFETY-CONTRA-001",
        product_id=product.product_id,
        claim_id="CLM-SKIN-SAFETY-CONTRA-001",
        source_type="OFFICIAL_MANUFACTURER",
        source_reference="test://skin-safety/contraindications",
        claim="Avoid contact with eyes.",
        field="contraindications",
        claim_type="FACT",
        evidence_strength="VERIFIED",
        qa_status="VERIFIED",
        conflict_status="NONE",
    ))
    db_session.commit()

    recommendations = service.generate_recommendations(
        case.case_id, {"concerns": "ضدآفتاب"}
    )
    assert len(recommendations) == 1
    assert recommendations[0].eligibility_status == "ELIGIBLE"


def test_inventory_quantity_does_not_change_ranking_score(db_session):
    customer = Customer(customer_id="CUST-RV1-002", name="Contract Customer")
    case = Case(case_id="CASE-RV1-002", customer_id=customer.customer_id)
    db_session.add_all([customer, case])
    db_session.commit()
    _record_skin_consultation_answer(db_session, case)

    for product_id, quantity, reserved in (
        ("PROD-RV1-STOCK-1", 1, 0),
        ("PROD-RV1-STOCK-2", 100, 99),
    ):
        _seed_product(
            db_session,
            product_id=product_id,
            known_use_cases="sun protection",
            quantity=quantity,
            reserved=reserved,
        )

    recs = RecommendationService(db_session).generate_recommendations(
        case.case_id,
        {"concerns": "ضدآفتاب"},
    )

    assert len(recs) == 2
    assert {r.ranking_score for r in recs} == {1.0}
    assert {
        r.product_id for r in db_session.query(Recommendation)
        .filter_by(case_id=case.case_id)
    } == {"PROD-RV1-STOCK-1", "PROD-RV1-STOCK-2"}


def test_missing_approved_evidence_blocks_automatic_recommendation(db_session):
    customer = Customer(customer_id="CUST-RV1-003", name="Contract Customer")
    case = Case(case_id="CASE-RV1-003", customer_id=customer.customer_id)
    product = Product(
        product_id="PROD-RV1-NO-EVIDENCE",
        brand="HBI Contract Test",
        product_name="No Evidence Product",
        identity_status="VERIFIED",
        identity_confidence=1.0,
        qa_verdict="VALID",
        status="ACTIVE",
    )
    knowledge = ProductKnowledge(
        product_knowledge_id="PK-PROD-RV1-NO-EVIDENCE",
        product_id=product.product_id,
        known_use_cases="sun protection",
        claimed_benefits="contract test",
        evidence_status="SUPPORTED",
        knowledge_confidence=1.0,
    )
    inventory = Inventory(
        inventory_id="INV-PROD-RV1-NO-EVIDENCE",
        product_id=product.product_id,
        quantity_available=10,
        quantity_reserved=0,
        quantity_damaged=0,
        stock_status="active",
        sale_price_usd=10.0,
    )
    db_session.add_all([customer, case, product, knowledge])
    db_session.commit()
    _record_skin_consultation_answer(db_session, case)
    db_session.add(inventory)
    db_session.commit()

    recs = RecommendationService(db_session).generate_recommendations(
        case.case_id,
        {"concerns": "ضدآفتاب"},
    )

    assert recs == []



def test_candidate_query_uses_sellable_stock_and_stock_status(db_session):
    _seed_product(
        db_session, product_id="PROD-WP321-AVAILABLE", known_use_cases="sun protection",
        quantity=5, reserved=0,
    )
    _seed_product(
        db_session, product_id="PROD-WP321-PARTIAL", known_use_cases="sun protection",
        quantity=5, reserved=4,
    )
    _seed_product(
        db_session, product_id="PROD-WP321-FULLY-RESERVED", known_use_cases="sun protection",
        quantity=5, reserved=5,
    )
    _seed_product(
        db_session, product_id="PROD-WP321-ZERO", known_use_cases="sun protection",
        quantity=0, reserved=0,
    )
    _seed_product(
        db_session, product_id="PROD-WP321-OUT", known_use_cases="sun protection",
        quantity=5, reserved=0, stock_status="OUT_OF_STOCK",
    )

    candidates = ProductRepository(db_session).find_by_identity_status_and_active("VERIFIED")
    candidate_ids = {product.product_id for product in candidates}

    assert candidate_ids == {"PROD-WP321-AVAILABLE", "PROD-WP321-PARTIAL"}


def test_service_guard_rejects_zero_sellable_missing_and_out_of_stock(db_session):
    customer = Customer(customer_id="CUST-WP321-001", name="WP321 Contract Customer")
    case = Case(case_id="CASE-WP321-001", customer_id=customer.customer_id)
    db_session.add_all([customer, case])
    db_session.commit()
    _record_skin_consultation_answer(db_session, case)

    _seed_product(
        db_session, product_id="PROD-WP321-GUARD-RESERVED", known_use_cases="sun protection",
        quantity=5, reserved=5,
    )
    _seed_product(
        db_session, product_id="PROD-WP321-GUARD-ZERO", known_use_cases="sun protection",
        quantity=0, reserved=0,
    )
    _seed_product(
        db_session, product_id="PROD-WP321-GUARD-OUT", known_use_cases="sun protection",
        quantity=5, reserved=0, stock_status="OUT_OF_STOCK",
    )
    missing_inventory_product = Product(
        product_id="PROD-WP321-GUARD-MISSING",
        brand="HBI Contract Test",
        product_name="Missing Inventory Product",
        identity_status="VERIFIED",
        identity_confidence=1.0,
        qa_verdict="VALID",
        status="ACTIVE",
    )
    db_session.add(missing_inventory_product)
    db_session.commit()

    candidate_ids = [
        "PROD-WP321-GUARD-RESERVED",
        "PROD-WP321-GUARD-ZERO",
        "PROD-WP321-GUARD-OUT",
        "PROD-WP321-GUARD-MISSING",
    ]
    candidates = [
        db_session.query(Product).filter_by(product_id=product_id).one()
        for product_id in candidate_ids
    ]
    service = RecommendationService(db_session)
    # Simulate an alternate candidate provider to exercise the service-level
    # defense-in-depth guard even when the repository query is bypassed.
    service.product_repo.find_by_identity_status_and_active = lambda _status: candidates

    recs = service.generate_recommendations(case.case_id, {"concerns": "ضدآفتاب"})

    assert recs == []
    assert db_session.query(Recommendation).filter_by(case_id=case.case_id).count() == 0



def test_recommendation_reasoning_is_market_neutral_and_keeps_all_conflicts(db_session):
    customer = Customer(customer_id="CUST-MN-001", name="Market Neutral Customer")
    case = Case(
        case_id="CASE-MN-001",
        customer_id=customer.customer_id,
        case_type="SKIN",
    )
    product = Product(
        product_id="PROD-MN-001",
        brand="HBI Market Neutral Test",
        product_name="Market Neutral Test Product",
        market_region="EU",
        product_line="SKIN",
        identity_status="VERIFIED",
        identity_confidence=1.0,
        qa_verdict="VALID",
        status="ACTIVE",
    )
    claim_ids = [f"CLAIM-MN-{index}" for index in range(1, 7)]
    knowledge = ProductKnowledge(
        product_knowledge_id="PK-PROD-MN-001",
        product_id=product.product_id,
        ingredients="glycerin",
        known_use_cases="sun protection",
        claimed_benefits="market-neutral regression test",
        usage_instructions="apply daily",
        contraindications="avoid eye area",
        evidence_refs=json.dumps(claim_ids),
        evidence_status="SUPPORTED",
        domain_evidence_status=json.dumps({
            "ingredients": "SUPPORTED",
            "known_use_cases": "SUPPORTED",
            "usage_instructions": "SUPPORTED",
            "contraindications": "SUPPORTED",
        }),
        knowledge_confidence=1.0,
    )
    evidence_rows = []
    evidence_markets = ["US", "MEXICO", None, "JAPAN", "UK", "CANADA"]
    for index, (claim_id, market) in enumerate(zip(claim_ids, evidence_markets), start=1):
        is_conflict = index in {4, 5}
        evidence_rows.append(Evidence(
            evidence_id=f"EV-MN-{index}",
            product_id=product.product_id,
            claim_id=claim_id,
            source_type="OFFICIAL_MANUFACTURER",
            source_reference=f"test://market-neutral/{index}",
            claim=f"market-neutral claim {index}",
            field="claimed_benefits",
            market_region=market,
            claim_type="CONFLICT" if index == 6 else "BENEFIT",
            evidence_strength="HIGH",
            qa_status="PENDING" if index == 5 else "APPROVED",
            conflict_status="CONFLICT" if is_conflict else "NONE",
        ))
    inventory = Inventory(
        inventory_id="INV-PROD-MN-001",
        product_id=product.product_id,
        quantity_available=10,
        quantity_reserved=0,
        quantity_damaged=0,
        stock_status="active",
        sale_price_usd=10.0,
    )
    db_session.add_all([customer, case, product, knowledge, *evidence_rows])
    db_session.commit()
    db_session.add(inventory)
    db_session.commit()
    _record_skin_consultation_answer(db_session, case, value="sun_protection")

    returned = RecommendationService(db_session).generate_recommendations(
        case.case_id,
        {"concerns": "ضدآفتاب"},
    )

    assert returned == []
    persisted = db_session.query(Recommendation).filter_by(
        case_id=case.case_id, product_id=product.product_id
    ).one()
    assert persisted.evidence_score == 0.6
    assert persisted.eligibility_status == "INELIGIBLE_PENDING_REVIEW"
    assert "Evidence items considered: 6" in persisted.ranking_reasons
    assert "Conflicts detected: 3" in persisted.ranking_reasons
    assert "product_conflicts=3" in persisted.ranking_reasons
    evidence_trace = json.loads(persisted.evidence_refs)
    assert {
        item["evidence_id"]: item["market_region"]
        for item in evidence_trace
    } == {
        f"EV-MN-{index}": market
        for index, market in enumerate(evidence_markets, start=1)
    }
    trace_by_id = {item["evidence_id"]: item for item in evidence_trace}
    assert trace_by_id["EV-MN-4"]["conflict_status"] == "CONFLICT"
    assert trace_by_id["EV-MN-6"]["claim_type"] == "CONFLICT"
