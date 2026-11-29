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



## 7. Follow-up source discovery — 2026-11-30

A fresh source-discovery pass was performed after the initial inventory. These are leads and identity/catalog observations only; none is specialist validation.

| Source | Observation from current retrieval | Classification / permitted use | Validation limitation |
|---|---|---|---|
| Emad Ara Products public Telegram channel: https://t.me/s/EmadAraProducts | Public channel identifies itself as Emad Ara Products and includes posts tagged for Bijourka hair color and a Bijourka hair-color video post (observed in retrieved public page). | Manufacturer-associated source lead; use to locate original product material and confirm source/product identity. | Retrieved page did not provide product-specific technical instructions, formulation/version, safety/compatibility evidence, or qualified sign-off. |
| Emper Kish Bijourka brand listing: https://www.emperkperfumes.com/brands/bijourka/ | Listing shows Bijourka hair color, oxidant 6/9/12%, hair spray and mask product categories. | Retail/distribution catalog identity lead only. | Does not establish manufacturer, formula, exact market/version, compatibility, or specialist rules. |
| Technolife Bijourka product listings (examples): https://www.technolife.com/product-357426/ and https://www.technolife.com/product-357732/ | Retail pages list BI1 and BI5 shade identifiers, 100 ml and retail labeling/claims. | Retail identity/label cross-check only. | Listings are not manufacturer technical documents; shade equivalence or claims cannot be inferred. |
| Nariix listing example: https://nariix.com/ | Search result surfaced BI5 listing and retailer product attributes. | Retail identity lead only. | Exact product URL/source snapshot still needs capture; no technical validation. |

### Immediate evidence disposition
- **New authoritative technical documents found in this pass:** none.
- **Qualified specialist sign-off found:** none.
- **Catalog identity leads:** additional listing evidence for BI1/BI5 and product-category existence; does not resolve the 88-row reconciliation or naming/version conflicts.
- **Next execution task:** reconcile the existing 88-row catalog snapshot against these identity leads and record row-level match/conflict/unknown. Do not activate any rules or infer equivalence.


## 8. Row-level Bijourka catalog reconciliation — 2026-11-30

### Reconciliation method and limits

- Compared the repository's registered 88-row CSV snapshot against all four visible pages of Technolife's Bijourka brand listing (101 retailer listings in total; retrieved 2026-11-30): https://www.technolife.com/brand/bijourka
- This is a **retailer catalog identity cross-check**, not manufacturer validation. A code/100 ml match is only a catalog lead; it does not validate formula, composition, safety, shade result, compatibility, or use instructions.
- Code normalization used Persian-to-ASCII digits and separator normalization only for matching identifiers. Original snapshot identifiers and names are preserved in the table.
- Rows not found in the retrieved retailer listing are marked NOT-ASSESSED, not false or invalid. Duplicate/variant listings on the retailer site are not treated as distinct manufacturer editions.
- Source page 1: https://www.technolife.com/brand/bijourka ; page 2: https://www.technolife.com/brand/bijourka?page=2 ; page 3: https://www.technolife.com/brand/bijourka?page=3 ; page 4: https://www.technolife.com/brand/bijourka?page=4

### Result

- Snapshot rows processed: 88 (expected 88).
- Rows with a retailer code/100 ml identity lead: 70.
- Rows without a direct listing match in the retrieved pages: 18.
- Explicit naming discrepancies observed: BI.3 (retailer: «مسی»; snapshot: «سولار مسی»), BI.5 (retailer: «سربی»; snapshot: «سربی سرامیکی»), and 6.45 (retailer: «بلوند ماهگونی تیره»; snapshot: «بلوند مسی آلبالویی تیره»). These are retained as conflicts/label differences; no equivalence or correction is inferred.
- The retailer pages show products as unavailable at retrieval time; availability is not used as evidence of catalog validity.

### Row-by-row register

| # | Snapshot series | Snapshot code | Snapshot label | Retailer cross-check | Disposition |
|---:|---|---|---|---|---|
| 1 | طبیعی | ۱ | مشکی | NOT-ASSESSED | No direct row-level match established in retrieved Technolife pages |
| 2 | طبیعی | ۲ | قهوه ای خیلی تیره | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 3 | طبیعی | ۳ | قهوه ای تیره | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 4 | طبیعی | ۴ | قهوه ای | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 5 | طبیعی | ۵ | قهوه ای روشن | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 6 | طبیعی | ۶ | بلوند تیره | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 7 | طبیعی | ۷ | بلوند | NOT-ASSESSED | No direct row-level match established in retrieved Technolife pages |
| 8 | طبیعی | ۸ | بلوند روشن | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 9 | طبیعی | ۹ | بلوند خیلی روشن | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 10 | طبیعی | ۱۰ | بلوند خیلی خیلی روشن | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 11 | طبیعی اکسترا | +۰۵ | قهوه ای روشن اکسترا | NOT-ASSESSED | No direct row-level match established in retrieved Technolife pages |
| 12 | طبیعی اکسترا | +۰۶ | بلوند تیره اکسترا | NOT-ASSESSED | No direct row-level match established in retrieved Technolife pages |
| 13 | طبیعی اکسترا | +۰۷ | بلوند اکسترا | NOT-ASSESSED | No direct row-level match established in retrieved Technolife pages |
| 14 | طبیعی اکسترا | +۰۸ | بلوند روشن اکسترا | NOT-ASSESSED | No direct row-level match established in retrieved Technolife pages |
| 15 | طبیعی اکسترا | +۰۹ | بلوند خیلی روشن اکسترا | NOT-ASSESSED | No direct row-level match established in retrieved Technolife pages |
| 16 | خاکستری | ۱.۱ | مشکی پر کلاغی | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 17 | خاکستری | ۴.۱ | قهوه ای خاکستری | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 18 | خاکستری | ۵.۱ | قهوه ای خاکستری روشن | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 19 | خاکستری | ۶.۱ | بلوند خاکستری تیره | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 20 | خاکستری | ۷.۱ | بلوند خاکستری متوسط | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 21 | خاکستری | ۸.۱ | بلوند خاکستری روشن | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 22 | خاکستری | ۹.۱ | بلوند خاکستری خیلی روشن | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 23 | خاکستری | ۱۰.۱ | بلوند نقره ای | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 24 | دودی | ۶.۲ | بلوند دودی تیره | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 25 | دودی | ۷.۲ | بلوند دودی متوسط | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 26 | دودی | ۸.۲ | بلوند دودی روشن | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 27 | دودی | ۹.۲ | بلوند دودی خیلی روشن | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 28 | دودی | ۱۰.۲ | بلوند دودی نقره ای | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 29 | زیتونی | ۵.۳ | قهوه ای زیتونی روشن | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 30 | زیتونی | ۶.۳ | بلوند زیتونی تیره | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 31 | زیتونی | ۷.۳ | بلوند زیتونی متوسط | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 32 | زیتونی | ۸.۳ | بلوند زیتونی روشن | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 33 | زیتونی | ۹.۳ | بلوند زیتونی خیلی روشن | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 34 | زیتونی | ۱۰.۳ | بلوند زیتونی پلاتینه | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 35 | طلایی | ۵.۵ | قهوه ای طلایی روشن | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 36 | طلایی | ۶.۵ | بلوند طلایی تیره | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 37 | طلایی | ۷.۵ | بلوند طلایی متوسط | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 38 | طلایی | ۸.۵ | بلوند طلایی | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 39 | طلایی | ۹.۵ | بلوند طلایی روشن | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 40 | طلایی | ۱۰.۵ | بلوند طلایی خیلی خیلی روشن | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 41 | بژ | ۷.۳۱ | بلوند بژ متوسط | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 42 | بژ | ۸.۳۱ | بلوند بژ روشن | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 43 | بژ | ۹.۳۱ | بلوند بژ خیلی روشن | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 44 | بژ | ۱۰.۳۱ | بلوند بژ خیلی خیلی روشن | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 45 | نسکافه ای | ۶.۷ | بلوند نسکافه ای تیره | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 46 | نسکافه ای | ۷.۷ | بلوند نسکافه ای | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 47 | نسکافه ای | ۸.۷ | بلوند نسکافه ای روشن | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 48 | نسکافه ای | ۹.۷ | بلوند نسکافه ای خیلی روشن | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 49 | آلبالویی | ۵.۶ | آلبالویی تیره | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 50 | آلبالویی | ۶.۶ | آلبالویی | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 51 | آلبالویی | ۷.۶ | آلبالویی روشن | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 52 | شکلاتی | ۵.۵۳ | قهوه ای کاکائویی متوسط | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 53 | شکلاتی | ۶.۵۳ | قهوه ای کاکائویی روشن | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 54 | شکلاتی | ۷.۵۳ | بلوند کاکائویی متوسط | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 55 | شکلاتی | ۸.۵۳ | بلوند کاکائویی روشن | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 56 | عسلی | ۶.۵۴ | عسلی تیره | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 57 | عسلی | ۷.۵۴ | عسلی متوسط | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 58 | عسلی | ۸.۵۴ | عسلی روشن | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 59 | فندقی | ۵.۶۵ | قهوه ای فندقی روشن | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 60 | فندقی | ۶.۶۵ | بلوند فندقی تیره | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 61 | فندقی | ۷.۶۵ | بلوند فندقی متوسط | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 62 | فندقی | ۸.۶۵ | بلوند فندقی روشن | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 63 | شرابی | ۴.۲۰ | شرابی تیره | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 64 | شرابی | ۵.۲۰ | شرابی متوسط | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 65 | شرابی | ۶.۲۰ | شرابی روشن | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 66 | شرابی | ۷.۲۰ | شرابی خیلی روشن | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 67 | قرمز | ۵.۶۲ | بلوطی | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 68 | قرمز | ۶.۴۵ | بلوند مسی آلبالویی تیره | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation; retailer label «بلوند ماهگونی تیره» differs from snapshot «بلوند مسی آلبالویی تیره» |
| 69 | قرمز | ۶.۴۶ | بلوند مسی قرمز تیره | NOT-ASSESSED | No direct row-level match established in retrieved Technolife pages |
| 70 | قرمز | RE.7 | قرمز آتشی روشن | NOT-ASSESSED | No direct row-level match established in retrieved Technolife pages |
| 71 | عروسکی | ۸.۵۶ | مینیاتوری- ضد زردی | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 72 | عروسکی | ۸.۵۷ | کنفی عروسکی | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 73 | عروسکی | ۸.۵۳۱ | بژ عروسکی | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 74 | بیسکویتی | ۶.۷۳ | قهوه ای بیسکویتی تیره | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 75 | بیسکویتی | ۸.۷۳ | قهوه ای بیسکویتی روشن | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 76 | کاپوچینو | ۶.۷۵ | بلوند کاپوچینوی متوسط | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 77 | کاپوچینو | ۸.۷۵ | بلوند کاپوچینوی خیلی روشن | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 78 | ترکیبی | BI.1 | عنابی | NOT-ASSESSED | No direct row-level match established in retrieved Technolife pages |
| 79 | ترکیبی | BI.2 | غروب آفتاب | NOT-ASSESSED | No direct row-level match established in retrieved Technolife pages |
| 80 | ترکیبی | BI.3 | سولار مسی | NOT-ASSESSED | No direct row-level match established in retrieved Technolife pages |
| 81 | ترکیبی | BI.4 | پوست پیازی | NOT-ASSESSED | No direct row-level match established in retrieved Technolife pages |
| 82 | ترکیبی | BI.5 | سربی سرامیکی | NOT-ASSESSED | No direct row-level match established in retrieved Technolife pages |
| 83 | ترکیبی | BI.6 | پاستل | NOT-ASSESSED | No direct row-level match established in retrieved Technolife pages |
| 84 | ترکیبی | BI.7 | صورتی کوارتز | NOT-ASSESSED | No direct row-level match established in retrieved Technolife pages |
| 85 | ترکیبی | BI.8 | شامپاینی | NOT-ASSESSED | No direct row-level match established in retrieved Technolife pages |
| 86 | واریاسیون | ۰۰۰ | روشن کننده | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 87 | واریاسیون | ۰۰۲ | واریاسیون سبز- ضد قرمزی | CATALOG-LEAD-MATCH | Technolife brand listing: code/100ml identity lead; retailer-only, not manufacturer validation |
| 88 | واریاسیون | ۰۰۴ | واریاسیون نقره ای | NOT-ASSESSED | No direct row-level match established in retrieved Technolife pages |

### Stage 3 disposition

This pass establishes a traceable retailer identity cross-check for the rows marked above and isolates label discrepancies. It does not close Stage 3. Next evidence work is to obtain primary manufacturer-issued catalog/technical documents with edition/version and exact product identifiers, then prepare claim-level items for qualified specialist review. No specialist rule or product equivalence is activated.


## 7. Executed 88-row catalog crosswalk — 2026-11-30

- Parsed the repository's canonical Bijourka CSV snapshot (88 records; source artifact SHA recorded in master manifest) and generated a row-preserving crosswalk with the original brand, series, shade-code, and shade-name fields.
- Crosswalk file: `catalog/bijourka-88-row-source-crosswalk-2026-11-30.csv` (88 rows; 22 code matches against the codes explicitly visible in the returned Technolife listing excerpt).
- Cross-check source reviewed: Technolife Bijourka listing, https://www.technolife.com/brand/bijourka — search excerpt reports 101 listings and explicitly displays a subset of BI codes and shade codes. A Nariix listing excerpt independently displays some slash-format shade identifiers: https://nariix.com/.
- Crosswalk match means **code visible in the retrieved marketplace excerpt only**; it does not certify manufacturer identity, technical content, formulation, or product version. `NOT_VISIBLE_IN_EXCERPT` means not surfaced in that excerpt, not absent from the marketplace or catalog.
- This is a completed first-pass reconciliation artifact, not a full 88-row external-source audit. All 88 canonical rows are preserved; only 22 have a code explicitly surfaced in the returned listing excerpt. No chemistry/technical claims are inferred.
