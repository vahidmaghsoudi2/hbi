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
**Progress (2026-12-12):**  
- Pure helpers updated: EMPTY uses `variant=""`, `size_value=0`, `size_unit=""`.  
- Hard-coded brand invention lists removed from `completeFromIntro`.  
- `fromProduct` no longer injects clear/50ml.  
- Full component body temporarily incomplete (tool size limit) — restore required before merge (see V1_1_NO_GUESS_DEFAULTS_PATCH.md).

**Value-add:** Protects Product Master integrity and DuplicateCheck honesty.  
**Risk if left:** Silent wrong identity records.

**Status:** PARTIAL (logic done; full file restore pending)

### 2. Governed Smart Completion (باکس تکمیل هوشمند)
**Progress:** Governance document added: `V1_1_SMART_COMPLETION_GOVERNANCE.md`  
Rules locked: suggestion-only, no invented data, source attribution required, never auto-create/activate, Product Line never inferred.

**Value-add:** Speeds operator work while protecting FACT integrity.  
**Risk if over-automated:** Operator trusts suggestion as truth.

**Status:** PARTIAL (rules documented; UI labelling still to implement after file restore)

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
Infrastructure present; end-to-end real-product readiness not fully proven.  
**Status:** PARTIAL

### 7. ProductProblemLink / consultation readiness
**Status:** OUT_OF_SCOPE (per V1.1)

## Immediate next actions
1. **Operator/PO:** Restore full `ProductIntakePanel.tsx` from master + apply the 3 surgical changes in `V1_1_NO_GUESS_DEFAULTS_PATCH.md`.
2. Add visible UI label «پیشنهاد — نیاز به تأیید اپراتور» on Smart Completion output.
3. After green build/tests, convert PR #685 from Draft to Ready.

## Non-goals of this branch
- No new templates / no SERUM_TREATMENT
- No automatic activation
- No ProductProblemLink work
- No Schema/API/Lifecycle mutation
- No parallel intake path
