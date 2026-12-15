/**
 * Minimal HBI API client — endpoints only as present on backend.
 * Base path: /api/v1
 */
import type {
  CaseCreateRequest,
  CaseDTO,
  SkinConsultationContext,
  CustomerIntakeRequest,
  CustomerSearchResult,
  GuestCreateRequest,
  PilotTokenRequest,
  ProductDTO,
  RecommendationDTO,
  RecommendationRequest,
  ConsultationOutputDTO,
  ExplainableSuitabilityDTO,
  TokenPair,
  SaleCreateRequest,
  SaleDTO,
  ProductCreateRequest,
  ProductUpdateRequest,
  SalesReportDTO,
  InventoryReportRow,
  FinancialSummaryDTO,
  StockMovementDTO,
  EvidenceDTO,
  ProductKnowledgeDTO,
  ProductKnowledgeCompletenessDTO,
  MutationLogDTO,
  DuplicateCheckRequest,
  DuplicateCheckResponse,
  DuplicateCheckOperatorDecisionRequest,
  DuplicateCheckOperatorDecisionResponse,
  ResearchAssertionRequest,
  HairSpecialistPreviewRequest,
  HairSpecialistPreviewResponse,
  HairDialogueTurnRequest,
  HairDialogueTurnResponse,
} from "../types/api";

const BASE = import.meta.env?.VITE_API_BASE ?? "/api/v1";

async function request<T>(
  path: string,
  options: RequestInit = {},
  token?: string
): Promise<T> {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string> | undefined),
  };
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }
  const res = await fetch(`${BASE}${path}`, { ...options, headers });
  if (!res.ok) {
    const body = await res.text();
    let message = res.status === 409
      ? "این اطلاعات با یک پرونده موجود تعارض دارد."
      : res.status === 422
        ? "اطلاعات واردشده معتبر نیست؛ موارد مشخص‌شده را بررسی کن."
        : res.status === 404
          ? "پرونده یا اطلاعات درخواستی پیدا نشد."
          : res.status === 403
            ? "دسترسی لازم برای این عملیات وجود ندارد."
            : "انجام درخواست با خطا روبه‌رو شد.";
    try {
      const parsed = JSON.parse(body) as { detail?: unknown; message?: unknown };
      const detail = parsed.detail ?? parsed.message;
      if (typeof detail === "string" && detail.trim()) message = detail;
      else if (detail && typeof detail === "object" && "message" in detail && typeof (detail as { message?: unknown }).message === "string") {
        message = String((detail as { message: string }).message);
      }
    } catch {
      if (body.trim() && !body.trim().startsWith("{")) message = body.trim();
    }
    throw new Error(message);
  }
  return res.json() as Promise<T>;
}

/** Public — no auth */
export function listProducts(): Promise<ProductDTO[]> {
  return request<ProductDTO[]>("/products/");
}

/** Admin sale picker — only active, QA-valid, identity-verified products with available stock. */
export function listSellableProducts(adminToken: string): Promise<ProductDTO[]> {
  return request<ProductDTO[]>("/products/sellable", {}, adminToken);
}

/** Dev/Pilot only */
export function pilotToken(body: PilotTokenRequest): Promise<TokenPair> {
  return request<TokenPair>("/auth/pilot-token", {
    method: "POST",
    body: JSON.stringify(body),
  });
}

/** Dev/Pilot only — operator session for Product Intake governance actions. */
export function pilotOperatorToken(): Promise<TokenPair> {
  return request<TokenPair>("/auth/pilot-operator-token", {
    method: "POST",
  });
}

/** Dev/Pilot only — governed PO session for Product Review transitions. */
export function pilotPoToken(): Promise<TokenPair> {
  return request<TokenPair>("/auth/pilot-po-token", {
    method: "POST",
  });
}

/** Requires auth; body must use case_type, NOT concerns */
export function createCase(
  body: CaseCreateRequest,
  token: string
): Promise<CaseDTO> {
  return request<CaseDTO>(
    "/cases/",
    { method: "POST", body: JSON.stringify(body) },
    token
  );
}

export function listCasesByCustomer(
  customerId: string,
  token: string
): Promise<CaseDTO[]> {
  return request<CaseDTO[]>(`/cases/customer/${customerId}`, {}, token);
}

export function saveCaseConsultation(
  caseId: string,
  body: SkinConsultationContext,
  token: string
): Promise<{ case_id: string; consultation_context: SkinConsultationContext }> {
  return request(`/cases/${encodeURIComponent(caseId)}/consultation`, {
    method: "PUT",
    body: JSON.stringify(body),
  }, token);
}

export function getCaseConsultation(
  caseId: string,
  token: string
): Promise<{ case_id: string; consultation_context: SkinConsultationContext | null }> {
  return request(`/cases/${encodeURIComponent(caseId)}/consultation`, {}, token);
}

/** Active customer profile — requires the active customer token. */
/** Search existing customers by name — requires an authenticated operational/customer access token. */
export function searchCustomers(query: string, token: string): Promise<CustomerSearchResult[]> {
  return request<CustomerSearchResult[]>(
    `/customers/search?q=${encodeURIComponent(query)}`,
    {},
    token
  );
}

export function getCustomerById(customerId: string, token: string): Promise<Record<string, unknown>> {
  return request<Record<string, unknown>>(
    `/customers/id/${encodeURIComponent(customerId)}`,
    {},
    token
  );
}

export interface OperatorCustomerProfileDocument {
  schema_version: 1;
  current: Record<string, unknown>;
  history: Array<Record<string, unknown>>;
  legacy_observations?: string;
}

export interface OperatorCustomerCaseDTO {
  case_id: string;
  case_type?: string | null;
  created_at?: string | null;
  updated_at?: string | null;
  consultation_context?: Record<string, unknown> | null;
  followups?: Array<{
    follow_up_id: string;
    scheduled_at?: string | null;
    status: string;
    created_at?: string | null;
  }>;
}

export interface OperatorCustomerSearchResponse {
  found: boolean;
  customer: CustomerSearchResult | null;
  matches: CustomerSearchResult[];
  ambiguous: boolean;
  duplicate_mobile?: boolean;
}

export function searchOperatorCustomer(
  criteria: { mobile?: string; familyName?: string; customerId?: string },
  operatorToken: string
): Promise<OperatorCustomerSearchResponse> {
  const params = new URLSearchParams();
  if (criteria.mobile?.trim()) params.set("mobile", criteria.mobile.trim());
  if (criteria.familyName?.trim()) params.set("family_name", criteria.familyName.trim());
  if (criteria.customerId?.trim()) params.set("customer_id", criteria.customerId.trim());
  return request(
    `/customers/operator-search?${params.toString()}`,
    {},
    operatorToken
  );
}

export function createOperatorCustomer(
  body: { name: string; family_name?: string; mobile?: string; guest?: boolean },
  operatorToken: string
): Promise<CustomerSearchResult> {
  return request(
    "/customers/operator",
    { method: "POST", body: JSON.stringify(body) },
    operatorToken
  );
}

export function getOperatorCustomerProfile(
  customerId: string,
  operatorToken: string
): Promise<{
  customer: CustomerSearchResult;
  profile: OperatorCustomerProfileDocument;
  cases: OperatorCustomerCaseDTO[];
  customer_followups?: Array<{
    follow_up_id: string;
    customer_id: string;
    case_id: null;
    scheduled_at?: string | null;
    status: string;
    created_at?: string | null;
  }>;
}> {
  return request(
    `/customers/operator/${encodeURIComponent(customerId)}/profile`,
    {},
    operatorToken
  );
}

export function createOperatorCustomerFollowUp(
  customerId: string,
  body: { case_id?: string; scheduled_at: string; recommendation_id?: string; feedback_id?: string },
  operatorToken: string
): Promise<{ follow_up_id: string; case_id?: string | null; customer_id: string; scheduled_at: string; status: string }> {
  return request(
    `/customers/operator/${encodeURIComponent(customerId)}/follow-ups`,
    { method: "POST", body: JSON.stringify(body) },
    operatorToken
  );
}

export function saveOperatorCustomerProfile(
  customerId: string,
  profile: Record<string, unknown>,
  operatorToken: string,
  reason?: string
): Promise<{ customer_id: string; profile: OperatorCustomerProfileDocument; saved_version: string }> {
  return request(
    `/customers/operator/${encodeURIComponent(customerId)}/profile`,
    {
      method: "PUT",
      body: JSON.stringify({ profile, reason }),
    },
    operatorToken
  );
}

export function generateRecommendations(
  body: RecommendationRequest,
  token: string
): Promise<RecommendationDTO[]> {
  return request<RecommendationDTO[]>(
    "/recommendations/generate",
    { method: "POST", body: JSON.stringify(body) },
    token
  );
}

export interface SkinNextQuestionResponse {
  case_id: string;
  status: "QUESTION_REQUIRED" | "NO_QUESTION";
  question: null | {
    question_id: string;
    options: Array<{ value: string; label: string }>;
  };
}

export function getSkinNextQuestion(
  caseId: string,
  token: string
): Promise<SkinNextQuestionResponse> {
  return request<SkinNextQuestionResponse>(
    `/recommendations/next-question/${encodeURIComponent(caseId)}`,
    {},
    token
  );
}

export function answerSkinNextQuestion(
  caseId: string,
  questionId: string,
  answers: string[],
  token: string
): Promise<Record<string, unknown>> {
  return request<Record<string, unknown>>(
    `/recommendations/next-question/${encodeURIComponent(caseId)}/answer`,
    {
      method: "POST",
      body: JSON.stringify({ question_id: questionId, answer: answers }),
    },
    token
  );
}

export function listRecommendationsByCase(
  caseId: string,
  token: string
): Promise<RecommendationDTO[]> {
  return request<RecommendationDTO[]>(
    `/recommendations/case/${caseId}`,
    {},
    token
  );
}

/** Read-only structured output for the customer's current consultation. */
export function getConsultationOutput(
  caseId: string,
  token: string
): Promise<ConsultationOutputDTO> {
  return request<ConsultationOutputDTO>(
    `/recommendations/case/${encodeURIComponent(caseId)}/consultation-output`,
    {},
    token
  );
}

/** Read-only explainability for one P01-P61 ProductProblemLink problem scope. */
export function getExplainableSuitability(
  caseId: string,
  problemId: string,
  token: string
): Promise<ExplainableSuitabilityDTO> {
  return request<ExplainableSuitabilityDTO>(
    `/recommendations/case/${encodeURIComponent(caseId)}/suitability/${encodeURIComponent(problemId)}`,
    {},
    token
  );
}

/** Internal operator view — includes eligible and rejected evaluation records. */
export function listInternalEvaluationsByCase(
  caseId: string,
  operatorToken: string
): Promise<RecommendationDTO[]> {
  return request<RecommendationDTO[]>(
    `/recommendations/case/${caseId}/evaluations`,
    {},
    operatorToken
  );
}

/** Customer Intake — requires auth */
export function customerIntake(
  body: CustomerIntakeRequest,
  token: string
): Promise<unknown> {
  return request<unknown>(
    "/customers/intake",
    { method: "POST", body: JSON.stringify(body) },
    token
  );
}

/** Guest creation — no auth required (public) */
export function createGuest(
  body: GuestCreateRequest
): Promise<unknown> {
  return request<unknown>("/customers/guest", {
    method: "POST",
    body: JSON.stringify(body),
  });
}

/** Get product evidence — requires auth */
export function getProductEvidence(
  productId: string,
  token: string
): Promise<EvidenceDTO[]> {
  return request<EvidenceDTO[]>(`/evidence/?product_id=${encodeURIComponent(productId)}`, {}, token);
}

/** Read the existing QA-eligible ProductKnowledge projection. Read-only. */
export function getProductKnowledge(productId: string, token: string): Promise<ProductKnowledgeDTO> {
  return request<ProductKnowledgeDTO>(`/evidence/knowledge/${encodeURIComponent(productId)}`, {}, token);
}

/** Server-evaluated, product-scoped PK completeness report. Read-only. */
export function getProductKnowledgeCompleteness(productId: string, token: string): Promise<ProductKnowledgeCompletenessDTO> {
  return request<ProductKnowledgeCompletenessDTO>(`/evidence/knowledge/${encodeURIComponent(productId)}/completeness`, {}, token);
}

/** Create source-traceable research assertions; they remain PENDING/UNKNOWN until reviewed. */
export function createResearchDraft(
  productId: string,
  assertions: ResearchAssertionRequest[],
  token: string
): Promise<EvidenceDTO[]> {
  return request<EvidenceDTO[]>(`/products/${encodeURIComponent(productId)}/research-draft`, {
    method: "POST",
    body: JSON.stringify({ assertions }),
  }, token);
}

/** Explicit QA review of one evidence record. */
export function verifyEvidence(
  evidenceId: string,
  verdict: string,
  token: string,
  reason = "Product Intake research review"
): Promise<EvidenceDTO> {
  return request<EvidenceDTO>(`/evidence/${encodeURIComponent(evidenceId)}/verify`, {
    method: "POST",
    body: JSON.stringify({ verdict, reason }),
  }, token);
}

/** Resolve an evidence conflict by selecting this evidence row as the winning claim. */
export function resolveEvidenceConflict(
  evidenceId: string,
  resolution: string,
  token: string
): Promise<EvidenceDTO> {
  return request<EvidenceDTO>(`/evidence/${encodeURIComponent(evidenceId)}/resolve`, {
    method: "POST",
    body: JSON.stringify({ resolution }),
  }, token);
}

/** POST /api/v1/sales/ — requires ADMIN role; body.customer_id is the buyer (not the token subject).
 * Auth header uses hbi_admin_access_token when present (AdminGate session).
 * Pilot/customer session token must not authorize financial sale writes.
 */
export function createSale(
  body: SaleCreateRequest,
  _token: string
): Promise<SaleDTO> {
  const adminToken =
    typeof sessionStorage !== "undefined"
      ? sessionStorage.getItem("hbi_admin_access_token")
      : null;
  if (!adminToken) {
    return Promise.reject(
      new Error(
        "برای ثبت فروش باید با حساب مدیر وارد شده باشید. نشست مشتری برای ثبت فروش کافی نیست."
      )
    );
  }
  return request<SaleDTO>(
    "/sales/",
    { method: "POST", body: JSON.stringify(body) },
    adminToken
  );
}

/** GET /api/v1/sales/total — customer-session scoped total for the authenticated customer_id. */
export function getTotalSales(token: string): Promise<{ total_sales: number }> {
  return request<{ total_sales: number }>("/sales/total", {}, token);
}


/** POST /api/v1/inventory/stock-in — Admin-only purchase/stock intake. */
export function stockInInventory(
  body: {
    product_id: string;
    quantity: number;
    purchase_price_usd: number;
    fx_rate_usd_to_irr: number;
    note?: string;
    reference_type?: string;
    reference_id?: string;
  },
  adminToken: string
): Promise<{
  inventory: Record<string, unknown>;
  movement: Record<string, unknown>;
  before_quantity: number;
}> {
  return request(
    "/inventory/stock-in",
    { method: "POST", body: JSON.stringify(body) },
    adminToken
  );
}

/** GET /api/v1/fx/current — official operational USD/IRR rate; null means unavailable. */
export function getCurrentFx(): Promise<{ fx_rate_usd_to_irr: number | null; source?: unknown }> {
  return request<{ fx_rate_usd_to_irr: number | null; source?: unknown }>("/fx/current");
}

/** GET /api/v1/sales/customer/{customerId} — own purchase history only (AuthZ on path). */
export function listSalesByCustomer(
  customerId: string,
  token: string
): Promise<SaleDTO[]> {
  return request<SaleDTO[]>(
    `/sales/customer/${encodeURIComponent(customerId)}`,
    {},
    token
  );
}

/** POST /api/v1/products/ — requires operator JWT; may include duplicate_check_id */
export function createProduct(body: ProductCreateRequest, token: string): Promise<ProductDTO> {
  return request<ProductDTO>("/products/", {
    method: "POST",
    body: JSON.stringify(body),
  }, token);
}

/** POST /api/v1/products/duplicate-check/ — governed identity review before create. */
export function checkDuplicate(
  body: DuplicateCheckRequest,
  token: string
): Promise<DuplicateCheckResponse> {
  return request<DuplicateCheckResponse>(
    "/products/duplicate-check/",
    { method: "POST", body: JSON.stringify(body) },
    token
  );
}

/** POST /api/v1/products/duplicate-check/audit/{check_id}/decision */
export function recordDuplicateDecision(
  checkId: string,
  body: DuplicateCheckOperatorDecisionRequest,
  token: string
): Promise<DuplicateCheckOperatorDecisionResponse> {
  return request<DuplicateCheckOperatorDecisionResponse>(
    `/products/duplicate-check/audit/${encodeURIComponent(checkId)}/decision`,
    { method: "POST", body: JSON.stringify(body) },
    token
  );
}

/** Operational catalog — includes DRAFT products; requires operator role. */
export function listManageableProducts(token: string): Promise<ProductDTO[]> {
  return request<ProductDTO[]>("/products/manage", {}, token);
}

/** GET /api/v1/products/{id} */
export function getProduct(productId: string): Promise<ProductDTO> {
  return request<ProductDTO>(`/products/${encodeURIComponent(productId)}`);
}

/** GET /api/v1/inventory/product/{id} — authoritative sell price and stock. */
export function getInventoryByProduct(
  productId: string,
  token: string
): Promise<{ product_id: string; quantity_available: number; quantity_reserved: number; stock_status: string; sale_price_toman?: number | null; sale_price_usd?: number | null }> {
  return request(
    `/inventory/product/${encodeURIComponent(productId)}`,
    {},
    token
  );
}

/** PATCH /api/v1/products/{id} — PO edit after save */
export function updateProduct(
  productId: string,
  body: ProductUpdateRequest,
  token: string
): Promise<ProductDTO> {
  return request<ProductDTO>(`/products/${encodeURIComponent(productId)}`, {
    method: "PATCH",
    body: JSON.stringify(body),
  }, token);
}

/** Product governance transitions — backend is the authority. */
export function submitProduct(productId: string, token: string): Promise<ProductDTO> {
  return request<ProductDTO>(`/products/${encodeURIComponent(productId)}/submit`, { method: "POST" }, token);
}

export function enterProductQaReview(productId: string, token: string): Promise<ProductDTO> {
  return request<ProductDTO>(`/products/${encodeURIComponent(productId)}/enter-qa-review`, { method: "POST" }, token);
}

export function approveProduct(productId: string, token: string): Promise<ProductDTO> {
  return request<ProductDTO>(`/products/${encodeURIComponent(productId)}/approve`, { method: "POST" }, token);
}

export function rejectProduct(productId: string, reason: string, token: string): Promise<ProductDTO> {
  return request<ProductDTO>(`/products/${encodeURIComponent(productId)}/reject`, {
    method: "POST",
    body: JSON.stringify({ reason }),
  }, token);
}

export function setProductQa(
  productId: string,
  body: { verdict: string; notes?: string | null },
  token: string
): Promise<ProductDTO> {
  return request<ProductDTO>(`/products/${encodeURIComponent(productId)}/qa`, {
    method: "POST",
    body: JSON.stringify(body),
  }, token);
}

export function verifyProductIdentity(
  productId: string,
  body: { identity_status: string; source_refs?: string | null; confidence?: number | null },
  token: string
): Promise<ProductDTO> {
  return request<ProductDTO>(`/products/${encodeURIComponent(productId)}/verify-identity`, {
    method: "POST",
    body: JSON.stringify(body),
  }, token);
}

export function getProductMutationLog(
  productId: string,
  token: string
): Promise<MutationLogDTO[]> {
  return request<MutationLogDTO[]>(
    `/products/${encodeURIComponent(productId)}/mutation-log`,
    {},
    token
  );
}

/** Mission B — Specialist Override.
 * specialist_id is NOT sent; backend derives operator from authenticated token only.
 */
export function createSpecialistOverride(
  body: {
    recommendation_id: string;
    case_id: string;
    action: string;
    reason: string;
    notes?: string;
  },
  token: string
): Promise<Record<string, unknown>> {
  return request<Record<string, unknown>>(
    "/specialist/overrides",
    { method: "POST", body: JSON.stringify(body) },
    token
  );
}

export function listOverridesByCase(
  caseId: string,
  token: string
): Promise<Record<string, unknown>[]> {
  return request<Record<string, unknown>[]>(
    `/specialist/overrides/case/${encodeURIComponent(caseId)}`,
    {},
    token
  );
}

/** Mission B — Feedback / Follow-up */
export function createFeedback(
  body: {
    case_id: string;
    source: string;
    outcome?: string;
    rating?: string;
    comment?: string;
    recommendation_id?: string;
    follow_up_at?: string;
  },
  token: string
): Promise<Record<string, unknown>> {
  return request<Record<string, unknown>>(
    "/specialist/feedback",
    { method: "POST", body: JSON.stringify(body) },
    token
  );
}

export function listFeedbackByCase(
  caseId: string,
  token: string
): Promise<Record<string, unknown>[]> {
  return request<Record<string, unknown>[]>(
    `/specialist/feedback/case/${encodeURIComponent(caseId)}`,
    {},
    token
  );
}


/** Admin-only reporting APIs used by the Accounting console. */
export function getSalesPeriod(
  kind: "today" | "week" | "month",
  adminToken: string
): Promise<SalesReportDTO> {
  return request<SalesReportDTO>(`/reports/sales/period/${kind}`, {}, adminToken);
}

export function getSalesRange(
  start: string,
  end: string,
  adminToken: string
): Promise<SalesReportDTO> {
  return request<SalesReportDTO>(
    `/reports/sales/range?start=${encodeURIComponent(start)}&end=${encodeURIComponent(end)}`,
    {},
    adminToken
  );
}

export function getFinancialSummary(
  start: string,
  end: string,
  adminToken: string
): Promise<FinancialSummaryDTO> {
  return request<FinancialSummaryDTO>(
    `/reports/financial?start=${encodeURIComponent(start)}&end=${encodeURIComponent(end)}`,
    {},
    adminToken
  );
}

export function getInventoryReport(adminToken: string): Promise<InventoryReportRow[]> {
  return request<InventoryReportRow[]>("/reports/inventory", {}, adminToken);
}

export function getLowStockReport(
  threshold: number,
  adminToken: string
): Promise<InventoryReportRow[]> {
  return request<InventoryReportRow[]>(
    `/reports/inventory/low-stock?threshold=${threshold}`,
    {},
    adminToken
  );
}

export function getStockMovements(
  adminToken: string,
  options: { productId?: string; movementType?: string; limit?: number; offset?: number } = {}
): Promise<StockMovementDTO[]> {
  const params = new URLSearchParams();
  if (options.productId) params.set("product_id", options.productId);
  if (options.movementType) params.set("movement_type", options.movementType);
  params.set("limit", String(options.limit ?? 100));
  params.set("offset", String(options.offset ?? 0));
  const suffix = params.toString();
  return request<StockMovementDTO[]>(
    `/inventory/movements${suffix ? `?${suffix}` : ""}`,
    {},
    adminToken
  );
}


/** Internal, read-only, synthetic-only Hair specialist preview. */
export function previewHairSpecialist(
  body: HairSpecialistPreviewRequest,
  adminToken: string,
): Promise<HairSpecialistPreviewResponse> {
  return request<HairSpecialistPreviewResponse>(
    "/hair/specialist-preview",
    { method: "POST", body: JSON.stringify(body) },
    adminToken,
  );
}

/** Stateless synthetic-only dialogue transition. */
export function runHairDialogueTurn(
  body: HairDialogueTurnRequest,
  internalToken: string,
): Promise<HairDialogueTurnResponse> {
  return request<HairDialogueTurnResponse>(
    "/hair/dialogue/turn",
    { method: "POST", body: JSON.stringify(body) },
    internalToken,
  );
}
