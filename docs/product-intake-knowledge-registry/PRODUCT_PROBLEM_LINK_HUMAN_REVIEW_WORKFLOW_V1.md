# ProductProblemLink Human Review Workflow V1

Status: design contract plus first implementation slice on the isolated consultation branch. This does not enable `SUPPORTED`, alter RecommendationService, or authorize production deployment.

## 1. Purpose

ProductProblemLink currently stores an append-only assessment proposition and its reassessment history. Candidate Retrieval exposes current `CANDIDATE` rows for human review, but there is no first-class record of the reviewer's decision. A review decision must therefore be modeled separately from the proposition itself.

This workflow closes that audit gap without turning a reviewer action into product suitability, a canonical Need, or a customer-facing recommendation.

## 2. Patterns reviewed and selectively adopted

### 2.1 RecBole: keep retrieval, ranking, and evaluation contracts distinct

RecBole separates data structures, model implementations, and standardized evaluation protocols. Its documented evaluation layer compares candidate recommenders under common splits and metrics rather than treating a model score as proof of quality.

HBI adaptation:
- ProductProblemLink Candidate Retrieval remains a bounded, explainable review queue.
- RecommendationService remains a separate Need/evidence-based service.
- Any future bridge must be evaluated as a distinct signal and must not silently rewrite the existing Need or evidence contracts.
- Given the current six-product operational scope and absence of a validated interaction dataset, HBI should not introduce collaborative filtering or a learned ranker merely because mature recommender projects use them.

References:
- https://github.com/RUCAIBox/RecBole
- https://www.recbole.io/docs/user_guide/train_eval_intro.html

### 2.2 Argilla: explicit review queues and submitted responses

Argilla distinguishes Pending, Draft, Submitted, and Discarded responses. It also supports saving incomplete work as a draft and submitting a completed response. This is useful because a partially completed review is not the same thing as a final reviewer decision.

HBI adaptation:
- Pending: no review decision exists for this exact assessment revision.
- Draft: reserved for a future UI workflow; a draft must never be interpreted as a decision.
- Submitted: a reviewer has submitted one of the explicit decision outcomes below.
- Discarded: a review attempt was abandoned; it is not a rejection of the ProductProblemLink proposition.

References:
- https://docs.argilla.io/latest/how_to_guides/annotate/
- https://github.com/argilla-io/argilla

## 3. Domain boundaries

Three records have different meanings and must remain separate:

| Record | Meaning | Must not do |
|---|---|---|
| ProductProblemLink assessment | An evidence-anchored proposition for one product, problem, role, variant, market, and map version | Approve itself or generate a recommendation |
| Human review decision | A named, authenticated reviewer's disposition of one exact assessment revision | Rewrite the assessment or change Product / ProductKnowledge / Need |
| Recommendation | A case-specific output from the existing recommendation pipeline | Treat a review decision as evidence or as a canonical Need |

A review decision is attached to the exact `link_id` and `revision_no`. It is never inherited by a successor assessment. Reassessment creates a new proposition revision and returns it to Pending review.

## 4. Allowed review outcomes

The first implementation should support only these outcomes:

- `CONFIRM_ASSESSMENT`: reviewer confirms that the proposition is coherent and sufficiently documented for the next controlled review step. This is not a scientific SUPPORTED status and does not establish clinical efficacy.
- `REQUEST_REVISION`: reviewer identifies a concrete deficiency that requires a new append-only assessment revision.
- `REJECT_ASSESSMENT`: reviewer concludes that the proposition is not acceptable for the stated scope; the assessment remains immutable.
- `DEFER_ASSESSMENT`: evidence, definition, variant, or scope is incomplete and review is postponed.

Every submitted decision requires:
- authenticated actor ID and server-resolved role;
- exact assessment ID and revision;
- non-empty reason;
- decision timestamp;
- idempotency key and request fingerprint;
- immutable before/after decision snapshots.

The reviewer cannot supply their own actor identity or role in the request body.

## 5. Authorization and separation of duties

- `Reviewer/QA` may submit a technical review decision.
- `PO` may submit a product-owner disposition.
- `Admin` may perform either action only through the same authenticated audit path.
- A future approval-to-pilot transition must require an explicit, separately authorized PO action and a documented policy gate. A QA review alone cannot authorize recommendation use.
- A reviewer cannot decide on a stale assessment revision. The service must verify that the submitted `link_id` is still the current revision for its assertion.

## 6. State projection

The review queue status is a projection of immutable review events, not a mutable field on ProductProblemLink:

| Latest event | Queue projection |
|---|---|
| No submitted decision | `PENDING` |
| `CONFIRM_ASSESSMENT` | `REVIEW_CONFIRMED` |
| `REQUEST_REVISION` | `REVISION_REQUIRED` |
| `REJECT_ASSESSMENT` | `REVIEW_REJECTED` |
| `DEFER_ASSESSMENT` | `DEFERRED` |

Draft and discarded UI actions, if implemented later, must be stored as review-workflow events and must not overwrite a submitted decision. The queue projection must always identify the decision actor, role, timestamp, reason, and exact assessment revision.

## 7. Hard non-effects

Recording any review outcome must not:
- set `relationship_status = SUPPORTED`;
- alter the ProductProblemLink assessment row;
- mutate the Problem Bank or mark a P-code Accepted;
- write P-codes into `ProductKnowledge.known_use_cases`;
- generate or modify canonical Needs;
- change RecommendationService eligibility, ranking, or persisted recommendations;
- bypass product identity, QA, stock, safety, or evidence-conflict gates;
- expose internal review details through customer-facing recommendation endpoints.

The current `SUPPORTED` prohibition remains in force.

## 8. Future bridge to RecommendationService

No direct bridge is authorized by this design. If a later phase is approved, it must use a separate, versioned mapping contract:

1. A canonical Problem must have an explicitly accepted mapping to a canonical Need. Similar wording is not enough.
2. The mapping must record owner, version, rationale, and source Problem Bank version.
3. Only a separately approved and current ProductProblemLink disposition may contribute a bounded ranking signal.
4. The signal must retain traceability to `link_id`, `revision_no`, `problem_id`, `claim_id`, `evidence_id`, map version, and limitations.
5. It may not satisfy evidence, safety, identity, inventory, consultation-input, or medical-context gates.
6. It must not silently turn a candidate into an eligible recommendation.
7. Offline evaluation must compare the existing baseline against the added signal and report ranking quality, coverage, false-positive review rate, and safety-gate regressions before any pilot.

## 9. Required acceptance tests

- A review decision is linked to the exact current assessment revision.
- A stale revision cannot receive a new decision.
- Repeating the same idempotency key and payload returns the original decision; reusing the key with a different payload conflicts.
- An unauthenticated or unauthorized actor cannot submit a decision.
- Empty reasons and unknown decision values are rejected.
- Review history is append-only and includes actor, role, timestamp, reason, revision, and correlation ID.
- Reassessment creates a new Pending review state; prior decisions remain attached to the predecessor.
- `CONFIRM_ASSESSMENT` does not set `SUPPORTED` and does not alter Candidate Retrieval or RecommendationService eligibility.
- Rejected, deferred, or revision-requested assessments remain unavailable as approved recommendation signals.
- Customer-facing APIs do not expose internal review decisions unless a future contract explicitly authorizes a safe projection.

## 10. Implementation sequence

1. Add a dedicated append-only review-decision record and migration; do not overload ProductProblemLink assessment fields.
2. Add authenticated decision submission and history projection with idempotency and stale-revision protection.
3. Add a reviewer queue projection with Pending / Submitted / Deferred / Revision Required states.
4. Add isolated service, API, migration, authorization, and no-side-effect tests.
5. Run the full CI suite on the feature branch.
6. Only after owner review, design the separate Problem-to-Need mapping and recommendation signal. Do not enable it as part of the review-ledger implementation.

The first implementation slice now includes an immutable review-decision table, authenticated submit/history endpoints, current-revision and candidate-only checks, actor-bound idempotency, and focused API tests. The complete reviewer UI, a separate PO pilot authorization step, Problem-to-Need mapping, and recommendation bridge remain unimplemented. CI must pass on the exact branch head before this implementation slice is considered verified. No product/problem relationship is marked SUPPORTED, and no recommendation is approved.


## 11. Implemented first slice (branch verification pending)

- Table: `ProductProblemLinkReviewDecision`, with one decision per exact `link_id`, immutable decision fields, unique idempotency key, actor/role, revision, reason, correlation ID, and timestamp.
- API: `POST /api/v1/product-problem-links/{link_id}/review` and `GET /api/v1/product-problem-links/{link_id}/review-history`.
- Submission is restricted to authenticated `Reviewer/QA` or `Admin`; the actor and role are resolved server-side.
- Candidate Retrieval projects the latest review state (`PENDING`, `REVIEW_CONFIRMED`, `REVISION_REQUIRED`, `REVIEW_REJECTED`, or `DEFERRED`) and reviewer attribution alongside each current candidate; this is a review status only, never recommendation eligibility.
- Only current `CANDIDATE` assessments can enter the review queue. A predecessor with a successor is rejected.
- Idempotent retries by the same actor and payload return the original decision. Reusing the key with different content or submitting a second decision for the same revision returns a conflict.
- The review record is separate from assessment rows and does not mutate ProductProblemLink, ProductKnowledge, Problem Bank, Need, or Recommendation.
- SQLite storage triggers reject direct `UPDATE` and `DELETE` operations on review-decision rows; the metadata lifecycle installs the guards in fresh/test and initialized SQLite databases.
- Candidate queue projection includes reviewer identity, server-resolved role, reason, and timestamp while keeping the global `recommendation_eligible=false` contract.
- The table is registered in SQLAlchemy metadata and created additively by the existing `init_db/create_all` lifecycle. No local operational database migration has been executed by this work.



## 12. Separate Product Owner authorization ledger (implemented on branch)

- Added `ProductProblemLinkPOAuthorization` as a separate append-only ledger. It records `AUTHORIZE_PILOT_SIGNAL`, `DENY_PILOT_SIGNAL`, or `REVOKE_PILOT_SIGNAL` against the exact current `link_id` and `revision_no`.
- The submission endpoint requires a server-resolved `PO` role; Reviewer/QA alone cannot submit a PO disposition.
- `AUTHORIZE_PILOT_SIGNAL` requires a prior `CONFIRM_ASSESSMENT` decision for the same assessment revision and a clear current candidate projection with no product/problem blockers.
- Every disposition records authenticated actor, role, reason, timestamp, idempotency key, fingerprint, and correlation ID. Repeated idempotency requests are safe; conflicting reuse is rejected.
- SQLite triggers reject direct UPDATE and DELETE of PO authorization rows. History remains append-only; a revocation is a new event, not an edit.
- Candidate Retrieval projects the latest PO disposition for reviewer visibility only. Global and per-candidate recommendation eligibility remain false; RecommendationService is unchanged.
- This authorization is permission to evaluate a bounded future pilot signal, not a production recommendation approval, ProductProblemLink `SUPPORTED` state, Product activation, or a database migration.



## 13. Versioned Problem-to-Need mapping registry (implemented on branch)

- Added immutable `ProblemNeedMapping` proposals with a stable mapping key, sequential mapping version, exact P-code, source Problem Map version, canonical Need ID/surface, accountable owner, authenticated proposal actor, rationale, and evidence reference.
- Added a separate append-only `ProblemNeedMappingDecision` ledger. Reviewer/QA decisions (`CONFIRM_MAPPING`, `REQUEST_REVISION`, `REJECT_MAPPING`, `DEFER_MAPPING`) are separate from PO decisions (`ACCEPT_MAPPING`, `PO_REJECT_MAPPING`, `PO_DEFER_MAPPING`, `REVOKE_MAPPING`). PO acceptance requires an independent `CONFIRM_MAPPING` decision on the exact current mapping version.
- Stale mapping versions cannot receive decisions. Revisions create a new immutable version; earlier versions and decisions remain auditable. Both ledgers reject SQLite UPDATE and DELETE operations.
- Mapping targets are restricted to the existing deterministic `CANONICAL_NEEDS` vocabulary; unknown target IDs are rejected. P04/P22/P51 and items blocked by the current structural candidate policy cannot enter this ordinary mapping proposal path.
- No Problem-to-Need mappings are pre-populated or inferred from wording. The registry starts empty. A proposal requires an accountable owner, explicit rationale, source Map version, exact Problem reference, evidence reference, and idempotency key.
- A PO-accepted mapping means only that the specified relation has passed this mapping workflow. It does **not** accept the underlying Problem medically, create/accept a canonical Need, establish treatment efficacy, set ProductProblemLink `SUPPORTED`, activate products, or authorize RecommendationService.
- RecommendationService, Need normalization behavior, scoring, ProductKnowledge, and candidate eligibility are unchanged. The mapping registry is not read by recommendation or candidate-retrieval paths.
- The tables are registered through SQLAlchemy metadata and are created additively by the existing `init_db/create_all` lifecycle. No operational database migration or runtime database change has been executed by this work.


### Source eligibility hold

- P01 and P02 proposals may be recorded for traceability and reviewed for wording/evidence completeness, but PO acceptance is blocked while their source Problem Bank dispositions remain deferred/unresolved. A reviewer confirmation of mapping quality cannot override that source-level hold.


## 14. Evidence-intake queue and P-code boundary hardening

The detailed evidence-intake sequence is maintained in [Problem-to-Need Evidence Review Queue V1](./PROBLEM_TO_NEED_EVIDENCE_REVIEW_QUEUE_V1.md). That queue is a working artifact, not an acceptance register. It records the current source-backed status, evidence packet requirements, review priorities, and explicit holds before any mapping proposal is submitted.

The queue makes an important implementation distinction explicit: the API's non-empty `evidence_reference` field is a locator supplied with a proposal, not an automated determination that the cited material is authoritative, current, or sufficient. A citation string must never be treated as evidence approval. The evidence packet must be independently reviewed before the proposal enters reviewer/PO disposition.

### P61 ordinary-mapping exclusion

The live Map describes P61 as a symptom/clinical presentation with an S09↔S10 relationship. The mapping service previously had no explicit P61 problem-level blocker, which meant the generic proposal path could accept it despite the clinical/context boundary. The candidate policy now blocks P61 from the ordinary Problem-to-Need proposal path with `PROBLEM_CLINICAL_CONTEXT_ONLY`, and the API mapping test plus direct ProductProblemLink service test include P61 in the structural-exclusion rejection set. A separate Candidate Retrieval regression test simulates a legacy/manual P61 row and verifies that the read path still projects a problem blocker, keeps recommendation eligibility false, and retains the human-review-only gate.

This guard preserves the Map record and does not create a clinical determination. Any future reconsideration requires a separately approved scope and safety review. P61 cannot be used as an ordinary mapping shortcut merely because it was absent from the previous blocker dictionary.

### Current phase boundary

- Evidence intake and review queue: documented.
- P-code source references and controlled Need target validation: implemented.
- P61 clinical/context blocker: implemented with an API regression test.
- Actual evidence packets: not yet supplied/verified.
- Actual Problem-to-Need proposals and PO-accepted mappings: none authorized by this phase.
- ProductProblemLink `SUPPORTED`, Recommendation eligibility, ProductKnowledge, and operational databases: unchanged.


## 15. Enforced separation of duties

The API now enforces actor separation using authenticated subject IDs, not merely role names:

- A Problem-to-Need mapping proposer cannot submit a reviewer decision or a PO disposition for that same mapping.
- The actor who submitted the latest reviewer decision cannot submit the PO disposition for that mapping version.
- For ProductProblemLink pilot authorization, the PO actor must differ from the reviewer recorded against the exact assessment revision.
- Multi-role accounts do not bypass these checks: holding both Reviewer/QA and PO roles does not permit one person to review and authorize the same record.
- Rejected attempts create no decision or authorization ledger row. A different authenticated actor must perform the next stage.

This is a control on actor identity and workflow accountability. It does not imply that the organization has completed an access review or that any real-world reviewer/PO assignment has occurred.


## 16. Source-readiness enforcement for Problem-to-Need proposals

The Problem-to-Need service now enforces the evidence queue rather than relying on a human to notice a documentation warning:

- EVIDENCE_PACKET_READY_PROBLEM_IDS is a closed-by-default allowlist. Proposal creation is rejected unless the P-code has a completed, independently reviewed evidence packet. Its current production value is empty.
- PO_ACCEPTANCE_READY_PROBLEM_IDS is a separate closed-by-default allowlist. PO acceptance is rejected unless the source Problem Bank item has its own recorded PO acceptance. Its current production value is empty.
- A free-text evidence_reference cannot satisfy either gate.
- These gates are separate from mapping reviewer confirmation and cannot be bypassed by a role or a reviewer decision.
- The allowlists require a future, separately reviewed code change supported by the actual evidence packet and source-level PO record. No P-code is silently promoted by this implementation.


## 17. Source Problem acceptance gate for ProductProblemLink pilot signals

Candidate assessments may still be recorded as immutable CANDIDATE rows for traceability and human review. However, Candidate Retrieval now adds PROBLEM_SOURCE_NOT_ACCEPTED when the underlying P-code is not in the closed-by-default PRODUCT_LINK_READY_PROBLEM_IDS allowlist. Explainable Suitability reports this blocker, and PO pilot authorization rejects the candidate while the blocker remains.

The production allowlist is currently empty because the active Problem Bank records show no P-code with the source-level acceptance and evidence readiness required by this workflow. A reviewer confirmation cannot clear this source-level hold. The allowlist may be populated only by a separate reviewed change backed by the authoritative Problem Bank decision and completed evidence packet. This is not a product activation or Recommendation eligibility grant.


## 18. Assessment creator and reviewer separation of duties

The immutable ProductProblemLink assessment event is the authoritative record of the actor who created or reassessed an exact revision. A reviewer cannot submit a decision for that same revision when their authenticated actor ID matches the assessment event actor ID. Legacy assessments without a verifiable creation/reassessment event fail closed and must be reassessed through the audited workflow before entering human review. This is separate from the PO-versus-reviewer separation rule and does not grant recommendation eligibility.


The same exact-revision creator identity is also checked again at PO authorization: the assessment creator cannot authorize their own candidate, even after a different reviewer confirms it. A missing creator event blocks both review and PO disposition. The event ledger is protected against UPDATE and DELETE at the SQLite storage boundary.


## 19. Exact evidence-packet binding for Problem-to-Need proposals

A non-empty free-text evidence reference is not sufficient to create a mapping. The service now requires an exact packet reference registered for that P-code in EVIDENCE_PACKET_READY_REFERENCES. The production registry is empty. When a packet is independently reviewed, its immutable packet identifier or content digest must be registered explicitly; a caller cannot substitute another URL, note, or arbitrary string. This packet gate remains separate from source Problem Bank PO acceptance.


The trigger protection is also installed through an additive SQLite startup migration (init_db), so an already-existing assessment-event table receives the same UPDATE/DELETE guards; relying only on SQLAlchemy after_create would protect fresh test databases but not an existing local database.
