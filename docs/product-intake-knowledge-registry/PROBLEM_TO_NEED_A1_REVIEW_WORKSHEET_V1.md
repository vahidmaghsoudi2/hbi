# Problem-to-Need A1 Independent Review Worksheet V1

**Status:** BLANK REVIEW WORKSHEET — NO REVIEW OR APPROVAL RECORDED  
**Companion:** `PROBLEM_TO_NEED_EVIDENCE_REVIEW_QUEUE_V1.md`  
**Scope:** P03, P05, P07, P15 only  
**Purpose:** Capture an independent, attributable review of the A1 source packets before any mapping proposal is considered.

## 1. Mandatory separation of decisions

This worksheet records evidence sufficiency and Problem-boundary review only. It does not:
- accept or clinically validate a Problem;
- create or approve a canonical Need;
- approve a Problem-to-Need mapping;
- approve a product/problem relationship;
- set ProductProblemLink `SUPPORTED`;
- authorize a recommendation signal or product sale;
- modify ProductKnowledge, Evidence, Inventory, Product, or any operational database.

The reviewer must not use the existence of a canonical Need, similar wording, or product marketing copy as proof that a P-code maps to that Need.

## 2. Reviewer identity and packet-level decision

Complete one copy per P-code. The reviewer actor and role must be authenticated by the workflow; do not accept self-declared identity/role in the worksheet as authorization.

| Field | Reviewer entry |
|---|---|
| P-code | |
| Problem Map version | `SKIN_PROBLEM_SPACE_MAP_V0.1` |
| Exact Problem Map anchor | |
| Working Records anchor / explicit no-record note | |
| Reviewer actor ID (system-resolved) | |
| Reviewer role (system-resolved) | |
| Review date/time (server-recorded) | |
| Packet version / fingerprint | |
| Decision | `SUFFICIENT_FOR_MAPPING_REVIEW` / `INSUFFICIENT` / `CONFLICTING` / `DEFERRED` |
| Reason | |
| Source conflicts or missing sources | |
| Limitations / population mismatch | |
| Retail-scope boundary | |
| Referral/safety boundary | |
| Next action | |

A `SUFFICIENT_FOR_MAPPING_REVIEW` decision means only that the Problem definition and evidence packet may proceed to a separate mapping-proposal discussion. It does not confirm a target Need and is not PO acceptance.

## 3. Source-by-source review record

For every source in the companion queue, record:

| Field | Required reviewer check |
|---|---|
| Source identity | Confirm title, author/organization, journal/site, publication or update date |
| Source class | Confirm whether guideline, consensus, systematic review, primary study, official health reference, or patient information |
| Source locator | Confirm exact section/page/table/abstract and that the source is accessible |
| Supported claim | Rewrite one narrow claim in the reviewer's own words |
| Applicability | Confirm whether the population, site, severity, and context match the P-code |
| Contradiction | Record conflicting or materially different sources |
| Evidence strength | Explain why the source is adequate or inadequate for the exact claim |
| Scope limitation | State what the source does not establish |
| Decision | `RETAIN`, `REJECT`, or `REPLACE` with reason |

Do not paste long source passages. Preserve a short claim summary and a stable locator.

## 4. P-code-specific boundary questions

### P03 — Oily skin / seborrhoea

- Does the owner-designated Problem definition intend a customer-observable oily-skin presentation, the clinical term seborrhoea, or both?
- Is seborrhoeic dermatitis explicitly excluded from the ordinary oily-skin presentation?
- Are shiny/greasy appearance and customer-reported oiliness sufficient as presentation descriptors, without implying a diagnosis?
- Do sources support one operational boundary, or should the ambiguity remain unresolved pending owner clarification?
- Does the reviewer explicitly avoid selecting a canonical Need based only on “oil control” wording?

**Hard stop:** if the combined Map label cannot be operationally bounded without clinical interpretation, return `DEFERRED`; do not infer a Need.

### P05 — Sensitive skin

- Is the IFSI sensory definition represented accurately?
- Does the packet distinguish unpleasant sensory response from lesions or signs attributable to another skin disease?
- Are burning, stinging, pain, itch, and tingling treated as reported symptoms rather than a retail diagnosis?
- Does the packet avoid asserting that all sensitive skin is caused by barrier dysfunction?
- Is P05 preserved as independent from P01 (dryness) and P06 (irritant dermatitis) unless a separately approved source review changes that boundary?

**Hard stop:** if active dermatitis or another underlying dermatosis cannot be safely distinguished within retail scope, defer rather than label it P05.

### P07 — Fissuring / cracking

- Is fissure treated as a morphological sign rather than a diagnosis or cause?
- Does the packet preserve possible associations with xerosis without claiming that every fissure is caused by dryness?
- Does the reviewer preserve the recorded P07↔P01 relationship as `UNKNOWN / NOT VERIFIED`?
- Does the retail boundary exclude open/deep lesions, ulceration, wounds, bleeding, suspected infection, or unexplained fissures from ordinary product matching?
- Is the reviewer avoiding treatment claims derived from a xerosis position paper as if they applied to all P07 cases?

**Hard stop:** do not merge P07 into P01 or propose a dryness Need without an explicit owner decision and evidence supporting that exact relationship.

### P15 — Pseudofolliculitis / razor bumps

- Does the source evidence support a hair-removal-associated inflammatory presentation?
- Is the Map scope broader than beard-area PFB, and do the sources cover the full set of body sites intended by the Map?
- Is infectious folliculitis kept distinct, including the possibility that the two can coexist?
- Are pustules, abscesses, scarring, persistent/severe disease, and possible infection treated as referral/safety boundaries rather than cosmetic product opportunities?
- Does the reviewer avoid converting medical treatment guidance into HBI retail instructions?

**Hard stop:** if the Map scope cannot be distinguished from infectious folliculitis or other follicular disorders, defer.

## 5. Separate mapping discussion (not approval)

Only after the packet is independently judged sufficient may a separate mapping proposal be considered.

| Field | Required content |
|---|---|
| Candidate canonical Need ID | Existing controlled vocabulary ID only; leave blank if not justified |
| Exact canonical Need surface | Exact existing vocabulary surface |
| Problem-to-Need rationale | Evidence-based explanation connecting this P-code boundary to the Need |
| Alternative Need(s) considered | Include why rejected, or state none |
| Why this is not lexical matching | Explain the semantic/operational relationship |
| Remaining uncertainty | List all residual unknowns |
| Proposal author / owner | Attributable actor |
| Proposal version | Service-generated immutable version |

The reviewer may conclude that no existing Need is appropriate. That is a valid result; do not create a new Need to force a mapping.

## 6. Required decision sequence

1. Independent reviewer completes source-by-source assessment for one P-code.
2. Reviewer records `SUFFICIENT_FOR_MAPPING_REVIEW`, `INSUFFICIENT`, `CONFLICTING`, or `DEFERRED` with reasons.
3. If sufficient, a separate actor may create an immutable mapping proposal against the exact P-code anchor and source map version.
4. Reviewer evaluates the exact mapping version and records a separate mapping decision.
5. PO independently decides whether to accept, reject, defer, or revoke that exact mapping version, subject to the source-level Problem Bank hold.
6. A PO-accepted mapping remains only a mapping registry disposition. It does not accept the Problem, approve the Need for customer use, set ProductProblemLink `SUPPORTED`, or enable Recommendation.

## 7. Current state

No reviewer decision has been recorded in this worksheet. No A1 evidence packet has been marked complete. No mapping proposal or PO-accepted mapping has been created for P03, P05, P07, or P15.

**This file is a blank control template, not evidence that review occurred.**