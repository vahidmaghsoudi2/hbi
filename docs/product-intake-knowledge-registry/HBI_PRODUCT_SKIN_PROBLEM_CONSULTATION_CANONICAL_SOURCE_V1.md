# HBI — مرجع Canonical محصولات، بانک مشکلات پوستی و مشاوره

**Document ID:** HBI-PRODUCT-SKIN-CONSULTATION-SSOT-V1  
**Status:** ACTIVE CANONICAL SOURCE — merged to `master` via PR #684 on 2026-12-12  
**Created:** 2026-12-12  
**Governing Issue:** [#683 — HBI Canonical Source of Truth](https://github.com/vahidmaghsoudi2/hbi/issues/683)  
**Initial audit baseline (historical):** `master @ 31ff501d5751872638be985630060d93955bb766`  
**Scope:** Product Gallery · Product Master · ProductKnowledge · Evidence · Skin Problem Bank · ProductProblemLink · Problem-to-Need · Consultation · Recommendation

> این سند مرجع یکپارچه و نقطه ورود این دامنه است. تا زمان Merge، فقط پیشنهاد مستنداتی در شاخه PR است. پس از Merge، Issue #683 و همین سند مرجع اصلی یکپارچه‌سازی می‌شوند. مراجع قدیمی در بخش تاریخچه و provenance حفظ می‌شوند؛ هیچ منبع تاریخی حذف یا بی‌دلیل بازنویسی نمی‌شود.

---

## 1. قاعده مرجعیت

از زمان پذیرش این سند، برای جلوگیری از تعارض مرجعیت: #403 مرجع بالادستی برنامه و ترتیب فازها، #406 مرجع roadmap تخصصی Product Knowledge، #276 مرجع راهبردی Skin Intake، و #283 tracker عملیاتی Intake/G8 باقی می‌مانند. #683 نقش registry و reconciliation cross-domain را دارد. سپس:

1. برای دامنه یکپارچه Product Gallery ↔ Skin Problem Bank ↔ Consultation، ابتدا به **Issue #683 و همین سند** مراجعه کنید.
2. Issue/PRها فقط مطابق disposition صریح همین سند نقش می‌گیرند؛ برخی منابع قدیمی صرفاً provenance هستند، اما #403 همچنان مرجع بالادستی برنامه و ترتیب فازها و #406 مرجع جاری roadmap تخصصی Product Characteristics & Capabilities باقی می‌مانند.
3. فایل‌های canonical دامنه‌ای (قرارداد Intake، Map و Working Records بانک مشکلات، کد و تست‌های Master) همچنان منبع داده/قرارداد تخصصی خود هستند. این سند جایگزین محتوای آن‌ها یا بانک‌های موجود نمی‌شود؛ نقش و تقدم آن‌ها را مشخص می‌کند.
4. هیچ قابلیت branch-only یا unmerged را قابلیت Master تلقی نکنید.
5. وضعیت‌ها را تفکیک کنید: **DESIGNED ≠ IMPLEMENTED IN MASTER ≠ TESTED ON EXACT HEAD ≠ OPERATIONALLY VERIFIED ≠ PO ACCEPTED**.
6. هر تغییر فنی/داده‌ای نیازمند WP محدود، مجوز مربوط و آزمون/Read-back است. این سند مجوز تغییر Schema، API، DB، Recommendation، محصول، Evidence، QA، موجودی یا lifecycle نیست.

## 2. معماری و مرزهای داده

| لایه | مسئولیت | نباید با چه چیزی یکی شود |
|---|---|---|
| Product Master | هویت یکتای محصول واقعی و نسخه | ProductKnowledge، موجودی، شواهد |
| Evidence | گزاره، منبع، نوع ادعا، provenance، QA و تعارض | ProductKnowledge تأییدشده یا ProductProblemLink |
| ProductKnowledge | دانش عملیاتی محصول و ویژگی‌های پذیرفته‌شده | Evidence خام یا بانک موازی |
| Skin Problem Bank | Problem/P-code، تعریف، مرز، روابط و وضعیت بررسی | Need، تشخیص پزشکی یا مجوز توصیه |
| ProductProblemLink | ارزیابی مستند ارتباط Product با P-code | Product QA، Evidence QA، Need یا suitability |
| Problem-to-Need Mapping | ارزیابی مستقل ارتباط Problem با canonical Need | رابطه مستقیم Product↔Problem |
| Consultation / Recommendation | ارزیابی مشتری‌محور و خروجی مشاوره | صرف وجود Candidate یا P-code |
| Inventory / Stock-In | موجودی فیزیکی و عملیات تجاری | Product Master یا پذیرش علمی محصول |

**قواعد غیرقابل مذاکره**
- Problem ≠ Need ≠ Symptom/Manifestation ≠ Clinical Condition/Diagnosis ≠ Safety/Referral Signal.
- Manufacturer Claim ≠ independent evidence ≠ proven efficacy.
- Product registration ≠ ProductKnowledge acceptance ≠ QA approval ≠ recommendation eligibility.
- ProductProblemLink Candidate ≠ Supported ≠ Suitability ≠ Recommendation.
- نبود داده یا Candidate به معنی نبود محصول مناسب نیست؛ از UNKNOWN / NOT ASSESSED استفاده شود.
- بازار جغرافیایی provenance است و نباید شرط تطبیق/رتبه‌بندی باشد؛ Variant و هویت واقعی محصول همچنان اهمیت دارند.
- Product Gallery باید از محصولات واقعی تشکیل شود؛ محصول فرضی و تطبیق صرفاً بر پایه نام مشکل ممنوع است.

## 3. مرجع‌های تخصصی موجود در Master

### 3.1 Product Intake و Product Master
- قرارداد اجرایی: `docs/product-intake-knowledge-registry/SKIN_PRODUCT_INTAKE_EXECUTION_CONTRACT_v1.1.md`
- مسیر اجرایی و وضعیت Intake/G8 در تاریخ ممیزی: Issue #283 (صرفاً tracker عملیاتی Intake/G8؛ وضعیت آن را با این مرجع cross-domain یکی نکنید).
- ثبت هویت/بارکد/کالای گالری: Issue #398 و قابلیت‌های جاری Product Intake.
- خرید و انبار/Stock-In: Issue #402؛ مسیر تجاری مستقل و پس از وجود Product ID.
- Product Intake taxonomy: `docs/homepage/product-management/SKIN_INTAKE_TEMPLATE_FORMS_V1.md`؛ ۹ دسته موجود. تصمیم PO قبلی: Serum قالب مستقل نیست و بر اساس کارکرد اصلی در یکی از دسته‌های موجود قرار می‌گیرد؛ serum فقط form/descriptor است.
- Homepage product-management IA: PR #602 ادغام‌شده؛ فهرست کالاها نقطه ورود اصلی است و از آن اقدامات پرونده/ویرایش در IA پیش‌بینی شده‌اند. PR #602 صریحاً تکمیل full dossier UI یا ProductProblemLink UI را ادعا نمی‌کند؛ تلاش Stage 4 در PR #647 بسته و ادغام‌نشده مانده است.
- Skin intake templates: PR #452 ادغام‌شده و سند ۹ template در Master؛ PR #449 نسخه قبلی است که بسته شد و ادغام نشد. مرجع جاری همان فایل template است، نه PR قدیمی.
- PR #589 ادغام‌شده، ابزار bulk intake اپراتوری برای 100–500 ردیف از طریق API موجود است؛ این ابزار مسیر موازی Homepage نیست و نباید بدون WP/تصمیم مجزا جایگزین مسیر موردنظر گالری شود.
- اطلاعات نامعلوم variant/size/unit نباید با پیش‌فرض ساختگی پر شود؛ PR #680 در تاریخ ممیزی Draft و unmerged است و فقط در صورت revalidation باید وضعیت آن به‌روز شود.

### 3.2 Product Knowledge و Evidence
- Product Knowledge roadmap جاری/تخصصی: Issue #406؛ مرجع جاری تصمیم‌ها و نقشه‌راه تیم Product Characteristics & Capabilities است. #683 فقط registry و reconciliation بین‌دامنه‌ای است و جایگزین #406 نمی‌شود.
- منبع داده عملیاتی ProductKnowledge: مدل و سرویس موجود در Master؛ بانک موازی ایجاد نشود.
- Evidence: منبع هر گزاره، claim_type، source_reference، QA/conflict و محدودیت‌ها باید حفظ شوند.
- تصمیم ثبت‌شده PO درباره دانشنامه: Approved Encyclopedia محل authoring/review دانش تأییدشده است؛ Evidence ردیابی و پشتوانه گزاره است؛ ProductKnowledge تنها بانک عملیاتی محصول است.
- سندها و manifestهای پژوهشی صرفاً منبع پژوهش‌اند؛ محتوای آن‌ها تا ثبت/Read-back/QA مجاز، به‌طور خودکار به ProductKnowledge یا Evidence تأییدشده تبدیل نمی‌شود.
- PR #478 ادغام‌شده، Evidence draft را به Product منتخب در Intake متصل می‌کند؛ pending-only Evidence نباید ProductKnowledge را ایجاد/تغییر دهد.
- PR #471 ادغام‌شده، نمایش پرونده‌های پژوهشی محصول را در دانشنامه فراهم کرده، اما P1–P7 را Product Master/QA-approved/active نمی‌کند.
- PR #537 ادغام‌شده، GET دانشنامه را read-only کرده و `other_attributes` و `domain_evidence_status` را نمایش می‌دهد؛ GET نباید row بسازد یا داده را تغییر دهد.
- PR #571 ادغام‌شده، شکاف‌های ProductKnowledge را توضیح می‌دهد؛ نقص عادی دانش به‌تنهایی candidate را حذف نمی‌کند و contraindications بررسی‌نشده نباید «بدون منع» نمایش داده شوند.
- PR #582 ادغام‌شده، Acceptance Report فقط‌خواندنی را ارائه می‌کند؛ Evidence QA، Product identity، Product QA و lifecycle را جدا نگه می‌دارد.
- PR #666 ادغام‌شده، متن کامل claim را در ProductKnowledge حفظ می‌کند؛ ادغام این اصلاح فنی، Evidence QA یا refresh عملیاتی ProductKnowledge را ثابت نمی‌کند.
- PR #650 ادغام‌شده، baseline مستند هفت Product ID را ثبت کرده؛ snapshot آن تاریخ‌دار و provenance-limited است و نباید به‌عنوان وضعیت زنده گالری استفاده شود.
- PR #532 ادغام‌شده، نسخه قبلی manifest هفت محصول را در Master ثبت کرد؛ PR #594 نسخه جدیدترِ unmerged است و نباید به‌جای Master فرض شود. تصمیم جدیدتر PO در #406 (2026-12-09) P6 Clinique را از active gallery/catalog/consultation بازنشسته می‌کند؛ dossier تاریخی می‌تواند برای audit حفظ شود، اما active scope نیست. PR #594 نیز صفر assertion برای P6 دارد.
- یادداشت محلی 2026-12-10 در PR #594 اختلاف مهمی ثبت می‌کند: فایل محلی 24 assertion دارد و P6 هنوز 3 assertion نگه داشته، درحالی‌که قرارداد #594 تعداد 25 assertion در P1–P5/P7 و صفر assertion برای P6 می‌خواهد. DB محلی فقط candidate بوده و هیچ query/read-back موفقی ارائه نشده؛ بنابراین نه آن فایل و نه DB محلی، مرجع پذیرش یا وضعیت زنده گالری نیستند.

### 3.3 Skin Problem Bank
- نقطه ورود و ناوبری: `SKIN_PROBLEM_BANK_WORKSPACE_INDEX.md`
- مرجع ساختاری شناسه‌ها: `SKIN_PROBLEM_SPACE_MAP_V0.1.md`، P01–P61.
- Working Records: `SKIN_PROBLEM_BANK_WORKING_RECORDS.md`
- مرجع تجمیعی: `SKIN_PROBLEM_BANK_CONSOLIDATED_REFERENCE.md`
- قواعد retirement و provenance: `PRODUCT_INTAKE_SOURCE_RETIREMENT_REGISTER.md`
- این منابع نقش متفاوت دارند؛ Map را جایگزین Working Records یا وضعیت پذیرش هر مشکل نکنید. P01–P61 فهرست مرجع عملیاتی است، نه تأیید پزشکی/Need یا مجوز محصول.
- UI بانک مشکلات در Master read-only است؛ نمایش رکورد به معنی consultation-ready بودن آن نیست.

### 3.4 روش Product ↔ Problem
- استاندارد پژوهش: `PRODUCT_FEATURES_TO_SKIN_PROBLEM_LINKING_STANDARD_V1_ISDIN_P5_PILOT.md`
- کد Master: `app/models/product_problem_link.py`, `app/services/product_problem_link_service.py`, `app/services/product_problem_candidate_retrieval_service.py`, `app/api/routers/product_problem_links.py`, `app/services/explainable_suitability_service.py`
- تست‌های اصلی: `tests/test_product_problem_link_service.py`, `tests/test_product_problem_candidate_retrieval.py`, API و explainability tests مربوط.
- مسیر API موجود: `/api/v1/product-problem-links`؛ شامل create/reassess/read/candidate retrieval تحت role gates موجود.
- Explainable Suitability در Master محاسباتی و read-only است؛ candidateهای فاقد blocker را همچنان HUMAN_REVIEW_REQUIRED می‌داند و `recommendation_eligible=false` برمی‌گرداند.

## 4. واقعیت Master در SHA مبنا

### 4.1 ProductProblemLink
مدل، سرویس و API در Master وجود دارند. وضعیت‌های ذخیره‌پذیر فعلی:
- `CANDIDATE`
- `NOT_LINKED`
- `DEFERRED`

`SUPPORTED` در validation سرویس و CHECK constraint دیتابیس رد می‌شود. سرویس فعلی:
- P-code را به P01–P61 محدود می‌کند؛
- P22 را برای لینک مستقل منع می‌کند؛
- نسخه Map را به `SKIN_PROBLEM_SPACE_MAP_V0.1` محدود می‌کند؛
- role/status allowlist فعلی را اعمال می‌کند؛
- revision history را append-only نگه می‌دارد.

این محدودیت‌ها وضعیت واقعی Master در SHA مبنا هستند؛ پیشنهادهای PRهای باز آن‌ها را تغییر نمی‌دهند.

### 4.2 Candidate retrieval و suitability
بازیابی Candidate و Explainable Suitability در Master موجود است. کنترل‌های هویت محصول، QA محصول، lifecycle، QA/conflict شواهد و Variant اعمال می‌شوند. این مسیر تأیید نهایی رابطه یا تولید خودکار Recommendation نیست.

### 4.3 Problem-to-Need
در Master مبنا، جست‌وجوی کد برای `ProblemNeedMapping` و `problem_need_mapping` نتیجه نداد. بنابراین مدل/سرویس/Schema مستقل Problem-to-Need در Master **NOT FOUND / NOT IMPLEMENTED** ثبت می‌شود. PR #670 شامل پیاده‌سازی پیشنهادی آن است، اما هنوز branch-only است.

### 4.4 Recommendation
RecommendationService در Master از canonical Need و ProductKnowledge/known_use_cases استفاده می‌کند. مصرف مستقیم ProductProblemLink برای تولید Recommendation در کد بررسی‌شده اثبات نشد. دو مسیر باید مستقل بمانند تا قرارداد و پیاده‌سازی مجاز، خلاف آن را ثابت کند.
Issue #37 همچنان OPEN است: وزن‌ها/درصدها، نقش Weight/Gate/Filter/Signal و فرمول ترکیب Recommendation تصویب نشده‌اند. اتصال تازه نباید scoring weight یا ضریب عددی ایجاد کند.

### 4.5 Market neutrality
PR #678 در 2026-12-07 ادغام شد و Market metadata را از منطق authoritative تصمیم‌گیری خارج کرد. Market همچنان provenance است. PR #668 و #670 نباید به‌عنوان منبع اجرای این تصمیم جایگزین PR #678 شوند.

## 5. ماتریس وضعیت Issueهای مهم

| Issue | نقش/دامنه تاریخی | Disposition در مرجع جدید |
|---|---|---|
| #260 | Product Intake collaboration و Reality Matrix تاریخی | Historical; از #278/#283 و اسناد فعلی پیروی شود |
| #37 | Recommendation Parameter Weighting | OPEN؛ وزن/درصد/فرمول و نقش پارامترها NOT APPROVED؛ هر اتصال تازه نباید scoring weight ایجاد کند |
| #329 | Product Intake ↔ Inventory ↔ Accounting/Sales audit | historical audit با SHA قدیمی؛ فقط provenance، وضعیت جاری از Master و Issueهای تخصصی خوانده شود |
| #276 | Strategic Skin Product Intake baseline | مرجع راهبردی جاری Skin Intake؛ نه وضعیت Runtime و نه tracker عملیاتی G8 |
| #278 | Historical Product Intake reconciliation | CLOSED / SUPERSEDED؛ خود Issue صریحاً #283 را تنها مرجع جاری Intake/G8 معرفی می‌کند؛ فقط provenance تاریخی |
| #283 | Product Intake/G8 operational tracker | مرجع عملیاتی جاری Intake/G8؛ وضعیت G8 باید از آخرین evidence/کامنت آن خوانده شود و این سند آن را تغییر نمی‌دهد |
| #293 | REC-V1 و comments قدیمی Problem Bank | بخش Problem Bank آن historical است؛ محتوای یکتا فقط به‌عنوان provenance |
| #294 | Skin Discovery Foundation | Historical discovery charter؛ latest recorded gate: 0 verified customer-language sources; corpus creation BLOCKED / NOT AUTHORIZED; absence in repo is not proof of absence externally |
| #396 | Source audit/retirement tracker | قواعد provenance و controlled retirement حفظ شوند |
| #403 | Unified three-domain roadmap | مرجع بالادستی برنامه و ترتیب فازها باقی می‌ماند؛ #683 فقط registry و reconciliation cross-domain است و آن را supersede نمی‌کند |
| #406 | Product Characteristics & Capabilities roadmap | مرجع جاری نقشه‌راه تخصصی تیم Product Characteristics & Capabilities؛ #683 فقط ثبت و تطبیق cross-domain را انجام می‌دهد و جایگزین آن نیست |
| #398 | Product registration/barcode | backend exact-GTIN lookup در PR #429 merged؛ UI lookup در PR #431 هنوز OPEN/UNMERGED است؛ از ساخت مسیر موازی پرهیز شود |
| #402 | Purchase/Inventory/Stock-In | مرجع تخصصی عملیات تجاری؛ شامل gap ثبت‌شده receipt replay/idempotency؛ مستقل از ProductKnowledge/Problem mapping |
| #410 | Red-team stale-source audit | provenance قواعد navigation و authority |
| #321 / PR #322 | Sellable-stock candidate admission | PR #322 MERGED؛ stock admission gate است، نه suitability/QA gate |
| PR #599 | Product lifecycle approval / Stock-In guard | MERGED؛ QA_REVIEW + PO APPROVE مستقیم ACTIVE می‌شود؛ Stock-In فقط برای ACTIVE مجاز است |
| #340 | Product-line gallery & accounting attribution | OPEN؛ Product.product_line با Category.category_id یکی نیست؛ mapping و COGS policy حل‌نشده |
| #352 / PR #395 | Homepage IA single source | #352 pointer/PO decision history؛ PR #395 OPEN/DRAFT/UNMERGED و branch diverged؛ سند آن در Master نیست |
| #175 | Homepage E2E mission | baseline تاریخی؛ full current-master cross-flow E2E هنوز باید جداگانه اثبات شود |
| #266 | Unified Seller Workflow Contract | design/proposal provenance؛ implementation authorization ندارد؛ seller role/decision surface/audit timeline gapها باید حفظ شوند |
| #386 / PR #387 | Same-source Evidence conflict classification | PR #387 MERGED؛ ambiguity به review می‌رود اما conflict persisted و blocking می‌ماند |
| #667 | درخواست تصمیم PO درباره PR #666 | Issue همچنان OPEN است، درحالی‌که PR #666 قبلاً MERGED شده؛ tracker از نظر وضعیت قدیمی است و باید پس از حفظ provenance به این مرجع ارجاع داده شود. |
| #667 | تصمیم Merge مربوط به PR #666 | فقط در صورت ارتباط با manifest/claim preservation به‌عنوان سابقه استفاده شود |

این فهرست جایگزین تمام Issueهای عمومی مخزن نیست؛ دامنه آن Issueهای مرتبط با سه حوزه و مسیرهای مجاور است. هر Issue تازه باید ابتدا با #683 تطبیق داده شود تا مرجع موازی ساخته نشود.

## 6. زنجیره PRها و تصمیم آن‌ها

### 6.1 Problem Bank / Source Governance
- #397: Source Retirement Register؛ ادغام‌شده.
- #409: Workspace Index و legacy-source navigation؛ ادغام‌شده.
- #413/#414 و #419–#428: Working Records و مرزبندی P-code؛ ادغام‌های مستنداتی.
- #433/#442/#444/#448/#450–#454: central source/navigation/readiness records؛ مستندات و اصلاحات بانک.
- #493: read-only Skin Problem Bank parser/UI؛ ادغام‌شده، بدون Need یا clinical acceptance.
- #509: نمایش P01–P61؛ ادغام‌شده، read-only.
- #472/#492/#517/#518/#519: readiness و human-intake source research؛ موارد یکتا در #519 ادغام شدند؛ #517/#518 به‌عنوان منابع کاری جداگانه ادغام نشدند.
- #658: consultation form + read-only P01–P61; ادغام‌شده؛ به معنی پذیرش P-codes یا Product mapping نیست.
- #449 (superseded/closed unmerged) و #452 (merged): تثبیت ۹ template پوستی و مسیر واحد Homepage.
- #471، #478، #537، #571، #582: نمایش/اتصال Evidence، read-only Encyclopedia، ProductKnowledge gap disclosures و Acceptance Reports؛ همگی در Master، با مرزهای فوق.
- #589: bulk intake runner؛ قابلیت اپراتوری مستقل، نه جایگزین مسیر Homepage.
- PR #395: Homepage single-source ledger + HP-05؛ هنوز OPEN/DRAFT/UNMERGED و compare فعلی 25 ahead / 352 behind، diverged؛ مستندات branch-only را مرجع Master تلقی نکنید.
- PR #431: UI اتصال exact-GTIN lookup؛ OPEN/UNMERGED، 11 ahead / 354 behind، diverged؛ HBI CI، Auto Tasks و Browser Proof روی HEAD فعلی fbb4c912 موفق‌اند، اما شاخه 11 ahead / 354 behind و diverged است.
- PR #647: Product Dossier Stage 4 UI؛ CLOSED/UNMERGED، 42 ahead / 85 behind، diverged؛ تست‌های mock-based آن runtime dossier را ثابت نمی‌کنند.
- PR #429: backend exact-GTIN lookup؛ MERGED و موجود در Master.
- PR #387: same-source evidence ambiguity classification؛ MERGED و موجود در Master، بدون پاک کردن conflict.
- PR #322: sellable-stock candidate admission؛ MERGED و موجود در Master.
- #602: Homepage Product Management IA؛ merged، اما full dossier/relationship UI را اثبات نمی‌کند.
- #650: baseline تاریخی هفت محصول؛ نه live read-back.

### 6.2 Product ↔ Problem
- #480: روش پژوهش پنج‌مرحله‌ای ISDIN P5؛ ادغام‌شده.
- #481: طرح معماری ProductProblemLink؛ ادغام‌شده.
  - **تعارض مجوز مهم:** متن خود PR #481 ثبت می‌کند که در Issue #406 comment #6520097663، PO در 2026-10-30 صریحاً خواسته بود #480 و #481 باز و Draft بمانند؛ GitHub Reviews برای هر دو خالی بوده و PR #481 نتیجه گرفته بود AUTHORIZATION NOT VERIFIED. با وجود آن، هر دو از نظر فنی Merge شده‌اند. بنابراین Merge فنی #480/#481 را نباید تأیید PO، پذیرش طراحی یا مجوز اجرای downstream تلقی کرد. این تعارض باید پیش از هر تغییر اجرایی ProductProblemLink با تصمیم صریح PO حل شود.
- #483: زیرساخت persistence؛ ادغام‌شده.
- #484: API داخلی و role gate؛ ادغام‌شده.
- #485/#486: تست‌های P5 و negative boundaries؛ ادغام‌شده.
- #496: append-only revisions/history؛ ادغام‌شده.
- #529: migration history index hardening؛ ادغام‌شده.
- #659: candidate retrieval؛ ادغام‌شده.
- #660: Explainable Suitability و Consultation Output؛ ادغام‌شده.
- #662: E2E و operational handoff؛ ادغام‌شده. #661 نسخه قدیمی باز و superseded است.
- #678: market metadata non-authoritative؛ ادغام‌شده در 2026-12-07.
- #663: پرونده مستنداتی QA برای COSRX؛ ادغام‌شده، اما خود PR تصریح می‌کند تلاش تغییر QA قبل از ثبت verdict متوقف شد؛ آن را QA واقعی/اجراشده تلقی نکنید.
- #666: اصلاح claim preservation در ProductKnowledge؛ ادغام‌شده با تست‌های exact-head ثبت‌شده. این اصلاح فنی، Evidence QA یا ProductKnowledge refresh عملیاتی را به‌تنهایی اثبات نمی‌کند.

### 6.3 شاخه‌های باز/غیرقابل Merge مستقیم در تاریخ ممیزی
| PR | وضعیت ثبت‌شده | اقدام |
|---|---|---|
| #670 | OPEN/UNMERGED؛ HEAD `bd772f5a926e408b7eacd8acc8c004b7748e7b32`؛ 174 ahead / 26 behind؛ 60 فایل؛ diverged/dirty | هیچ merge/cherry-pick مستقیم. PR description قدیمی است و به‌روزرسانی وضعیت و rebase/reconciliation کامل لازم است. شامل ProblemNeedMapping، reviewer decisions، source readiness و pilot authorization است. |
| #668 | OPEN/UNMERGED؛ 10 ahead / 26 behind؛ diverged/dirty | مقایسه با #670 و #678؛ بدون merge مستقیم. |
| #522 | OPEN/UNMERGED؛ 4 ahead / 196 behind؛ stale base | migration fix فقط اگر Master فعلی شکاف واقعی داشته باشد دوباره طراحی شود. |
| #539 | OPEN/UNMERGED؛ base شاخه Hair Color؛ exact-head CI تأییدنشده | خارج از مسیر اجرایی این دامنه؛ cherry-pick ممنوع تا بررسی مستقل. |
| #594 | OPEN/DRAFT؛ 21 ahead / 86 behind؛ diverged؛ current HEAD HBI CI و Auto Tasks FAILURE، Browser SUCCESS | manifest پیشنهادی 25 assertion برای P1–P5/P7 و صفر برای P6؛ P6 dossier تاریخی است اما طبق تصمیم PO در #406 از active gallery/catalog/consultation بازنشسته شده؛ PR ادغام‌نشده است. یادداشت محلی 24 assertion/سه P6 دارد و DB query ناموفق بوده؛ قابل استفاده برای intake/QA نیست. |
| #598 | OPEN/DRAFT؛ Homepage target IA | سند هدف؛ Runtime proof نیست. |
| #523 | OPEN/UNMERGED؛ read-only snapshot exporter | ابزار پیشنهادی؛ اجرای محلی/DB از این سند اثبات نمی‌شود. |
| #411 | OPEN/UNMERGED؛ یک فایل پژوهش continuity؛ 5 ahead / 196 behind؛ diverged | فقط provenance پژوهش هفت محصول؛ merge مستقیم روی شاخه stale ممنوع. |
| #504 | OPEN tracker؛ 9 ahead / 205 behind؛ diverged/dirty | acceptance tracker هفت‌محصولی؛ کد قدیمی آن نباید re-merge شود؛ فقط گیت پذیرش/شواهد تاریخی. |
| #594 | OPEN/DRAFT؛ 21 ahead / 86 behind؛ diverged | 25-assertion manifest پیشنهادی؛ P1–P5/P7 فعال و P6=0 assertion تاریخی؛ P6 از active scope بازنشسته است. آخرین exact-head HBI CI/Auto FAILED و Browser SUCCESS؛ manifest size با PO decision/test تعارض دارد. |
| #608 | OPEN/DRAFT؛ 8 ahead / 85 behind؛ diverged | مستندات Encyclopedia و ProductKnowledge؛ تصمیم PO در #406 معتبر است، اما PR هنوز در Master نیست. |
| #680 | OPEN/DRAFT؛ 4 ahead / 1 behind؛ diverged؛ exact-head checks SUCCESS | اصلاح nullable identity defaults در Product Intake؛ قبل از Merge باید با یک commit جدید Master reconcile شود؛ قابلیت هنوز در Master فعلی قطعی نیست. |
| #661 | OPEN/UNMERGED | نسخه #662 جایگزین شده؛ فقط provenance تاریخی. |
| #295 | OPEN/DRAFT؛ 1 ahead / 481 behind؛ based on old master | Phase 2 Customer Language criteria; provenance only. Issue #294 آخرین گیت را صفر منبع تأییدشده و corpus creation را BLOCKED/NOT AUTHORIZED ثبت کرده؛ این PR منبع واقعی مشتری یا مجوز جمع‌آوری نیست. |
| #304 / #307 | OPEN/DRAFT؛ به‌ترتیب 2/1 ahead و هر دو 481 behind | Working drafts قدیمی S04 و S06؛ NOT BASELINE و نه پذیرش Problem/Need؛ از مسیر فعال خارج، فقط provenance. |
| #405 | OPEN؛ 2 ahead / 378 behind؛ diverged/dirty | اصلاح مستندات قدیمی ROADMAP_THREE_DOMAINS؛ با #683 و این سند جایگزین می‌شود. |
| #412 | OPEN/DRAFT؛ 6 ahead / 376 behind | Dry-skin evidence packet؛ DRAFT / NOT ACCEPTED؛ مدرک پذیرفته‌شده یا P01/P02 Need eligibility نیست. |
| #416 | OPEN/DRAFT؛ 9 ahead / 366 behind؛ diverged/dirty | S01 evidence/intake proposal؛ شواهد و contract proposal برای بازبینی انسانی؛ نه مجوز اجرا یا پذیرش. |
| #473 | OPEN/DRAFT؛ 12 ahead / 319 behind | Status index S04–S10؛ گزارش ساختاری تاریخی، نه تأیید پزشکی/مشاوره. |
| #520 | OPEN؛ 13 ahead / 196 behind | Roadmap v3.4 با 76 activity؛ شاخه قدیمی و وضعیت‌های زمان‌دار؛ برای cross-domain authority از #683 پیروی شود. |
| #521 | OPEN؛ 2 ahead / 196 behind | Skin selector UI filter؛ جایگزین #476 اعلام شده اما شاخه stale و unmerged است؛ Runtime capability در Master فقط از کد فعلی اثبات شود. |

**بررسی دقیق branch-only در PR #670:** در `ProblemNeedMappingService` دو allowlist `EVIDENCE_PACKET_READY_REFERENCES` و `PO_ACCEPTANCE_READY_PROBLEM_IDS` عمداً خالی‌اند؛ بنابراین هیچ P-code به‌طور پیش‌فرض برای proposal یا PO acceptance آماده نیست. سرویس فقط exact immutable packet reference ثبت‌شده برای همان P-code را می‌پذیرد، P01/P02 را برای PO acceptance مسدود می‌کند و separation of duties را با actor ID اعمال می‌کند. این‌ها طراحی fail-closed در branch هستند، نه قابلیت Master. صف پژوهشی/worksheet مربوط به P03/P05/P07/P15 یا desk research به‌تنهایی packet مستقلِ تکمیل و پذیرفته‌شده محسوب نمی‌شوند؛ هیچ P-code را از روی نام فایل یا یادداشت پژوهشی ready اعلام نکنید. سندهای branch-only همراه آن عبارت‌اند از `PROBLEM_TO_NEED_EVIDENCE_REVIEW_QUEUE_V1.md` و `PRODUCT_PROBLEM_LINK_HUMAN_REVIEW_WORKFLOW_V1.md`؛ هیچ‌کدام در Master مبنا نیستند.
- صف Evidence در #670، A1 را برای P03/P05/P07/P15، A2 را برای P17/P20/P24/P33 و A3 را برای P08/P09–P11/P13/P19/P25/P43 پیشنهاد می‌کند؛ این‌ها اولویت‌بندی پژوهشی مهندسی‌اند، نه اولویت PO یا فوریت بالینی. P01/P02 در HOLD، P04/P22/P51 در مسیر descriptor/context و P61 و clinical/safety/referral anchors خارج از mapping معمولی‌اند. هیچ موردی در صف `READY_FOR_PO_ACCEPTANCE` نیست.
- لینک‌های MedlinePlus/AAD/DermNet و منابع مشابه در آن صف فقط source leads هستند؛ تا packet کامل، locator دقیق، limitations و reviewer decision ثبت نشود، Evidence پذیرفته‌شده محسوب نمی‌شوند.


**مهم:** در checkpoint مورخ 2026-12-11 در PR #670 ثبت شده که Mapping جامع باید تا ورود Product Gallery واقعی و شناسایی شواهد محصولات متوقف بماند. نبود پوشش/شواهد باید UNKNOWN / NOT ASSESSED بماند، نه «محصول مناسب وجود ندارد».

## 7. تصمیم‌ها و ترتیب اجرایی

1. **Product Gallery first:** ورود محصولات واقعی از مسیر موجود Homepage/Product Intake و Product Master. Duplicate gate، هویت و variant/size واقعی حفظ شود.
2. **Knowledge & Evidence:** برای هر محصول ProductKnowledge و Evidence تکمیل شود؛ Claim، Fact، Evidence، Inference، Unknown و Conflict مخلوط نشوند. QA مستقل باقی بماند.
3. **Read-back:** فقط با داده واقعی و مجوز read-only، وضعیت ذخیره‌شده Product, ProductKnowledge, Evidence, QA و Inventory بررسی شود. Snapshot تاریخی جایگزین read-back فعلی نیست.
4. **Problem Bank:** P01–P61 و Working Records استفاده شوند؛ Map ساختاری با Need/clinical acceptance یکی نیست.
5. **Relationship contract:** ابتدا کد و قرارداد فعلی ProductProblemLink و PR #480/#481/#496/#659/#660 تطبیق داده شود. تغییر وضعیت‌ها یا برداشتن محدودیت‌های P-code/role/version نیازمند تصمیم و WP مستقل است.
6. **Problem-to-Need:** طرح #670 فقط پس از تطبیق کامل روی Master و Product Gallery واقعی بررسی شود. نگاشت Need مستقل از ProductProblemLink است.
7. **Human decision:** proposer، reviewer و PO باید جدا و قابل ردیابی باشند؛ self-review ممنوع.
8. **Consultation integration:** فقط بعد از قراردادهای پذیرفته‌شده بررسی شود کدام داده برای explainability و کدام برای Recommendation مجاز است.
9. **E2E & acceptance:** candidate، blocked، conflict، unknown، no-candidate، source-unaccepted، no-stock و approved scope آزموده شوند.
10. **Release:** Merge/deploy/activation/QA/Stock-In فقط با مجوز و مسیر مخصوص خود.

## 8. جلوگیری از دوباره‌کاری و کنترل کیفیت

- هیچ مدل/جدول/API/UI موازی برای ProductProblemLink یا ProductKnowledge ایجاد نشود.
- کد موجود و تست‌های Master قبل از هر WP جدید بررسی شوند.
- branchهای قدیمی با Master فعلی مقایسه شوند؛ صرف CI سبز روی SHA قدیمی کافی نیست.
- هر تغییر باید exact-head CI، تست مرتبط، review و read-back متناسب داشته باشد.
- تصمیم‌های PO و unresolved conflictها با تاریخ و منبع حفظ شوند.
- هیچ Issue/PR/file/comment تاریخی حذف نشود. Supersession با banner و لینک جایگزین انجام شود.
- این سند هیچ ادعایی درباره live DB، تعداد واقعی روابط ذخیره‌شده، یا وضعیت فعلی محصولات گالری نمی‌کند.

## 9. منابع تاریخی و provenance

این شناسه‌ها برای traceability حفظ می‌شوند و نباید به‌عنوان مراجع اجرایی موازی استفاده شوند:
- Issues: #260, #276, #283, #293, #294, #396, #398, #402, #403, #406, #410.
- PRs: #397, #404, #409, #413, #414, #419–#428, #433, #442, #444, #448, #450–#454, #472, #480, #481, #483–#486, #493, #496, #509, #517–#519, #522, #523, #529, #539, #594, #598, #658–#662, #668, #670, #678.
- منابع canonical داده/قرارداد در بخش 3.

---

## 10. Change control

هر اصلاح این سند باید:
1. در Issue #683 ثبت شود؛
2. منبع/commit/SHA دقیق داشته باشد؛
3. وضعیت فعلی و تاریخی را تفکیک کند؛
4. تصمیم Product Owner را در موارد سیاستی حفظ کند؛
5. از ایجاد مسیر یا بانک موازی جلوگیری کند.

**Current disposition (verified 2026-12-13):** ACTIVE CANONICAL SOURCE — PR #684 merged to `master` at `7760401fd8c43a8446cc09d7dbf3eda5c8657be7`. The SHA above is the historical audit baseline, not the current Master SHA. Current cross-domain navigation is governed by Issue #683; domain authorities #403, #406, #276 and #283 remain distinct.

## 11. تکمیل مرجع‌های عملیاتی و وضعیت واقعی Homepage / Product Intake

این بخش بر ممیزی تکمیلی دور سوم متکی است؛ جزئیات کامل و provenance در فایل `HBI_PRODUCT_SKIN_CONSULTATION_SECOND_PASS_AUDIT_20261212.md` آمده است.

### 11.1 Homepage و مسیرهای محصول
- کد فعال Master: `frontend/src/pages/NewHomePage.tsx`; مسیرهای Product Intake، Product Review، Skin Product Encyclopedia و Skin Problem Bank در این فایل دیده می‌شوند.
- `docs/homepage/menu-structure.json` داده پیش‌نمایش/مستندسازی است، نه کد اجرایی.
- PR #395 هنوز OPEN/DRAFT/UNMERGED است؛ compare فعلی 25 ahead / 352 behind و diverged. فایل `docs/HBI_HOMEPAGE_SINGLE_SOURCE_OF_TRUTH.md` در Master فعلی موجود نیست.
- PR #431 هنوز OPEN/UNMERGED است؛ compare فعلی 11 ahead / 354 behind و diverged. UI exact-GTIN lookup در Master فعلی اثبات نشده؛ backend آن از PR #429 merged است.
- PR #647 بسته ولی UNMERGED است؛ compare 42 ahead / 85 behind و diverged. Product Dossier UI آن را قابلیت Master تلقی نکنید.
- PR #175 گزارش E2E قدیمی دارد؛ همه منوها و customer→consultation→recommendation→product→sale/accounting باید روی SHA فعلی با runtime evidence مجدداً اثبات شوند.

### 11.2 Product taxonomy و product-line
- Product Intake در Master پنج Product Line دارد: SKIN/HAIR/BEAUTY/TOOLS/OTHER.
- Product Category در مدل جداگانه مقادیر BOOST/HAIR/BEAUTY/TOOLS/PERFUME/OTHER دارد.
- Issue #340 تنها مسیر شناخته‌شده برای تعیین نگاشت شش خط گالری، Product.product_line و Category.category_id است؛ نگاشت BOOST→SKIN یا PERFUME→product_line را حدس نزنید.
- نه template پوستی در Master موجود است؛ serum template مستقل ندارد و serum فقط فرم/descriptor است. این با تصمیم PO تثبیت‌شده سازگار است.

### 11.3 Evidence و Stock gateها
- PR #387 same-source wording ambiguity را به REVIEW_REQUIRED/NEEDS_REVIEW طبقه‌بندی می‌کند، اما conflict_status=CONFLICT را حفظ می‌کند؛ EvidenceReadiness همچنان fail-closed است.
- PR #322 sellable stock را از available منهای reserved محاسبه می‌کند و موجودی OUT_OF_STOCK/مفقود/صفر را از candidate evaluation حذف می‌کند. این فقط stock admission است، نه suitability.
- Issue #321 متن status خود را به‌روز نکرده و هنوز READY FOR PO AUTHORIZATION می‌گوید؛ اما PR #322 merge پس از PO authorization ثبت شده است. وضعیت را از تاریخچه PR و Master بخوانید، نه از خط status قدیمی Issue.
- Issue #402 کامنت‌های audit، عدم idempotency/replay guard در Stock-In و نبود integration test کامل receipt sequence را ثبت کرده‌اند؛ این کار باید در مسیر تجاری #402 بماند، نه در Product Master یا ProductProblemLink.

### 11.4 Seller workflow و E2E
- #266 قرارداد workflow طراحی شده، اما implementation authorization ندارد؛ seller role، explicit decision surface و unified persistent Case audit timeline از شکاف‌های گزارش‌شده‌اند.
- OutcomeAssessment اثبات نتیجه واقعی محصول نیست؛ همچنان باید به‌عنوان داده گزارش‌شده/مشاهده‌شده با provenance حفظ شود.
- هیچ‌یک از این مرجع‌ها مجوز تغییر scoring، recommendation eligibility، stock, sale یا automation نیستند.


## 12. Smart Product Intake و V1.1 — مرجع زنده و وضعیت شاخه‌های مرتبط

### 12.1 مرجع مرکزی اختصاصی Intake
- **PR #677** مرجع مرکزی زنده Smart Product Intake است: `docs/homepage/product-management/SMART_PRODUCT_INTAKE/README.md`. این PR عمداً Draft و unmerged می‌ماند و دستور PO آن است که مراحل بعدی در همان سند/همان PR ثبت شوند؛ PR/Issue جداگانه برای هر مرحله ساخته نشود.
- دامنه اولویت‌دار آن SKIN و HAIR COLOR است؛ لاین‌های HAIR غیررنگ، BEAUTY، TOOLS و OTHER فعلاً skeleton-only هستند.
- PR #684 نباید محتوای آن را کپی یا جایگزین کند؛ PR #684 فقط registry/reconciliation بین Product Intake، Problem Bank و Consultation است.
- Compare فعلی PR #677 با Master: 25 ahead / 1 behind، diverged؛ baseline متن سند 73c315 قدیمی است و هنگام ادامه همان PR باید تازه شود. Merge همچنان ممنوع است.

### 12.2 no-guess identity defaults — مسیرها را یکی نکنید
| PR | وضعیت فعلی | Disposition |
|---|---|---|
| #680 | OPEN/DRAFT/UNMERGED؛ 4 ahead / 1 behind؛ exact-head `e9d55c46738503ebe7015267ffbba1858222dc2b` تست‌های CI/Browser موفق | کاندیدای محدود برای nullable variant/size؛ exact-head HBI CI، Auto Tasks و Browser Proof روی SHA ثبت‌شده موفق‌اند؛ اما branch فعلی 4 ahead / 1 behind است و پس از reconcile/rebase باید exact-head checks دوباره اجرا شوند؛ Merge نیازمند مجوز جداگانه است |
| #685 | OPEN/DRAFT؛ 9 ahead / 0 behind؛ exact-head CI و Browser SUCCESS | کد از نظر معنا هنوز ناقص: size_value=0، blank unit در payload به ml تبدیل می‌شود، preset صریح SKIN1004 50 ml در فیلد حفظ نمی‌شود و brand fallback heuristic است؛ merge نکنید و مسیر محدود #680 را مبنا قرار دهید |
| #669 | OPEN/DRAFT؛ 40 ahead / 26 behind؛ mixed-scope و 17 فایل | wholesale merge/cherry-pick ممنوع؛ حاوی Homepage، Sales/Customer، Purchase/FX، Launcher، Intake و taxonomy؛ Pilot Browser Proof در SHA ثبت‌شده 16 failure / 12 pass دارد؛ فقط کار یکتای هر حوزه پس از بررسی جداگانه قابل استخراج است |

**قاعده:** در PR #680 preset صریح SKIN1004 با 50 ml حفظ می‌شود؛ حذف default عمومی نباید داده مستند محصول خاص را پاک کند. هیچ صفر، variant یا unit پیش‌فرضی برای هویت نامعلوم جایگزین نشود.

### 12.3 Homepage و PRهای مرتبط
- PR #674 در 2026-12-10 واقعاً MERGED شده؛ merge commit `73c31587dd9fd6559b8180a0b7832330f494513a`. HP-06 داشبورد اکنون در Master است.
- `docs/HOMEPAGE_COMPLETION_LEDGER.md` در Master هنوز وضعیت «merge pending» برای HP-06 را نشان می‌دهد؛ این status stale است و باید در مسیر Homepage به‌روزرسانی شود، نه با سند موازی در این PR.
- HP-05 در PR #596 به معنی حذف دکمه logout مدیر است؛ HP-05 در PR #395 به معنی Sales customer-search state isolation است. این دو شناسه collision دارند و نباید فقط با شماره HP به هم ارجاع داده شوند.
- PR #395 همچنان OPEN/DRAFT/UNMERGED و 25 ahead / 352 behind است؛ Homepage SSOT آن branch-only است.
- PR #598 Stage 3 target documentation هنوز OPEN/DRAFT/UNMERGED و 20 ahead / 85 behind است؛ target dossier-first است، نه runtime.
- PR #602 MERGED فقط IA/navigation را تغییر داده و full dossier UI را خارج از scope اعلام کرده است.
- PR #647 CLOSED/UNMERGED و 42 ahead / 85 behind است؛ Product Dossier UI آن Master behavior نیست.

### 12.4 Skin intake UI و Encyclopedia — تفکیک قابلیت‌ها
- PR #455 MERGED: selector و UI skeleton نه template پوست در ProductIntakePanel؛ انتخاب template local-only است و template field به API/persistence ارسال نمی‌شود؛ boxها disabled هستند.
- PR #456–#464 MERGED: اسناد field contract برای 9 template؛ اسناد به‌تنهایی runtime save نیستند.
- PR #466 CLOSED/UNMERGED: mapping مستندات box→form؛ نه قابلیت اجرایی مستقل.
- PR #468 CLOSED/UNMERGED و توسط #469 superseded.
- PR #469 MERGED: P1c Evidence boxes فقط برای `TEST-P1C-001` موجود و SKIN؛ فقط فیلدهای matrix-OK و source-bound؛ no product create/QA/activation. Live POST/read-back عمومی برای محصولات واقعی اثبات نشده است.
- PR #474 MERGED: read-only Skin Product Encyclopedia detail؛ نمایش Product identity، Evidence و ProductKnowledge؛ با Product Dossier عملیاتی یکی نیست.
- PR #478/#537 نیز مرز Evidence draft و read-only GET را حفظ می‌کنند؛ GET نباید ProductKnowledge row ایجاد کند.

**نتیجه:** Skin template UI skeleton، P1c test-only Evidence submit، read-only Encyclopedia، و Product Dossier target چهار سطح جدا هستند. هیچ‌کدام را به‌عنوان قابلیت یکپارچه و کامل دیگر معرفی نکنید.


### 12.5 Exact-head CI/Browser status for no-guess branches
- #680 exact SHA `e9d55c46738503ebe7015267ffbba1858222dc2b`: HBI CI, Auto Tasks and Pilot Browser Proof all SUCCESS; this does not carry over after branch synchronization.
- #685 exact SHA `873057c9d267743a965b0fbe7796efc9b7c290af`: HBI CI SUCCESS, Pilot Browser Proof FAILURE (4 failed / 25 passed); ProductIntakePanel is also explicitly reported truncated in PR body.
- #669 exact SHA `0fdb2d1948b7b8edf148dc96b9b9937861df5ea0`: HBI CI and Auto Tasks SUCCESS, Pilot Browser Proof FAILURE (16 failed / 12 passed).


### 4.6 Product lifecycle و ورود به مجموعه کاندیداهای مشاوره
- PR #599 در Master ادغام شده است: Product Master DRAFT با Inventory quantity صفر می‌تواند پیش از پذیرش نهایی ایجاد شود؛ این DRAFT نه sellable است و نه consultation candidate.
- مسیر lifecycle فعلی پس از QA_REVIEW با اقدام APPROVE از سوی PO مستقیماً به ACTIVE می‌رود؛ transition/endpoint جداگانه Activate حذف شده است.
- Stock-In برای Product غیر ACTIVE رد می‌شود؛ بنابراین ثبت Product، QA review، PO approval، و Stock-In چهار عمل قابل‌جایگزینی نیستند.
- PR #322 gate ورود به candidate evaluation را با sellable quantity (available minus reserved) اعمال می‌کند؛ موجودی مثبت فقط شرط تجاری ورود به ارزیابی است، نه تأیید تناسب.
- ProductProblemLink Candidate/Explainability و Recommendation eligibility همچنان gates مستقل دارند؛ ACTIVE یا sellable بودن محصول، SUPPORTED یا suitability را ایجاد نمی‌کند.
- بنابراین مسیر عملیاتی فعلی باید به‌ترتیب از Product Draft → QA Review → PO Approval/ACTIVE → Stock-In/sellable stock → Recommendation candidate gates خوانده شود. ترتیب دقیق candidate evaluation در سرویس‌های Master تعیین می‌شود و این خلاصه مجوز تغییر lifecycle نیست.


### 4.7 Evidence version-scope limitation — package/formula provenance
- PR #571 records an architectural limitation: the current Evidence model has no independent packaging-version/formula-scope field.
- Product.packaging_version therefore cannot, by itself, prove which historical package/formula version an Evidence assertion belongs to.
- PR #582 Acceptance Report explicitly reports version scope UNKNOWN and blocks eligibility rather than inferring applicability from the current Product package version.
- No Evidence-level schema/migration was authorized by those PRs. Until a separately approved change, version-specific evidence applicability must remain UNKNOWN/blocked where the exact version cannot be established.
- PR #678 made market metadata non-authoritative for identity/decision gates; market remains provenance. This does not remove the need to preserve actual variant and packaging/formula-version distinctions.


### 12.6 Bulk intake is an enabling utility, not the end-to-end consultation path
- Issue #585 is CLOSED and clarifies that 100–500 rows is a future scalability requirement, not an instruction to import 100–500 products now.
- PR #589 is MERGED: resumable, operator-run, Skin-only identity intake using existing APIs, DuplicateCheck, snapshot-bound human decisions, dry-run, per-row checkpointing and fail-closed UNKNOWN_OUTCOME recovery.
- It creates only governed Product DRAFT/PENDING/NEEDS_REVIEW records with zero-stock anchor; it does not import Evidence, approve ProductKnowledge, perform QA, activate, create recommendation eligibility, Stock-In or change stock quantities.
- #585 explicitly says this utility does not complete or replace the seven-product Product Intake → Research/Evidence → ProductKnowledge → Skin Consultation path. Its governing mission remains #283.
- Therefore PR #589 is an existing utility to reuse where authorized, not a second homepage intake system and not a Product↔Problem mapping implementation.


### 12.7 Homepage navigation to Product Features and Skin Problems is not a live relationship view
- PR #489 is MERGED and fixes the knowledge navigation to: Encyclopedia → Skin Knowledge → (Product Features / Skin Problems).
- It explicitly keeps the product-feature research list and P01–P61 Problem Bank as separate sources; it does not duplicate either dataset.
- PR #489 states ProductProblemLink is the sole relationship source; known_use_cases and skin_goals are not substitutes.
- The PR explicitly excludes live rendering of ProductProblemLink relationships in UI. Therefore two menu destinations being adjacent does not mean users can see or manage product↔problem links in Homepage.
- PR #441 is earlier navigation history; #489 is the later merged structure. PR #471 exposes read-only product characteristics, while #493/#509 expose read-only Problem Bank. These surfaces do not together constitute a live relationship editor.



### 11.3 Third-pass corrections — Homepage, commercial lines, GTIN, Evidence and active Skin V1 scope

- **#340 commercial gallery lines:** the six business lines (Skin, Hair, Beauty, Fragrance, Tools, Other) are not the same thing as the six active Skin V1 products. Master Product.product_line permits SKIN/HAIR/BEAUTY/TOOLS/OTHER; Category.category_id separately permits BOOST/HAIR/BEAUTY/TOOLS/PERFUME/OTHER. Do not infer BOOST→SKIN or PERFUME→product_line. #340 remains OPEN; route mapping, persisted runtime distribution and COGS attribution remain unresolved.
- **#352 / PR #395 Homepage:** NewHomePage is the active Master implementation. PR #395 is OPEN/DRAFT/UNMERGED, 25 ahead / 352 behind and diverged; its Homepage SSOT file is branch-only. Exact-head workflows succeeded but do not establish merge readiness or current-master runtime proof.
- **#398 / PR #429 / #431 GTIN:** backend exact-GTIN lookup is in Master via merged #429. The current ProductIntakePanel has a manual GTIN field and DuplicateCheck but no call to the exact lookup endpoint. PR #431's UI integration remains OPEN/UNMERGED, 11 ahead / 354 behind and diverged; historical green checks are for an older SHA.
- **#386 / PR #387 Evidence conflict:** PR #387 is MERGED. Same-source wording ambiguity is reported as REVIEW_REQUIRED/NEEDS_REVIEW while persisted conflict_status=CONFLICT remains fail-closed. Different/missing source identity remains HIGH/UNRESOLVED. Issue #386 and G8 pilot remain BLOCKED/NOT VERIFIED; no live evidence rows were changed.
- **#599 / #322 lifecycle and candidate admission:** PR #599 is MERGED; PO approval at QA_REVIEW transitions directly to ACTIVE, and Stock-In requires ACTIVE. PR #322 separately requires sellable stock (available minus reserved) for candidate admission. These are commercial/lifecycle gates, not ProductProblemLink support or clinical suitability.
- **#493 Problem Bank UI:** the Master UI reads the local Map and Working Records, parses and displays P01–P61 read-only, with search/filter and pinned source blobs. It does not create Need, clinical acceptance, ProductProblemLink or Recommendation. The old PR description's six-record pilot wording is narrower than the current Master component behavior; current code is the operational reference.
- **#406 latest PO decision (2026-12-09):** active Skin Consultation V1 scope is P1–P5 and P7 (six products). P6 Clinique is retired from active gallery/catalog/consultation; preserve only the historical identity/audit trace required. PR #594's historical dossier retention with zero assertions is compatible with this retirement, not evidence that P6 remains active.
- **#594 / #504 / #650 reconciliation:** #594 remains OPEN/DRAFT/UNMERGED at HEAD `6b5840a1a2f2ef9153f7634a47a921e790a926ac`, 21 ahead / 86 behind; current-head HBI CI and Auto Tasks failed, Browser Proof succeeded. Its proposed manifest is 25 assertions for P1–P5/P7 and zero P6. The local 2026-12-10 manifest is 24 assertions with three P6 rows and its DB query failed; neither is an accepted read-back. #504 still describes a seven-product acceptance tracker and must be reconciled with the newer six-active-product PO decision in #406. #650 is historical baseline only.
- **Homepage/Problem navigation boundary:** #489 provides the navigation structure and #493 the read-only Problem Bank page; the separate Skin Product Encyclopedia reads Product/ProductKnowledge/Evidence/Completeness. Neither page's existence proves a live ProductProblemLink UI or recommendation bridge.

No implementation, data mutation, QA decision, lifecycle change, stock operation, merge or deployment was performed by this audit.


### 11.4 Smart Product Intake authority — PR #677 and no-guess implementation candidate #685

- PR #677 is the Product Owner-designated living Smart Product Intake workspace. It remains OPEN/DRAFT/UNMERGED by explicit instruction; its guide is `docs/homepage/product-management/SMART_PRODUCT_INTAKE/README.md`. All Intake-specific field matrices, unknown/conflict rules, and subsequent findings must continue there. This cross-domain registry does not replace or duplicate it.
- #677's current-master audit identifies generic identity defaults `clear / 50 ml` in new draft and edit fallback. These values can fabricate variant/size for products whose package identity is unknown. The existing ProductCreate contract already allows nullable identity fields.
- PR #685 is a no-guess implementation candidate, not an accepted fix. Its current patch sends numeric `0` for unknown size and substitutes `ml` in create/update payloads, removes the explicitly sourced SKIN1004 50 ml preset, and retains a fallback that guesses Brand from the first capitalized Latin token. Despite green exact-head CI/Browser, these data-integrity defects and the PR's own warning mean it must not be merged as-is.
- #677 current HEAD `f56bea6e5e8c72361c14c31bafeb2f8f0cccf07c` is 25 ahead / 1 behind; exact-head CI/Browser passed, but explicit PO instruction remains Draft/do not merge.
- #685 current HEAD `fbd2175284c3db647f4d71f1299af2cdf6aee984` is 9 ahead / 0 behind; exact-head CI/Browser passed, but this does not establish semantic correctness or PO authorization.
- Any future work must continue in #677 and reconcile nullable identity semantics, duplicate fingerprinting, and preservation of product-specific sourced values before implementation. No runtime change is authorized by this audit.


### 11.5 Encyclopedia, seller workflow and current Home E2E authorities

- PO decision #406 comment #6989651765 (2026-11-18) is binding: Approved Encyclopedia is the primary editable/curated reference for approved product knowledge; original package/manufacturer/scientific sources remain preserved; Evidence is traceability/support, not a parallel knowledge bank or extra pillar; ProductKnowledge remains the single operational runtime product-knowledge store. Target flow: `Approved Encyclopedia → Evidence / Source Traceability → ProductKnowledge → Consultation`.
- PR #608 is the documentation-alignment branch for this decision, OPEN/DRAFT/UNMERGED, 8 ahead / 85 behind and diverged; HBI CI succeeded but Pilot Browser Proof failed. The PO decision itself remains authoritative; the PR is not Master.
- Issue #175 remains the current pointer for a complete Home Page 0→100 operational E2E, but its accepted report is pinned to an old Master SHA and empty local SQLite runtime. D1/D2 fixes were merged later; they do not prove a fresh full current-Master cross-flow. Current operational acceptance remains NOT PROVEN.
- Issue #266 / G-O1 has a later reality audit and contract draft (comment #5836416697); it records missing seller role, unified decision entity, persistent unified Case audit timeline and seller-facing decision surface. It is design/provenance only and explicitly does not authorize implementation.
- Issue #321 / merged PR #322 establishes sellable-stock candidate admission (available minus reserved). This is only a commercial admission gate, not suitability or evidence acceptance.


### 12.8 Skin V1 active scope, P6 retirement and COSRX size correction (latest PO confirmation)
- The controlling PO decision in Issue #406 comment 7562945071 sets active Skin V1 scope to six products: P1–P5 and P7. Clinique P6 is RETIRED from active gallery/catalog/consultation because it was sold and will not return.
- P6 may retain only the minimum historical identity/audit trace. It is not an active ProductKnowledge completion target; do not continue its historical dossier or transfer replacement-product claims/formula. PR #594's P6=0 assertion row is historical only, not active.
- The PO-directed branch `work/skin-v1-retired-catalog-20261209` is unmerged and has no CI; no production lifecycle/archive transition was performed. Therefore removal from active views is a target decision, not verified Master/runtime completion.
- Issue #504 remains OPEN as a seven-product E2E acceptance tracker and must be reconciled to the six active products; it cannot be closed until a fresh read-only snapshot and isolated E2E acceptance are completed.
- **COSRX size — PO CORRECTION (2026-12-13):** Product Owner explicitly reconfirmed that COSRX The 6 Peptide Skin Booster Serum is **150 ml**. This supersedes older #406 comments 7562945071 and 7563677367 that recorded 200 ml. Do not retain a live 150/200 ml PO conflict. The actual physical package/GTIN/market/formula match remains a separate verification item.
- PR #594 remains OPEN/DRAFT/UNMERGED and is the current 25-assertion manifest proposal, not accepted ProductKnowledge/Evidence and not live read-back. Its P6 zero-assertion row is compatible only as historical trace.


## Current PO scope correction — P6 retirement and COSRX size mismatch

- Issue #406 comment 7562945071 is the controlling PO decision: active Skin V1 = P1–P5 and P7 (six products); Clinique P6 is RETIRED from active gallery/catalog/consultation. Retain only minimum historical/audit trace; no further P6 dossier completion or replacement-claim transfer.
- PR #594 retains a P6 zero-assertion historical row; treat it as audit history only, never active product scope. The separate branch work/skin-v1-retired-catalog-20261209 is unmerged and no production archive transition was performed, so active-view removal is not runtime-verified.
- PR #504 remains an open seven-product acceptance tracker; it must be reconciled to the six active IDs but remain open until fresh read-only snapshot and isolated E2E acceptance are completed.
- **COSRX P1 size correction (2026-12-13):** controlling PO value is **150 ml**. This supersedes #406 comment 7563677367's older 200 ml note. The historical PR #594 test expectation of 200 ml is stale and needs correction within that existing PR. PR #594's previously recorded exact-head failure is historical; rerun checks after correcting the assertion. Physical package/GTIN/market/formula identity remains independently subject to read-only verification.


### 12.10 Six-product acceptance tooling and Encyclopedia alignment branches are not Master
- PR #504 (seven-product E2E acceptance) is OPEN/UNMERGED, 9 ahead / 205 behind and diverged. Its exact-head CI/Auto/Browser checks are green on an old branch, but the tracker scope is stale against #406's six active products.
- PR #523 (read-only seven-product snapshot exporter) is OPEN/UNMERGED, 13 ahead / 86 behind and diverged. HBI CI/Auto Tasks pass on its exact head, but Pilot Browser Proof fails. The exporter is not present in current Master; do not assume it is available locally or use its seven-product scope without reconciliation.
- PR #411 (seven-product research continuity ledger) is OPEN/UNMERGED, 5 ahead / 196 behind and diverged; preserve as history only, not current product scope.
- PR #608 (Encyclopedia-primary source-of-truth documentation alignment) is OPEN/DRAFT/UNMERGED, 8 ahead / 85 behind and diverged; HBI CI passed, Browser Proof failed. PO decision #406 comment 6989651765 remains binding even though #608's documentation branch is not Master.
- These branches must not be merged/replayed wholesale. Reconcile the six-product acceptance path and source-of-truth language under #406/#283 before any implementation or local snapshot action.


### 4.9 ProductKnowledge read-back contract: claim_id, not Evidence ID; limited completeness fields
- Issue #406 execution update (2026-12-09) states ProductKnowledge.evidence_refs stores claim_id values. Any reconciliation must follow Evidence ID → claim_id → ProductKnowledge reference; comparing Evidence IDs alone is insufficient.
- The current completeness reporter evaluates only five fields: ingredients, known_use_cases, usage_instructions, contraindications and evidence_refs. It does not certify every ProductKnowledge field, all Evidence rows, or consultation readiness.
- A successful completeness report is therefore a limited structural check, not independent evidence QA or proof of product/problem suitability.
- PR #594's current P5 ISDIN claim capture is updated to the current Mexico manufacturer page: 22% reduction in visible spot intensity and a 30-subject evaluation (ages 35–65, 84 days). The previous 31-subject / 15%-area wording is not present on the current page and is superseded; all current figures remain MANUFACTURER_CLAIM / UNVERIFIED, not independent evidence.
- **Current PO correction (2026-12-13):** PR #594 P1 COSRX reference size is **150 ml**. This supersedes older #406 comments recording 200 ml. The old 200 ml test expectation is stale; correct it within the existing PR #594. Keep the PO value distinct from physical package/GTIN/market verification.


## Live GitHub disposition refresh — 2026-12-13

The following live GitHub states supersede the older dated status snapshots above. All closures preserve the public PR/Issue body, commits, diff and discussion; no branch or historical record was deleted.

| Item | Verified live disposition | Reason / retained authority |
|---|---|---|
| PR #284 | CLOSED / UNMERGED | Superseded by DuplicateCheck UI code already present in Master; historical six-scenario evidence remains in the PR. |
| PR #312 | CLOSED / UNMERGED | Superseded by corrected cross-shelf audit PR #313; both are now closed/unmerged historical sources. |
| PR #661 | CLOSED / UNMERGED | Superseded by PR #662, merged 2026-11-25. |
| PR #668 | CLOSED / UNMERGED | Market metadata non-authoritative policy is already in Master through merged PR #678; no claim that PR #670's other work is implemented or authorized. |
| PR #685 | CLOSED / UNMERGED | Unsafe no-guess candidate; semantic defects remain documented. Continue Intake-specific standards in PO-designated PR #677; PR #680 remains a separate nullable-identity candidate and must be independently revalidated. |
| Issue #667 | CLOSED / COMPLETED | Its merge-decision request is complete: PR #666 merged 2026-11-26 and earlier assessment PR #663 also merged. Neither merge applied a QA verdict or ProductKnowledge refresh/read-back; those remain unverified and are not implied by this closure. |

These are controlled retirements of stale or superseded review paths, not a blanket cleanup of unrelated open work. Keep distinct active authorities #403, #406, #276, #283, #396 and the cross-domain registry #683. No Product Master, ProductKnowledge, Evidence, QA, lifecycle, Inventory, application code, schema, API or database data was changed by this status refresh.


### Additional historical draft retirement — 2026-12-13

The unmerged S03–S10 / cross-shelf draft group was closed as historical provenance after confirming that these branches are not accepted current baselines and the active Problem Bank references already live in Master:
- Closed: PRs #303, #304, #306–#311 and #313.
- Earlier closures retained: PR #305 (superseded by #306) and PR #312 (superseded by #313).
- The full branch histories, diffs, source text and comments remain available on GitHub; no branch content was merged, deleted or represented as accepted clinical/Need data.
- Current data/working authority remains the Master P01–P61 Map and Working Records. Issue #683 is the cross-domain navigation/reconciliation front door; this retirement does not close or replace #403/#406/#276/#283/#396.


### Additional adjacent historical proposal retirement — 2026-12-13

The following stale documentation/research proposals were closed unmerged after their active authority and acceptance boundary were identified. Their branch histories and unique source material remain preserved on GitHub; none was promoted to current Master behavior or accepted evidence.

| Closed PRs | Historical scope | Current authority / boundary |
|---|---|---|
| #295–#300, #314 | Customer-language criteria, source registry, verification/acquisition reports and evidence plan | Issue #294 remains the current discovery gate; its latest recorded result is zero verified sources and corpus creation BLOCKED / NOT AUTHORIZED. |
| #348 | Early integrated skin consultation intelligence roadmap | Program roadmap #403 and cross-domain registry #683; domain authorities remain separate. |
| #356 | Product Intake Stage 1–2 reality audit on an old Master SHA | Operational Intake/G8 tracker #283; cross-domain registry #683. |
| #405 | Correction to former three-domain roadmap | Current program roadmap #403 and cross-domain registry #683. |
| #412, #416 | Draft dry-skin and S01 evidence/intake packets | Draft/provenance only; Product Knowledge decisions remain under #406. No clinical or evidence acceptance is implied. |
| #411 | Seven-product research continuity ledger | Historical seven-product provenance only; active Skin V1 scope remains six products P1–P5 and P7 under #406. |
| #473 | Structural S04–S10 status view | Historical status artifact only; current Problem Bank records remain the P01–P61 Map and Working Records in Master. |
| #520 | Old v3.4 roadmap branch | #403 is the program-level roadmap; #683 is the cross-domain registry. No parallel roadmap branch remains active. |
| #608 | Encyclopedia-primary documentation alignment proposal | PO decision in #406 remains authoritative; this branch's documentation is not merged into Master. |

PR #521 (skin selector UI filter), #523 (snapshot exporter), #594 (six-product manifest), #598 (Homepage target IA), #670 (Problem-to-Need proposal), #680 (nullable identity candidate), and #677 (PO-designated Smart Product Intake workspace) were deliberately **not** closed in this pass because they represent distinct unresolved candidate work or an explicit PO-preserved draft. Their current status must be refreshed before any merge or operational claim.


### Older audit and predecessor PR retirement — 2026-12-13

Additional stale review paths were closed unmerged after confirming their dated baseline or explicit successor. Their full history remains preserved:

| Closed PR | Disposition | Current reference |
|---|---|---|
| #261, #265 | Historical customer-consultation / operational reality audits pinned to old Master SHAs | #403 / #683; use live Master for current state. |
| #271 | Historical Product Intake roadmap/ledger reconciliation on an old SHA | #283 operational tracker; #403 program roadmap; #683 cross-domain registry. |
| #289, #315 | Early strategic / consolidated roadmap proposals, not accepted current baselines | #403 / #683. |
| #342 | Old pilot browser-proof draft; not current G8 acceptance or merge authorization | #283; G8 remains BLOCKED / NOT VERIFIED. |
| #355 | Disposable in-memory Product Intake test; not identity evidence or live G8 acceptance | #283 / #683. |
| #358 | Dated Stage 5–6 reality audit on an old Master SHA | #403 / #683. |
| #465 | Earlier ProductKnowledge read-only GET implementation | Superseded by merged PR #537 (e6e9cdd08cd74df38cf719f499622b17605e6305), which includes no-write GET behavior and additional read-only fields/tests. |

These closures retire obsolete review paths only. They do not delete the underlying evidence or assert completion of any separate operational acceptance gate.
