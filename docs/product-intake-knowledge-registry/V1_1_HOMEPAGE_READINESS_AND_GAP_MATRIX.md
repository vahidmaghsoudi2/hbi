# V1.1 Homepage Readiness & Gap Matrix

**Date:** 2026-12-12 (updated)  
**Authority:** سند مبنای ورود، شناسایی و تکمیل دانش محصولات پوستی گالری در HBI — V1.1  
**Branch:** `agent/grok/homepage-v1.1-alignment-no-guess-smart-complete/20261212`  
**PR:** #685 (Draft)

## Status Legend
- READY: Fully aligned and usable under V1.1 rules
- PARTIAL: Present but has governance or maturity gaps
- BLOCKED: Not ready; requires prior work or PO decision
- OUT_OF_SCOPE: Explicitly deferred by V1.1

## Ordered Work Items (Value / Risk driven)

### 1. Eliminate invented defaults in identity draft (Priority 1)
**Done on branch** (`fbd21752`):  
- EMPTY: `variant=""`, `size_value=0`, `size_unit=""`  
- Hard-coded brand invention lists removed  
- `fromProduct` no longer injects clear/50ml

**Value-add:** Protects Product Master integrity and DuplicateCheck honesty.  
**Status:** READY (on this branch)

### 2. Governed Smart Completion (باکس تکمیل هوشمند)
**Done on branch** (`2870c69a` + governance doc):  
- Rules documented in `V1_1_SMART_COMPLETION_GOVERNANCE.md`  
- UI labels: «فقط پیشنهاد» / «نیاز به تأیید اپراتور»  
- Post-complete message updated

**Value-add:** Speeds operator work while protecting FACT integrity.  
**Status:** READY (on this branch)

### 3. Template selection (9 templates only)
Exactly the 9 V1 templates. No SERUM_TREATMENT.  
**Status:** READY

### 4. Product Line explicit selection
Explicit, never inferred.  
**Status:** READY

### 5. DuplicateCheck gate
Fully wired.  
**Status:** READY

### 6. Evidence → QA → ProductKnowledge path + Read-back
Infrastructure present; end-to-end real-product readiness not fully proven for Gallery scale.  
**Status:** PARTIAL — next priority after PR merge/test

### 7. ProductProblemLink / consultation readiness
**Status:** OUT_OF_SCOPE (per V1.1)

## Immediate next actions
1. Local smoke-test of intake on Homepage (optional but recommended).
2. Convert PR #685 from Draft → Ready for Review after PO approval.
3. After merge: Evidence/Read-back discipline hardening.

## Non-goals of this branch
- No new templates / no SERUM_TREATMENT
- No automatic activation
- No ProductProblemLink work
- No Schema/API/Lifecycle mutation
- No parallel intake path
