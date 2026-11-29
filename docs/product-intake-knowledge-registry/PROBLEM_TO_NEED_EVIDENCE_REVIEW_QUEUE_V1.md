# Problem-to-Need Evidence Review Queue V1

**Status:** CONTROLLED REVIEW WORKING ARTIFACT — NOT AN ACCEPTANCE REGISTER  
**Branch:** `fix/consultation-market-neutral-20261128`  
**Source list:** `SKIN_PROBLEM_SPACE_MAP_V0.1.md` (owner-designated P01–P61 reference list)  
**Companion records:** `SKIN_PROBLEM_BANK_WORKING_RECORDS.md`, `SKIN_PROBLEM_BANK_CONSOLIDATED_REFERENCE.md`, `PRODUCT_INTAKE_SOURCE_RETIREMENT_REGISTER.md`  
**Purpose:** Convert the existing Problem Bank's recorded UNKNOWNs and review dispositions into a bounded, auditable evidence-intake queue before any Problem-to-Need proposal is submitted.

## 1. Authority and non-effects

This queue is an evidence-work planning artifact. It does not change the owner-designated P01–P61 list, accept a Problem, create a Need, establish clinical validity, authorize treatment, approve a product relationship, or enable RecommendationService.

The following distinctions are mandatory:

- Map placement is a structural reference, not medical validation.
- A Problem Bank status such as `Identified`, `Scoped`, `Mapped`, or `needs_review` is not `Accepted`.
- A source that describes a condition does not, by itself, prove that the condition is an HBI Need.
- A canonical Need's existence in `CANONICAL_NEEDS` proves only that it is in the controlled software vocabulary. It does not prove that a particular P-code maps to it.
- A reviewer-confirmed mapping is not PO acceptance. A PO-accepted mapping is still not Need acceptance, ProductProblemLink `SUPPORTED`, product activation, or recommendation eligibility.

The mapping registry must remain empty of speculative mappings. Do not populate it by matching similar words, shelf labels, product marketing language, or assumed treatment intent.

## 2. Current implementation boundary

The mapping workflow on this branch has:
- immutable, versioned `ProblemNeedMapping` proposal records;
- a separate append-only reviewer/PO decision ledger;
- exact P-code source-reference validation;
- controlled Need target validation;
- current-version, role, idempotency, and terminal-PO-state checks;
- structural candidate blockers;
- no automatic bridge into RecommendationService.

The service currently accepts a non-empty `evidence_reference` as a proposal locator. That field is not itself proof that the cited material is authoritative or sufficient. Therefore, a proposal must not be submitted merely because a citation string can be entered. Evidence admissibility and claim-level review must happen first and be recorded in the evidence packet described below.

## 3. Evidence packet required before a proposal

Each P-code considered for mapping must have a separate evidence packet. A packet is complete only when it contains all of the following:

| Field | Required content |
|---|---|
| P-code and exact source locator | Exact `SKIN_PROBLEM_SPACE_MAP_V0.1.md#Pxx` locator and source Map version |
| Working-record locator | Exact section/record in `SKIN_PROBLEM_BANK_WORKING_RECORDS.md`, or explicit statement that no item-specific working record exists |
| Source identity | Publisher/organization, authors where available, title, stable URL or DOI, publication/version date |
| Source quality | Guideline/consensus, systematic review, peer-reviewed primary study, official public-health source, or other explicitly justified class |
| Claim supported | One narrow statement the source actually supports; no extrapolation from a broad abstract |
| Exact evidence location | Page, section, table, recommendation number, or short excerpt locator sufficient for an independent reviewer to find the support |
| Mapping relevance | Explanation of why the source informs the Problem definition/boundary or the proposed Need relationship |
| Limitations | Population, setting, severity, terminology, uncertainty, conflicts, and any scope mismatch |
| Reviewer conclusion | `SUFFICIENT`, `INSUFFICIENT`, or `CONFLICTING`, with a reason; no silent default |
| Evidence owner | Named accountable role/person and the review actor responsible for packet preparation |

### Source handling rules

1. Prefer current professional guidelines, consensus statements, systematic reviews, and authoritative public-health or dermatology sources for definitions, boundaries, and safety context.
2. Use peer-reviewed primary research only for a claim that the study design and population can actually support.
3. Manufacturer pages may support product identity, ingredients, directions, and manufacturer-stated cosmetic claims. They do not establish clinical classification of a P-code or prove a Problem-to-Need mapping.
4. Retail pages, SEO articles, influencer content, forums, and unsourced summaries may be leads only; they are not sufficient evidence for mapping acceptance.
5. Record publication/version and access details. If sources disagree or are not current, preserve the conflict and defer the mapping.
6. Do not copy broad clinical recommendations into a cosmetic retail consultation rule. The HBI use boundary and referral limits must be stated separately.
7. Do not treat a source's mention of a treatment or ingredient as evidence that a product in HBI's six-product operational scope is suitable.

This packet standard is an evidence-intake control for this workstream. It does not substitute for independent clinical, legal, or PO review.

## 4. Initial review queue

The following ordering prioritizes source clarity and structural reviewability. It is not a declaration that any item is ready, accepted, or mapped.

| Priority | P-code(s) | Current recorded position | Required evidence/review work | Current mapping disposition |
|---|---|---|---|---|
| A1 | P03 | Problem/presentation in S02; Working Records mark `needs_review`, Accepted=no, operational status undetermined | Define the operational boundary between oiliness and seborrhoea; source-backed definition; customer-language gap; safety/referral boundaries; assess whether a canonical Need is actually justified | Evidence intake only; no proposal yet |
| A1 | P05 | Independent S01 Problem/presentation; Scoped/Identified but Accepted=no; PO-confirmed boundary; not to be merged with P01 | Preserve independence; source-backed definition and limits; clarify customer-facing description and safety/referral handling | Evidence intake only; no proposal yet |
| A1 | P07 | Manifestation with independent ID; relationship to P01 explicitly UNKNOWN / NOT VERIFIED | Obtain direct evidence for its boundary and relation to P01; distinguish fissuring/cracking from wounds or other presentations; document referral limits | Evidence intake only; no proposal yet |
| A1 | P15 | Problem/follicular presentation in S03; `needs_review`, Accepted=no | Define the operational boundary and evidence; distinguish from P14 without assuming equivalence; record safety/referral limits | Evidence intake only; no proposal yet |
| A2 | P17 | Problem/presentation in S04; Identified, Accepted=no, operational status undetermined | Define the boundary of hyperpigmentation/dark spots; distinguish parent presentation from P18 clinical condition and P19 sequela; document evidence and referral limits | Hold until evidence packet and independent review |
| A2 | P20 | Problem/presentation in S04; evidence boundary explicitly retained; Accepted=no | Resolve only with independent evidence for the presentation and boundary; preserve UNKNOWN if evidence does not support a safe HBI scope | Hold; evidence boundary remains |
| A2 | P24 | Persistent redness; Map placement only; Working Records state operational definition UNKNOWN and Accepted=no | Establish whether a stable presenting-problem definition is defensible; distinguish P25 signal and P26 clinical condition; establish safety/referral boundaries | Hold; definition and evidence unresolved |
| A2 | P33 | Unspecified rash; unresolved presenting Problem; Accepted=no | Determine whether a non-diagnostic customer-presenting boundary can be stated safely; no diagnosis inference; establish when referral is required | Hold; unresolved |
| A3 | P08 | Acne parent presentation in S03; `needs_review`, Accepted=no | Independent definition/boundaries, current evidence, permitted response limits, safety/referral, HBI relevance | Hold for independent review |
| A3 | P09–P11 | Child/related manifestations/subtypes of P08; each Accepted=no | Require subtype-specific evidence and an explicit boundary for each P-code; parent-child relationship does not prove equivalence or a Need mapping | Separate evidence packets; no grouped auto-mapping |
| A3 | P13, P19 | Sequela/cross-shelf or related pigmentation records | Preserve the Map's recorded relationship only; establish independent scope and evidence before considering any Need | Structural relationship only until separately reviewed |
| A3 | P25 | Flushing; symptom/manifestation and related signal under P24 | Define the signal and its boundary; do not turn a signal into an ordinary cosmetic Need by default | Hold pending explicit evidence/review |
| A3 | P43 | Uneven skin texture; Map boundary explicitly open | Resolve the open boundary before any mapping work | Blocked by structural policy |
| HOLD | P01–P02 | P01 Scoped/Deferred, not Accepted; P02 linked to P01 and not independently scoped; source-level acceptance hold is explicit | Any reconsideration requires new direct evidence and explicit PO action; preserve P02's linked status and do not operationally merge it | PO acceptance blocked by service policy |
| HOLD | P04, P22, P51 | Descriptor/context/discovery-only; P51 explicitly not Need-eligible | No ordinary Problem-to-Need mapping | Structurally blocked |
| EXCLUDED | Clinical anchors, clinical conditions, clinical-severity anchors, parked evidence-boundary items, and Safety/Referral signals | The Map and candidate policy mark these as clinical, safety, referral, or parked boundaries | Keep outside ordinary product-candidate mapping; any future handling requires a separate approved clinical/safety workflow | Structurally blocked or outside ordinary mapping scope |
| EXCLUDED | P61 | Symptom/clinical presentation with S09↔S10 clinical/context relationship | Must not enter ordinary Problem-to-Need mapping without a separate owner-approved scope and safety review | Structurally blocked by this branch's added policy guard |

### Interpretation

- A1/A2/A3 are evidence-work priorities, not ranking scores or clinical urgency.
- No row in this table is marked `READY_FOR_PO_ACCEPTANCE`.
- A row may move forward only after its evidence packet is complete, its source-level disposition permits review, and an independent reviewer records a reasoned decision on an exact mapping version.
- A missing or weak source is recorded as UNKNOWN/INSUFFICIENT, not filled by inference.

## 5. Structural exclusions and special holds

The candidate policy is intentionally conservative. It excludes descriptor/context items, open-boundary items, clinical anchors/conditions, clinical-severity anchors, parked evidence-boundary items, and Safety/Referral signals from the ordinary candidate mapping path.

The P61 guard was added because the Map classifies it as a symptom/clinical presentation spanning S09 and S10. Treating it as an ordinary presentation solely because it had no explicit code blocker would have created a path to reviewer and PO acceptance that its recorded clinical/context boundary does not justify.

The P61 restriction is a workflow boundary, not a medical conclusion. It does not delete or alter P61 in the owner-designated Map.

P01/P02 remain a separate source-level hold: proposals may be retained for traceability, but PO acceptance remains blocked until the underlying Problem Bank disposition is explicitly resolved by its owner. Reviewer confirmation cannot override that hold.

## 6. Mapping review decision protocol

For any future proposal:

1. Confirm the P-code is in the owner-designated Map and the exact source reference is correct.
2. Confirm that the P-code is not structurally excluded and has no unresolved source-level hold that prevents acceptance.
3. Complete the evidence packet and identify the exact Need target from the existing controlled vocabulary. The target must be justified by the evidence and the Problem definition, not by lexical similarity.
4. Record one proposal version with owner, actor, rationale, source version, evidence locator, and idempotency key.
5. Reviewer/QA assesses the exact version and records `CONFIRM_MAPPING`, `REQUEST_REVISION`, `REJECT_MAPPING`, or `DEFER_MAPPING`.
6. Only after reviewer confirmation may the PO independently accept, reject, defer, or revoke that exact mapping version.
7. A terminal PO disposition cannot be overwritten on the same version. Any permitted reconsideration requires a new immutable mapping revision and a new evidence basis.
8. Preserve the full proposal and decision history. Never rewrite or delete prior decisions.

A reviewer confirmation means the mapping proposition is sufficiently documented for the mapping registry's next controlled step. It does not mean the underlying Problem is clinically accepted or the Need is approved for customer use.

## 7. Exit criteria for this evidence-intake phase

This phase is complete only when:

- [ ] Each A1 item has a complete, source-backed evidence packet or an explicit `INSUFFICIENT / DEFERRED` result.
- [ ] Every source-level hold and structural exclusion is represented in the review queue.
- [ ] No Problem-to-Need relation has been inferred from wording or product claims.
- [ ] A reviewer can independently reproduce each evidence conclusion from the recorded source locator.
- [ ] Any proposed mapping has an explicit rationale connecting the Problem boundary to one existing canonical Need.
- [ ] Reviewer and PO decisions remain separate, append-only, version-bound, and attributable.
- [ ] RecommendationService and ProductProblemLink eligibility remain unchanged.

## 8. Explicit non-goals

This queue does not:
- create or approve a new canonical Need;
- revise the P01–P61 Map or create a parallel Problem list;
- mark a Problem Accepted;
- assert clinical efficacy or diagnosis;
- create product/problem relationships;
- set ProductProblemLink `SUPPORTED`;
- modify ProductKnowledge or the six-product operational scope;
- activate RecommendationService signals;
- modify any operational database.

**Current result:** the workflow and evidence queue are prepared; actual mappings remain unproposed until the required source-backed packets exist.