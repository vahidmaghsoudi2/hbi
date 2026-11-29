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

The following ordering is an engineering evidence-intake triage proposal based on recorded source gaps and structural reviewability. It is not a PO-approved priority, nor a declaration that any item is ready, accepted, or mapped.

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

## 9. Preliminary source leads for the A1 cohort

The sources below were located during initial desk research. They are **source leads, not completed evidence packets**. Their presence does not approve a P-code definition, establish a Need, or justify a product mapping. An independent reviewer must still verify the source version, exact claim, applicability, limitations, and any conflicting evidence.

### P03 — Oily skin / seborrhoea

| Source | Potentially supported point | Limitation / required follow-up |
|---|---|---|
| [MedlinePlus — Oily skin](https://medlineplus.gov/ency/article/002043.htm) (reviewed 2024-10-14; clinical review noted on page) | Describes oily skin as increased oil production by sebaceous glands and notes genetic/hormonal influence | General patient information; does not establish an HBI Need or define a customer threshold |
| [DermNet — Seborrhoea](https://dermnetnz.org/topics/seborrhoea) (reviewed/updated June 2014) | Treats seborrhoea as excessively oily skin associated with overactive sebaceous glands; distinguishes greasy/scaly patches of seborrhoeic dermatitis | Older page; its synonym/category presentation must be reconciled with current terminology and the P03 boundary |
| [AAD — How to control oily skin](https://www.aad.org/public/everyday-care/skin-care-basics/dry/oily-skin) (last updated 2024-09-03) | Dermatologist-reviewed consumer guidance on routine care, gentle cleansing, moisturization, and avoiding overly harsh cleansing | Advice page, not a diagnostic definition or evidence that oil-control is the correct HBI Need target |

**Unresolved:** P03's combined Map label “Oily skin/Seborrhoea” may cover consumer-visible oiliness and a named clinical term. Evidence must define the safe HBI presentation boundary and determine whether these terms can be treated as one operational unit. None of these sources selects a canonical Need.

### P05 — Sensitive skin

| Source | Potentially supported point | Limitation / required follow-up |
|---|---|---|
| [Misery et al. — IFSI Expert Position Paper, Acta Dermato-Venereologica 97(1), 2017, DOI 10.2340/00015555-2397](https://doi.org/10.2340/00015555-2397) | Delphi-derived definition based on unpleasant sensations to normally non-provocative stimuli, not explained by lesions attributable to a skin disease; skin may appear normal or with erythema | Expert consensus paper; symptoms are subjective and the paper records unresolved questions. It does not establish product suitability |
| [DermNet — Sensitive skin](https://dermnetnz.org/topics/sensitive-skin) (page currently presents an older 2009 author credit) | Secondary overview records that “sensitive skin” is used as a lay term and can overlap with irritant/allergic dermatitis, rosacea, dry skin, and other conditions | The page's author credit is old and its broad usage differs in emphasis from the IFSI syndrome definition; do not treat it as resolving the HBI boundary |
| [IFSI position paper — Pathophysiology and management of sensitive skin](https://pubmed.ncbi.nlm.nih.gov/31660659/) (2019; consensus statement) | Notes nervous-system involvement, frequent barrier abnormalities without proving a direct causal relation, and insufficient evidence for a uniform treatment consensus | Does not authorize treatment recommendations; reinforces the need to avoid simplistic barrier-repair assumptions |

**Unresolved:** the operational definition must distinguish self-reported sensory sensitivity from visible dermatitis or another underlying dermatosis. P05 must remain independent of P01 and P06; do not collapse it into dryness or irritant dermatitis.

### P07 — Fissuring / cracking

| Source | Potentially supported point | Limitation / required follow-up |
|---|---|---|
| [DermNet — Glossary: Fissure](https://dermnetnz.org/glossary) | Defines a fissure as a split/crack and notes that skin fissures may present as erosion or narrow ulceration | Terminology only; does not determine cause, severity, referral threshold, or relationship to P01 |
| [Augustin et al. — Diagnosis and treatment of xerosis cutis: a position paper, JDDG 17 Suppl 7 (2019), DOI 10.1111/ddg.13906](https://doi.org/10.1111/ddg.13906) | Includes fissures/rhagades among symptom-specific features considered in xerosis care | Does not prove that every P07 fissure is caused by xerosis or that P07 should be merged with P01 |

**Unresolved:** the Map and PO-confirmed working record explicitly preserve P07 as an independent ID and its relationship to P01 as UNKNOWN / NOT VERIFIED. These sources are not sufficient to change that decision. The packet must distinguish superficial dryness-associated fissuring from deeper erosion, ulceration, infection, wounds, or other presentations requiring referral.

### P15 — Pseudofolliculitis / razor bumps

| Source | Potentially supported point | Limitation / required follow-up |
|---|---|---|
| [DermNet — Pseudofolliculitis barbae](https://dermnetnz.org/topics/pseudofolliculitis-barbae) (February 2022) | Describes an inflammatory follicular reaction commonly associated with shaving and distinguishes folliculitis barbae, which is due to infection | Clinical overview; not a basis for self-diagnosis or automatic product advice |
| [Primary Care Dermatology Society — Pseudofolliculitis patient information leaflet](https://www.pcds.org.uk/files/pils/Pseudofolliculitis-barbae-PIL-Final-04-25-2.pdf) (2025 leaflet) | Describes recurring inflammation related to hair growing into skin, common hair-removal sites, and possible complications including post-inflammatory pigmentation, scarring, and abscesses | Patient information; its self-care details must not be converted into HBI treatment instructions |
| [Best Practices for Managing Pseudofolliculitis Barbae: Expert Consensus Delphi Study](https://pubmed.ncbi.nlm.nih.gov/42776558/) (2026; PubMed record) | Reports expert consensus on diagnostic criteria, behavioral modification, treatment, and procedural management | Clinical management consensus, not authorization for cosmetic retail diagnosis or medication recommendations |

**Unresolved:** P15 must remain distinct from P14 (folliculitis) unless a separate source-backed review resolves the boundary. The evidence packet must include referral limits for infection, abscess, scarring, or persistent/severe presentations.

### Source-lead disposition

- P03: useful terminology and consumer-care leads; boundary review still required.
- P05: a strong consensus definition exists, but the operational distinction from underlying dermatoses remains essential.
- P07: terminology and xerosis association are supported; direct P07↔P01 relation remains UNKNOWN.
- P15: distinction from infectious folliculitis is supported; ordinary cosmetic suitability is not established.
- None of these four packets is marked complete or sufficient for mapping acceptance.


## 10. Source review notes — A1 evidence packets (desk-review pass)

**Review status:** source claims and boundaries checked against the linked source records available for this pass. These notes improve source traceability but do not complete the evidence packets: source-version capture, exact page/section locators for every claim, independent reviewer sign-off, and owner acceptance remain outstanding.

### P03 — Oily skin / seborrhoea

**Source A — MedlinePlus Medical Encyclopedia, “Oily skin”**  
URL: https://medlineplus.gov/ency/article/002043.htm  
Page review date: 2024-10-14. Clinical review credit: Elika Hoss, MD, with Mayo Clinic affiliation stated on the page.  
Supported claim: oily skin is described as the result of sebaceous glands producing large amounts of oil; genes and hormones are described as important influences. The page says oily skin may lead to acne.  
Evidence class: government health information / medically reviewed patient reference.  
Limit: it supports a general oily-skin presentation, not a diagnosis, severity threshold, or a particular HBI canonical Need.

**Source B — American Academy of Dermatology, “How to control oily skin”**  
URL: https://www.aad.org/public/everyday-care/skin-care-basics/dry/oily-skin  
Last updated: 2024-09-03. The page lists board-certified dermatologist reviewers.  
Supported claim: dermatologist-reviewed consumer guidance recommends gentle cleansing, avoiding harsh scrubbing, using suitable non-comedogenic/oil-free products, and maintaining moisturization and sun protection.  
Evidence class: professional dermatology association patient guidance.  
Limit: routine-care guidance, not a diagnostic definition or product-specific efficacy evidence.

**Source C — DermNet, “Seborrhoea”**  
URL: https://dermnetnz.org/topics/seborrhoea  
Page credit: reviewed/updated June 2014 by a dermatologist and editorial contributors.  
Supported claim: the page uses seborrhoea for excessively oily skin associated with overactive sebaceous glands and describes shiny skin; it also notes possible associations and that greasy/scaly inflammatory patches may represent seborrhoeic dermatitis.  
Evidence class: dermatologist-authored specialist reference.  
Limit: older page. Its broad use of “seborrhoea” must not collapse ordinary oily skin, seborrhoeic dermatitis, acne, or possible systemic associations into one customer-facing condition.

**Boundary conclusion:** P03's Map label combines “Oily skin/Seborrhoea.” The reviewed sources support an oily-skin presentation and show why inflammatory seborrhoeic dermatitis must remain distinct. They do not settle whether the Problem Bank intends one broad cosmetic presentation or multiple separate operational concepts. Keep P03 in evidence review; do not select a canonical Need yet.

### P05 — Sensitive skin

**Source A — Misery et al., IFSI Expert Position Paper, “Definition of Sensitive Skin,” Acta Dermato-Venereologica 97(1), 2017, pp. 4–6**  
DOI: https://doi.org/10.2340/00015555-2397  
PubMed: https://pubmed.ncbi.nlm.nih.gov/26939643/  
Supported claim: Delphi expert consensus defines sensitive skin as unpleasant sensations (including stinging, burning, pain, itch, and tingling) in response to stimuli that normally should not provoke them, where the sensations cannot be explained by lesions attributable to a skin disease; skin may appear normal or with erythema.  
Evidence class: international expert position/consensus paper.  
Limit: the paper itself notes unresolved aspects; a consensus definition does not make a customer self-report a confirmed diagnosis.

**Source B — Misery et al., IFSI position paper, “Pathophysiology and management of sensitive skin,” JEADV 34(2), 2020, pp. 222–229**  
DOI: https://doi.org/10.1111/jdv.16000  
PubMed: https://pubmed.ncbi.nlm.nih.gov/31660659/  
Supported claim: the paper describes nervous-system involvement; it says barrier abnormalities are frequently associated but a direct causal relationship is not established. It also reports insufficient evidence for a uniform management consensus and no clinical-trial support for topical/systemic drugs specifically for sensitive skin at the time of publication.  
Evidence class: international expert position/consensus paper.  
Limit: not a product-selection protocol; it explicitly supports a personalized and cautious interpretation rather than assuming that every sensitive-skin complaint is a barrier disorder.

**Boundary conclusion:** P05 can be framed as a customer-reported sensory presentation only if symptoms are not explained by another skin disease. Visible dermatitis, persistent inflammation, or other lesions must not be relabelled as simple sensitive skin by retail staff. Do not merge P05 with P01 (dryness) or infer a “barrier repair” Need from the label.

### P07 — Fissuring / cracking

**Source A — International League of Dermatological Societies revised glossary, Br J Dermatol 174(6), 2016**  
DOI: https://doi.org/10.1111/bjd.14419  
Supported claim: the revised lesion terminology describes a fissure as a linear disruption of the stratum corneum that may extend into the dermis; examples include chronic hand dermatitis and angular cheilitis.  
Evidence class: international dermatology terminology standard / peer-reviewed glossary.  
Limit: morphology terminology only; it does not identify cause or suitable treatment.

**Source B — British Association of Dermatologists, “Dermatology: Handbook for medical students & junior doctors,” 3rd edition, November 2020**  
URL: https://cdn.bad.org.uk/uploads/2021/12/29200247/Derm_Handbook_3rd-Edition-_Nov_2020-FINAL.pdf  
Supported claim: the handbook describes a fissure as an epidermal crack often due to excess dryness.  
Evidence class: professional dermatology association educational handbook.  
Limit: “often” does not mean always; the glossary does not make every crack a xerosis presentation.

**Source C — Augustin et al., “Diagnosis and treatment of xerosis cutis — a position paper,” JDDG 17 Suppl 7, 2019, pp. 3–33**  
DOI: https://doi.org/10.1111/ddg.13906  
PubMed: https://pubmed.ncbi.nlm.nih.gov/31738016/  
Supported claim: the position paper includes fissures/rhagades among features assessed in xerosis and discusses symptom-dependent skin care. It also states that urea should not be used on open lesions in its fissure discussion.  
Evidence class: dermatologist-authored position paper based on literature review and expert consensus.  
Limit: it concerns xerosis management; it does not establish that every P07 case is caused by xerosis or justify HBI staff recommending treatment for open wounds.

**Boundary conclusion:** A fissure is a morphology/sign, not a cause. P07 must remain independent of P01 unless the owner separately resolves the recorded UNKNOWN relationship. Retail consultation must not treat open, deep, ulcerated, infected, bleeding, or unexplained lesions as routine dryness; the exact referral rule requires a separately approved safety protocol.

### P15 — Pseudofolliculitis / razor bumps

**Source A — Primary Care Dermatology Society, “Pseudofolliculitis” patient information leaflet**  
URL: https://www.pcds.org.uk/patient-info-leaflets/psuedofolliculitis  
Last updated: 2025-06-02.  
Supported claim: describes pseudofolliculitis as a recurring inflammatory reaction involving hairs growing into the skin after hair removal; says it is not usually caused by infection; lists post-inflammatory pigmentation, scarring/keloids, hair loss, and possible abscess-related complications.  
Evidence class: specialist primary-care dermatology society patient information.  
Limit: patient information is not a diagnostic instrument and its management advice must not be converted into HBI medication or treatment instructions.

**Source B — DermNet, “Pseudofolliculitis barbae”**  
URL: https://dermnetnz.org/topics/pseudofolliculitis-barbae  
Supported claim: describes pseudofolliculitis barbae as a clinical diagnosis and lists folliculitis barbae, tinea barbae, acne vulgaris, and other disorders in the differential diagnosis.  
Evidence class: specialist dermatology reference.  
Limit: beard-focused page; P15 in the HBI Map may have a broader hair-removal-site scope, which must be checked against its exact Map definition.

**Source C — Alomary et al., “Best Practices for Managing Pseudofolliculitis Barbae: An Expert Consensus Delphi Study,” JAMA Dermatology, published online 2026-09-23**  
DOI: https://doi.org/10.1001/jamadermatol.2026.3579  
PubMed: https://pubmed.ncbi.nlm.nih.gov/42776558/  
Supported claim: a three-round Delphi process among board-certified dermatologists produced consensus statements on diagnostic criteria and management topics. The abstract reports consensus for behavioral modification of hair-removal practices as first-line and notes areas where consensus was not reached.  
Evidence class: recent peer-reviewed expert consensus study.  
Limit: clinical management consensus, not authority for retail diagnosis, prescribing, or automatic suitability of a cosmetic product.

**Boundary conclusion:** P15 should remain separate from P14 (folliculitis). A non-infectious hair-penetration mechanism is described in the specialist sources, but the differential includes infectious and other disorders. Pustules, suspected infection, abscesses, scarring, or persistent/severe disease must not be handled as a routine cosmetic product match. Exact retail referral thresholds remain to be defined by the approved safety owner.

## 11. A1 packet disposition after this desk-review pass

| P-code | Source review status | Main unresolved item | Mapping status |
|---|---|---|---|
| P03 | Three relevant sources reviewed | Combined oily-skin/seborrhoea label and separation from seborrhoeic dermatitis | No proposal |
| P05 | Two IFSI consensus papers reviewed | Customer-reported sensory symptoms versus underlying dermatosis | No proposal |
| P07 | Terminology standard, BAD handbook, and xerosis position paper reviewed | Sign versus cause; P07↔P01 relation remains UNKNOWN; retail referral boundary | No proposal |
| P15 | PCDS 2025, DermNet, and JAMA Dermatology 2026 consensus reviewed | Exact HBI scope beyond beard-area PFB; separation from infectious folliculitis | No proposal |

**Exit decision:** this is a source-review pass, not a completed evidence packet and not reviewer/PO approval. No canonical Need has been selected, no Problem-to-Need proposal has been created, no Problem has been marked Accepted, and no ProductProblemLink or Recommendation eligibility state has changed. The next valid action is an independent reviewer assessment of the four packet boundaries and evidence sufficiency, followed by owner decisions where the source Problem Bank requires them.


## 12. Reproducible source locators for independent review

The following locators identify the exact source sections reviewed. Line numbers refer to the fetched web-page representation at the time of this pass; for journal articles indexed only through PubMed abstracts, the abstract is the available locator and the full paper should be checked by the independent reviewer.

| P-code | Source | Exact review locator |
|---|---|---|
| P03 | MedlinePlus, Oily skin | Page heading “Oily skin”; definition and Information paragraphs; review date 2024-10-14. https://medlineplus.gov/ency/article/002043.htm |
| P03 | AAD, How to control oily skin | Page sections “How to control oily skin” and “10 do's and don'ts from dermatologists”; lines 171–192 and reviewer/update metadata at 204–215. https://www.aad.org/public/everyday-care/skin-care-basics/dry/oily-skin |
| P03 | DermNet, Seborrhoea | Page heading “Seborrhoea”; synonym list and author/update credit; “What is seborrhoea?” section. https://dermnetnz.org/topics/seborrhoea |
| P05 | Misery et al., IFSI definition paper | PubMed abstract; title, publication metadata, and abstract definition. PMID 26939643; DOI 10.2340/00015555-2397. https://pubmed.ncbi.nlm.nih.gov/26939643/ |
| P05 | Misery et al., IFSI pathophysiology/management paper | PubMed abstract; title, publication metadata, and abstract statements on nervous-system involvement, barrier association, and lack of management consensus. PMID 31660659; DOI 10.1111/jdv.16000. https://pubmed.ncbi.nlm.nih.gov/31660659/ |
| P07 | ILDS revised glossary | “Fissure” entry in the revised cutaneous-lesion terminology table. DOI 10.1111/bjd.14419. https://doi.org/10.1111/bjd.14419 |
| P07 | British Association of Dermatologists handbook | Third-edition handbook, glossary/lesion morphology entry “Fissure”; printed page 20 in the PDF. https://cdn.bad.org.uk/uploads/2021/12/29200247/Derm_Handbook_3rd-Edition-_Nov_2020-FINAL.pdf |
| P07 | Augustin et al., xerosis position paper | PubMed abstract and full-text section “Fissures, rhagades”; use the article's fissure subsection for the statement on open lesions and urea. PMID 31738016; DOI 10.1111/ddg.13906. https://pubmed.ncbi.nlm.nih.gov/31738016/ |
| P15 | PCDS, Pseudofolliculitis | Sections “What is pseudofolliculitis,” “What causes pseudofolliculitis,” and “What are possible complications”; page updated 2025-06-02. https://www.pcds.org.uk/patient-info-leaflets/psuedofolliculitis |
| P15 | DermNet, Pseudofolliculitis barbae | Sections “What is pseudofolliculitis barbae,” “What is the differential diagnosis,” and “Complications”; page author/update credit February 2022. https://dermnetnz.org/topics/pseudofolliculitis-barbae |
| P15 | Alomary et al., JAMA Dermatology consensus study | Journal abstract and publication metadata; published online 2026-09-23. PMID 42776558; DOI 10.1001/jamadermatol.2026.3579. https://pubmed.ncbi.nlm.nih.gov/42776558/ |

### Review integrity notes

- The MedlinePlus page explicitly says its content is not a substitute for professional diagnosis or treatment. Its content is used here only for the general oily-skin description.
- AAD is used as consumer skin-care guidance, not as proof of a diagnosis or product-specific claim.
- The DermNet seborrhoea page carries a June 2014 update credit; its terminology is therefore not treated as the sole authority for the P03 boundary.
- The IFSI records are consensus/position papers. Their conclusions are not equivalent to an HBI-approved retail protocol.
- The ILDS glossary and BAD handbook describe lesion morphology; neither determines the cause of an individual fissure.
- PCDS and DermNet describe clinical presentations and differentials for P15. HBI retail staff must not diagnose pseudofolliculitis or rule out infection from a text-only intake.
- The JAMA 2026 paper is recorded as a clinical expert-consensus source. Its medical management recommendations are not copied into the cosmetic recommendation engine.

**Evidence packet completeness remains NOT COMPLETE.** These locators improve reproducibility; they do not replace independent review of full source documents, source-version archival, and PO approval of the Problem Bank boundary.


## 13. Independent reviewer worksheet

The blank, per-P-code review form is maintained in [Problem-to-Need A1 Independent Review Worksheet V1](./PROBLEM_TO_NEED_A1_REVIEW_WORKSHEET_V1.md). It captures source-by-source verification, P-code-specific boundary questions, evidence sufficiency, and the separation between packet review, mapping review, and PO disposition.

The worksheet is intentionally blank. It does not record a reviewer decision, and its existence must not be represented as completed human review. A separate copy/review event is required for each P-code.


## 14. Executable source-readiness gates

The mapping service now has two explicit, closed-by-default allowlists:

- EVIDENCE_PACKET_READY_PROBLEM_IDS: a P-code may be proposed only after its evidence packet is complete and independently reviewed. The current production set is empty.
- PO_ACCEPTANCE_READY_PROBLEM_IDS: a mapping may receive PO acceptance only after the underlying Problem Bank item has a separately recorded source-level PO acceptance. The current production set is empty.

This closes a gap between the evidence queue documented hold and the API former ability to accept any non-empty evidence_reference string. A citation locator is not a reviewed packet. A reviewer-confirmed mapping is not source Problem acceptance.

The allowlists are deliberately not populated by this implementation. They may be changed only in a separately reviewed code change that cites the completed packet and the authoritative source-level PO disposition. Until then, no Problem-to-Need proposal can be created through the production service and no mapping can be PO-accepted. Existing structural exclusions and the P01/P02 hold remain in force.


## 15. ProductProblemLink source-level gate

The same source-readiness principle applies to product/problem candidates. Candidate rows may be stored for traceability, but Candidate Retrieval now blocks the ordinary pilot-review path with PROBLEM_SOURCE_NOT_ACCEPTED unless the P-code appears in PRODUCT_LINK_READY_PROBLEM_IDS. The production allowlist is empty because the current Problem Bank records do not establish source-level PO acceptance for an operational P-code.

A reviewer decision alone cannot clear this blocker. PO pilot authorization remains unavailable until the source Problem Bank disposition and evidence packet have both been explicitly cleared through a separately reviewed code change. The blocker is projected in Explainable Suitability and is enforced again by the PO authorization service through the current candidate projection.
