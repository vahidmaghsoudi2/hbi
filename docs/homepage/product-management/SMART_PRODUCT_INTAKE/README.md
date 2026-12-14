# ورود هوشمند محصولات — مرجع مرکزی استانداردسازی Product Intake

**نام منو / فضای کاری:** ورود هوشمند محصولات  
**Repository:** `vahidmaghsoudi2/hbi`  
**PR مرکزی:** [#677 — ورود هوشمند محصولات](https://github.com/vahidmaghsoudi2/hbi/pull/677) — Draft و ادغام‌نشده. **Branch:** `docs/smart-product-intake-central-guide`. مراحل بعدی با به‌روزرسانی همین سند و همین PR انجام می‌شود؛ PR/Issue جدا برای هر مرحله ساخته نمی‌شود.  
**وضعیت:** WORKING DOCUMENT — REVIEWABLE / NOT MERGED  
**Baseline audit:** `master` در SHA `73c31587dd9fd6559b8180a0b7832330f494513a`  
**آخرین بررسی ساختار:** 2026-12-11

> این سند دفتر مرکزی یافته‌ها، وضعیت، تصمیم‌های در انتظار بازبینی و مسیر کار است. فایل‌های canonical موجود که از قبل جزئیات تخصصی دارند حذف یا کپی نمی‌شوند؛ در اینجا وضعیت و لینک دقیق آن‌ها نگهداری می‌شود. تمام یافته‌های جدید این کار باید ابتدا در همین سند ثبت و سپس در صورت نیاز در سند تخصصی موجود، با همان PR و بدون ایجاد مرجع موازی، تکمیل شوند.

## 1) قواعد قطعی پروژه

1. **GitHub-first:** یافته، نتیجه بررسی، Unknown/Conflict، تصمیم پیشنهادی، پیشرفت و کار باقی‌مانده در همین مرجع مرکزی GitHub ثبت می‌شود؛ اطلاعات فقط در چت باقی نمی‌ماند.
2. **One living PR:** PR این پروژه Draft و عمداً ادغام‌نشده می‌ماند تا بتوانیم آن را مداوم بازبینی، اصلاح و تکمیل کنیم. مراحل بعدی به همین branch/PR اضافه می‌شوند؛ PR/Issue شماره‌دار تازه برای هر مرحله ایجاد نمی‌شود مگر کاربر بعداً صریحاً بخواهد یا محدودیت فنی/حاکمیتی اجبار کند.
3. **Single central menu:** عنوان منوی مستندات این کار «ورود هوشمند محصولات» است و از README مدیریت محصولات به این مرجع لینک می‌شود.
4. **Quality first:** هیچ Fact با حدس پر نمی‌شود. وضعیت‌ها: FACT، MANUFACTURER_CLAIM، EVIDENCE، INFERENCE، UNKNOWN و CONFLICT.
5. **No false completion:** تحقیق و طراحی، ثبت واقعی محصول، read-back و QA مستقل از هم هستند. وجود قالب یا سند به معنی پیاده‌سازی، ثبت، ذخیره یا QA-approved نیست.
6. **Product Master / ProductKnowledge / Evidence / QA / Inventory / Purchase** مستقل باقی می‌مانند. این کار فقط طراحی و استاندارد intake است؛ موجودی و خرید را وارد Product Master نمی‌کند.
7. **Reuse before creating:** قبل از افزودن سند، PR یا ساختار جدید، GitHub و اسناد canonical موجود بررسی شوند. سند موجود را به‌روز می‌کنیم؛ مرجع موازی ایجاد نمی‌کنیم.
8. **No implementation without explicit authorization:** این PR مستندسازی و استانداردسازی است. Schema/API/DB/UI/seed/product lifecycle، اجرای ثبت محصول، تأیید QA، merge یا deployment بدون مجوز صریح جداگانه انجام نمی‌شود.
9. **Operator review:** موارد حساس هویت/Variant/Market/duplicate، taxonomy یا تعارض اطلاعات برای تأیید اپراتور مشخص می‌شوند؛ سؤال‌ها باید کمینه و تصمیم‌محور باشند.

## 2) محدوده و اولویت

### اولویت اصلی — تکمیل کامل و تخصصی
- **SKIN / محصولات پوستی**
- **HAIR COLOR / رنگ مو** (محصولات رنگ مو، نه کل مراقبت مو)

### اولویت دوم — ساخت اسکلت، فعلاً ناقص
- HAIR / مراقبت مو (غیر از رنگ مو)
- BEAUTY / آرایشی و میکاپ
- TOOLS / ابزار
- OTHER / سایر

در فاز فعلی برای لاین‌های اولویت دوم فقط taxonomy اولیه، تعریف دامنه، فیلدهای مشترک و placeholder فیلدهای اختصاصی ایجاد می‌شود؛ تحقیق و تکمیل نهایی آن‌ها به فاز بعد موکول است. رها نمی‌شوند، اما نباید توجه و ظرفیت فاز اول را از SKIN و HAIR COLOR بگیرند.

## 3) ساختار استاندارد Intake — هسته مشترک

هر محصول/قالب باید از همین هسته استفاده کند. فیلدهای مشترک با نام و معنی ثابت تعریف می‌شوند و فقط فیلدهای واقعاً اختصاصی در template category افزوده می‌شوند.

### A. Identification & capture
- Brand (برند)
- Product name / exact label name
- Product line (انتخاب اپراتور؛ سیستم از روی متن حدس نزند)
- Category / subtype (taxonomy کنترل‌شده)
- Variant / shade / scent / version (در صورت وجود)
- Size / net content + unit
- GTIN / barcode (اگر روی محصول موجود است)
- Market / country + packaging/version (اگر برای identity مهم است)
- Packaging photos: front/back/side, readable label, barcode, instructions (در صورت دسترسی)
- Identity resolution status + duplicate check

### B. Classification
- Product line
- Category / subcategory / template ID
- Form / format
- Intended area/use
- Product-specific attributes
- Category assignment source; unresolved taxonomy is UNKNOWN / REVIEW

### C. Formula & technical facts
- Ingredients / INCI (exact transcription where available)
- Active ingredients / material / technical specifications
- Concentration only if explicitly sourced
- Product compatibility / system dependencies (conditional)
- Label directions, warnings, limitations, storage, expiry/batch (where visible/relevant)

### D. Claims & product knowledge
هر claim جداگانه و منبع‌دار باشد:
- claim text / normalized meaning
- claim type: MANUFACTURER_CLAIM vs EVIDENCE
- source and source date/version/market
- evidence quality/status
- confidence and limitations
- UNKNOWN/CONFLICT explicitly retained
- no converting marketing language into established scientific fact

### E. Usage & suitability (information capture only)
- Manufacturer directions as sourced; no invented directions
- Use area / intended audience if specified
- suitability/contraindications/warnings only when source-supported
- frequency, timing, rinse/leave-on, mixing/application directions only as transcribed from authoritative product instructions and relevant template
- safety/patch-test or professional-only notes as source states
- do not create personalized or procedural advice from incomplete product data

### F. Evidence & QA boundary
- Source hierarchy: real package → official manufacturer source for exact market/product → official documents → credible specialist/scientific source → distributor for cross-check → social/general only as lead
- Duplicate gate before create/update
- Validation: identity, taxonomy, size/unit, source attribution, required fields, unknown/conflict, template completeness
- Research draft does not automatically verify Evidence
- QA verdict and operational status are separate from intake completeness

### G. Field contract for each template
Each field must be labeled:
- **MANDATORY** — required for identity/safety/meaningful catalog record
- **CONDITIONAL** — required only when applicable or claim/source exists
- **OPTIONAL** — useful but not blocking
- **UNKNOWN allowed** — field can remain explicitly unknown; never fill by guess
For every field define: normalized label, accepted type/unit/value format, source requirement, validation rule, conditional trigger, unknown/conflict handling, and whether operator confirmation is needed.

## 4) Verified repository baseline and existing canonical references

### SKIN
- Existing canonical template document: [SKIN_INTAKE_TEMPLATE_FORMS_V1.md](../SKIN_INTAKE_TEMPLATE_FORMS_V1.md)
- It already defines **9 approved V1 templates**; do not restart or replace this specification from scratch.
- Existing document is very extensive and includes shared boxes, template-specific field contracts, evidence boundaries, Unknown/Conflict and acceptance criteria. Audit it for consistency and completeness, then record the review in this central guide. Do not copy its entire text into a parallel document.

| Template ID | Category | Current verified status |
|---|---|---|
| HYDRATING_MOISTURIZER | آبرسان / مرطوب‌کننده | Existing V1; detailed field contract and claim/evidence review present |
| SUNSCREEN | ضدآفتاب | Existing V1; detailed field contract, market/terminology and evidence rules present |
| BRIGHTENING_SPOT | روشن‌کننده / ضدلک | Existing V1; detailed field contract and evidence/terminology rules present |
| MICELLAR | میسلار واتر | Existing V1; detailed field contract and evidence/terminology rules present |
| TONER | تونر | Existing V1; detailed field contract and evidence/terminology rules present |
| CLEANSING_GEL | ژل شستشو | Existing V1; detailed field contract and evidence/terminology rules present |
| ANTI_ACNE | ضدجوش | Existing V1; detailed field contract and review/acceptance requirements present |
| EXFOLIANT | لایه‌بردار | Existing V1; detailed field contract and review/acceptance requirements present |
| OTHER_SKIN | سایر پوست | Existing fallback template with selection/evidence rules |

**Audit caveat:** These are existence/structure observations from the current master file. They are not a claim that every field has been independently revalidated against the latest operator workflow or that UI implementation is complete.

### HAIR COLOR — distinction from encyclopedia
- Existing specialized Hair Color encyclopedia manager: [README.md](../../encyclopedia/hair-color/README.md). This is a knowledge/consultation management source, not Product Intake template authority.
- Hair-color knowledge is a distinct domain from the commercial Product Line `HAIR`, generic Hair Knowledge, SKIN, and Product Master.
- This project defines **hair-color products intake templates**. Do not transplant encyclopedia consultation workflow into catalog intake, and do not create a parallel ProductKnowledge/Evidence store.
- A dedicated hair-color product intake template has **not yet been verified** in the current Product Management documentation inventory. This is an audit finding to be investigated, not proof that no implementation exists elsewhere in repository/UI.

## 4.1 Actual UI inventory — verified code observations (2026-11-30)

Sources fetched from current `master`:
- `frontend/src/pages/ProductIntakePanel.tsx`
- `frontend/src/pages/NewHomePage.tsx`

**Verified observations:**
- Product Line selector exposes five values: `SKIN`, `HAIR`, `BEAUTY`, `TOOLS`, `OTHER`.
- Product intake has a generic text category field (`category`); no controlled non-skin Gallery category tree was verified in this component.
- Specialized template list in the intake panel is Skin-only and contains the same nine IDs listed above.
- The code has skin-specific evidence-field mapping and a limited existing-product/template map. This must not be treated as general category-template coverage.
- The Home Page includes Product Intake as an operational panel; this audit did not exercise the UI at runtime.

**Hair Color separation verified:**
- The Hair Color encyclopedia has its own manager README and catalog folder, including a hair-color catalog CSV and snapshot JSON. These are encyclopedia/catalog support assets, not verified Product Intake category templates.
- No Hair Color-specific Product Intake template selector or template contract was identified in the reviewed ProductIntakePanel excerpt/source.

| Gallery/Product Intake layer | Observed in current code | Status |
|---|---|---|
| Product Line | 5 selector options: SKIN, HAIR, BEAUTY, TOOLS, OTHER | VERIFIED IN CODE |
| Generic Category | Free-text `category` field | VERIFIED IN CODE |
| Skin template list | 9 controlled templates | VERIFIED IN CODE |
| Hair Color intake template list | No specific list identified in reviewed panel | GAP / INVESTIGATE |
| Other lines’ controlled category trees | Not verified; generic category field only in reviewed component | NOT VERIFIED |
| Runtime behavior | No UI/runtime test performed in this audit | NOT TESTED |

This is code evidence only, not runtime acceptance or confirmation of every gallery menu category.

## 5) Proposed Hair Color intake taxonomy — working draft, operator review required

Initial proposed types to validate against actual gallery products and current taxonomy:

| Template / category (draft) | Product examples | Status |
|---|---|---|
| Permanent oxidative color | Permanent color cream / tube | PROPOSED |
| Demi-permanent / tone | Demi, gloss, toner (clarify actual taxonomy) | PROPOSED |
| Semi-permanent / direct dye | Direct pigment / fashion shades | PROPOSED |
| Bleach / lightener | Powder/cream lightener | PROPOSED |
| Developer / oxidant | Developer with volume/strength variants | PROPOSED |
| Color mask / deposit care | Pigmented mask/conditioner | PROPOSED |
| Color remover / correction product | Remover / correction aids | PROPOSED |
| Other hair-color product | Controlled fallback with exact product type | PROPOSED |

### Hair Color category-specific attributes — draft field map

**Identity/variant**
- Brand, exact product line/name
- Product type
- Shade number and shade name (exact package transcription; do not normalize away the original)
- Shade family / tone direction only if manufacturer taxonomy supports it
- Packaging size / unit, GTIN, market/version

**Technical & formula**
- Product format (cream, gel, powder, liquid, mask, etc.)
- Color system / classification as stated by manufacturer
- Developer compatibility or required companion product (conditional)
- Manufacturer-specified ratio / processing details: capture as source-attributed label instructions only; never infer or generate
- Ingredient/INCI and relevant disclosed components
- Claims such as grey coverage, lift, deposit, durability, ammonia-free, etc. must remain claims unless independent evidence supports them
- Relevant warnings and restrictions exactly sourced from package/official directions

**Validation rules (proposed)**
- Shade number/name must be exact and traceable to package or official source for same market/version.
- Variant/format/size cannot be inferred from product family page if exact SKU is not identified.
- Developer/ratio/time/compatibility values are not guessed and are not extrapolated between brands or variants.
- Color-result, lift, coverage, longevity, or safety claims are not automatically Evidence.
- Duplicate check includes exact brand/product/type/shade/size/market identifiers where available.
- If shade identity or technical compatibility is unresolved, keep UNKNOWN/REVIEW and require operator confirmation before catalog create/update.

## 6) Phase-two skeletons (not full research)

| Line | Skeleton scope now | Explicitly deferred |
|---|---|---|
| HAIR (non-color) | Define taxonomy placeholder and shared capture fields; note distinction from Hair Color | Full templates, formula research, field contracts, validation |
| BEAUTY | Draft category tree (complexion, powder, cheek, eye, lip, removal); shared fields | Detailed product-specific templates and claims research |
| TOOLS | Draft type buckets (brushes/applicators, hair tools, manual beauty tools, devices/accessories) | Detailed specs, compatibility, electrical safety research |
| OTHER | Fallback exact type + reason + intended purpose + area + form + source + unknowns + review gate | Full taxonomy expansion until real gallery needs justify it |

## 7) Working status board

Status values: NOT STARTED / IN PROGRESS / REVIEW REQUIRED / VERIFIED IN REPO / OPERATOR REVIEW / COMPLETE. “COMPLETE” only when defined acceptance criteria and evidence are satisfied.

| Workstream | Status | Next action |
|---|---|---|
| Central reference & one-PR rule | IN PROGRESS | PR #677 remains the sole Draft workspace; branch synced to current master; continue in this PR only |
| Actual Gallery taxonomy inventory | IN PROGRESS | Category model constrained to six IDs; no Category router/service/repository or Category endpoint found in inspected paths and app router registration; seed/admin path and actual Gallery rows remain unverified |
| Shared intake field schema | DRAFT | ProductCreate has identity fields plus optional knowledge seed fields; Skin evidence drafts use separate Evidence boundary; category mapping unresolved and category input intentionally not treated as evidence |
| Skin V1 nine-template audit | RECONCILED DOCUMENTATION CHECKLIST | Field collection matrix reconciled to Execution Contract v1.1/P4 lifecycle gates; canonical templates unchanged; operator/runtime validation pending |
| Hair Color taxonomy | DRAFT | Product Model uses category_id FK; no category-specific hair-color validation found in reviewed model; actual Gallery product rows and taxonomy reconciliation pending |
| Hair Color field contracts | DRAFT 0.1 | Identity field contract and provisional families drafted; actual package/category evidence required for final taxonomy and validation |
| HAIR skeleton | SKELETON ONLY | Define initial menu/types; stop before detailed completion |
| BEAUTY skeleton | SKELETON ONLY | Define category structure; defer detailed field research |
| TOOLS skeleton | SKELETON ONLY | Define categories; defer detailed technical research |
| OTHER skeleton | SKELETON ONLY | Define fallback contract and review gate |
| Duplicate / identity validation | IN PROGRESS | Skin v1.1 duplicate rules reconciled; current-master UI defaults and nullable API contract documented in §40; implementation remains gated |
| Operator review | NOT STARTED | Present decisions/questions only after research minimizes operator effort |
| Product Master / UI / Schema implementation | NOT AUTHORIZED | Separate authorization gate required |
| Merge | NOT AUTHORIZED | PR remains Draft/unmerged until explicit instruction |

## 8) Standard change/update method (use this every work session)

1. Check current `master`, this branch/PR, existing issues/PRs, and canonical docs for duplicate work.
2. Update **this central guide first** with the verified finding, source, status, and next action.
3. If detailed content belongs in an existing canonical file, edit that existing file within the same PR and link it here; avoid new files unless a real need is documented.
4. Verify changed files by fetching them back from GitHub and checking exact branch/head.
5. Update this status board and change history in the same PR.
6. Do not open new Issue/PR for ordinary stage-by-stage updates.
7. Do not merge. Keep this living PR open for review/editing until the Product Owner explicitly changes the rule.

## 9) Change history (append short entries; keep in this file)

- **2026-11-30 — Initial central workspace:** Confirmed master has an existing nine-template SKIN V1 canonical spec; found existing Hair Color encyclopedia manager, but its role is consultation knowledge, not commercial product intake. Set focus to SKIN + HAIR COLOR; other lines are skeleton-only. Established one Draft PR and one central document rule.\n- **2026-11-30 — UI code inventory:** Verified five Product Line options, a generic category text field, and Skin-only nine-template list in ProductIntakePanel. Hair Color catalog assets are present under the encyclopedia; no specialized Hair Color Product Intake template list was verified. Runtime was not tested.
- Next entries must state: date, verified work completed, sources/paths, changed scope, unresolved items, next step. No speculative progress claims.


## 11) Gallery and Product Intake inventory — verified follow-up (2026-11-30)

### Observed in current source
- **Homepage menu structure** is documented in `docs/homepage/menu-structure.json` (source frontend `NewHomePage.tsx`). The main menu has nine operational sections: home/dashboard, customers, consultation, sales, product management, inventory, purchases, accounting/reports, encyclopedia. These are operational menus, not a cosmetic taxonomy.
- **Product Management submenus** observed: product list, product intake/edit, QA review. Product Intake is under management; stock-in and purchase are separate workflows.
- **Product Line selector in ProductIntakePanel.tsx:** SKIN, HAIR, BEAUTY, TOOLS, OTHER. Selection is operator-owned; code comment states the line must not be inferred from text/category/AI.
- **Category field:** the current draft state has a generic `category` text field. This is not a verified controlled category taxonomy/menu. Category values should not be treated as standardized taxonomy until actual validation/menu behavior is confirmed.
- **SKIN templates:** nine fixed templates are present in the component and correspond to the nine existing V1 IDs. Template-specific box lists are present. A skin-template selector and template field mapping are present in the source. The central document does not claim browser/runtime behavior verified.
- **Product identity draft fields:** product_id, brand, product_name, product_line, variant, size_value, size_unit, spf, category, barcode_gtin, market_region, packaging_version, identity_status, qa_verdict, status. The defaults include size 50 ml, variant clear, identity NEEDS_REVIEW, QA PENDING, status DRAFT. These are code defaults—not facts about a product. The default size/variant deserve review as possible misleading prefilled values when operator intake begins.
- **Duplicate gate:** identity snapshot covers product_id, brand, product_name, variant, size_value/unit, barcode, market_region, packaging_version. Fingerprint changes require a fresh check. EXISTING blocks; NEW allows; POSSIBLE_MATCH requires an operator decision (recorded NEW is the only shown allow path). Unknown check results block. This is observed source behavior, not a newly proposed implementation.
- **Hair Color:** Product Line HAIR exists, and the encyclopedia has a distinct Hair Color knowledge/consultation manager. These do not establish that Hair Color commercial intake templates exist. In the ProductIntakePanel template inventory, no Hair Color template family was found in this source review.

### Actual-vs-proposed taxonomy boundary
At this stage the Gallery's actual category taxonomy remains **UNVERIFIED / REVIEW REQUIRED**: the homepage JSON describes operational menus and the intake component exposes a free-text category field, not a confirmed controlled list of product categories. Draft taxonomies in this document (especially Hair Color) are proposals only and must be reconciled with actual products in the gallery and operator evidence before approval.

### Current gaps / risks to audit
1. Generic category text field: determine existing backend validation/normalization and whether category is persisted as free text or controlled values. Read-only code audit only; no changes authorized.
2. Prefilled size=50 ml and variant=clear: verify UX context and whether these defaults can be accidentally saved without explicit operator confirmation; flag as data-integrity risk, not an established defect.
3. Product line and category/template relation: confirm whether line/template changes clear incompatible fields and whether existing products preserve identity on edit; do not test live product operations without permission.
4. Skin templates: compare each nine template field list with its canonical field contract and required/conditional/optional status; source-attribution and validation should be explicit.
5. Hair Color intake: locate any existing category-specific intake in other frontend/backend files before concluding absence. Separate commercial products (color, developer, lightener, care, removal, etc.) from encyclopedia consultation knowledge.
6. Duplicate: reconcile UI gate with backend duplicate service, check snapshots, decision persistence, and QA/identity lifecycle; this is a documentation/code audit only.

### Status update
- Actual homepage operational menu: VERIFIED IN DOCUMENTED SOURCE.
- Product lines (5): VERIFIED IN INTAKE COMPONENT.
- Nine Skin template IDs/box lists: VERIFIED IN INTAKE COMPONENT and canonical V1.
- Controlled product category taxonomy in Gallery/intake: NOT VERIFIED.
- Hair Color commercial intake templates: NOT FOUND IN REVIEWED COMPONENT; repository-wide search/audit still required before an absence conclusion.
- Runtime/UI tests, end-to-end validation, and real product operations: NOT PERFORMED.

## 12) Change history
- **2026-11-30 — Verified source inventory:** inspected `NewHomePage.tsx`, `ProductIntakePanel.tsx`, and `docs/homepage/menu-structure.json`. Added observed menu/product-line/template/identity/duplicate facts and marked category taxonomy and Hair Color intake coverage as unresolved. No implementation or live product operations performed.


## 14) Preliminary audit — SKIN V1 field-contract completeness (2026-11-30)

### Verified strengths in the existing canonical SKIN specification
- All nine templates have dedicated field-contract subsections (5.1.1 through 5.9.1), with concepts/candidate keys, semantics, source/provenance, validation and unknown/conflict behavior, and consultation relevance.
- Strong product identity safeguards are repeated: exact brand/name, operator-selected Product Line, market/version/variant, size/GTIN/package version; no fabricated defaults; sibling-SKU evidence must not be transferred.
- Full INCI is distinguished from selected/key ingredients; partial ingredient lists are labeled partial; concentrations, pH, and efficacy are not inferred from INCI/order or product family claims.
- Claim/evidence boundaries and template-specific acceptance criteria exist in the canonical document. These are conceptual contracts and not proof of current DTO/API/database/UI implementation.
- The existing skin spec is substantive and should be preserved; review should target consistency and operational simplification, not rewrite.

### Gap identified in this preliminary audit
The canonical SKIN document has detailed per-field contracts and acceptance criteria, but a repository text scan did not find an explicit standardized field-level **MANDATORY / CONDITIONAL / OPTIONAL** classification vocabulary. The scan is preliminary (wording may use equivalents); therefore status is **REVIEW REQUIRED**, not a definitive absence claim. The next audit should derive a compact, operator-facing field matrix for each template using the existing contract, without changing schema or creating a second source of truth. Proposed rules for operator review:
- Required identity fields are either sourced/verified or explicitly marked UNKNOWN/NEEDS_REVIEW; do not block the operator by inventing values.
- Conditional fields are activated only when applicable (e.g., tint/shade, water-resistance claim, specific ingredient/concentration disclosed, rinse/leave-on instructions).
- Optional descriptive fields must not be mistaken for evidence or claims.
- Every field classification should include source type, validation, unknown/conflict handling, and review gate.

### Suggested audit sequence (skin)
1. Shared identity fields and default-value risk (50 ml, clear) — verify UI handling before classifying requiredness.
2. HYDRATING_MOISTURIZER and SUNSCREEN (identity/claim/evidence complexity).
3. BRIGHTENING_SPOT, ANTI_ACNE, EXFOLIANT (claim/evidence and warnings).
4. MICELLAR, TONER, CLEANSING_GEL (directions/format/source semantics).
5. OTHER_SKIN fallback and taxonomy/reclassification safeguards.
6. Produce one compact field matrix and operator review notes in this central workspace, then update the existing canonical SKIN spec only if an approved clarification is needed—same PR, no parallel document.

**No template was changed or newly approved during this preliminary audit.**


## 16) Draft field classification matrix — SKIN (operator review; not approved)

This is a working classification proposal derived from the existing V1 field contracts. It is not a schema proposal, and does not authorize UI/database changes. **Mandatory means the operator must attempt capture/resolve identity; if evidence is unavailable, explicitly mark UNKNOWN/NEEDS_REVIEW rather than inventing data.** This matrix should be reconciled against the existing spec before any canonical edit.

### Shared fields — proposed classification
| Field | Proposed class | Source / validation | Unknown or conflict behavior |
|---|---|---|---|
| Brand | MANDATORY identity attempt | Package or exact official source; retain exact brand text | UNKNOWN if unreadable/unavailable; identity review |
| Exact product name | MANDATORY identity attempt | Package front or exact SKU/manufacturer source; exact wording | UNKNOWN / identity review; do not substitute similar item |
| Product Line | MANDATORY operator selection | Select SKIN explicitly; never infer | Stop template flow if line not selected |
| Category / template | MANDATORY operator selection | One of existing nine SKIN templates; fallback only with reason | Uncertain mapping → REVIEW; no silent classification |
| Identity source / capture reference | MANDATORY source attempt | Package photos and/or exact manufacturer source; source date/market when relevant | If no identity source, keep draft/review; not QA-ready |
| Variant / shade / formula version | CONDITIONAL | Package/SKU/source for exact variant | Unknown stays unknown; do not default “clear” |
| Size and unit | CONDITIONAL identity detail, capture if label shows | Package or exact source; numeric value and unit validated together | Unknown allowed; no default 50 ml; possible duplicate review |
| GTIN / barcode | CONDITIONAL if present/available | Scan or visible digits; exact digits only | Unknown allowed; no fabricated barcode |
| Market / region | CONDITIONAL identity context | Package or exact regional official source | Unknown allowed; do not default IR |
| Packaging version | CONDITIONAL when distinguishable/relevant | Dated/observed package or exact source | Unknown if no clear version; packaging changes not automatically formula changes |
| Full INCI | CONDITIONAL / priority source field | Complete package INCI or exact official source same market/version | Label full vs partial; never reconstruct missing entries |
| Product-specific directions/warnings | CONDITIONAL when stated on source | Package or exact manufacturer directions | Unknown if source missing; do not invent directions |
| Manufacturer claims | CONDITIONAL — only capture claims actually present | Exact wording/source; claim remains MANUFACTURER_CLAIM | No claim inferred from category or ingredient |
| Scientific ingredient roles / efficacy interpretation | OPTIONAL research layer; never operator fact by default | Reliable ingredient/product-specific evidence; label INFERENCE/EVIDENCE separately | Unknown/conflict retained; not auto-verified |
| Extra observations | OPTIONAL | Operator observation labeled observation, not claim | Keep descriptive; no unsupported conclusion |

### Template-specific draft classification
| Existing template | MANDATORY (template routing / identity) | CONDITIONAL (capture if source/applicable) | OPTIONAL / research-only |
|---|---|---|---|
| HYDRATING_MOISTURIZER | Template selection; label-defined product format if stated | Texture, skin feel, day/night directions, hydration claim, humectants/emollients/occlusive-role ingredients, full/partial INCI, fragrance/alcohol disclosure | Scientific ingredient-role interpretation with independent sources; claims/evidence analysis |
| SUNSCREEN | Template selection; identity and exact market/version review | SPF, UVA notation/scheme, UV-filter list, water-resistance wording/duration, tinted/untinted, face/body scope—only if label/source provides | Independent protection/evidence interpretation; method/regulatory-context review |
| BRIGHTENING_SPOT | Template selection; exact intended-use/claim wording when present | Target discoloration, stated actives, disclosed concentrations, timeline/numeric claims, INCI | Scientific claim/evidence analysis; distinguish claim types and endpoints |
| MICELLAR | Template selection; product format/identity | Makeup-removal claims and target types, rinse instruction, eye-area claim/restriction, INCI | Product-specific cleansing performance evidence |
| TONER | Template selection; product identity | Stated function, format/texture, alcohol disclosure, exfoliating/hydration/soothing claims, INCI | Scientific analysis of actives/roles, pH or efficacy only if sourced |
| CLEANSING_GEL | Template selection; product identity | Rinse instruction, stated cleansing targets, frequency/directions, texture, surfactant/INCI details, claims | Mildness, pH, cleansing performance, or tolerance interpretation only with suitable evidence |
| ANTI_ACNE | Template selection; exact product claim and market/label identity review | Claimed target, active ingredient naming, concentrations, leave-on/rinse-off, directions/warnings, INCI | Product-specific evidence; ingredient mechanism separated from outcome claim |
| EXFOLIANT | Template selection; product identity and exact stated type where available | Physical/chemical/enzyme classification, named ingredients/particles, concentration, pH, usage directions/frequency, warnings | Evidence and interpretation; never infer strength or safety from ingredient names |
| OTHER_SKIN | Template selection; operator records why no specific template fits | Exact product type, intended function/area, INCI, directions, claims, warnings, attributes | Research classification; if a recurring type emerges, propose taxonomy revision rather than ad hoc fields |

### Proposed consistency rules (for review)
- A field can be **mandatory to attempt**, while the value can remain UNKNOWN; requiredness must not encourage fabrication.
- CONDITIONAL fields are triggered by the exact product, claim, label, or applicable variant—not by assumptions.
- OPTIONAL fields should not block intake and must not be mistaken for QA or verified knowledge.
- A source-bound claim is captured as MANUFACTURER_CLAIM; independent support is separately EVIDENCE; analyst interpretation is INFERENCE; missing/contradictory data remain UNKNOWN/CONFLICT.
- Template-specific fields should map to existing authorized destinations only after backend contract audit. Do not create persistent fields or change UI as part of this documentation step.
- Category/template selection is a routing choice; it is not a complete scientific classification and cannot suppress overlapping claims/attributes.

**Next audit action:** compare this draft matrix to the canonical V1 acceptance criteria and current intake persistence mappings; revise classifications before presenting to operator for approval.


## 18) Hair Color repo-wide findings — preliminary (2026-11-30)

The recursive repository tree confirms related Hair Color files and tests, but their role must be separated carefully:

- `app/hair_color/adapter.py` is an isolated, engine-neutral adapter boundary, draft contract version `0.2-draft`. Its module header explicitly says it does not implement hair-color chemistry, infer facts from images, access the database, or publish results; engine is injected, tests use synthetic engines.
- The adapter has request/response envelope fields, consultation status/state enums, reason codes, and prohibited execution/decision fields. It explicitly excludes chemical execution instructions and prevents the adapter from controlling authoritative workflow decisions.
- `tests/schemas/hair-color-adapter-0.2-draft.schema.json` and `tests/test_hair_color_adapter_schema_contract.py` are structural draft-contract artifacts. The test asserts enum alignment and schema constraints; it is not evidence of scientific validation, production consultation engine, or commercial Hair Color Product Intake templates.
- Existing Hair Color encyclopedia documentation and synthetic catalog preview remain in the knowledge/consultation domain. They are not the Product Master category intake source.
- An older generic `PRODUCT_INTAKE_CONTRACT_v1.md` is explicitly marked HISTORICAL and says not to use as current Skin baseline; its authority is not fully reconciled. Do not reuse it as governing intake template. Current Skin baseline points to the Skin-specific execution contract v1.1 and Source Retirement Register.

**Finding:** Hair Color has related isolated adapter/draft-contract code, but no verified commercial product-category intake template family has been established by this review. This distinction is now recorded so that existing adapter work is reused/referenced, not duplicated or misrepresented as intake templates.

**Next research priority:** read the current Hair Color encyclopedia manager boundaries and relevant Product Intake governance/current Skin contract + source retirement register. Then audit whether any existing backend/catalog fields or category data can support product-intake templates. No implementation, adapter modification, schema change, or chemistry/procedure advice is authorized by this audit.

## 19) Acceptance / operator review gates

- [ ] Actual Gallery category inventory verified (separate observed UI from proposed taxonomy)
- [ ] Shared field contract approved
- [ ] Skin nine-template audit completed with any changes routed through existing canonical spec
- [ ] Hair Color product taxonomy reconciled with actual gallery products
- [ ] Hair Color template field contracts complete and source/validation/unknown rules defined
- [ ] Skeletons for HAIR / BEAUTY / TOOLS / OTHER recorded without full research
- [ ] Duplicate gate and identity rules reconciled with existing HBI implementation
- [ ] Operator review completed; decisions captured in this document
- [ ] Final scope/acceptance confirmed
- [ ] No UI/schema/API/DB/product operation was performed without explicit separate authorization



## 20) Skin authority reconciliation — canonical contracts and template spec (2026-11-30)

### Authority / status clarified
- **SKIN Product Intake Execution Contract v1.1** `docs/product-intake-knowledge-registry/SKIN_PRODUCT_INTAKE_EXECUTION_CONTRACT_v1.1.md` is the current PO-approved execution baseline. Its minimum DRAFT identity is `product_name` + `brand`; product_id is backend-generated after DuplicateCheck, except explicit legacy compatibility. Size, variant, barcode/GTIN and other metadata are captured when known. Requirements increase by lifecycle stage; optional fields do not block DRAFT.
- **P4 Product Intake & Governance Contract V1** `docs/P4_PRODUCT_INTAKE_GOVERNANCE_CONTRACT_V1.md` governs lifecycle, permissions, QA, approval, activation and mutation governance. It remains separate from intake template research.
- **Source Retirement Register** `docs/product-intake-knowledge-registry/PRODUCT_INTAKE_SOURCE_RETIREMENT_REGISTER.md` is active governance. It directs stale/historical docs to be preserved but not used as active parallel instructions. Do not reopen retired inventories or reconstruct lists; use active references and keep unresolved conflicts explicit.
- **SKIN_INTAKE_TEMPLATE_FORMS_V1.md** is marked **DRAFT specification for implementation planning**, although the nine template decisions themselves were PO-approved via Issue #406. Thus: template set = approved decision; detailed field-map/spec and its implementation = draft, not implemented/accepted runtime behavior. Existing matrix in this guide remains a proposal pending reconciliatory review.

### Lifecycle and field-contract corrections
- The current draft matrix's use of “MANDATORY” must not be interpreted as new mandatory columns/fields for DRAFT creation. Contract v1.1 minimum create identity is exact name + brand. Other identity details are captured when known; downstream lifecycle requirements increase under existing P4 gates.
- Empty vs UNKNOWN are distinct: empty means not populated; UNKNOWN is an explicit unresolved assertion; neither means safe or eligible.
- Product-level contraindication status before APPROVE must be supported by valid information or explicit UNKNOWN. This does not imply diagnosis/customer medical context or an eligibility boolean.
- V1 duplicate policy is exact product_id or exact barcode/GTIN => EXISTING; same brand/name with size/variant difference can be distinct/new path; ambiguous packaging/name => POSSIBLE_MATCH review. No fuzzy score or formal shade/formula identity key is authorized.
- Research → Evidence → QA/conflict resolution → ProductKnowledge. Research drafts and pending Evidence are not trusted knowledge; AI cannot approve, activate, bypass gates, or silently turn inference into FACT.

### Field-map / persistence audit — verified source-level findings
- Skin form spec explicitly states P0 documentation only, not UI implementation; one primary template is used and template is a layout, not exclusive scientific classification.
- Shared boxes are source_ref, source_type, market_region, stated_skin_goals, warnings_limits, usage_directions, key_ingredients, extras. Template-specific boxes are conceptual; document says only semantically compatible existing Evidence fields are structured, and unmapped values retain labels in claim text / remain UNKNOWN until review.
- Component source has a Skin-specific draft-box save path for existing products, with assertions carrying claim, source type/reference, and claim type; displayed save note keeps QA=PENDING and evidence_status=UNKNOWN. A separate evidence list/read-back panel is present in source. This is source observation only, not runtime verification.
- Component also contains generic research-draft input for claim, source type/reference, claim type, field, market and notes; Evidence rows are shown with QA/evidence/conflict statuses. No runtime/end-to-end tests were performed in this audit.
- The Skin template box map is not equivalent to Product Master schema. Mapping is partial and varies by template/label; unmapped template text must not be described as persisted in a dedicated structured field. Further precise per-template mapping audit remains open.

### Reconciliation result / next step
The prior draft classification matrix is useful as a research capture checklist, but must be adjusted to the lifecycle contract: identity minimum for DRAFT is brand + exact product name; the remaining fields are conditional/when-known or lifecycle-gated, not new DRAFT blockers. Complete the nine-template mapping audit against the canonical draft spec and current source mappings, preserving approved template decisions and not altering implementation. Then present only unresolved operator/PO decisions.

**No implementation, product registration, UI runtime, QA, or schema/API/DB changes were performed.**

## 21) Change history
- **2026-11-30 — Skin authority reconciliation:** read current Skin Execution Contract v1.1, P4 governance contract, Source Retirement Register, and Skin template specification. Clarified authority/status (approved template decision vs draft field specification), minimum DRAFT identity, lifecycle gates, UNKNOWN semantics, and partial evidence-box mapping. Updated next action to a lifecycle-aligned per-template mapping audit.


## 22) SKIN template-to-Evidence mapping audit — source-level (2026-11-30)

### Verified mapping coverage
The reviewed `ProductIntakePanel.tsx` helper `skinTemplateEvidenceField(template,label)` contains explicit mappings for all nine existing templates. The mappings target existing ProductKnowledge/Evidence-compatible field names; this is not a new schema and is not proof that values are stored as dedicated template columns.

| Template | Mapping observed | Important limitation |
|---|---|---|
| HYDRATING_MOISTURIZER | format/texture → other_attributes; feel → manufacturer_claims; day/night → usage_instructions; hydration claim → claimed_benefits; ingredient roles → ingredient_roles; ingredient list/roles disclosure → ingredients | All values source-bound; map may combine concepts into existing field |
| SUNSCREEN | SPF/UVA/tint → other_attributes; filter type → ingredients; water-resistance → manufacturer_claims; face/body → known_use_cases | Regulatory context/market/version remains essential; not structured SPF schema |
| BRIGHTENING_SPOT | target → known_use_cases; actives → ingredients; timeline/numeric claims → manufacturer_claims | claim/time details not independently evidence-validated by mapping |
| MICELLAR | makeup/eye-area label claims → known_use_cases; rinse → usage_instructions | Suitability remains label-claim only |
| TONER | stated role → known_use_cases; alcohol → ingredients | Does not prove pH, exfoliation, or efficacy |
| CLEANSING_GEL | rinse/frequency → usage_instructions; stated focus → known_use_cases | No inferred surfactant, pH, mildness or acne effect |
| ANTI_ACNE | stated focus → known_use_cases; actives → ingredients; leave-on/rinse → usage_instructions | Mapping itself does not establish efficacy/safety |
| EXFOLIANT | exfoliant type/acids/particles → ingredients; frequency → usage_instructions; label irritation warning → contraindications | No inferred concentration, strength or safety |
| OTHER_SKIN | fallback boxes → other_attributes | Not a dedicated structured type or category expansion |

### Shared and product-specific persistence observations
- Shared capture boxes include goals/uses, warnings, directions, key ingredients and ingredient roles; each has an existing destination field in the source helper. Source reference/type are required by the save path.
- Product-specific box lists exist for **seven approved existing dossiers only**. The helper uses label-based generic mappings; labels matching ingredients/filters/peptides/acid disclosures map to `ingredients`, market/version and PA/UVA to `other_attributes`, water resistance/claim/test-result labels to `manufacturer_claims`. No dedicated product-specific mapping was verified for arbitrary new products.
- Template save path combines shared, selected-template, and product-specific boxes. It sends claim type + source type/reference, and the UI note says QA=PENDING, evidence_status=UNKNOWN. The source supports these observations; runtime persistence/read-back has not been exercised.
- Mapped field destination ≠ semantic verification. A field such as `ingredients` may receive a disclosed subset or label text; full INCI must remain explicitly full/partial and versioned. `manufacturer_claims` is not Evidence/efficacy.
- Unmapped fields are intentionally not silently given new schema. Current UI labels them as source-bound claims/unmapped; the audit does not establish whether every unmapped value is reliably retained in the backend without runtime test.

### Audit conclusion
**Template-to-existing-field mapping coverage: source-level VERIFIED for nine templates; persistence semantics and runtime: NOT VERIFIED.** There is no basis to expand the schema or alter the current mapping during this documentation pass. The remaining Skin review is to compare exact canonical box wording/validation against helper mapping, including any labels that fall through to `undefined`, and to inspect backend DTO/service behavior read-only. No template changes or product operations were performed.

## 23) Change history
- **2026-11-30 — Skin template mapping audit:** inspected mapping helpers and box-save path in ProductIntakePanel. Confirmed explicit mappings for all nine templates, shared field destinations, and seven existing-product-specific box lists. Documented semantic limitations and marked runtime/backend persistence read-back as unverified.


## 24) HAIR COLOR — existing gallery/knowledge inventory check (2026-11-30)

### Repository evidence and boundary
- Product Line selector in Product Intake currently offers `HAIR` only as the broad commercial line; the reviewed component has no Hair Color-specific template family.
- The Hair Color encyclopedia is explicitly a consultation/knowledge domain separate from commercial `HAIR` Product Line and Product Master. Do not use its consultation workflow as Product Intake.
- Existing encyclopedia catalog asset `docs/homepage/encyclopedia/hair-color/catalog/raeaka_bijourka_catalog.csv` contains Bijourka shade rows with brand, series, shade number/name, product description and 100 mL size. This is a shade-level catalog for one brand/source set—not a verified complete Gallery Product Master inventory or taxonomy for the Hair Color commercial line.
- The encyclopedia README contains consultation scope, project rules and its own governance; no category-intake field contract is established there. Bulk Product Intake runbook is Skin-only and requires explicit `product_line=SKIN`, so it is not a reusable Hair Color intake contract.

### Hair Color taxonomy — evidence-based refinement (still PROPOSED)
The first practical category candidate, based on the existing catalog, is **commercial hair-color product with brand/series/shade identity** (e.g., a shade-numbered dye product). This suggests identity attributes must preserve series, exact shade number and shade name, and packaging size. It does **not** establish the full taxonomy or support assumptions about permanent/demi/direct-dye chemistry.

| Candidate intake category | Evidence status | Decision status |
|---|---|---|
| Shade-numbered hair color product / color cream | Existing Bijourka catalog demonstrates shade/series/size rows | Candidate; confirm against actual Gallery products and packages |
| Developer / oxidant | Not established by reviewed catalog excerpt | Proposed only; inventory confirmation needed |
| Bleach / lightener | Not established by reviewed catalog excerpt | Proposed only; inventory confirmation needed |
| Toner / demi / semi/direct dye | Not established by reviewed catalog excerpt | Proposed only; terminology and actual products require review |
| Color-deposit mask/care | Not established by reviewed catalog excerpt | Proposed only |
| Color remover/correction product | Not established by reviewed catalog excerpt | Proposed only |
| Other hair-color product | Fallback concept | Proposed only; controlled fallback review needed |

### Next Hair Color audit action
Find read-only backend Product fields, category validation (if any), duplicate identity semantics, and any current Gallery product rows/catalog sources that establish the actual stock categories. Then reconcile a proposed taxonomy and mandatory/conditional/optional field matrix with actual operator/package evidence. No product registration, chemistry/procedure research, UI/schema/API/database change, or live inventory action was performed.

## 25) Change history
- **2026-11-30 — Hair Color inventory evidence:** reviewed Gallery operator guide, bulk-intake runbook, Product Intake strategy, Hair Color encyclopedia README and Bijourka catalog. Confirmed the catalog is shade-level supporting evidence, not comprehensive Product Intake taxonomy; Hair Color consultation and commercial intake remain separate.


## 26) Skin mapping + Product Master/category backend audit — read-only (2026-11-30)

### Anti-drift checkpoint
- **Pipeline location:** P5 Validation / field-contract audit, with P2/P3 source reconciliation.
- **Scope fit:** SKIN and HAIR COLOR only. No detailed work on other product lines.
- **No implementation or product operations:** no runtime UI test, API calls against operational HBI, DB query, registration, QA, inventory, schema or code changes.

### SKIN — mapping helper coverage
Re-fetched the current `master` ProductIntakePanel and inspected `skinTemplateEvidenceField(template,label)` against all nine V1 template box labels. Explicit mappings exist for every label in the current template arrays; no label in those arrays falls through to `undefined`. `OTHER_SKIN` intentionally routes fallback boxes to `other_attributes`.

This verifies the **label-to-existing-field mapping helper only**. It does not verify:
- that the save payload retains each box and label correctly in every scenario;
- backend DTO acceptance and persistence;
- product-knowledge read-back after saving;
- the semantics of the destination field for every box;
- any runtime/end-to-end behavior.

### Product Master backend — Category distinction
Read-only inspection of `app/models/product.py`, `app/models/category.py`, `app/core/governance.py`, `app/interface/product_service.py` (service), and `app/api/routers/products.py` on `master` shows:

- Product has optional `category_id` FK to Category; Product Line is a separate nullable field constrained to `SKIN, HAIR, BEAUTY, TOOLS, OTHER`.
- Category model V1 is constrained to six IDs: `BOOST, HAIR, BEAUTY, TOOLS, PERFUME, OTHER`. The category model's comment gives examples; the check constraint is the enforceable list.
- ProductIntakePanel currently exposes a free-text `category` state/input, but the reviewed ProductCreate payload does **not** include that free-text category. The ProductCreate frontend contract also does not expose `category_id`.
- The model/category definitions do not establish Skin subcategories or Hair Color subcategories. Product Line `HAIR` is not a Hair Color-specific category.
- Seed product records contain free-text `category` strings, but they are not evidence of current Gallery taxonomy or a controlled Category assignment/read-back.

**Result:** A material UI/backend category contract gap is verified at source level: intake displays/captures free-text category but the create payload omits it; controlled `category_id` is not exposed in the reviewed intake contract. Do not fix this here—implementation requires explicit authorization. Actual live Gallery categories/products remain UNKNOWN because no operational DB/UI inventory was queried.

### Hair Color — what backend evidence establishes
Product model supports only generic Product Line plus optional category FK; no dedicated Hair Color field or subtype/category validation was observed in the reviewed model. This is not proof that no other layer has Hair Color-specific behavior; current source audit was limited to Product model, category model, Product Intake component, Product create router/service contracts.

### Next bounded tasks
1. Continue read-only audit of ProductCreate schema, Category read/write paths and seeded category rows to determine how controlled categories are populated and whether existing source-level category assignment exists.
2. Inspect actual gallery product inventory only through an authorized read-only source; until then, keep Hair Color taxonomy proposals provisional.
3. Reconcile Hair Color candidate taxonomy and field contracts only after evidence from actual Gallery products/packages.
4. Skin: inspect the exact shared/product-specific box submission serialization and backend DTO/service save/read path. Keep runtime/read-back NOT VERIFIED unless actually exercised with authorization.

## 27) Change history
- **2026-11-30 — Skin mapping + Product/category backend audit:** confirmed no template-label fall-through in the current nine Skin mapping arrays; identified source-level category contract gap (free-text intake category omitted from create payload; Product uses optional controlled `category_id`; category ID list constrained to six generic values). Actual Gallery category/product inventory remains unverified. No code or operational changes.


## 28) Skin research serialization and Category intent — read-only (2026-11-30)

### Anti-drift checkpoint
- **Pipeline:** P3 extraction / P5 validation, with P8 evidence boundary review.
- **Scope:** SKIN and HAIR COLOR only. This pass is limited to source behavior and regression-test evidence.
- **No operational actions:** no live API/DB, UI runtime, product registration, QA, inventory, code changes, or schema changes.

### SKIN structured-box serialization — verified in source
- Shared, template, product-specific and “other” boxes are combined; blank values are filtered out. The save path requires source type and source reference.
- Each populated box becomes a ResearchAssertion with source type/reference, claim type, market (when supplied), and notes containing box kind, label, and template.
- When destination is `other_attributes` or mapping is undefined, the claim text includes the original box label prefix; otherwise the claim text is the box value. This preserves box label context for unmapped assertions in the Evidence claim.
- For the moisturizer hydration claim, the dedicated `claimed_benefits` assertion is separately serialized.
- ResearchDraftService validates required claim/source/source-reference and claim-type; sets QA=PENDING, evidence_status=UNKNOWN, and evidence_strength=UNVERIFIED; tags notes as research draft; invokes Knowledge rebuild.
- ProductKnowledgeService source states PENDING research assertions are excluded from ProductKnowledge. Evidence read-back panel is in UI source, but no runtime persistence/read-back was performed.

### Important category intent clarification
- Existing browser regression test `tests/browser/product-intake-category-evidence.spec.cjs` explicitly describes the category field as operator-only and verifies the create payload excludes category and knowledge/evidence fields.
- Therefore the free-text category omission is **not simply an accidental loss of Evidence or Knowledge**: current test coverage treats it as intentional separation. However, controlled Product.Category assignment still is not wired in the reviewed ProductCreate form contract. Whether category should be captured as Product Master taxonomy remains a Product Owner decision; do not change the test or implementation in this documentation-only pass.
- ProductCreate schema confirms required Product Line and identity fields, optional market/version metadata and optional knowledge-seed fields. It has no `category_id`. ProductUpdate includes `category_id` and Product Line as informational/operator-controlled fields, but create-intake category contract remains unresolved.

### Findings and residual unknowns
- Skin mapping/serialization is source-level verified; Evidence persistence, DB read-back, QA state behavior in operational UI remain NOT VERIFIED.
- Category model is constrained to six IDs; current browser regression test confirms the UI category input is deliberately excluded from create payload. Actual active category records, their labels and usage in Gallery products remain UNKNOWN without authorized operational read-only inventory.
- Hair Color Product Master does not have dedicated schema fields in reviewed model; proposed taxonomy remains provisional until actual gallery product/package evidence.

### Next bounded steps
1. Read-only locate and inspect Category seed/administration source (if present) and actual Gallery product/category inventory only through an authorized source.
2. Keep the category issue framed as an unresolved Product Owner contract decision, not an implementation bug, unless operational evidence shows mismatch.
3. Continue Hair Color evidence reconciliation; do not finalize category taxonomy or field requirements from the Bijourka catalog alone.
4. Maintain central doc and existing Draft PR; no new issue/PR.

## 29) Change history
- **2026-11-30 — Skin research serialization audit:** inspected serialization and ResearchDraftService boundaries; confirmed source-label preservation for unmapped assertions, blank-box filtering, source requirement, PENDING/UNKNOWN/UNVERIFIED states and draft exclusion from ProductKnowledge at source level. Reconciled category finding with existing browser regression test: category is intentionally operator-only in current create path, not evidence/knowledge. Controlled Category assignment remains unresolved; actual runtime/read-back and Gallery data remain unverified.


## 30) Category administration/seed path — bounded source audit (2026-11-30)

### Anti-drift checkpoint
- **Pipeline:** P4 Taxonomy/Attribute Mapping + P5 Validation; Category control-path research only.
- **Scope:** SKIN and HAIR COLOR only. This pass investigates the shared Product Master taxonomy contract without expanding detailed research into other lines.
- **No operational actions:** no live DB/API/UI, no code/schema/seed changes, no product registration, QA, inventory, or deployment.

### Verified source observations
- Re-fetched `app/models/category.py`: Category is a data-driven model with primary key `category_id`, Persian name, optional English name, active flag and sort order; the enforceable V1 constraint permits exactly `BOOST, HAIR, BEAUTY, TOOLS, PERFUME, OTHER`.
- Re-fetched `app/interface/schemas.py`: ProductCreate does not include `category_id`; ProductUpdate includes optional `category_id`.
- Re-fetched `app/api/routers/products.py`: Product create and informational update endpoints are present; no Category-specific endpoint is present in this router.
- Re-fetched `app/main.py`: registered routers list inspected; no Category router is imported or registered in the visible router registration list.
- Tried likely Category router/service/repository and seed file paths (`app/api/routers/category(s).py`, `app/services/category_service.py`, `app/repositories/category_repository.py`, `app/db/seed.py`, `scripts/seed_categories.py`); these exact paths were not found on the reviewed branch.

### Interpretation and UNKNOWNs
- **INFERENCE (limited source coverage):** a dedicated Category API/service administration path was not located in the inspected source paths. This does not establish that category rows cannot be populated through migration, startup SQL, scripts under another path, or another branch/deployment.
- **UNKNOWN:** active Category table rows and labels; actual Gallery product/category assignments; seed/migration source; any admin UI or non-HTTP population path; whether product create is expected to assign controlled Category in a future intake contract.
- Do not label this a defect or implement a category endpoint. Operator-only category separation remains intentional per regression test; Product Master controlled Category assignment is a separate unresolved PO decision.

### Next bounded actions
1. Continue locating migration/startup/seed files and any category UI using repository-tree or search capability if available; if source discovery remains unavailable, record the limitation rather than infer absence.
2. Actual Gallery taxonomy/product inventory can only be reconciled through an authorized read-only export/UI source; operational DB/API access was not used.
3. Continue Hair Color taxonomy work only once actual Gallery product/package evidence is available. Keep candidate types provisional.

## 31) Change history
- **2026-11-30 — Category control-path audit:** model/schema/product-router/main-router registration inspected; no Category API/service/seed path located in the inspected paths. Exact likely filenames were not found. Active rows, migrations/alternate seed path and Gallery assignment remain UNKNOWN. No implementation or operational changes.


## 32) Repository-tree and startup/seed audit — Category population (2026-11-30)

### Scope and checkpoint
- **Pipeline:** P4 Taxonomy / P5 Validation; shared Category population path only.
- **Scope remains:** SKIN + HAIR COLOR. Other lines Skeleton-only.
- **Read-only:** repository tree and source files; no operational database/API/UI, no code/schema/seed changes, no registration, QA, inventory, or deployment.

### Verified additional observations
- Recursive repository tree on `master` was reviewed for paths containing Category, seed, migration, startup, initial, or bootstrap. No dedicated Category seed file or Category migration path was found among returned paths; this is bounded to tree/path evidence and not proof of absence in every runtime/deployment source.
- `app/main.py` lifespan calls `init_db()` and `ensure_admin_account(db)`; no Category population call is visible in the inspected lifespan source.
- `scripts/seed_products_from_records.py` seeds Product, Inventory, ProductKnowledge and Evidence from JSON records. It does not create Category rows or assign Product.category_id in its reviewed Product constructor. This script is a seed utility, not an approved Product Intake registration path, and it includes Inventory writes; do not run it for this project intake investigation.
- `scripts/seed_test_db.py` creates a minimal temporary test fixture database with test Products only; it is not Gallery inventory or a Category seed source.
- Repository-tree migration paths were limited to scripts/migrations and a few named SQL migration scripts; none of the returned migration paths named Category. Migration coverage remains bounded to this tree listing.

### Status / interpretation
- **INFERENCE, limited source coverage:** no Category-row population mechanism was located in the reviewed master tree, startup source, or seed utilities.
- **UNKNOWN:** deployed/runtime Category rows and labels; whether population is manual, external, environment-specific, or via an unlisted process; actual Gallery product Category assignments; whether controlled Category should be assigned at ProductCreate.
- Do not execute seed scripts or query live operational systems. Operator-only intake Category remains intentional per regression test; the Product Master controlled Category contract is still a Product Owner decision.

### Next action
- Continue source research only if a more authoritative repository path or authorized Gallery export becomes available. Otherwise, pause this Category discovery and use a user-provided non-sensitive export/screenshot to reconcile actual rows and products when available. Hair Color taxonomy remains provisional until actual Gallery product/package evidence is received.

## 33) Change history
- **2026-11-30 — Category population path audit:** reviewed recursive master tree, app lifespan, product seed utility and test fixture. No Category seed/population source was located in inspected sources; seed utility does not create Category rows and is unsuitable for intake because it writes Inventory. Runtime rows and Gallery assignments remain UNKNOWN. No operational actions.


## 34) SKIN V1 — reconciled field contract matrix (2026-11-30)

### Pipeline checkpoint
- **Current position:** P4 Taxonomy & Attribute Mapping → P5 Validation, documentation-only.
- **Verified sources:** SKIN Execution Contract v1.1 (PO APPROVED baseline), P4 Product Intake & Governance Contract V1, and canonical Skin Template Forms V1 (nine approved templates).
- **Scope:** SKIN only. This is a reconciliation checklist, not a new contract, API/schema definition, or authorization to register products.

### Lifecycle-stage matrix

| Field / group | Capture classification | Requirement / trigger | Source and validation | UNKNOWN / conflict rule |
|---|---|---|---|---|
| Product name (exact) | MANDATORY for DRAFT identity | Required to create a DRAFT | Exact package or identity-confirmed source; preserve variant wording | Missing blocks minimum DRAFT identity; ambiguity → POSSIBLE_MATCH/review |
| Brand | MANDATORY for DRAFT identity | Required to create a DRAFT | Package or identity-confirmed source; normalize separately from product name | Missing blocks minimum DRAFT identity; ambiguity → review |
| Product Line = SKIN | MANDATORY classification decision | Operator selects; never infer | Existing Product Line selector and approved workflow | Unresolved line → REVIEW; no silent default |
| Primary Skin V1 template | CONDITIONAL/operator decision; required when using template capture | Select one of nine approved templates; layout is not exclusive scientific classification | Canonical template spec; closest valid template; OTHER_SKIN governed fallback | Unresolved classification → REVIEW/UNKNOWN; no invented template |
| Category / subtype | CONDITIONAL; controlled taxonomy unresolved | Only when governed controlled category is available | Actual Gallery Category inventory unverified; generic text is not controlled taxonomy | Do not fabricate IDs or labels |
| Variant / formula / version / market | CONDITIONAL identity context | Capture when it distinguishes identity, formula, directions, or claims | Exact package/SKU/GTIN or official source tied to same version/market | Unknown stays UNKNOWN; conflicts retained as separate assertions |
| Size / net content + unit | CONDITIONAL identity metadata; capture when stated | Capture whenever visible; may distinguish variant | Package or exact SKU; normalize unit without losing original text | Missing is not guessed; size differences → duplicate review |
| Barcode / GTIN | CONDITIONAL | Capture if present on package or exact source | Exact transcription and package match | Missing acceptable; conflicts → identity review |
| Package photos | OPTIONAL, strongly recommended | When available; front/back, label, barcode, directions | Operator-supplied images | Unavailable is recorded; photo alone does not establish all fields |
| Full INCI | CONDITIONAL enrichment, not DRAFT blocker | Only complete list from package/exact official source | Distinguish full vs partial; exact market/version | Partial list labelled; never borrow from sibling variant |
| Highlighted/key ingredients | CONDITIONAL, source-bound subset/claim | If package/source identifies them | Preserve names; distinguish from full INCI/evidence | Presence does not establish concentration or efficacy |
| Template-specific attributes | CONDITIONAL enrichment | Applicable fields for selected template, sourced | Canonical labels and compatible existing Evidence fields; unmapped label preserved | Empty, not stated, UNKNOWN and CONFLICT distinct; no new fields/mapping guesses |
| Manufacturer claims / intended purpose | CONDITIONAL, claim-by-claim | Material claims with source/version | Preserve wording; classify as MANUFACTURER_CLAIM unless independently supported | Claim is not evidence; conflicting claims retained |
| Directions / warnings / contraindications | CONDITIONAL enrichment; safety-status gate before APPROVE | Capture only when sourced; before APPROVE contraindication status must be supported information or explicit UNKNOWN | Exact package/official directions; no generated directions | “Not stated” ≠ “none”; no personal advice from incomplete data |
| Evidence / QA status | GOVERNED lifecycle fields, not intake free-fill | Existing Evidence QA, Product QA, readiness and lifecycle gates | Existing workflows authoritative | Intake completeness never silently upgrades QA/approval |
| Extras / unmapped attributes | OPTIONAL fallback | Genuine detail not represented by approved fields | Existing extras route; source-bound label/value | No persistent schema additions or parallel taxonomy |

### Gate interpretation
- DRAFT minimum remains **product_name + brand**, after DuplicateCheck; backend-generated product_id remains authoritative. Optional enrichment does not block DRAFT.
- Before QA/APPROVE/ACTIVE, requirements increase under Execution Contract v1.1 and P4 Governance. This matrix does not replace lifecycle gates.
- Nine Skin templates remain approved V1; this review does not declare runtime/UI completion.
- **Status:** RECONCILED DOCUMENTATION CHECKLIST — operator/runtime validation pending. No implementation, registration, read-back, or QA operation performed.

## 35) HAIR COLOR — identity and taxonomy field contract (draft 0.1, 2026-11-30)

### Pipeline checkpoint
- **Current position:** P1 Identity Resolution → P4 Taxonomy/Attribute Mapping → P5 Validation, research-only.
- **Scope:** HAIR COLOR only; non-color Hair remains Skeleton-only. Gallery package inventory is unavailable; all category families below are provisional candidates.

### Identity contract

| Field | Classification | Capture/validation rule | Status / unresolved |
|---|---|---|---|
| Brand | MANDATORY DRAFT identity | Exact package/confirmed source; normalize separately | Existing Product Master minimum |
| Exact product name / commercial line | MANDATORY DRAFT identity | Preserve exact package name; generic family label is not exact identity | Validate against actual packages |
| Product Line | MANDATORY operator-selected broad line | Existing selector currently exposes HAIR; Hair Color subtype remains proposal | Dedicated Hair Color Product Line not verified |
| Hair Color subtype | CONDITIONAL taxonomy assignment | Operator selection from reconciled controlled type; no text-only auto-classification | Actual Gallery IDs/labels and ProductCreate mapping UNKNOWN |
| Shade number / shade name | CONDITIONAL; required for shade-bearing products | Exact package transcription; preserve number/name and original format | Not applicable to non-shade products; no inferred shade |
| Variant / formula/version / market | CONDITIONAL identity context | Capture when it distinguishes formula, system, instructions, SKU, or market | Unknown stays unknown; do not merge versions/markets without evidence |
| Net content + unit | CONDITIONAL; capture if stated | Preserve original and normalized unit | Never borrow size from sibling product |
| GTIN/barcode | CONDITIONAL, if present | Exact package identifier | Missing acceptable; conflict → review |
| Packaging/version and photos | OPTIONAL capture aid, strongly recommended | Front/back and relevant label/instructions | Gallery evidence pending |
| Format (cream, powder, liquid, gel, etc.) | CONDITIONAL descriptive attribute | Package/source observation; separate from functional subtype | Format alone is not taxonomy identity |
| Manufacturer claims | CONDITIONAL, source-bound | Exact wording, source, market/version | Coverage, lift, duration, “gentle”, ammonia-free etc. remain claims |
| INCI / technical details | CONDITIONAL enrichment | Full vs partial list; quantitative values only if exact source states | UNKNOWN; no transfer from sibling items |
| Companion compatibility | CONDITIONAL only when documentation explicitly states | Capture exact companion/system/version and source | No inferred compatibility or ratios; no generated instructions |
| Directions and warnings | CONDITIONAL source transcription only | Exact package/official source and market/version | No synthesized/extrapolated procedure; conflicts flagged |

### Provisional category families — identity-oriented

| Candidate family | Boundary / distinction | Status |
|---|---|---|
| Shade-bearing color product (permanent / demi / semi / direct) | Preserve manufacturer system classification and exact shade identity; distinguish only when source supports | PROVISIONAL |
| Toner / gloss / color-refresh product | Separate only when manufacturer identifies it; may overlap other system labels | PROVISIONAL |
| Developer / oxidant | Non-shade identity; strength/volume and size only as stated, not derived | PROVISIONAL |
| Lightener / bleach | Separate type; format is attribute, not type substitute | PROVISIONAL |
| Pigment-depositing mask / conditioner / care | Color-deposit vs non-color care distinction only when source supports | PROVISIONAL |
| Remover / correction-support product | Exact stated type/claim; no correction procedure inferred | PROVISIONAL |
| Other Hair Color-related product | Fallback with exact package type and review reason | PROVISIONAL |

### Duplicate and validation gate (draft)
- Exact product_id or exact barcode/GTIN follows existing duplicate policy; no alternate matching behavior.
- For shade-bearing products, brand + commercial line/name + shade identifier + size + market/version are comparison attributes, **not a new formal identity key**. Ambiguity → POSSIBLE_MATCH/operator review.
- Non-shade items must not receive fake shade values. Different strengths/formulas/sizes/markets must not be collapsed.
- No fuzzy-score matching, automatic shade normalization, cross-brand compatibility, chemistry inference, or procedure generation.
- Package/source conflicts remain CONFLICT; absent fields remain UNKNOWN. Claims remain distinct from Evidence QA and Product QA.

### Evidence needed / operator review trigger
- Small representative Gallery sample across shade-bearing color, developer/oxidant, lightener, toner/demi/semi if present, pigment-care/remover if present. Front/back images plus barcode where available; no full inventory export required.
- Actual Gallery Category rows/labels and sample assignments are needed to reconcile taxonomy. This is a blocker for final taxonomy, not a reason to invent IDs.
- No operator decision requested yet; after package evidence, ask only the minimum decisions.

## 36) Change history
- **2026-11-30 — SKIN lifecycle-field reconciliation and HAIR COLOR identity draft:** aligned Skin capture matrix to Execution Contract v1.1 and P4 governance without changing canonical contracts; clarified DRAFT minimum vs lifecycle enrichment and contraindication UNKNOWN gate. Added Hair Color identity fields and provisional type families, pending actual Gallery package/category evidence. Documentation-only; no runtime validation, code, registration, Evidence/QA action, Inventory, or deployment.


## 37) Operational Product Intake Gap Audit — source review only (2026-11-30)

### Mission checkpoint
The work is to manage the real Gallery product-entry workflow in HBI. Repository review is a means to that end, not a separate architecture project. Do not request Gallery samples until a specific intake test is justified.

### Verified workflow capability / gap matrix
| Workflow step | Source-level finding | Operational status |
|---|---|---|
| Intake UI product-line selection | UI exposes SKIN, HAIR, BEAUTY, TOOLS, OTHER; selection is operator-driven | Source verified; live UI not tested |
| Identity capture | Intake draft captures brand, product name, variant, size, barcode/GTIN, market and packaging version fields | Source verified; runtime not tested |
| Duplicate gate | UI helper blocks EXISTING, requires identity recheck if fingerprint changes, and requires operator decision for POSSIBLE_MATCH | Source verified; live API behavior not tested |
| Create Product | UI imports and invokes createProduct; create is gated by DuplicateCheck helper | Source reviewed; no live registration |
| Category | Intake category is operator-only and intentionally excluded from Create payload by existing regression test | Source/test verified; actual Gallery category rows remain unknown |
| SKIN capture | Nine template definitions and field mapping exist; only seven existing product dossiers are wired to product-specific boxes; shared template UI is present | Source verified; real product workflow not tested |
| Research draft | ResearchDraftService attaches source-traceable assertions to an existing product; requires claim, source type/ref, valid claim type; sets QA PENDING and evidence UNKNOWN | Source verified; persistence/readback not exercised |
| ProductKnowledge | Research draft path calls knowledge rebuild; pending research is governed separately from trusted/approved knowledge (prior source review) | Source verified; runtime/readback not exercised |
| Evidence readback/review | Intake panel has getProductEvidence and verification actions in its imports | Presence verified; live behavior not tested |
| HAIR COLOR-specific capture | No Hair Color template/field contract is wired in the reviewed ProductIntakePanel source; Hair Color taxonomy remains provisional draft | Documentation draft only; not operationally verified |
| Runtime/QA | No real UI session, live API, database read-back, end-to-end intake, or QA approval was executed in this audit | NOT TESTED / NOT CLAIMED |

### Practical workflow to use when a real item is authorized for intake
1. Capture package identity and available label/barcode evidence.
2. Normalize brand, exact product name, variant/shade (if applicable), size, GTIN, market and package version; retain UNKNOWN rather than infer.
3. Run DuplicateCheck; stop on EXISTING; route POSSIBLE_MATCH for explicit operator decision; repeat check after identity changes.
4. Create only a DRAFT Product through the existing authorized intake path. Do not create stock, purchase, or QA records.
5. Research official/package sources; structure each statement with claim type, source type and exact source reference.
6. Save source-bound Research Draft; keep QA PENDING and Evidence UNKNOWN until independent review.
7. Read back the saved Product/Evidence/Knowledge records where access permits; document mismatches and unresolved fields.
8. QA/approval remains a separate authorized gate. Intake does not imply approval or activation.

### Immediate readiness conclusion
- **SKIN:** documentation and source-level intake building blocks exist; a real intake is not yet runtime-validated end-to-end. Use the existing SKIN path; do not redesign templates.
- **HAIR COLOR:** identity/taxonomy draft exists, but specialized intake capture and runtime path are not established by reviewed code. Do not treat the draft as operational.
- **Cross-line:** category persistence/population and actual Gallery Category values are still unknown; no category implementation work is authorized or recommended based only on this audit.
- **Next work:** map the existing authorized operator path to a minimal test protocol and readiness checklist; keep code/schema/UI changes out unless a specific failure is proven and separately approved.

This audit is source-based only. No product was created, no data was written, no evidence was verified, no QA was performed, and no inventory operation occurred.

### 37.1 Fresh ProductKnowledge source refresh — 2026-11-30 (correction to stale audit note)

A current-master read-only recheck of `app/services/product_knowledge_service.py`, `app/models/product_knowledge.py`, and `app/models/evidence.py` found that the previously reported ProductKnowledge `evidence_status` rebuild gap is **no longer present in the inspected source**. The rebuild now derives per-domain statuses and an overall status, and writes both `evidence_status` and `domain_evidence_status` in its update payload. The model also declares the domain-status field. This supersedes any earlier intake audit wording that treated the status-write omission as a current source defect.


**Observed derivation (source only):** domain CONFLICT / out-of-scope evidence / approved evidence / evaluated-empty are handled distinctly; overall status is derived from those domain results. This source inspection does not prove runtime persistence, current live rows, or independent test coverage. Tests were not executed in this session; test coverage for these specific status semantics remains NOT VERIFIED here.


**Disposition:** record this as an existing capability to REUSE, not a defect to implement. No code, schema, API, database, product, Evidence, ProductKnowledge, QA, lifecycle, Inventory, merge, or deployment action was performed.



## 38) Operator Runbook — first real intake (ready-to-use checklist)

### A. Before opening Intake
- [ ] Scope selected: SKIN or HAIR COLOR only.
- [ ] Package photos captured (front/back/side; legible label and barcode if present).
- [ ] Product identity facts transcribed from package; unreadable/absent items marked UNKNOWN.
- [ ] Product not confused with shade/size/market/packaging variants.
- [ ] No stock quantity, purchase, or QA action included in Product Intake.

### B. Identity and Duplicate Gate
- [ ] Product Line set by operator (not AI-inferred).
- [ ] Brand and exact commercial product name entered.
- [ ] Variant/shade and size captured if stated.
- [ ] GTIN/barcode, market, package/version captured when available.
- [ ] DuplicateCheck run after identity fields are complete.
- [ ] EXISTING → stop and inspect existing Product; do not create.
- [ ] POSSIBLE_MATCH → operator decision and documented rationale required.
- [ ] NEW → proceed; if identity changes, rerun DuplicateCheck.

### C. Product Master Draft
- [ ] Create only DRAFT through current intake.
- [ ] Confirm backend Product ID returned.
- [ ] Verify returned brand/name/line/identity fields.
- [ ] Keep identity_status/QA pending as returned; do not force approval.
- [ ] Category is not treated as persisted unless actual save/read-back proves it.

### D. Research and Knowledge
- [ ] Package and official sources prioritized; source market/version recorded.
- [ ] Each statement typed FACT / MANUFACTURER_CLAIM / EVIDENCE / INFERENCE / UNKNOWN / CONFLICT.
- [ ] Exact source reference attached to each Research Draft assertion.
- [ ] INCI only from matching product/version; full vs partial clearly stated.
- [ ] Directions/warnings transcribed, not generated or extrapolated.
- [ ] Missing facts remain UNKNOWN; source conflict remains CONFLICT.
- [ ] Research draft saved with pending review; no automatic QA/approval.

### E. Read-back and close
- [ ] Product record re-read from HBI and compared with captured identity.
- [ ] Evidence/research record re-read where available.
- [ ] ProductKnowledge result checked; pending/unverified claims not treated as trusted knowledge.
- [ ] Any failed mapping, missing save, or discrepancy logged as a concrete issue.
- [ ] Intake outcome: DRAFT_CREATED / EXISTING_MATCH / POSSIBLE_MATCH_REVIEW / BLOCKED / NOT_RUN.
- [ ] No inventory/stock-in or purchase record created as part of this run.

### F. Hair Color extra identity guard
- [ ] Shade number/name only when the package/product actually has one.
- [ ] Developer/oxidant, lightener, toner, remover, and care products are not assigned fake shade identities.
- [ ] Strength/volume, compatibility, mixing ratios, and directions are captured only if exact source states them.
- [ ] No shade normalization, compatibility inference, chemistry conclusions, or procedure generation.

This checklist is a run protocol, not a claim of completed runtime execution. Record evidence and the outcome for each checkbox during the first authorized real intake.


## 39) Authority alignment — HBI Product Intake program (2026-11-30)

### Correct execution authority
This Smart Product Intake central guide is a supporting product-intelligence reference only. The authoritative operational Product Intake/G8 tracker is Issue #283; phase order and program governance are Issue #403; Product Owner decisions for product characteristics/management are Issue #406. This guide must not replace those trackers or authorize work outside their gates.

### Current program checkpoint (reconciled to live issue bodies/comments)
- **Stage 2 — lifecycle / Stock-In:** implementation PR #599 is merged and exact-head CI/browser evidence was recorded. Stage disposition is still **PARTIAL / BLOCKED / NOT VERIFIED** until the unresolved legacy APPROVED records are reconciled from authorized read-only operational data. No local DB access is available in this chat; no mutation or cleanup may be attempted.
- **Stage 3 — product-management IA documentation:** existing Draft PR #598 is the documentation target, open/unmerged. The observed menu JSON parses and preserves nine observed main-menu entries. Proposed target is list-first product dossier; quality controls embedded before PO approval; direct PO approval to ACTIVE; Stock-In after PO acceptance; sellable quantity > 0 enters consultation candidate set, suitability remains consultation-engine/customer-context decision. User-path checklist steps remain NOT RUN absent operator/browser evidence. This review does not merge or accept PR #598.
- **Stage 4 — runtime UI implementation:** NOT AUTHORIZED / NOT STARTED by the current roadmap gate. No runtime, API, schema, DB, product, inventory, customer, or QA mutation is permitted based on this guide. A fresh explicit PO authorization and preceding-stage disposition are required.
- **G8 real operator pilot:** BLOCKED / NOT VERIFIED. Historical recovery found no matching local session; do not substitute live API writes or candidate creation.

### Review result for this guide
Sections 37–38 (source audit and operator runbook) remain supporting documentation. They are not a separate implementation roadmap, do not claim live execution, and must be read in the authority order above. Future work should advance the actual authorized issue/phase, not create more reporting artifacts in this guide.

No product registration, database change, inventory action, Evidence verification, QA, merge, or deployment occurred.


## 40) Current-master reconciliation — ProductIntakePanel and intake contracts (2026-12-11)

### 40.1 Branch / source checkpoint

- Current `master`: `73c31587dd9fd6559b8180a0b7832330f494513a` (includes the separately verified HP-06 merge from PR #674).
- This central guide remains in PR #677, Draft and unmerged. Its branch was advanced non-destructively with a two-parent merge commit:
  - merge commit: `566f6309a95dab8656a7b7357b60c9b1dcd82b6a`
  - parent 1: current master `73c31587dd9fd6559b8180a0b7832330f494513a`
  - parent 2: prior PR #677 head `0bdcd9f5ceed5ac31c5e589c8ac63fdeac9c6ec8`
- The PR branch now compares as **23 commits ahead / 0 behind** current master. Only the existing two documentation files remain in the PR diff: this guide and the product-management README link.
- No new Issue, PR, branch, UI, API, schema, database, product, inventory, or QA change was created in this checkpoint.

### 40.2 Verified current-master Product Intake behavior

Read-only source inspection of `frontend/src/pages/ProductIntakePanel.tsx`, `frontend/src/types/api.ts`, and `app/interface/schemas.py` confirms:

| Surface | Current-master observation | Disposition |
|---|---|---|
| Empty draft | `variant = "clear"`, `size_value = 50`, `size_unit = "ml"` | These are generic defaults, not facts about a newly captured product; they must not silently populate an unknown identity. |
| Edit fallback | `fromProduct()` converts missing/null variant to `"clear"` and missing/null size to `50 ml` | This can misrepresent legacy records during edit; preserve null/unknown instead of manufacturing identity. |
| Duplicate snapshot | The UI draft currently types size as a non-null number and serializes the current draft value | Unknown size cannot be reliably preserved while the draft model forces a number. |
| Create/update payload | Both paths send `draft.size_value`; both substitute `"ml"` when unit is blank | Payload behavior must be aligned with nullable identity fields; do not substitute zero or a generic unit. |
| Backend ProductCreate | `variant`, `size_value`, and `size_unit` are optional/nullable | The existing backend contract already permits unknown values; no schema change is justified by this finding alone. |
| Frontend ProductCreateRequest | The matching fields are typed optional/nullable | UI state and payload can be reconciled to the existing contract without adding a new API field. |
| Market region | Not present in current ProductCreate schema or ProductCreateRequest | Do not transplant the `market_region` payload/state from PR #669 without an approved backend contract. |

**Important product-specific exception:** the existing SKIN1004 preset in ProductIntakePanel explicitly sets `50 ml` for its identified product. That is a product-specific value, not the generic default. Preserve it only as long as its source/identity mapping remains valid; do not erase it while removing generic defaults.

### 40.3 Taxonomy and template reconciliation

- The canonical SKIN template specification remains `docs/homepage/product-management/SKIN_INTAKE_TEMPLATE_FORMS_V1.md` and defines these nine approved V1 codes: `HYDRATING_MOISTURIZER`, `SUNSCREEN`, `BRIGHTENING_SPOT`, `MICELLAR`, `TONER`, `CLEANSING_GEL`, `ANTI_ACNE`, `EXFOLIANT`, and `OTHER_SKIN`.
- The previously reported `frontend/src/config/productTaxonomy.ts` and `docs/homepage/product-management/PRODUCT_TAXONOMY_V1.md` paths were not found in the current-master repository tree during this checkpoint. Therefore their earlier branch-side taxonomy mismatch is **not confirmed as a current-master implementation defect**. Do not copy, activate, or reconcile those branch-only artifacts as if they were live master code.
- Any future taxonomy implementation must first identify the actual current-master category/configuration path and remain compatible with the nine approved SKIN template codes and existing legacy behavior.

### 40.4 Gate and next action

- **Confirmed defect/risk:** generic UI defaults and edit fallbacks can turn unknown variant/size into `clear / 50 ml`; this is a data-integrity risk in current master.
- **Available safe contract:** backend and frontend request types already permit null/omission for variant and size. A schema/API expansion is not currently indicated.
- **Not authorized:** runtime UI changes, schema/API/database changes, category activation, product registration, QA, merge, or deployment. The existing roadmap/gates remain authoritative.
- **Next bounded action:** prepare a focused implementation proposal and tests for nullable draft identity, duplicate fingerprint handling, and create/update payloads; preserve the explicitly identified SKIN1004 50 ml preset. Submit it for the required PO implementation authorization before changing runtime code. Do not extract the entire ProductIntakePanel or taxonomy files from mixed-scope PR #669.

### 40.5 Evidence boundary

This was a source-level read-only audit plus a documentation-branch synchronization. No UI/browser behavior was executed in this checkpoint; no product was registered; no ProductKnowledge or Evidence was written; no QA or inventory action occurred. CI was not triggered by the documentation synchronization commit.


### 40.6 Existing regression coverage and required focused tests

Read-only inspection of `tests/browser/product-intake-selected-skin-evidence.spec.cjs` confirms its fixtures use already populated products (including an explicit `clear / 50 ml` Neutrogena fixture and a 30 ml Anua fixture) to test source-bound research-draft behavior. Those tests do **not** establish that a new empty draft preserves unknown variant/size, nor that a legacy record with null identity metadata remains null during edit and save.

The focused implementation WP should add regression coverage for these exact cases before runtime changes are considered complete:

1. **New draft defaults:** empty variant, size value, and size unit remain empty/null; no `clear`, `50`, `0`, or `ml` is silently introduced.
2. **Product-specific known preset:** the existing SKIN1004 preset retains its explicitly sourced `50 ml`; the generic default fix must not erase it.
3. **Legacy edit hydration:** API values `null` / absent remain empty in the edit form; saving unrelated fields does not convert them to `clear / 50 ml`.
4. **Duplicate snapshot:** null size and blank unit are represented deterministically; changing from unknown to a known size invalidates the prior duplicate check; null and blank are normalized consistently with the backend contract.
5. **Create payload:** unknown variant/size are sent as null or omitted according to the existing request contract; no fabricated numeric size or unit is sent.
6. **Update payload:** unchanged unknown identity fields are omitted or preserved as null without overwriting the stored values; unrelated edits do not mutate identity.
7. **Known identity regression:** explicit package-backed variant and size values still flow through DuplicateCheck and create/update unchanged.
8. **No lifecycle bypass:** DuplicateCheck remains mandatory; EXISTING and unresolved POSSIBLE_MATCH continue to block creation; no QA/approval/activation behavior changes.

Test execution must be against the exact resulting code head. Existing CI/browser results from other commits are not transferable evidence for this WP.
