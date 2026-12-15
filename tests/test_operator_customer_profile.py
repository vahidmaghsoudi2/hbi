"""Operator-only customer lookup and append-only profile history API tests."""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

from app.core.auth import create_access_token
from app.models.case import Case
from app.models.customer import Customer
from app.models.user_role import UserRole, ROLE_EDITOR
from app.services.profile_fact_context_service import ProfileFactContextService


def _headers(subject: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {create_access_token({'sub': subject})}"}


def _customer(db_session, **overrides) -> Customer:
    values = {
        "customer_id": "CUST-OPERATOR-PROFILE-001",
        "name": "Sara",
        "family_name": "Rahimi",
        "mobile": "09123456789",
    }
    values.update(overrides)
    customer = Customer(**values)
    db_session.add(customer)
    db_session.commit()
    return customer


def _operator(db_session, subject: str = "operator-profile-test") -> str:
    db_session.add(UserRole(
        user_role_id="ROLE-" + subject,
        subject_id=subject,
        role=ROLE_EDITOR,
    ))
    db_session.commit()
    return subject


def test_operator_profile_endpoints_require_operator_role(client, db_session):
    customer = _customer(db_session)

    no_token = client.get(
        f"/api/v1/customers/operator/{customer.customer_id}/profile"
    )
    assert no_token.status_code == 401

    customer_token = client.get(
        f"/api/v1/customers/operator/{customer.customer_id}/profile",
        headers=_headers(customer.customer_id),
    )
    assert customer_token.status_code == 403


def test_operator_lookup_accepts_mobile_or_family_name_independently(client, db_session):
    customer = _customer(db_session)
    operator = _operator(db_session)

    by_mobile = client.get(
        "/api/v1/customers/operator-search",
        headers=_headers(operator),
        params={"mobile": customer.mobile},
    )
    assert by_mobile.status_code == 200
    assert by_mobile.json()["found"] is True
    assert by_mobile.json()["customer"]["customer_id"] == customer.customer_id

    by_family = client.get(
        "/api/v1/customers/operator-search",
        headers=_headers(operator),
        params={"family_name": "Rah"},
    )
    assert by_family.status_code == 200
    assert by_family.json()["found"] is True
    assert by_family.json()["customer"]["customer_id"] == customer.customer_id

    mismatch = client.get(
        "/api/v1/customers/operator-search",
        headers=_headers(operator),
        params={"mobile": customer.mobile, "family_name": "Karimi"},
    )
    assert mismatch.status_code == 200
    assert mismatch.json()["matches"] == []


def test_operator_lookup_returns_choices_for_repeated_family_names(client, db_session):
    first = _customer(db_session)
    second = Customer(
        customer_id="CUST-OPERATOR-PROFILE-002",
        name="Mina",
        family_name=first.family_name,
        mobile="09123456780",
    )
    db_session.add(second)
    db_session.commit()
    operator = _operator(db_session)

    response = client.get(
        "/api/v1/customers/operator-search",
        headers=_headers(operator),
        params={"family_name": first.family_name},
    )

    assert response.status_code == 200
    assert response.json()["found"] is False
    assert response.json()["ambiguous"] is True
    assert {item["customer_id"] for item in response.json()["matches"]} == {
        first.customer_id, second.customer_id
    }

def test_operator_profile_save_preserves_previous_versions_and_legacy_observations(client, db_session):
    customer = _customer(db_session, observations="یادداشت قدیمی اپراتور")
    operator = _operator(db_session)

    path = f"/api/v1/customers/operator/{customer.customer_id}/profile"
    first_profile = {
        "basic_identity": "سن: ۳۲",
        "skin_baseline": "نوع پوست: مختلط",
        "skin_concerns": "لک گونه؛ شدت ۴ از ۱۰",
        "hair_baseline": {"hair_texture": "موج‌دار", "hair_density": "متوسط"},
        "scalp_baseline": {"scalp_type": "چرب", "scalp_flaking": "متناوب"},
    }
    first = client.put(
        path,
        headers=_headers(operator),
        json={"profile": first_profile, "reason": "first intake"},
    )
    assert first.status_code == 200, first.text
    first_body = first.json()
    assert first_body["profile"]["current"] == first_profile
    assert first_body["profile"]["current"]["hair_baseline"]["hair_texture"] == "موج‌دار"
    assert first_body["profile"]["current"]["scalp_baseline"]["scalp_type"] == "چرب"
    assert len(first_body["profile"]["history"]) == 1
    assert first_body["profile"]["legacy_observations"] == "یادداشت قدیمی اپراتور"

    second_profile = {**first_profile, "skin_baseline": "نوع پوست: خشک"}
    second = client.put(
        path,
        headers=_headers(operator),
        json={"profile": second_profile, "reason": "updated observation"},
    )
    assert second.status_code == 200, second.text
    second_body = second.json()
    assert second_body["profile"]["current"] == second_profile
    assert len(second_body["profile"]["history"]) == 2
    assert second_body["profile"]["history"][0]["profile"] == first_profile
    assert second_body["profile"]["history"][1]["actor_id"] == operator

    db_session.refresh(customer)
    stored = json.loads(customer.observations)
    assert stored["current"] == second_profile
    assert len(stored["history"]) == 2
    assert stored["legacy_observations"] == "یادداشت قدیمی اپراتور"



def test_operator_profile_save_works_for_every_customer(client, db_session):
    customer = _customer(db_session)
    operator = _operator(db_session)
    response = client.put(
        f"/api/v1/customers/operator/{customer.customer_id}/profile",
        headers=_headers(operator),
        json={"profile": {"skin_baseline": {"skin_type": "مختلط"}}, "reason": "profile completion"},
    )
    assert response.status_code == 200, response.text
    db_session.refresh(customer)
    assert json.loads(customer.observations)["current"]["skin_baseline"]["skin_type"] == "مختلط"

def test_operator_profile_free_text_is_not_promoted_into_ai_consultation_context(db_session):
    marker = "OPERATOR_ONLY_PROFILE_MUST_NOT_BE_USED_AS_A_CURRENT_FACT"
    customer = _customer(db_session, observations=json.dumps({
        "schema_version": 1,
        "current": {"skin_concerns": marker, "medical_history": marker},
        "history": [],
    }))
    case = Case(
        case_id="CASE-OPERATOR-PROFILE-CONTEXT-001",
        customer_id=customer.customer_id,
        case_type="SKIN",
    )
    db_session.add(case)
    db_session.commit()

    context = ProfileFactContextService(db_session).build(case, {})

    assert marker not in json.dumps(context, ensure_ascii=False)
    assert "skin_concerns" not in context
    assert "medical_history" not in context


def test_operator_profile_rejects_unknown_section(client, db_session):
    customer = _customer(db_session)
    operator = _operator(db_session)
    response = client.put(
        f"/api/v1/customers/operator/{customer.customer_id}/profile",
        headers=_headers(operator),
        json={"profile": {"invented_parallel_section": "not allowed"}},
    )
    assert response.status_code == 422


def test_operator_profile_read_missing_customer_returns_404(client, db_session):
    operator = _operator(db_session)
    response = client.get(
        "/api/v1/customers/operator/CUST-MISSING/profile",
        headers=_headers(operator),
    )
    assert response.status_code == 404


def test_operator_customer_creation_validates_mobile_length_and_uniqueness(client, db_session):
    operator = _operator(db_session)
    invalid = client.post(
        "/api/v1/customers/operator",
        headers=_headers(operator),
        json={"name": "Mina", "family_name": "Ahmadi", "mobile": "0912345"},
    )
    assert invalid.status_code == 422

    missing_mobile = client.post(
        "/api/v1/customers/operator",
        headers=_headers(operator),
        json={"name": "Mina", "family_name": "Ahmadi"},
    )
    assert missing_mobile.status_code == 422

    created = client.post(
        "/api/v1/customers/operator",
        headers=_headers(operator),
        json={"name": "Mina", "family_name": "Ahmadi", "mobile": "۰۹۱۲۳۴۵۶۷۸۹"},
    )
    assert created.status_code == 201, created.text
    assert created.json()["mobile"] == "09123456789"

    duplicate = client.post(
        "/api/v1/customers/operator",
        headers=_headers(operator),
        json={"name": "Sara", "family_name": "Karimi", "mobile": "09123456789"},
    )
    assert duplicate.status_code == 409


def test_operator_customer_creation_allows_guest_without_mobile(client, db_session):
    operator = _operator(db_session)
    response = client.post(
        "/api/v1/customers/operator",
        headers=_headers(operator),
        json={"name": "مهمان", "guest": True},
    )
    assert response.status_code == 201, response.text
    assert response.json()["customer_id"].startswith("CUST_GUEST_")
    assert response.json()["mobile"] is None


def test_operator_can_recover_guest_customer_by_mobile_after_homepage_restart(client, db_session):
    customer = _customer(
        db_session,
        customer_id="CUST_GUEST_20261214201858536634_c2c3c4",
        name="Neda",
        family_name="Ahmadi",
        mobile="09123456789",
    )
    operator = _operator(db_session)
    response = client.get(
        "/api/v1/customers/operator-search",
        headers=_headers(operator),
        params={"mobile": "09123456789"},
    )
    assert response.status_code == 200
    assert response.json()["found"] is True
    assert response.json()["customer"]["customer_id"] == customer.customer_id


def test_operator_can_recover_customer_by_exact_internal_id(client, db_session):
    customer = _customer(
        db_session,
        customer_id="CUST_GUEST_20261214201858536634_c2c3c4",
        mobile=None,
    )
    operator = _operator(db_session)
    response = client.get(
        "/api/v1/customers/operator-search",
        headers=_headers(operator),
        params={"customer_id": customer.customer_id},
    )
    assert response.status_code == 200
    assert response.json()["found"] is True
    assert response.json()["customer"]["customer_id"] == customer.customer_id


def test_operator_can_schedule_and_read_customer_follow_up(client, db_session):
    customer = _customer(db_session)
    case = Case(
        case_id="CASE-OPERATOR-FOLLOWUP-001",
        customer_id=customer.customer_id,
        case_type="SKIN",
    )
    db_session.add(case)
    db_session.commit()
    operator = _operator(db_session)
    scheduled_at = (datetime.now(timezone.utc) + timedelta(days=14)).isoformat()

    created = client.post(
        f"/api/v1/customers/operator/{customer.customer_id}/follow-ups",
        headers=_headers(operator),
        json={"case_id": case.case_id, "scheduled_at": scheduled_at},
    )
    assert created.status_code == 201, created.text
    assert created.json()["status"] == "SCHEDULED"

    profile = client.get(
        f"/api/v1/customers/operator/{customer.customer_id}/profile",
        headers=_headers(operator),
    )
    assert profile.status_code == 200
    assert profile.json()["cases"][0]["case_id"] == case.case_id
    assert profile.json()["cases"][0]["followups"][0]["follow_up_id"] == created.json()["follow_up_id"]


def test_operator_can_create_customer_follow_up_before_first_case(client, db_session):
    customer = _customer(db_session)
    operator = _operator(db_session)
    scheduled_at = (datetime.now(timezone.utc) + timedelta(days=7)).isoformat()

    created = client.post(
        f"/api/v1/customers/operator/{customer.customer_id}/follow-ups",
        headers=_headers(operator),
        json={"scheduled_at": scheduled_at},
    )
    assert created.status_code == 201, created.text
    body = created.json()
    assert body["customer_id"] == customer.customer_id
    assert body["case_id"] is None
    assert body["status"] == "SCHEDULED"

    profile = client.get(
        f"/api/v1/customers/operator/{customer.customer_id}/profile",
        headers=_headers(operator),
    )
    assert profile.status_code == 200
    assert profile.json()["customer_followups"] == [
        {
            "follow_up_id": body["follow_up_id"],
            "customer_id": customer.customer_id,
            "case_id": None,
            "scheduled_at": body["scheduled_at"],
            "status": "SCHEDULED",
            "created_at": profile.json()["customer_followups"][0]["created_at"],
        }
    ]
    assert profile.json()["cases"] == []


def test_operator_lookup_supports_exact_customer_id_for_guest_recovery(client, db_session):
    customer = _customer(
        db_session,
        customer_id="CUST_GUEST_20261214201858536634_c2c3c4",
        family_name="Ahmadi",
        mobile=None,
    )
    operator = _operator(db_session)
    response = client.get(
        "/api/v1/customers/operator-search",
        headers=_headers(operator),
        params={"customer_id": customer.customer_id},
    )
    assert response.status_code == 200
    assert response.json()["found"] is True
    assert response.json()["customer"]["customer_id"] == customer.customer_id
