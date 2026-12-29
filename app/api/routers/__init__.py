from app.api.routers.auth import router as auth_router
from app.api.routers.products import router as products_router
from app.api.routers.duplicate_checks import router as duplicate_checks_router
from app.api.routers.customers import router as customers_router
from app.api.routers.cases import router as cases_router
from app.api.routers.recommendations import router as recommendations_router
from app.api.routers.inventory import router as inventory_router
from app.api.routers.sales import router as sales_router
from app.api.routers.evidence import router as evidence_router
from app.api.routers.payments import router as payments_router
from app.api.routers.returns import router as returns_router
from app.api.routers.fx import router as fx_router
from app.api.routers.reports import router as reports_router
from app.api.routers.specialist import router as specialist_router
from app.api.routers.followups import router as followups_router
from app.api.routers.outcome_assessments import router as outcome_assessments_router
from app.api.routers.product_problem_links import router as product_problem_links_router
from app.api.routers.hair_catalog import router as hair_catalog_router
from app.api.routers.hair_dialogue import router as hair_dialogue_router
from app.api.routers.hair_mixing import router as hair_mixing_router
from app.api.routers.hair_consultation import router as hair_consultation_router
from app.api.routers.acceptance_reports import router as acceptance_reports_router

__all__ = [
    "auth_router", "products_router", "duplicate_checks_router", "customers_router", "cases_router",
    "recommendations_router", "inventory_router", "sales_router", "evidence_router",
    "payments_router", "returns_router", "fx_router", "reports_router",
    "specialist_router", "followups_router", "outcome_assessments_router", "product_problem_links_router",
    "hair_catalog_router", "hair_dialogue_router", "hair_mixing_router", "hair_consultation_router",
    "acceptance_reports_router",
]
