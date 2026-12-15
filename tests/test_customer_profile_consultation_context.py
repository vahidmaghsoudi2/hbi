"""Consultation boundary tests for operator-owned structured customer profiles."""
import json

from app.models.case import Case
from app.models.customer import Customer
from app.services.profile_fact_context_service import ProfileFactContextService


def test_structured_operator_profile_remains_historical_until_visit_confirmation(db_session):
    customer = Customer(
        customer_id="CUST-PROFILE-CONTEXT-001",
        name="Context Test",
        mobile=None,
        observations=json.dumps(
            {
                "schema_version": 1,
                "current": {
                    "basic_identity": {"age_range": "۳۰ تا ۳۵"},
                    "skin_baseline": {"skin_type": "مختلط", "sensitivity": "متوسط"},
                    "skin_concerns": [
                        {
                            "title": "خشکی گونه",
                            "severity": 4,
                            "customer_description": "شرح آزاد مشتری",
                            "operator_observation": "برداشت آزاد اپراتور",
                            "operator_notes": "یادداشت داخلی",
                        }
                    ],
                    "current_routine": [
                        {
                            "product_name": "محصول قدیمی",
                            "frequency": "هر شب",
                            "operator_notes": "یادداشت روتین",
                        }
                    ],
                    "medical_history": {"allergy": "اطلاعات نیازمند تأیید"},
                },
                "history": [],
            },
            ensure_ascii=False,
        ),
        operator_notes="یادداشت آزاد قدیمی اپراتور",
    )
    case = Case(
        case_id="CASE-PROFILE-CONTEXT-001",
        customer_id=customer.customer_id,
        case_type="SKIN",
    )
    db_session.add_all([customer, case])
    db_session.commit()

    context = ProfileFactContextService(db_session).build(case, {})
    trace = context["_profile_fact_context"]

    # Previously stored structured data is visible only as historical trace,
    # never as a current consultation fact or active profile dimension.
    assert "skin_baseline" not in context
    assert "skin_concerns" not in context
    assert "current_routine" not in context
    assert "basic_identity" not in context
    assert "medical_history" not in context
    snapshot = trace["historical_profile_snapshot"]
    assert snapshot["skin_baseline"] == {"skin_type": "مختلط", "sensitivity": "متوسط"}
    assert snapshot["skin_concerns"][0]["severity"] == 4
    assert "customer_description" not in snapshot["skin_concerns"][0]
    assert "operator_observation" not in snapshot["skin_concerns"][0]
    assert "operator_notes" not in snapshot["skin_concerns"][0]
    assert snapshot["current_routine"][0]["product_name"] == "محصول قدیمی"
    assert "operator_notes" not in snapshot["current_routine"][0]
    assert "اطلاعات نیازمند تأیید" not in json.dumps(context, ensure_ascii=False)
    assert "یادداشت آزاد قدیمی اپراتور" not in json.dumps(context, ensure_ascii=False)

    # A value explicitly reconfirmed for this visit is current; internal notes
    # remain excluded even when sent alongside current consultation input.
    current_context = ProfileFactContextService(db_session).build(
        case,
        {
            "skin_baseline": {"skin_type": "خشک"},
            "operator_notes": "CURRENT_OPERATOR_NOTE_MUST_NOT_LEAK",
        },
    )
    assert current_context["skin_baseline"] == {"skin_type": "خشک"}
    assert current_context["_profile_fact_context"]["sources"]["skin_baseline"]["source"] == "CURRENT_CONSULTATION"
    assert "operator_notes" not in current_context
    assert "CURRENT_OPERATOR_NOTE_MUST_NOT_LEAK" not in json.dumps(current_context, ensure_ascii=False)
