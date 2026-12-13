# HBI — مرجع نهایی یکپارچه لاین پوست و مشاوره پوستی
**شناسه:** HBI-SKIN-CONSULTATION-MASTER-INDEX-V1
**Issue حاکم:** [#689 — HBI Skin Consultation & Skin Line — Unified Master Index and Consolidation](https://github.com/vahidmaghsoudi2/hbi/issues/689)
**نسخه:** 1.0 — ممیزی و تجمیع وضعیت موجود
**تاریخ ممیزی:** 2026-12-13
**مبنای Git:** `master` @ `85fdd5990c5d319f5fdb488e510697d2bf677bac`
**وضعیت:** DOCUMENTATION BASELINE — NOT A PRODUCT / MEDICAL / OPERATIONAL ACCEPTANCE
**دامنه:** Skin Product Intake, Product Master, ProductKnowledge, Evidence, Skin Problem Bank, ProductProblemLink, Problem-to-Need, Customer Profile, Case Consultation, Recommendation, Outcome/Follow-up, Homepage and operational acceptance.

> این سند نقطه شروع واحد برای فهم وضعیت لاین پوست و مشاوره است. برای فهم وضعیت جاری، تصمیم‌ها، معماری، شکاف‌ها و ترتیب اقدام نباید لازم باشد Issueها و PRهای قدیمی جداگانه جست‌وجو شوند. لینک‌های منابع تخصصی در این سند فقط برای provenance، بررسی جزئیات اصلی یا اثبات ادعا نگهداری می‌شوند. هیچ داده یا بانک تخصصی موازی ایجاد نمی‌شود.

---

## 0. خلاصه مدیریتی

### 0.1 نتیجه ممیزی

اطلاعات لاین پوست و مشاوره قبلاً در چند خوشه مستند شده بود، اما یک مرجع عملیاتی واقعاً یکپارچه وجود نداشت. سند قبلی #683 بخش بزرگی از Product Gallery، Skin Problem Bank و ProductProblemLink را پوشش می‌داد؛ ممیزی تکمیلی 2026-12-12 نیز مسیرهای Customer Profile، Case، Need، Next Question، Outcome و Homepage را اضافه کرد. با این حال:
- بعضی بخش‌های اسناد قبلی دارای وضعیت‌های قدیمی‌اند که با تصمیم‌های بعدی تعارض دارند.
- برخی Issueها مرجع راهبردی‌اند، برخی tracker عملیاتی و برخی فقط تاریخچه/مدرک؛ نقش‌ها به‌روشنی از یک نقطه قابل فهم نبود.
- جریان‌های واقعی داده در Master به‌طور کامل به هم متصل نیستند و چند مسیر فقط ذخیره/نمایش دارند، نه مصرف تصمیمی.
- چند PR باز، branch-only هستند و نباید به‌عنوان قابلیت Master معرفی شوند.
- وضعیت عملیاتی G8 و پذیرش زنده محصولات از روی GitHub به‌تنهایی قابل تأیید نیست.

### 0.2 وضعیت کلی

| حوزه | وضعیت مستند در Master | وضعیت پذیرش |
|---|---|---|
| Product Master / Product Intake | مسیر ثبت و DuplicateCheck موجود؛ جزئیات no-guess و Smart Intake در مسیرهای جداگانه پیگیری می‌شوند | پذیرش زنده و read-back محلی کامل اثبات نشده |
| ProductKnowledge / Evidence | مدل‌ها، سرویس‌ها، Encyclopedia و مسیر Evidence موجودند | همه محصولات/ادعاها QA-approved یا consultation-ready نیستند |
| Skin Problem Bank | Map مرجع P01–P61 و Working Records موجود؛ UI فقط‌خواندنی | پذیرش پزشکی/Need برای کل بانک وجود ندارد |
| ProductProblemLink | مدل، سرویس، API، Candidate Retrieval و Explainable Suitability موجود | SUPPORTED و recommendation eligibility از این مسیر مجاز/اثبات‌شده نیست |
| Problem-to-Need | مدل/سرویس مستقل در Master پیدا نشد | PR #670 branch-only و unmerged |
| Customer Profile / ProfileFact | ProfileFact و context path موجودند | PR #686 روی شاخه مبتنی بر #670 است و در Master نیست |
| Consultation form / Next Question | ذخیره/نمایش Case consultation و بخشی از Next Question موجود | مصرف تمام عوامل فرم در Recommendation اثبات نشده |
| Recommendation | مسیر Need normalization و ProductKnowledge compatibility موجود | وزن‌ها/فرمول‌های #37 تصویب نشده‌اند |
| Outcome / Follow-up | Feedback، Follow-up، OutcomeAssessment و projection طولی موجودند | مصرف Outcome context در تصمیم Recommendation اثبات نشده |
| Homepage / E2E | مسیرهای UI و تست‌های مختلف وجود دارند | E2E کامل و تازه روی runtime اپراتور اثبات نشده |
| G8 | tracker و ابزارهای ایزوله وجود دارند | BLOCKED / NOT VERIFIED |

**قاعده:** DESIGNED ≠ IMPLEMENTED IN MASTER ≠ TESTED ON EXACT HEAD ≠ OPERATIONALLY VERIFIED ≠ PO ACCEPTED ≠ MERGED.

---

## 1. مرجعیت و حاکمیت — از این پس فقط از #689 شروع کنید

### 1.1 سلسله‌مراتب

| مرجع | نقش دقیق | چه چیزی را تعیین نمی‌کند |
|---|---|---|
| **Issue #689 + همین سند** | نقطه ورود نهایی، نمای یکپارچه، وضعیت جاری، نقشه مراجع، شکاف‌ها و ترتیب اقدام برای Skin Consultation / Skin Line | جایگزین مدل‌ها، رکوردهای تخصصی، قراردادهای اجرایی یا شواهد خام نیست |
| [#683](https://github.com/vahidmaghsoudi2/hbi/issues/683) | رجیستری cross-domain قبلی Product Gallery × Skin Problem Bank × Consultation؛ provenance و تاریخچه یکپارچه‌سازی | از این پس نقطه شروع روزمره نیست؛ تاریخچه و زمینه شکل‌گیری این مرجع است |
| [#403](https://github.com/vahidmaghsoudi2/hbi/issues/403) | نقشه‌راه بالادستی برنامه و ترتیب فازها در Product Knowledge × Problem Space × Evidence Relationships | وضعیت عملیاتی G8 یا تصمیم تخصصی Product Knowledge را جایگزین نمی‌کند |
| [#406](https://github.com/vahidmaghsoudi2/hbi/issues/406) | مرجع تخصصی Product Characteristics & Capabilities، تصمیم‌های PO درباره محصولات و دانشنامه | اثبات read-back زنده DB یا پذیرش Evidence هر محصول نیست |
| [#276](https://github.com/vahidmaghsoudi2/hbi/issues/276) | مرجع راهبردی Skin Product Intake | tracker اجرایی G8 یا مرجع cross-domain نیست |
| [#283](https://github.com/vahidmaghsoudi2/hbi/issues/283) | tracker عملیاتی Product Intake / G8 و شواهد پایلوت | مجوز تغییر Schema/DB یا پذیرش زنده بدون evidence نیست |
| [#396](https://github.com/vahidmaghsoudi2/hbi/issues/396) | مرجع کنترل retirement، provenance و منابع قدیمی | مأموریت بازیابی تکراری یا مسیر Intake مستقل نیست |
| [#294](https://github.com/vahidmaghsoudi2/hbi/issues/294) | گیت کشف زبان مشتری و مجوز منبع Customer Language | بانک مشکلات یا corpus تأییدشده ایجاد نمی‌کند |
| [#37](https://github.com/vahidmaghsoudi2/hbi/issues/37) | تصمیم باز وزن‌دهی Recommendation | هیچ وزن، درصد یا فرمولی را تصویب نکرده است |

### 1.2 مراجع تکمیلی Integration و تجربه مشتری

| مرجع | نقش / وضعیت |
|---|---|
| [#90](https://github.com/vahidmaghsoudi2/hbi/issues/90) | مأموریت broader Customer → Case → Recommendation → Gallery → Specialist → Feedback؛ Mission B پذیرفته شده، اما Gallery Browser Runtime و Full UI Journey در گزارش پذیرش PARTIAL و Production multi-product runtime UNKNOWN مانده‌اند |
| [#208](https://github.com/vahidmaghsoudi2/hbi/issues/208) و [#209](https://github.com/vahidmaghsoudi2/hbi/issues/209) | چارچوب Consultation و Reality Baseline اولیه؛ شروع از واقعیت موجود، نه طراحی greenfield |
| [#201](https://github.com/vahidmaghsoudi2/hbi/issues/201) | ممیزی Customer Profile / ProfileFact و مرزهای write/consent |
| [#223](https://github.com/vahidmaghsoudi2/hbi/issues/223) | Reality Gate برای Evidence Gap → Next Question؛ progressive profiling فقط جزئی و محدود |
| [#249](https://github.com/vahidmaghsoudi2/hbi/issues/249) | Outcome Assessment Reality Gate؛ رکورد نتیجه مستقل از Feedback و Follow-up |
| [#129](https://github.com/vahidmaghsoudi2/hbi/issues/129) | Integration trace تاریخی Profile → Consultation → Case → Recommendation؛ شکاف Sale trace در PR #141 رفع و ادغام شد |
| [#140](https://github.com/vahidmaghsoudi2/hbi/issues/140) | Recommendation → Sale traceability؛ PR #141 ادغام و post-merge verification ثبت شده |
| [#266](https://github.com/vahidmaghsoudi2/hbi/issues/266) | Seller workflow contract/provenance؛ گپ‌های seller role، decision entity و audit timeline؛ implementation مجاز نشده |
| [#175](https://github.com/vahidmaghsoudi2/hbi/issues/175) | Homepage full E2E pointer؛ گزارش پذیرفته‌شده قدیمی است و full current-master runtime acceptance تازه اثبات نشده |
| [#340](https://github.com/vahidmaghsoudi2/hbi/issues/340) | Product-line gallery و accounting attribution؛ mapping لاین/Category و COGS هنوز باز است |
| [#352](https://github.com/vahidmaghsoudi2/hbi/issues/352) | Homepage IA pointer و تاریخچه تصمیم؛ PR #395 در 2026-12-13 با merge commit bf952a54196bf9c6d3e0ee81f61ff227bbaa94b1 ادغام شده است؛ branch-only نیست. |

### 1.3 اسناد تخصصی — نقش و مرز

| سند در Master | نقش |
|---|---|
| `docs/product-intake-knowledge-registry/SKIN_PRODUCT_INTAKE_EXECUTION_CONTRACT_v1.1.md` | قرارداد اجرایی Skin Intake؛ lifecycle، identity، duplicate، evidence، UNKNOWN و AI boundary |
| `docs/product-intake-knowledge-registry/SKIN_PRODUCT_INTAKE_STRATEGIC_BASELINE_v0.1.md` | baseline راهبردی/مرزهای Skin، medical safety، Need و Recommendation؛ سند طراحی است نه مجوز اجرا |
| `docs/product-intake-knowledge-registry/SKIN_PROBLEM_SPACE_MAP_V0.1.md` | فهرست مرجع P01–P61 و مرزبندی ساختاری |
| `docs/product-intake-knowledge-registry/SKIN_PROBLEM_BANK_WORKING_RECORDS.md` | رکوردهای کاری، مرزها، Unknownها و صف‌های بازبینی انسانی |
| `docs/product-intake-knowledge-registry/SKIN_PROBLEM_BANK_CONSOLIDATED_REFERENCE.md` | تصمیم‌ها و provenance بانک مشکلات |
| `docs/product-intake-knowledge-registry/SKIN_PROBLEM_BANK_WORKSPACE_INDEX.md` | ناوبری قدیمی بانک مشکلات؛ از #689 شروع شود |
| `docs/product-intake-knowledge-registry/PRODUCT_FEATURES_TO_SKIN_PROBLEM_LINKING_STANDARD_V1_ISDIN_P5_PILOT.md` | استاندارد پژوهش ویژگی محصول و نمونه P5؛ پرونده پژوهشی است نه Product Master یا مجوز Recommendation |
| `docs/product-intake-knowledge-registry/PRODUCT_INTAKE_SOURCE_RETIREMENT_REGISTER.md` | provenance و controlled retirement |
| `docs/homepage/encyclopedia/skin/PRODUCTS.md` | فهرست/دفتر پژوهشی محصولات پوست؛ پژوهش مساوی Product Master یا QA نیست |
| `docs/homepage/encyclopedia/skin/README.md` و `DECISIONS.md` | مرز ناوبری دانش پوست و تفکیک Product Features از Problem Bank |
| `docs/architecture/HBI_CONSULTATION_MINIMAL_CONTRACT_v0.1.md` | قرارداد مفهومی Consultation؛ DRAFT / implementation not authorized |
| `docs/architecture/HBI_CONSULTATION_OUTCOME_ASSESSMENT_CONTRACT_v0.1.md` | قرارداد Outcome Assessment؛ DRAFT / implementation not authorized |
| `docs/11_customer_profile/` | مجموعه قراردادها، دیکشنری، roadmap و Reality Gateهای Customer Profile؛ برای وضعیت جاری از این Master استفاده شود |

---

## 2. معماری واحد و مرزهای داده

زنجیره مفهومی هدف:

`Product Capture → Product Identity / DuplicateCheck → Product Master → Approved Encyclopedia / Research → Evidence → QA / Conflict Resolution → ProductKnowledge → Product / Need Compatibility`

و در سمت مشتری:

`Customer Identity / Consent → ProfileFact + Current Case → Consultation Inputs → Need Normalization → ProductKnowledge Compatibility → Recommendation / Explainability → Customer Response → Follow-up → OutcomeAssessment → Longitudinal Profile Context`

Problem Bank و ProductProblemLink در کنار این زنجیره قرار می‌گیرند و نباید با Need matching یکی شوند:

`P01–P61 Problem Bank → ProductProblemLink → Candidate Retrieval → Explainable Suitability (Human Review)`

مسیر مستقل `Problem → Need` هنوز در Master تأیید نشده است.

### 2.1 مرزهای غیرقابل ادغام

- Product Master = هویت محصول واقعی و نسخه.
- Evidence = گزاره، منبع، claim type، provenance، QA و conflict.
- Approved Encyclopedia = محیط curated/authoring برای دانش پذیرفته‌شده، طبق تصمیم PO در #406.
- ProductKnowledge = تنها بانک عملیاتی runtime دانش محصول.
- Skin Problem Bank = Problem/P-code، تعریف و وضعیت بررسی؛ نه تشخیص پزشکی و نه Need.
- ProductProblemLink = ارزیابی رابطه Product ↔ P-code؛ نه Evidence QA، Product QA، Need یا Suitability.
- Problem-to-Need = نگاشت مستقل Problem به Need؛ در Master فعلی پیاده‌سازی آن اثبات نشده.
- Case = حقیقت رویداد/ویزیت جاری.
- ProfileFact = ویژگی پایدار مشتری، با provenance و consent.
- Feedback.outcome = disposition پاسخ مشتری؛ نه Outcome Assessment.
- FollowUp.status = چرخه عمر وظیفه پیگیری؛ تکمیل آن اثبات نتیجه محصول نیست.
- OutcomeAssessment = نتیجه صریح گزارش‌شده/مشاهده‌شده متصل به Case.
- Sale = تراکنش تجاری؛ نه مصرف محصول و نه نتیجه مراقبتی.
- Inventory / Stock-In = موجودی و عملیات تجاری؛ نه دانش محصول یا تأیید علمی.

### 2.2 طبقه‌بندی گزاره‌ها

در همه لایه‌ها این وضعیت‌ها جدا بمانند:

- `FACT`
- `MANUFACTURER_CLAIM`
- `EVIDENCE`
- `INFERENCE`
- `UNKNOWN`
- `CONFLICT`

`EMPTY ≠ UNKNOWN ≠ SAFE ≠ ELIGIBLE`. ادعای سازنده اثبات مستقل اثربخشی نیست. ثبت محصول، QA، ACTIVE، موجودی، ProductProblemLink و Recommendation eligibility وضعیت‌های مستقل‌اند.

---

## 3. Product Intake و Product Master

### 3.1 قرارداد اجرایی Skin V1.1

قرارداد `SKIN_PRODUCT_INTAKE_EXECUTION_CONTRACT_v1.1.md` مرجع اجرای Skin Intake است:
- ایجاد DRAFT با حداقل identity: product_name و brand؛ Product ID توسط backend پس از DuplicateCheck.
- Variant، size، unit، barcode/GTIN و packaging/version فقط در صورت دانسته‌شدن ثبت شوند.
- الزامات با lifecycle افزایش می‌یابد؛ optional field مانع DRAFT نیست.
- پیش از APPROVE، contraindication باید داده پشتیبانی‌شده یا assertion صریح UNKNOWN داشته باشد.
- EMPTY و UNKNOWN هر دو از ایمنی یا eligibility پشتیبانی نمی‌کنند.
- DuplicateCheck: exact product_id و GTIN → EXISTING؛ تفاوت size/variant می‌تواند مسیر distinct باشد؛ ابهام بسته‌بندی → POSSIBLE_MATCH برای بررسی اپراتور.
- AI مجاز به تحقیق/استخراج/پیشنهاد inference است، نه approve/activate/QA bypass.
- Research → Evidence → QA/Conflict Resolution → ProductKnowledge.

### 3.2 مسیر Smart Product Intake

- [PR #677](https://github.com/vahidmaghsoudi2/hbi/pull/677) مرجع زنده Smart Product Intake به دستور PO است؛ OPEN/DRAFT/UNMERGED و باید Draft بماند. سند مرکزی branch-only آن در `docs/homepage/product-management/SMART_PRODUCT_INTAKE/README.md` است.
- Intake-specific کارها باید در همان #677 ادامه یابد؛ این سند فقط نقش و وضعیت آن را خلاصه می‌کند.
- [PR #680](https://github.com/vahidmaghsoudi2/hbi/pull/680) اصلاح nullable identity defaults است؛ OPEN/DRAFT/UNMERGED با exact-head CI/Browser گزارش‌شده سبز. قبل از هر merge باید status و تست exact-head تازه، semantic behavior و PO authorization بازبینی شود.
- [PR #685](https://github.com/vahidmaghsoudi2/hbi/pull/685) به‌عنوان پیشنهاد ناامن no-guess بسته شده؛ صفر یا واحد پیش‌فرض و حذف preset واقعی SKIN1004 از اشکالات آن بود. از آن استفاده یا transplant نشود.
- هیچ‌یک از این شاخه‌ها به معنی تغییر Master نیستند.

### 3.3 GTIN و Bulk Intake

- [#398](https://github.com/vahidmaghsoudi2/hbi/issues/398) / PR #429: backend exact-GTIN lookup در Master ادغام شده.
- PR #431: اتصال UI به GTIN lookup باز و branch-only بوده؛ از Master UI فعلی فراخوانی endpoint اثبات نشده.
- PR #589: ابزار bulk intake ادغام شده؛ utility اپراتوری است، نه جایگزین Homepage و نه تکمیل مشاوره.

### 3.4 lifecycle و stock

- PR #599 ادغام شده: `QA_REVIEW + PO APPROVE → ACTIVE`; Stock-In فقط برای ACTIVE.
- PR #322 ادغام شده: candidate admission به sellable stock (available minus reserved) وابسته است.
- این گیت‌ها محصول را از نظر علمی/مشاوره‌ای تأیید نمی‌کنند.

---

## 4. Product Knowledge، Encyclopedia و Evidence

### 4.1 تصمیم منبع دانش

تصمیم PO در #406 (2026-11-18):
`Approved Encyclopedia → Evidence / Source Traceability → ProductKnowledge → Consultation`

- Approved Encyclopedia محل authoring/review دانش تأییدشده است.
- Evidence منشأ و پشتوانه گزاره را نگه می‌دارد؛ بانک موازی دانش نیست.
- ProductKnowledge تنها بانک عملیاتی runtime محصول است.
- فایل‌های پژوهشی و manifestها خودبه‌خود به Evidence QA یا ProductKnowledge تأییدشده تبدیل نمی‌شوند.

### 4.2 واقعیت فنی و کنترل‌ها

- PR #478: Evidence draft به Product انتخاب‌شده متصل می‌شود؛ PENDING evidence نباید ProductKnowledge را ایجاد/تغییر دهد.
- PR #537: GET دانشنامه read-only است و نباید row بسازد/داده تغییر دهد.
- PR #571: gapهای ProductKnowledge نمایش داده می‌شوند؛ نقص عادی دانش به‌تنهایی candidate را حذف نمی‌کند و contraindications بررسی‌نشده نباید «بدون منع» نشان داده شوند.
- PR #582: Acceptance Report فقط‌خواندنی است و Evidence QA، identity، Product QA و lifecycle را جدا نگه می‌دارد.
- PR #666: حفظ claim کامل در ProductKnowledge؛ این اصلاح فنی، Evidence QA یا refresh عملیاتی را اثبات نمی‌کند.
- `ProductKnowledge.evidence_refs` از `claim_id` استفاده می‌کند؛ read-back صحیح Evidence ID → claim_id → ProductKnowledge reference است.
- completeness reporter فقط پنج فیلد `ingredients`, `known_use_cases`, `usage_instructions`, `contraindications`, `evidence_refs` را بررسی می‌کند؛ این گزارش همه فیلدها یا consultation readiness را certify نمی‌کند.

### 4.3 هفت پرونده پژوهشی و شش محصول فعال

تصمیم جاری PO در #406:
- فعال: P1–P5 و P7 (شش محصول).
- P6 Clinique: RETIRED از active gallery/catalog/consultation؛ فقط ردپای حداقلی تاریخی حفظ شود. dossier آن تکمیل نشود و claims/formula محصول جایگزین به آن منتقل نشود.
- P7 Anua در scope فعال می‌ماند؛ Evidence و QA/conflict موجود آن بدون مجوز دستکاری نشوند.
- COSRX The 6 Peptide Skin Booster Serum: مقدار مرجع PO برابر **150 ml** است. یادداشت‌های قدیمی 200 ml superseded هستند. تطبیق بسته فیزیکی، GTIN، بازار و فرمول همچنان نیازمند بررسی جداگانه است.
- PR #594 OPEN/DRAFT/UNMERGED: manifest پژوهشی با 25 assertion (P1=5, P2=4, P3=4, P4=4, P5=4, P6=0, P7=4). تمام assertionها MANUFACTURER_CLAIM / UNVERIFIED هستند؛ این اعداد Evidence QA یا ProductKnowledge read-back نیستند.
- PR #504 مربوط به اصلاح Homepage recommendation results هنگام عدم دسترسی اپراتور است و OPEN/UNMERGED باقی مانده؛ E2E tracker نیست. PR #523 مرجع ابزار read-only هفت‌محصولی است؛ #175 مرجع Full Homepage E2E و #662 شامل تست‌های E2E مبتنی بر Fixture است.

---

## 5. Skin Problem Bank P01–P61

### 5.1 مرجع و ساختار

مرجع فهرست مشکلات پوستی، `SKIN_PROBLEM_SPACE_MAP_V0.1.md` با P01–P61 است. ده shelf سازمانی:
- S01 Barrier / Hydration / Surface
- S02 Oil / Sebum / Follicular Balance
- S03 Acne / Follicular / Pore Presentation
- S04 Pigmentation / Color
- S05 Redness / Inflammation / Rash
- S06 Infection / Infestation
- S07 Texture / Keratinization / Surface Growth
- S08 Lesions / Growths / Change
- S09 Sun / UV-Related Change
- S10 Systemic / Autoimmune / Clinically Significant Presentation

### 5.2 وضعیت پذیرش

- S01 فقط از نظر ساختاری/مرزبندی بسته شده؛ این پذیرش پزشکی نیست.
- S02–S10 ثبت ساختاری شده‌اند؛ ثبت ساختاری مساوی Accepted نیست.
- P01–P61 مرجع شناسه‌ها و ساختار است، نه فهرست مشکلات پزشکی تأییدشده.
- Need extraction و Problem→Need برای کل بانک پذیرفته نشده است.
- P06 در رکوردهای بانک به‌عنوان Clinical Anchor تعریف شده؛ نباید به‌عنوان یک مشکل مستقل قابل لینک/توصیه تلقی شود.
- P22 برای ProductProblemLink مستقل در محدودیت فعلی سرویس ممنوع است.
- Unknownهای بالینی، زبان مشتری، thresholds ایمنی و روابط بین موارد باید صریح باقی بمانند.
- Map و Working Records باید در جای خود بمانند؛ این سند خلاصه وضعیت است و نسخه دوم بانک نمی‌سازد.

### 5.3 Customer Language gate

Issue #294 و سوابق #295–#300/#314:
- repository-bounded source acquisition: صفر منبع Customer Language تأییدشده.
- Phase 2.1 BLOCKED؛ Gate 2 CLOSED؛ Customer Language Corpus NOT AUTHORIZED.
- این نتیجه فقط به محدوده منابع قابل دسترس مخزن مربوط است؛ نبود داده در خارج از مخزن را اثبات نمی‌کند.
- هیچ متن مصنوعی، fixture، سند روش‌شناسی یا متن محصول به‌عنوان زبان واقعی مشتری استفاده نشود.

---

## 6. ارتباط Product ↔ Problem و Product ↔ Need

### 6.1 ProductProblemLink — Master

در Master مدل، سرویس، API و candidate retrieval وجود دارد:
- `app/models/product_problem_link.py`
- `app/services/product_problem_link_service.py`
- `app/services/product_problem_candidate_retrieval_service.py`
- `app/services/explainable_suitability_service.py`
- `app/api/routers/product_problem_links.py`
- endpoint: `/api/v1/product-problem-links`

وضعیت‌های ذخیره‌پذیر فعلی:
- `CANDIDATE`
- `NOT_LINKED`
- `DEFERRED`

`SUPPORTED` توسط service validation و DB constraint رد می‌شود. محدودیت‌های P-code، P22، Map version و role allowlist جاری‌اند. Revision history append-only است.

Candidate Retrieval و Explainable Suitability:
- identity، QA، lifecycle، Evidence QA/conflict و Variant را بررسی می‌کنند.
- Candidate را به Supported ارتقا نمی‌دهند.
- خروجی human-review-only است و `recommendation_eligible=false` باقی می‌ماند.
- نبود Candidate به معنی نبود محصول مناسب نیست؛ از UNKNOWN / NOT ASSESSED استفاده شود.

### 6.2 ProductKnowledge → Need compatibility

در Master مسیر مستقلی وجود دارد:
- customer-side concerns/factors از طریق `need_normalization.py` به canonical Need تبدیل می‌شوند.
- product-side `ProductKnowledge.known_use_cases` از طریق `product_compatibility.py` به canonical Need تطبیق داده می‌شود.
- phrase مبهم/ناشناخته نباید حدس زده شود و unmapped می‌ماند.

این مسیر P-codeهای Problem Bank را مستقیماً مصرف نمی‌کند.

### 6.3 Problem → Need

- مدل/سرویس/API مستقل ProblemNeedMapping در Master ممیزی‌شده پیدا نشد.
- PR #670 شامل proposal/decision ledger، source-readiness و separation-of-duties است؛ OPEN/UNMERGED، 60 فایل، 174 ahead / 26 behind در snapshot ممیزی، diverged و mergeable=false.
- allowlistهای readiness در شاخه #670 خالی ثبت شده‌اند؛ هیچ P-code به‌طور پیش‌فرض برای PO acceptance آماده نیست.
- merge/cherry-pick مستقیم #670 ممنوع است؛ ابتدا diff، commitهای عقب‌مانده، migration/startup effects و exact-master reconciliation لازم است.
- PRهای #686 و #687 بر پایه شاخه #670 هستند؛ branch-only محسوب می‌شوند، نه Master.

### 6.4 تصمیم مجوز

وجود یک P-code، نام محصول، ترکیب یا claim تبلیغاتی مجوز ایجاد رابطه supported یا Recommendation نیست. Proposer، reviewer و PO باید جدا و قابل ردیابی باشند؛ self-review ممنوع.

---

## 7. Customer Profile، Case و Consultation

### 7.1 Customer / ProfileFact

- Customer ریشه هویت مشتری است.
- Case مرز و حقیقت رویداد/ویزیت جاری است.
- ProfileFact برای ویژگی پایدار مشتری با provenance و consent به‌کار می‌رود.
- در ProfileFact v0.1 کلیدهای مجاز شامل `skin_profile`, `hair_profile`, `scalp_profile`, `age_range`, `concerns` هستند.
- value_stateهای `KNOWN`, `UNKNOWN`, `PREFER_NOT_TO_SAY`, `NOT_APPLICABLE` معتبرند؛ حذف فیلد به‌تنهایی به معنی UNKNOWN نیست.
- consent و actor/provenance و audit باید حفظ شوند.
- RAW EVENT ≠ PROFILE FACT ≠ DERIVED INSIGHT ≠ RECOMMENDATION.
- خرید، مشاهده اپراتور یا پاسخ یک جلسه به‌طور خودکار Preference یا ProfileFact پایدار نمی‌شود.

### 7.2 Current consultation و Case

PR #513 و #658 ادغام شده‌اند:
- current consultation inputs از durable Customer fields جدا نگه داشته می‌شوند.
- Case consultation envelope با مسیر GET/PUT ذخیره و بازخوانی می‌شود.
- `consultation_v1` در `Case.evidence_gaps` ذخیره و در Consultation Output نمایش داده می‌شود.
- فیلدهایی مانند affected_areas، duration، severity، aggravating_factors، current_products و notes در مسیر ذخیره/نمایش دیده می‌شوند.
- مصرف تمام این فیلدها در Need normalization یا RecommendationService اثبات نشده؛ نباید صرفاً به دلیل ذخیره شدن، آن‌ها را ورودی تصمیم Recommendation فرض کرد.

### 7.3 Next Question / Progressive Profiling

- #223 Reality Gate، Progressive Profiling را PARTIAL ارزیابی کرد.
- بخشی از ProfileFact context و Case answer handling وجود دارد.
- Question selector عمومی/هوشمند یا تصمیم‌گیری خودکار بر اساس همه evidence gaps را نباید فرض کرد.
- PR #226 و مسیرهای بعدی باید با Master فعلی خوانده شوند؛ PRهای قدیمی #511 و #524 branch-only/closed-unmerged هستند و قابلیت Master نیستند.

### 7.4 PR #686 — Operator-owned Customer Profile

- PR #686 OPEN و unmerged است و branch آن بر پایه `fix/consultation-market-neutral-20261128` (شاخه PR #670) قرار دارد.
- محتوای آن شامل پروفایل اپراتورمحور و version history است؛ تا زمانی که بر Master مستقل reconcile و merge نشده، قابلیت Master محسوب نمی‌شود.
- PR #686 را با ProfileFact موجود یا قرارداد Customer Profile اشتباه نگیرید.

---

## 8. Recommendation، Explainability و وزن‌ها

- RecommendationService در Master از canonical Need و ProductKnowledge/known_use_cases استفاده می‌کند.
- ProductProblemLink به‌عنوان ورودی مستقیم Recommendation در Master اثبات نشده است.
- Explainable Suitability مسیر توضیحی human-review-only است، نه مجوز Recommendation.
- وزن‌ها، درصدها، اولویت عددی و فرمول ترکیب Recommendation در Issue #37 OPEN / NOT APPROVED هستند.
- ترتیب candidate priority در #37 وزن نیست؛ Weight ≠ Gate ≠ Filter ≠ Signal.
- هیچ PR یا سند طراحی مجاز به ایجاد درصد، coefficient یا scoring heuristic تازه بدون تصمیم PO نیست.
- «No recommendation» خروجی معتبر است؛ نبود Candidate یا داده نباید به «محصول مناسب وجود ندارد» تبدیل شود مگر شواهد لازم وجود داشته باشد.

---

## 9. Feedback، Follow-up و OutcomeAssessment

- Customer Response و `Feedback.outcome` پاسخ/Disposition مشتری را ثبت می‌کنند.
- FollowUp lifecycle وضعیت وظیفه پیگیری را ثبت می‌کند؛ COMPLETED به معنی موفقیت محصول نیست.
- OutcomeAssessment ساختار مستقل Case-owned دارد و می‌تواند به Recommendation، Feedback، FollowUp یا Product لینک اختیاری داشته باشد.
- OutcomeAssessment باید نتیجه گزارش‌شده/مشاهده‌شده و provenance آن را نگه دارد؛ Sale یا FollowUp completion جایگزین آن نیست.
- PR #259 Longitudinal Outcome Context را به consultation payload اضافه کرده است.
- در ممیزی Master، مصرف `_outcome_assessment_context` در تصمیم RecommendationService اثبات نشده؛ بنابراین اثر تصمیمی Outcome history بر Recommendation = NOT PROVEN / GAP.
- قرارداد Outcome Assessment در `docs/architecture/HBI_CONSULTATION_OUTCOME_ASSESSMENT_CONTRACT_v0.1.md` هنوز DRAFT / implementation not authorized ثبت شده است.

---

## 10. Homepage، UI و جریان عملیاتی

- `frontend/src/pages/NewHomePage.tsx` مسیر اصلی Homepage در Master است.
- دانشنامه پوست دو مقصد مستقل دارد: Product Features و Skin Problems.
- Skin Problem Bank UI از Map و Working Records محلی P01–P61 را read-only نمایش می‌دهد.
- Skin Product Encyclopedia اطلاعات Product/ProductKnowledge/Evidence/Completeness را نمایش می‌دهد.
- PR #489 navigation را ایجاد کرده؛ صریحاً UI زنده ProductProblemLink در scope آن نیست.
- وجود دو صفحه و منوی مرتبط، relationship editor یا Recommendation bridge را اثبات نمی‌کند.
- PR #602 Product Management IA را در Master بهبود داده؛ full dossier UI یا ProductProblemLink UI را کامل نمی‌کند.
- PR #598 یک target IA branch-only است؛ runtime implementation نیست.
- #175 full Homepage E2E را دنبال می‌کند؛ گزارش پذیرفته‌شده آن قدیمی است و current-master runtime journey تازه ثابت نشده است.

---

## 11. PRها و شاخه‌های مهم — disposition در ممیزی 2026-12-13

### 11.1 باز / branch-only / نیازمند پیگیری

| PR | وضعیت در snapshot | حکم |
|---|---|---|
| [#670](https://github.com/vahidmaghsoudi2/hbi/pull/670) | OPEN/UNMERGED؛ 60 فایل؛ diverged؛ mergeable=false | Problem-to-Need و تغییرات گسترده؛ merge/cherry-pick مستقیم ممنوع |
| [#594](https://github.com/vahidmaghsoudi2/hbi/pull/594) | OPEN/DRAFT/UNMERGED؛ 25 assertion | Manifest پژوهشی؛ MANUFACTURER_CLAIM/UNVERIFIED؛ نه QA یا ProductKnowledge acceptance |
| [#677](https://github.com/vahidmaghsoudi2/hbi/pull/677) | OPEN/DRAFT/UNMERGED؛ PO-designated | مرجع زنده Smart Product Intake؛ باید Draft بماند |
| [#680](https://github.com/vahidmaghsoudi2/hbi/pull/680) | OPEN/DRAFT/UNMERGED | nullable identity candidate؛ نیازمند refresh و تصمیم مجزا |
| [#598](https://github.com/vahidmaghsoudi2/hbi/pull/598) | OPEN/DRAFT/UNMERGED | Homepage target IA؛ سند هدف، نه Runtime |
| [#521](https://github.com/vahidmaghsoudi2/hbi/pull/521) | OPEN/UNMERGED | Skin selector filter؛ branch-only |
| [#523](https://github.com/vahidmaghsoudi2/hbi/pull/523) | OPEN/UNMERGED | snapshot exporter؛ branch-only و scope هفت‌محصولی باید با شش محصول فعال reconcile شود |
| [#504](https://github.com/vahidmaghsoudi2/hbi/pull/504) | OPEN/UNMERGED؛ mergeable=false در snapshot فعلی | اصلاح Homepage recommendation results؛ E2E tracker نیست |
| [#686](https://github.com/vahidmaghsoudi2/hbi/pull/686) | OPEN/UNMERGED؛ base شاخه #670 | Operator-owned Customer Profile؛ Master نیست |
| [#687](https://github.com/vahidmaghsoudi2/hbi/pull/687) | OPEN/DRAFT/UNMERGED؛ base شاخه #670 | Skin evidence intake برای محصولات جدید؛ Master نیست |

| [#431](https://github.com/vahidmaghsoudi2/hbi/pull/431) | OPEN/UNMERGED | GTIN UI integration؛ branch-only |

### 11.2 ادغام‌شده‌های کلیدی که نباید دوباره اجرا شوند

- #141 Recommendation → Sale traceability.
- PR #395: Homepage single-source و sales customer search؛ MERGED در commit bf952a54196bf9c6d3e0ee81f61ff227bbaa94b1.
- #222 ProfileFact → Consultation Context trace.
- #226 Next Question vertical slice.
- #253 Outcome Assessment implementation؛ #259 Longitudinal context projection.
- #387 Evidence ambiguity classification; conflict همچنان fail-closed است.
- #429 exact GTIN backend lookup.
- #452 skin intake templates.
- #478 source-bound Evidence intake binding.
- #489 Skin Encyclopedia navigation.
- #493 read-only Problem Bank UI؛ #509 P01–P61 expansion.
- #513 current consultation input isolation.
- #537 read-only ProductKnowledge Encyclopedia GET.
- #571 ProductKnowledge gap disclosure.
- #582 read-only Acceptance Report.
- #589 bulk intake utility.
- #599 Product approval → ACTIVE / Stock-In guard.
- #602 Product Management IA.
- #658 Consultation form + read-only Problem Bank stage.
- #659 ProductProblemLink Candidate Retrieval.
- #660 Explainable Suitability / Consultation Output.
- #662 E2E / operational handoff tests (fixture evidence; نه live production data).
- #666 claim preservation.
- #678 market metadata non-authoritative.
- #684/#688 اسناد cross-domain canonical و اصلاح وضعیت.

### 11.3 منابع تاریخی/بازنشسته

PRهای قدیمی و superseded که در ممیزی 2026-12-13 بسته شده‌اند، از جمله #261، #265، #271، #289، #315، #342، #355، #358، #465، #295–#300، #314، #348، #356، #405، #411، #412، #416، #473، #520 و دسته draftهای S03–S10، فقط provenance هستند. بسته‌شدن آن‌ها به معنی حذف history، پذیرش Evidence، یا تکمیل عملیاتی نیست. #396 مرجع کنترل این retirementهاست.

---

## 12. شکاف‌ها و کارهای باقی‌مانده — ترتیب پیشنهادی

| اولویت | کار | وضعیت / شرط خروج |
|---|---|---|
| 1 | تثبیت سند Master و کنترل همه ارجاعات | این PR مستنداتی؛ بدون تغییر کد/DB |
| 2 | تازه‌سازی وضعیت Issue/PRهای کلیدی در #689 | ثبت snapshot تاریخ‌دار و exact headها |
| 3 | Product snapshot شش محصول فعال | فقط read-only از ماشین اپراتور؛ P1–P5/P7؛ بدون DB write |
| 4 | تطبیق Product identity / package / GTIN | COSRX=150 ml به‌عنوان تصمیم PO؛ physical package match هنوز جداگانه |
| 5 | Evidence reconciliation | Evidence ID → claim_id → ProductKnowledge reference؛ حفظ MANUFACTURER_CLAIM/UNVERIFIED تا QA |
| 6 | ProductKnowledge completeness / QA | تفکیک گزارش پنج‌فیلدی از QA کامل |
| 7 | P6 retirement runtime read-back | تصمیم RETIRED قطعی است؛ حذف از active views در Master/runtime هنوز read-back نشده |
| 8 | Problem Bank human/clinical review | بدون پذیرش خودکار P01–P61؛ Unknownها حفظ شوند |
| 9 | ProductProblemLink governance | وضعیت‌های فعلی حفظ؛ SUPPORTED بدون قرارداد/مجوز ممنوع |
| 10 | Problem-to-Need | ابتدا PR #670 را روی Master فعلی بازطراحی/reconcile؛ نه merge wholesale |
| 11 | Consultation input coverage | تعیین اینکه کدام Case fields واقعاً وارد Need/Recommendation می‌شوند |
| 12 | Outcome context consumption | تصمیم و WP مستقل برای اثبات/عدم مصرف در Recommendation |
| 13 | Recommendation weights | فقط پس از تصمیم صریح PO در #37 |
| 14 | Full Homepage / six-product E2E | snapshot تازه، داده واقعی و runtime evidence؛ #504 را با شش محصول reconcile کنید |
| 15 | G8 operational acceptance | تا دریافت raw operator evidence و read-back: BLOCKED / NOT VERIFIED |

### 12.1 تصمیم‌های لازم از PO

این سند هیچ‌یک از موارد زیر را به‌جای PO تصویب نمی‌کند:
- هرگونه تغییر scoring/weights در #37.
- پذیرش بالینی/Need برای P-codeها.
- مجوز Problem-to-Need implementation یا قبول branch #670.
- پذیرش محتوایی Evidence یا QA/ACTIVE محصول.
- تصمیم درباره مصرف Outcome context در Recommendation.
- merge PRهای runtime یا branchهای وابسته.
- بستن G8 یا اعلام E2E عملیاتی.

---

## 13. پروتکل به‌روزرسانی و جلوگیری از پراکندگی مجدد

1. **برای فهم وضعیت جاری فقط از #689 و همین فایل شروع شود.**
2. هر یافته تازه ابتدا به این سند و Issue #689 متصل شود؛ Issue/PR موازی برای ثبت خلاصه ساخته نشود.
3. اگر موضوع متعلق به یک مرجع تخصصی زنده مانند #677 یا #283 است، جزئیات اجرایی در همان مرجع تخصصی باقی می‌ماند؛ این سند فقط خلاصه وضعیت، authority و لینک مستقیم را به‌روز می‌کند.
4. هیچ داده تخصصی P01–P61 یا ProductKnowledge در این سند کپی و به بانک موازی تبدیل نشود.
5. هر وضعیت دارای تاریخ، SHA/PR head و نوع evidence باشد.
6. وضعیت branch-only با Master اشتباه نشود.
7. تغییر سند از branch → PR → CI → read-back → PO review → merge.
8. هیچ merge مستقیم به master و هیچ تغییر محلی در DB/launcher در این مأموریت مجاز نیست.
9. پس از Merge سند، Issue #683 باید به‌عنوان predecessor/provenance به #689 ارجاع دهد؛ Issueهای تخصصی فقط در نقش‌های تعریف‌شده باقی بمانند.
10. هر اصلاح بعدی همین فایل را به‌روزرسانی کند؛ نسخه یا فایل موازی جدید نسازید.

---

## 14. Source map — لینک‌های مستقیم provenance

- Cross-domain predecessor: [#683](https://github.com/vahidmaghsoudi2/hbi/issues/683)
- Program roadmap: [#403](https://github.com/vahidmaghsoudi2/hbi/issues/403)
- Product Knowledge roadmap / PO decisions: [#406](https://github.com/vahidmaghsoudi2/hbi/issues/406)
- Skin Intake strategic baseline: [#276](https://github.com/vahidmaghsoudi2/hbi/issues/276)
- Intake / G8 operational tracker: [#283](https://github.com/vahidmaghsoudi2/hbi/issues/283)
- Source retirement: [#396](https://github.com/vahidmaghsoudi2/hbi/issues/396)
- Customer language gate: [#294](https://github.com/vahidmaghsoudi2/hbi/issues/294)
- Recommendation weights: [#37](https://github.com/vahidmaghsoudi2/hbi/issues/37)
- Consultation framework/reality: [#208](https://github.com/vahidmaghsoudi2/hbi/issues/208), [#209](https://github.com/vahidmaghsoudi2/hbi/issues/209)
- Customer profile audit: [#201](https://github.com/vahidmaghsoudi2/hbi/issues/201)
- Next Question gate: [#223](https://github.com/vahidmaghsoudi2/hbi/issues/223)
- Outcome Assessment: [#249](https://github.com/vahidmaghsoudi2/hbi/issues/249)
- Broader integration: [#90](https://github.com/vahidmaghsoudi2/hbi/issues/90)
- Home E2E: [#175](https://github.com/vahidmaghsoudi2/hbi/issues/175)
- Product lines: [#340](https://github.com/vahidmaghsoudi2/hbi/issues/340)
- Homepage IA: [#352](https://github.com/vahidmaghsoudi2/hbi/issues/352)
- Active Problem Bank Map: `docs/product-intake-knowledge-registry/SKIN_PROBLEM_SPACE_MAP_V0.1.md`
- Problem Bank Working Records: `docs/product-intake-knowledge-registry/SKIN_PROBLEM_BANK_WORKING_RECORDS.md`
- Skin Intake execution contract: `docs/product-intake-knowledge-registry/SKIN_PRODUCT_INTAKE_EXECUTION_CONTRACT_v1.1.md`
- Product research registry: `docs/product-intake-knowledge-registry/PRODUCT_INTAKE_EVIDENCE_KNOWLEDGE_REGISTRY.md`
- Approved Encyclopedia decision: #406 comment `6989651765`
- Six-product / P6 / COSRX decision: #406 latest PO execution update, 2026-12-13
- Smart Intake living workspace: [#677](https://github.com/vahidmaghsoudi2/hbi/pull/677)
- Product-to-Problem branch proposal: [#670](https://github.com/vahidmaghsoudi2/hbi/pull/670)
- Current six-product manifest proposal: [#594](https://github.com/vahidmaghsoudi2/hbi/pull/594)

---

## 15. Final status — post-merge checkpoint (2026-12-13)

**Documentation consolidation:** MERGED into `master` through PR #690; merge commit `a6714e27cf2cec102347aacea7aa3e5b3a24b9ec`.
**Code / Schema / API / DB / Product / Evidence / QA / Inventory:** NOT CHANGED by PR #690.
**G8:** BLOCKED / NOT VERIFIED.
**Operational E2E:** NOT VERIFIED on a fresh current runtime.
**Next action:** continue the remaining work in Section 12 through its existing authoritative Issues/PRs. The documentation merge does not constitute Product, Evidence, QA, G8, or operational E2E acceptance.

## 16. Post-merge authority reset — binding PO decisions (2026-12-13)

The following decisions control current HBI Skin Consultation / Skin Line work:

1. **Clinique P6: RETIRED.** Excluded from active gallery, catalog, and consultation use. Do not complete or extend its product dossier. Do not transfer its claims or formula to another product.
2. **COSRX The 6 Peptide Skin Booster Serum: 150 ml.** 150 ml is the controlling reference size. Historical 200 ml values and assertions based on them are superseded and must not be used for current product identification, Product Master decisions, or consultation.
3. **Legacy-reference rule:** Skin-related GitHub material created before PR #691 was merged is historical context only, not an active authority for current decisions. Do not cite or rely on pre-merge claims, drafts, or duplicated records as current truth unless explicitly revalidated and re-adopted in this post-merge Master Index or a newer PO decision. This rule does not delete GitHub history or imply that valid code/contracts have been removed; it prevents legacy conflicting records from overriding current decisions.

These decisions supersede contradictory historical references. Preserve legacy material only for audit/provenance; do not present it as an active alternative.
