from contextlib import asynccontextmanager
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.rate_limit import RateLimitMiddleware
from app.g8_http_evidence import G8RawHttpEvidenceMiddleware
from app.database import init_db, SessionLocal
from app.services.admin_auth_service import ensure_admin_account

from app.api.routers import (
    auth_router, products_router, duplicate_checks_router, customers_router, cases_router,
    recommendations_router, inventory_router, sales_router, evidence_router,
    payments_router, returns_router, fx_router, reports_router,
    specialist_router, followups_router, outcome_assessments_router,
    product_problem_links_router, hair_catalog_router, hair_dialogue_router,
    hair_mixing_router, hair_consultation_router, acceptance_reports_router,
)

try:
    from app.interface.errors import NotFoundError
except ImportError:
    NotFoundError = None

try:
    from app.interface.errors import ConsentError
except ImportError:
    ConsentError = None

try:
    from app.interface.errors import ValidationError
except ImportError:
    ValidationError = None

try:
    from app.interface.errors import ConflictError
except ImportError:
    ConflictError = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    db = SessionLocal()
    try:
        ensure_admin_account(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="HBI API",
    version="2.0.0",
    description="Health & Beauty Intelligence - Decision Support Engine",
    lifespan=lifespan,
)

_cors_origins = [
    origin.strip()
    for origin in os.getenv(
        "HBI_CORS_ORIGINS",
        "http://localhost:3000,http://localhost:5173,http://127.0.0.1:3000,http://127.0.0.1:5173",
    ).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(RateLimitMiddleware)

# The G8 runner opts in explicitly; normal application runs do not write HTTP bodies.
_g8_evidence_dir = os.getenv("G8_RAW_HTTP_EVIDENCE_DIR", "").strip()
if _g8_evidence_dir:
    app.add_middleware(G8RawHttpEvidenceMiddleware, output_dir=_g8_evidence_dir)


if NotFoundError:
    @app.exception_handler(NotFoundError)
    async def not_found_handler(request, exc):
        return JSONResponse(
            status_code=404,
            content={"error": {"code": "NOT_FOUND", "message": str(exc)}},
        )

if ConflictError:
    @app.exception_handler(ConflictError)
    async def conflict_handler(request, exc):
        return JSONResponse(
            status_code=409,
            content={"error": {"code": "CONFLICT", "message": str(exc)}},
        )

if ConsentError:
    @app.exception_handler(ConsentError)
    async def consent_handler(request, exc):
        return JSONResponse(
            status_code=403,
            content={"error": {"code": "CONSENT_REQUIRED", "message": str(exc)}},
        )

if ValidationError:
    @app.exception_handler(ValidationError)
    async def validation_handler(request, exc):
        return JSONResponse(
            status_code=422,
            content={"error": {"code": "VALIDATION_ERROR", "message": str(exc)}},
        )

app.include_router(auth_router, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(products_router, prefix="/api/v1/products", tags=["Products"])
app.include_router(duplicate_checks_router, prefix="/api/v1/products/duplicate-check", tags=["Product Duplicate Check"])
app.include_router(customers_router, prefix="/api/v1/customers", tags=["Customers"])
app.include_router(cases_router, prefix="/api/v1/cases", tags=["Cases"])
app.include_router(recommendations_router, prefix="/api/v1/recommendations", tags=["Recommendations"])
app.include_router(inventory_router, prefix="/api/v1/inventory", tags=["Inventory"])
app.include_router(sales_router, prefix="/api/v1/sales", tags=["Sales"])
app.include_router(payments_router, prefix="/api/v1/payments", tags=["Payments"])
app.include_router(returns_router, prefix="/api/v1/returns", tags=["Returns"])
app.include_router(fx_router, prefix="/api/v1/fx", tags=["FX"])
app.include_router(reports_router, prefix="/api/v1/reports", tags=["Reports"])
app.include_router(evidence_router, prefix="/api/v1/evidence", tags=["Evidence"])
app.include_router(specialist_router, prefix="/api/v1/specialist", tags=["Specialist Override & Feedback"])
app.include_router(followups_router, prefix="/api/v1/followups", tags=["Follow-ups"])
app.include_router(outcome_assessments_router, prefix="/api/v1/outcome-assessments", tags=["Outcome Assessments"])
app.include_router(product_problem_links_router, prefix="/api/v1/product-problem-links", tags=["Product Problem Links"])
app.include_router(hair_catalog_router, prefix="/api/v1/hair", tags=["Hair Catalog Identity"])
app.include_router(hair_dialogue_router, prefix="/api/v1/hair", tags=["Hair Dialogue Runtime"])
app.include_router(hair_mixing_router, prefix="/api/v1/hair", tags=["Hair Mixing Consultation"])
app.include_router(hair_consultation_router, prefix="/api/v1/hair", tags=["Hair Consultation Decision"])
app.include_router(acceptance_reports_router, tags=["Acceptance Reports"])


@app.get("/health", tags=["System"])
async def health_check():
    return {"status": "ok", "phase": "2", "gate": "6-5"}
