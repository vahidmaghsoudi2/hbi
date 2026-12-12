# V1.1 Homepage Readiness & Gap Matrix

**Date:** 2026-12-12  
**Authority:** سند مبنای ورود، شناسایی و تکمیل دانش محصولات پوستی گالری در HBI — V1.1  
**Branch purpose:** Align Homepage Product Intake with V1.1 governance (no-guess, explicit operator control, mandatory smart-complete as governed suggestion only).

## Status Legend
- READY: Fully aligned and usable under V1.1 rules
- PARTIAL: Present but has governance or maturity gaps
- BLOCKED: Not ready; requires prior work or PO decision
- OUT_OF_SCOPE: Explicitly deferred by V1.1

## Ordered Work Items (Value / Risk driven)

### 1. Eliminate invented defaults in identity draft (Priority 1 — START HERE)
**Current:** `EMPTY` hard-codes `variant: "clear"`, `size_value: 50`, `size_unit: "ml"`.  
`completeFromIntro` inherits these and also invents brands from hard-coded lists and category defaults.

**Value-add:**  
- Protects Product Master integrity.  
- Makes DuplicateCheck fingerprint honest.  
- Directly implements “هیچ داده‌ای از روی حدس ساخته نمی‌شود” and “UNKNOWN”.

**Risk if left:** Silent wrong identity records, future data-cleanup cost, wrong stock/recommendation linkage.

**Target change (minimal):**  
- `variant: ""`, `size_value: 0` (or null-safe), `size_unit: ""` in EMPTY.  
- In `completeFromIntro`: only fill fields that are actually extracted; leave others empty.  
- Remove or strictly gate hard-coded brand invention; prefer explicit brand marker or leave empty.  
- Category remains suggestion only; never becomes Product Line or scientific claim.

**Status after this PR series:** PARTIAL → closer to READY

### 2. Governed Smart Completion (باکس تکمیل هوشمند)
**Current:** `completeFromIntro` exists and is used. It is extractive in intent but still carries defaults and heuristic brand lists.

**Value-add:** Speeds operator work while preserving human review gate. Mandatory per V1.1 §7.

**Risk if over-automated:** Operator trusts suggestion as truth → FACT pollution.

**Target:** Suggestion-only, clearly labelled, never auto-creates or auto-approves product. Source attribution required for any persisted knowledge box.

### 3. Template selection (9 templates only)
**Current:** Exactly the 9 V1 templates are present. No SERUM_TREATMENT. Good.

**Status:** READY

### 4. Product Line explicit selection
**Current:** Explicit, never inferred. Good.

**Status:** READY

### 5. DuplicateCheck gate
**Current:** Fully wired. Good.

**Status:** READY

### 6. Evidence → QA → ProductKnowledge path + Read-back
**Current:** Infrastructure present; end-to-end real-product readiness and Read-back discipline not fully proven for Gallery scale.

**Status:** PARTIAL

### 7. ProductProblemLink / consultation readiness
**Status:** OUT_OF_SCOPE (per V1.1)

## Immediate next action on this branch
1. Minimal, surgical change to EMPTY + completeFromIntro (no schema, no API, no lifecycle change).
2. Add unit-testable pure helpers if missing.
3. UI note that suggested values are suggestions only.
4. Document the change in this matrix and in execution log.

## Non-goals of this branch
- No new templates
- No SERUM_TREATMENT
- No automatic activation
- No ProductProblemLink work
- No Schema/API/Lifecycle mutation
- No parallel intake path
