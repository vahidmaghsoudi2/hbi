/**
 * HBI Frontend API contracts — aligned with backend HEAD.
 * Source of Truth: FastAPI routers + app/interface/dto.py
 * Do not invent endpoints or fields not present on the backend.
 */

/** POST /api/v1/auth/pilot-token response (backend TokenPair) */
export interface TokenPair {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

/** POST /api/v1/auth/pilot-token body */
export interface PilotTokenRequest {
  customer_id: string;
}

/** POST /api/v1/cases/ body — backend CaseCreateRequest */
export interface CaseCreateRequest {
  customer_id: string;
  case_type?: string;
}

/** Case response */
export interface CaseDTO {
  case_id: string;
  customer_id: string;
  case_type?: string;
  [key: string]: unknown;
}

/** Structured data owned by one skin consultation visit. */
export interface SkinConsultationContext {
  affected_areas: string[];
  duration?: string | null;
  severity?: number | null;
  aggravating_factors: string[];
  current_products: string[];
  notes?: string | null;
}

/**
 * POST /api/v1/recommendations/generate body
 * concerns belong here (customer_profile), NOT on CaseCreateRequest.
 */
export interface RecommendationRequest {
  case_id: string;
  customer_profile?: {
    concerns?: string | string[];
    [key: string]: unknown;
  };
}

/**
 * Recommendation response — backend RecommendationDTO / AD-3.
 * Frontend may ignore optional fields but must not reject them.
 */
export interface RecommendationDTO {
  recommendation_id: string;
  case_id: string;
  product_id: string;
  need_match_score?: number | null;
  eligibility_status?: string | null;
  ranking_score?: number | null;
  ranking_reasons?: string | null;
  final_score?: number | null;
  confidence?: number | null;
  eligibility?: string | null;
  reasoning?: string | null;
  evidence_score?: number | null;
  evidence_refs?: unknown[] | null;
  warnings?: unknown[] | null;
  pk_completeness?: ProductKnowledgeCompletenessDTO | null;
  exclusion_reasons?: string[] | null;
  availability?: string | null;
  price?: number | null;
}

/** Public product listing item */
export interface ProductDTO {
  product_id: string;
  brand: string;
  product_name: string;
  identity_status: string;
  qa_verdict: string;
  /** Read-only lifecycle state returned by Product Review API. */
  status: string;
  /** Operator classification; null is preserved for legacy products. */
  product_line?: string | null;
  variant?: string | null;
  size_value?: number | null;
  size_unit?: string | null;
  [key: string]: unknown;
}

/** Customer intake request (POST /api/v1/customers/intake) */
export interface CustomerSearchResult {
  customer_id: string;
  name: string;
  family_name?: string | null;
  mobile?: string | null;
  concerns?: string | null;
  skin_profile?: string | null;
  created_at?: string | null;
  updated_at?: string | null;
}

/** POST /api/v1/customers/intake request */
export interface CustomerIntakeRequest {
  name: string;
  family_name?: string;
  mobile?: string;
  concerns?: string;
  skin_profile?: unknown;
  guest?: boolean;
  case_type?: string;
  open_case?: boolean;
}

/** Guest create */
export interface GuestCreateRequest {
  name?: string;
  mobile?: string;
  [key: string]: unknown;
}

/** Sale create */
export interface SaleCreateRequest {
  customer_id?: string | null;
  items?: Array<{ product_id?: string; quantity?: number; recommendation_id?: string | null }>;
  [key: string]: unknown;
}

/** Sale DTO */
export interface SaleDTO {
  sale_id: string;
  customer_id?: string;
  [key: string]: unknown;
}

/** POST /api/v1/products/ body — matches backend ProductCreate */
export interface ProductCreateRequest {
  /** Omit for system-generated IDs; supplied legacy IDs remain supported. */
  product_id?: string;
  brand: string;
  product_name: string;
  product_line: string;
  variant?: string | null;
  size_value?: number | null;
  size_unit?: string | null;
  barcode_gtin?: string | null;
  market_region?: string | null;
  country_of_origin?: string | null;
  packaging_version?: string | null;
  knowledge_use_cases?: string | null;
  knowledge_evidence_claim?: string | null;
  knowledge_evidence_source_reference?: string | null;
  /** WP-01: after POSSIBLE_MATCH + operator decision=NEW */
  duplicate_check_id?: string | null;
}

/** PATCH /api/v1/products/{id} — matches backend ProductUpdate */
export interface ProductUpdateRequest {
  brand?: string | null;
  product_name?: string | null;
  variant?: string | null;
  size_value?: number | null;
  size_unit?: string | null;
  barcode_gtin?: string | null;
  market_region?: string | null;
  country_of_origin?: string | null;
  packaging_version?: string | null;
  product_line?: string | null;
}

/** POST /api/v1/products/duplicate-check/ — identity payload */
export interface DuplicateCheckRequest {
  product_id?: string | null;
  barcode_gtin?: string | null;
  brand?: string | null;
  product_name?: string | null;
  variant?: string | null;
  size_value?: number | null;
  size_unit?: string | null;
  market_region?: string | null;
  packaging_version?: string | null;
}

export interface DuplicateCheckCandidate {
  product_id: string;
  brand?: string | null;
  product_name?: string | null;
  variant?: string | null;
  size_value?: number | null;
  size_unit?: string | null;
  packaging_version?: string | null;
  result?: string;
  match_tier?: string;
  conflicting_fields?: string[];
}

/** Response of POST /api/v1/products/duplicate-check/ */
export interface DuplicateCheckResponse {
  check_id: string;
  result: "NEW" | "POSSIBLE_MATCH" | "EXISTING" | string;
  reason?: string;
  candidates?: DuplicateCheckCandidate[];
  naming_reference?: Array<Record<string, unknown>>;
  operator_decision_required?: boolean;
  provenance?: Record<string, unknown>;
}

/** POST /api/v1/products/duplicate-check/audit/{check_id}/decision */
export interface DuplicateCheckOperatorDecisionRequest {
  decision: "NEW" | "EXISTING" | "RENAME" | string;
  selected_product_id?: string | null;
  final_product_name?: string | null;
  reason?: string | null;
}

export interface DuplicateCheckOperatorDecisionResponse {
  check_id: string;
  result?: string;
  operator_decision?: Record<string, unknown> | null;
  [key: string]: unknown;
}

/** Admin reporting contracts used by AccountingHomePage. */
export interface SalesReportDTO {
  start: string;
  end: string;
  sale_count: number;
  revenue_usd: number;
  revenue_irr: number;
  revenue_toman: number;
  sales?: Array<Record<string, unknown>>;
}

export interface InventoryReportRow {
  inventory_id: string;
  product_id: string;
  category_id?: string | null;
  quantity_available: number;
  quantity_reserved: number;
  stock_status: string;
  purchase_price_usd?: number | null;
  sale_price_usd?: number | null;
  purchase_price_toman?: number | null;
  sale_price_toman?: number | null;
  price_fx_rate_usd_to_irr?: number | null;
  inventory_value_usd?: number | null;
  inventory_value_irr?: number | null;
  inventory_value_toman?: number | null;
  inventory_value_basis?: string;
}

export interface FinancialSummaryDTO {
  start: string;
  end: string;
  revenue_usd: number;
  revenue_irr: number;
  revenue_toman: number;
  returns_usd: number;
  returns_irr: number;
  returns_toman: number;
  net_revenue_usd: number;
  net_revenue_irr: number;
  net_revenue_toman: number;
  return_count: number;
  sale_count: number;
  discounts?: { status: string; reason?: string };
  cogs?: { status: string; reason?: string };
  gross_profit?: { status: string; reason?: string };
}

export interface StockMovementDTO {
  movement_id: string;
  product_id: string;
  inventory_id?: string | null;
  movement_type: string;
  quantity_delta: number;
  quantity_after: number;
  amount_usd?: number | null;
  amount_irr?: number | null;
  amount_toman?: number | null;
  fx_rate_usd_to_irr?: number | null;
  reference_type?: string | null;
  reference_id?: string | null;
  note?: string | null;
  created_at?: string | null;
}

export interface EvidenceDTO {
  evidence_id: string;
  product_id: string;
  claim?: string | null;
  field?: string | null;
  claim_type?: string | null;
  qa_status?: string | null;
  conflict_status?: string | null;
  source_type?: string | null;
  source_reference?: string | null;
  evidence_status?: string | null;
  [key: string]: unknown;
}

export interface MutationLogDTO {
  id?: string | number | null;
  action?: string | null;
  actor_id?: string | null;
  actor_role?: string | null;
  target_id?: string | null;
  resulting_state?: string | null;
  reason?: string | null;
  before?: unknown;
  after?: unknown;
  created_at?: string | null;
  [key: string]: unknown;
}


/** POST /api/v1/products/{id}/research-draft — source-traceable assertion. */
export interface ResearchAssertionRequest {
  claim: string;
  source_type: string;
  source_reference: string;
  claim_type?: string;
  field?: string;
  source_date?: string;
  evidence_strength?: string;
  market_region?: string;
  notes?: string;
}


/** GET /api/v1/evidence/knowledge/{product_id} — read-only aggregate. */
export interface ProductKnowledgeDTO {
  product_knowledge_id: string;
  product_id: string;
  ingredients?: string | null;
  ingredient_roles?: string | null;
  other_attributes?: string | null;
  domain_evidence_status?: string | null;
  claimed_benefits?: string | null;
  known_use_cases?: string | null;
  contraindications?: string | null;
  usage_instructions?: string | null;
  manufacturer_claims?: string | null;
  evidence_refs?: string | null;
  evidence_status?: string | null;
  knowledge_confidence?: number | null;
  created_at?: string | null;
  updated_at?: string | null;
}


export interface ProductKnowledgeCompletenessDTO {
  status: "complete" | "partial";
  missing_domains: string[];
  incomplete_domains: Array<{ field: string; status: string }>;
  contraindications_unreviewed: boolean;
  pk_record_missing: boolean;
  domain_report: Array<{ field: string; label: string; status: string; message: string }>;
}

/** Stateless synthetic-only dialogue transition. */
export interface HairDialogueState {
  case_id: string;
  case_version: string;
  goal_version: string;
  active_proposal_id: string | null;
  active_proposal_case_version: string | null;
  active_proposal_goal_version: string | null;
  rejected_proposal_ids: string[];
  client_decision: "NONE" | "ACCEPTED" | "REJECTED";
  execution_consent_for_proposal_id: string | null;
}
export type HairDialogueAction =
  | "ANSWER_QUESTION"
  | "ATTACH_PROPOSAL"
  | "ACCEPT_PROPOSAL"
  | "RECORD_EXECUTION_CONSENT"
  | "CHANGE_GOAL";
export interface HairDialogueTurnRequest {
  action: HairDialogueAction;
  state: HairDialogueState;
  question_code?: "STATUS_REASON" | "MISSING_DATA" | "PROCESS_LIMIT";
  answer_code?: "STATUS_REASON" | "MISSING_DATA" | "PROCESS_LIMIT";
  proposal_id?: string;
  explicit_consent?: boolean;
  new_goal_version?: string;
}
export interface HairDialogueTurnResponse {
  action: HairDialogueAction;
  state: HairDialogueState;
  result: Record<string, unknown>;
  recommendation: null;
  display_allowed: false;
  client_visible: false;
  persistence: "COMPUTED_ONLY";
}

/** Read-only synthetic specialist preview. */
export interface HairSpecialistPreviewRequest {
  case_id: string;
  case_version: string;
  goal_version: string;
  service_kind: string;
  catalog_identity: {
    brand: string;
    series: string;
    shade_number: string;
    shade_name: string;
    product_specification?: string | null;
    product_volume?: string | null;
  };
}
export interface HairSpecialistPreviewResponse {
  view_version: string;
  audience: string;
  data_class: string;
  case: { case_id: string; case_version: string; goal_version: string; service_kind: string };
  decision: { status: string; reason_code?: string | null; summary_fa: string; recommendation: null; display_allowed: false; client_visible: false };
  evidence: Array<{ evidence_id: string; source_type: string; source_reference: string; qa_status: string }>;
  lineage: {
    run_id: string; knowledge_package_id: string; knowledge_package_version: string;
    rule_id: string; rule_version: string; snapshot_id: string; content_sha256: string;
    engine_version: string; dependencies: Array<{ kind: string; dependency_id: string; version: string }>;
    persistence: string;
  };
  review_controls: { specialist_review_required_by_this_slice: boolean; specialist_review_recorded: boolean; acceptance_inherited: boolean; execution_consent_inherited: boolean; available_actions: string[] };
  limitations: string[];
}


/** GET /api/v1/recommendations/case/{case_id}/consultation-output */
export interface ConsultationOutputDTO {
  case_id: string;
  case_type?: string | null;
  consultation_context: SkinConsultationContext | null;
  consultation_context_status: "PRESENT" | "NOT_RECORDED";
  recommendation_status: "RECOMMENDATIONS_AVAILABLE" | "NO_ELIGIBLE_RECOMMENDATION";
  recommendation_count: number;
  recommendations: Array<{
    recommendation_id: string;
    product_id: string;
    brand?: string | null;
    product_name?: string | null;
    eligibility_status: "ELIGIBLE";
    need_match_score?: number | null;
    evidence_score?: number | null;
    ranking_score?: number | null;
    warnings: unknown[];
  }>;
  generated_from: string;
  computed_only: boolean;
}

/** GET /api/v1/recommendations/case/{case_id}/suitability/{problem_id} */
export interface ExplainableSuitabilityDTO {
  problem_id: string;
  problem_map_version: string;
  evaluation_mode: "EXPLAINABLE_HUMAN_REVIEW_ONLY";
  computed_only: boolean;
  recommendation_eligible: false;
  candidate_count: number;
  excluded_integrity_count: number;
  empty_result_reason?: string | null;
  candidates: Array<{
    link_id: string;
    product_id: string;
    brand: string;
    product_name: string;
    evidence_id: string;
    evidence_claim: string;
    evidence_source_reference: string;
    relationship_status: "CANDIDATE";
    suitability_status: "BLOCKED" | "HUMAN_REVIEW_REQUIRED";
    product_gate_blockers: string[];
    explanations: string[];
    recommendation_eligible: false;
  }>;
}
