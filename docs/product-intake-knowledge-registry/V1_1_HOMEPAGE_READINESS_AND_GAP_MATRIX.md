# V1.1 Homepage Readiness & Gap Matrix

**Date:** 2026-12-12 (phase close)  
**Branch:** `agent/grok/homepage-v1.1-alignment-no-guess-smart-complete/20261212`  
**PR:** #685

## Status Legend
- READY · PARTIAL · BLOCKED · OUT_OF_SCOPE

## Work items

| # | Item | Status | Commit / note |
|---|------|--------|----------------|
| 1 | No invented identity defaults | READY | `fbd21752` |
| 2 | Smart Completion suggestion-only UI + rules | READY | `2870c69a` + governance doc |
| 3 | 9 templates only (no SERUM_TREATMENT) | READY | pre-existing |
| 4 | Explicit Product Line | READY | pre-existing |
| 5 | DuplicateCheck gate | READY | pre-existing |
| 6 | Evidence + Read-back discipline | READY on Homepage path | `259a4e8e` + `V1_1_EVIDENCE_READBACK_GOVERNANCE.md` |
| 7 | ProductProblemLink | OUT_OF_SCOPE | per V1.1 |

## Phase result

Homepage intake path is aligned with V1.1 for:
- identity without guess
- governed smart completion
- Evidence write with source
- Read-back list showing claim_type
- FACT warning

Remaining after merge (not blocking this PR):
- broader Gallery-scale operational proof of Evidence→ProductKnowledge
- PO decision to Ready/merge PR #685

## Non-goals (respected)
No new templates · no SERUM_TREATMENT · no auto-activation · no schema/API/lifecycle change · no parallel intake path
