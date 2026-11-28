# Hair Color Consultation — Benchmark Findings & Bijourka Evidence Inventory

**Date:** 2026-11-29  
**Project status:** Benchmark decision completed; Stage 3 (Bijourka Evidence Validation) remains active.  
**Canonical status and decisions:** Hair Color README on master. This document is supporting evidence/assessment, not a parallel roadmap.

## 1. Benchmark conclusion

The review of four benchmark examples is complete for the current decision. The objective was to identify architecture and governance patterns that may be useful to HBI, not to copy implementations or treat their claims as scientific validation.

| Benchmark | Observed pattern | Transferable principle | Evidence limitation |
|---|---|---|---|
| Hair Color Advisor — Daniel Fragoso | Portfolio-described conversational agent, deterministic colorimetry tools, API/streaming and client widgets | Keep deterministic computation separate from the AI dialogue layer; tool contracts should be testable | Public portfolio claims reviewed; source code was not found/audited in this pass |
| Huecut | Staged decision workflow; facts/content separated from UI/logic; provenance and deterministic recomputation patterns described in project materials | Explicit Facts/Unknown, source provenance, staged intake, explainable outputs, scenario/golden tests | Repository architecture/material reviewed; not an expert-validated color-chemistry source |
| Decision Readiness Sequencer | Small deterministic library for prioritizing questions using transparent heuristic inputs | Ask high-impact/irreversible/evidence-gap questions earlier; explain ordering; never convert unknown into guessed facts | Heuristic scores/weights are not scientifically validated and must not be transplanted as HBI risk metrics |
| Easy Hair Edit | Separate focused calculators; transparent arithmetic and limitations described on the website | Small, deterministic, independently testable tools; state limitations | Website claims/behavior reviewed; source code not audited |

### Benchmark decision

Selected architecture principles for HBI:
1. Separate conversational orchestration/AI from deterministic calculation and validation.
2. Represent facts, observations, claims, unknowns, assumptions, and recommendations as distinct types/statuses.
3. Attach source/provenance and applicability metadata to knowledge items.
4. Make question prioritization explainable; keep heuristic priority distinct from scientific risk.
5. Use scenario/golden tests and negative tests; fail closed when evidence or required fields are missing.
6. Keep the evidence gate independent from publication/runtime activation.

No benchmark implementation, score weights, or chemistry claims were adopted. Benchmark review is considered **closed for this decision** unless a new, specific question emerges.

## 2. Bijourka evidence status — what “not yet validated” means

The statement “specialist Bijourka knowledge is not yet validated” means the GitHub evidence record does not currently contain enough authoritative, product/market/version-specific source material and qualified specialist sign-off to activate specialist claims or rules. It does **not** mean the existing knowledge is proven wrong, nor that it is proven correct.

The current evidence review is preliminary and bounded:
- A catalog identity snapshot with 88 rows exists. It is catalog identity only; it does not establish formulas, safety, compatibility, performance, or outcomes.
- Retail listings and product pages may help identify products/labels or locate source leads. They are not, by themselves, adequate evidence for chemistry, safety, compatibility, performance, or professional rules.
- A manufacturer-associated public source lead (Emad Ara Products / Bijourka material) was located, but the retrieved public content did not provide sufficient product-specific technical documents for the claims being considered.
- A retailer/brand listing (Emper Kish) and other retail catalog listings were reviewed as identity leads. They do not independently establish manufacturer/formula/version or technical claims.
- A secondary article was excluded as an unverified source for specialist rules.
- No product-specific technical document adequate for validation and no specialist approval are recorded in this pass.

## 3. Source leads and their permitted use

| Source / lead | URL | Classification in this review | Permitted use / limitation |
|---|---|---|---|
| Hair Color Advisor portfolio | https://frogzdany.me/work/hair-color-advisor/ | Portfolio description; architecture claims, code not audited | Benchmark architecture patterns only |
| Huecut repository | https://github.com/SacitDev/huecut | Project source/docs reviewed | Architecture/testing/provenance patterns only; not specialist chemistry validation |
| Decision Readiness Sequencer | https://github.com/TheKingYouNeed/hairstyle-decision-readiness-sequencer | Small open-source code and tests reviewed | Explainable question-ordering pattern only; score is heuristic |
| Easy Hair Edit | https://easyhairedit.com/ | Public site/tool descriptions reviewed; code not audited | Transparent-tool pattern and limitation disclosure only |
| Emad Ara Products public channel/source lead | https://t.me/EmadAraProducts | Manufacturer-associated lead; retrieved material insufficient for product-specific validation | Locate original documents and confirm source/product/version; no claims activated |
| Emper Kish Bijourka listing | https://emperkish.com/ | Retail/brand catalog lead | Product identity/label lead only |
| Technolife product listings | https://www.technolife.ir/ | Retail listings | Identity/market-label leads only; not technical validation |
| Nariix retail listings | https://nariix.com/ | Retail listings | Cross-check identity/label only; not technical validation |
| AvinDaily secondary article (previously located) | https://avindaily.com/ | Secondary, unverified | Excluded from technical/chemistry evidence |

**Source quality note:** URLs are discovery leads and do not imply that the linked page currently contains or preserves the exact item reviewed. Source snapshots, exact product identifiers, market/version, claim-level links, and document dates must be captured during the next evidence-inventory pass.

## 4. Stage 3 work remaining — action sequence

1. Reconcile the 88-row catalog snapshot against source leads, preserving exact identifiers and recording naming/code conflicts; do not infer equivalence.
2. For each source/document candidate, record source owner/type, exact URL or file, capture date, product/market/version scope, claims it supports, claims it does not support, and any conflict.
3. Prioritize obtaining original manufacturer documents and product-specific technical information; retailer pages remain identity leads only.
4. Mark every claim as **supported / unsupported / conflicting / not yet assessed** with provenance. Unknown remains unknown.
5. Prepare a claim-level evidence packet for qualified specialist review; record reviewer identity/qualification, scope, date, decision, rationale, and unresolved limitations when supplied/authorized.
6. Only after explicit specialist validation may a knowledge item be considered for a separate PO-approved activation gate. This record itself activates nothing.

## 5. Explicit exclusions and safeguards

- No formulas, mixing/process instructions, application directions, or chemical rules are added here.
- No product equivalence is inferred from brand, shade labels, retailer descriptions, or similar names.
- No specialist advice, candidate recommendation, prediction, pilot, release, or real-customer-data handling is authorized.
- CI or software tests do not prove domain/scientific validity.
- This supporting record does not replace or create a parallel project roadmap; the current status and next action are maintained in the Hair Color README.

## 6. Traceability

- Primary project status: [Hair Color README](../README.md)
- Execution issue: [#652](https://github.com/vahidmaghsoudi2/hbi/issues/652)
- Technical/governance gates: [#657](https://github.com/vahidmaghsoudi2/hbi/issues/657)
- Synthetic implementation PR (Draft; not merged): [#656](https://github.com/vahidmaghsoudi2/hbi/pull/656)

