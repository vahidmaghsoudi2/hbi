# ممیزی تکمیلی دور دوم — منابع Consultation و مسیرهای واقعی Product ↔ Skin Problem

**تاریخ ممیزی:** 2026-12-12  
**مبنای کد:** GitHub `master` در محدوده ممیزی Issue #683؛ فایل‌های خوانده‌شده از Master فعلی  
**جایگاه:** ضمیمه تکمیلی PR #684؛ این فایل مرجع موازی یا مجوز پیاده‌سازی نیست.  
**هدف:** ثبت منابعی که در ممیزی نخست کم‌رنگ یا حذف شده بودند و تفکیک اتصال‌های واقعی از مسیرهای صرفاً ذخیره/نمایش.

---

## 1. نتیجه اصلی دور دوم

Issue #403 تنها منبع راهنمای اتصال Product Gallery، Skin Problem Bank و Consultation نیست. در تاریخچه، حداقل چهار جریان مستقل وجود دارد که باید کنار #403/#406/#283/#398/#402 دیده شوند:

1. **تصمیم و ورودی مشاوره:** Case، ProfileFact، current consultation، Evidence Gap، Next Question و Need normalization.
2. **ویژگی محصول به Need:** ProductKnowledge.known_use_cases → product-side canonical Need compatibility.
3. **محصول به Problem:** ProductProblemLink → P-code → Candidate retrieval → Explainable Suitability.
4. **نتیجه طولی مشاوره:** Recommendation → Feedback/Follow-up → OutcomeAssessment → Profile History و projection مشاوره.

این چهار جریان در Master کاملاً به هم متصل نیستند. مهم‌ترین نتیجه فنی دور دوم: **مسیرهای 2 و 3 مستقل‌اند و مسیر 4 نیز در حال حاضر به‌صورت projection ساخته می‌شود، اما ورودی آن در RecommendationService مصرف نمی‌شود.** همچنین بخشی از فرم ساختاریافته Consultation ذخیره و نمایش داده می‌شود، ولی از آن به‌تنهایی نباید نتیجه گرفت که این داده‌ها وارد Need/Recommendation شده‌اند.

---

## 2. مرجعیت Issueها — اصلاح یک ابهام مهم

### 2.1 Issue #276 همچنان مرجع راهبردی Skin Product Intake است
Issue #276 در کامنت رسمی خود در 2026-09-26 صریحاً خود را **CURRENT STRATEGIC AUTHORITY** برای «ورود محصولات پوستی» معرفی کرده است. همان کامنت:
- #144 و #146 را از حیث authority superseded، اما از نظر evidence قابل استفاده می‌داند.
- #260 را از حیث authority superseded، ولی برای evidence/history قابل استفاده می‌داند.
- #90 را broader integration و خارج از intake SoT معرفی می‌کند.
- #262 را sub-work-package می‌داند.
- implementation را در همان baseline هنوز NOT AUTHORIZED ثبت می‌کند.

بنابراین #276 نباید صرفاً به‌عنوان یک Issue تاریخی/منسوخ طبقه‌بندی شود. نقش دقیق آن:
**مرجع راهبردی Skin Product Intake؛ نه مرجع وضعیت اجرای فعلی و نه مرجع cross-domain واحد.**

### 2.2 Issue #283 مرجع عملیاتی Intake/G8 است
Issue #283 خود را operational single source of truth برای Product Intake/G8 معرفی می‌کند و قرارداد اجرایی v1.1 را پیوند می‌دهد. وضعیت ثبت‌شده در متن فعلی آن:
- G8 = BLOCKED / NOT VERIFIED
- A1–A4 = PARTIAL
- A5–A8 = NOT VERIFIED
- A9 = PARTIAL
- شواهد خام اپراتور برای pilot هنوز معیار closure است.

پس مرز صحیح:
- #276 = جهت راهبردی Skin Intake
- #283 = tracker عملیاتی Intake/G8
- #683 = نقطه ورود یکپارچه cross-domain، در صورت پذیرش/ادغام
- قرارداد v1.1 = قواعد اجرایی Intake

### 2.3 Issue #90 یک منبع مستقل و مهم Integration است
Issue #90 کل زنجیره Customer → Case → Problem/Need → Evidence → Decision → Recommendation → Product → Inventory → Gallery → Specialist Action → Feedback → Follow-up را پوشش می‌داد. این Issue به‌طور کامل با Product Intake یکی نیست و نباید حذف یا نادیده گرفته شود.

کامنت پذیرش PO در 2026-09-20، Mission B و سند IOV را پذیرفته، اما محدودیت‌های زیر را صریحاً باز نگه داشته است:
- Gallery Browser Runtime = PARTIAL
- Full generate → recommendation → UI journey = PARTIAL
- Production multi-product runtime = UNKNOWN

کامنت ممیزی مستقل #90 نیز توضیح می‌دهد که تست E2E قدیمی، Recommendation را مستقیماً به‌عنوان engine output شبیه‌سازی می‌کرد؛ بنابراین آن تست به‌تنهایی مسیر کامل generate واقعی تا Gallery را اثبات نمی‌کرد.

**Disposition:** #90 مرجع تاریخیِ مهم برای یکپارچگی کسب‌وکار و provenance است؛ نه Intake SoT و نه اثبات کامل Runtime فعلی.

### 2.4 Issue #260 و #278
- #260 بسته شده و به #278 ارجاع داده شده؛ تاریخچه و 20-area Reality Matrix آن ارزش provenance دارد.
- #278 صریحاً SUPERSEDED/HISTORICAL ONLY است و #283 را tracker جاری Intake/G8 می‌داند.
- هیچ‌یک نباید به‌عنوان دستور اجرایی مستقل دوباره فعال شوند.

---

## 3. منابع جاافتاده Consultation و ارتباط آن‌ها با محصول

| مرجع | موضوع | وضعیت/اهمیت برای مسیر اتصال |
|---|---|---|
| #65–#68 | GAP-05، Decision State و Need normalization | پایه تاریخی تولید Need از Factor/Decision State؛ کد جاری در #68 و اصلاحات بعدی تثبیت شده است. |
| #71، #74، #78، #82 | Decision Architecture و Runtime/Reality audits | منابع معماری و محدودیت‌های Need/Decision؛ تاریخچه‌اند، نه جایگزین قراردادهای جدیدتر. |
| #90 و PR #93 | Customer-to-Product business integration، Gallery، Override، Feedback | Mission B پذیرفته شد، اما سه محدودیت Runtime فوق باقی ماند. |
| PR #126، #130، #136، #137 | حفظ Active Customer Context و اتصال Profile به Consultation/Recommendation | نسل قدیمی ادغام پروفایل؛ باید در پرتو ProfileFact و PR #222/#513 خوانده شود، نه به‌عنوان مسیر مستقل فعلی. |
| #201 و PR #193/#194/#198/#199/#200/#204 | ProfileFact schema، implementation، integration، adapter و consent tests | منبع مهم lifecycle، consent، provenance و read/write boundary پروفایل مشتری. |
| #209–#213 | Consultation baseline و تصمیم‌های Phase 1 | تفکیک Customer، Case، Need، Evidence و Recommendation؛ قرارداد حداقلی در PR #210 و تصمیم‌ها در #213. |
| #217–#222 | ProfileFact write contract و ProfileFact → Consultation Context → Recommendation Trace | مسیر durable profile و اتصال کنترل‌شده به ورودی مشاوره؛ PR #222 ادغام شده است. |
| #223–#226 | Evidence Gap → Next Question → Case Answer → Recommendation | مسیر پرسش تکمیلی و پاسخ Case-owned؛ PR #226 ادغام شده است. |
| #227–#247 | Customer Response، Outcome، Follow-up و lifecycle | زنجیره پس از Recommendation؛ هر مرحله contract/reality gate مستقل دارد. |
| #249–#259 | Outcome Assessment و Longitudinal Outcome Context | OutcomeAssessment به‌عنوان رکورد مستقل Case-owned ساخته شد؛ PR #259 projection طولی را به context اضافه کرد، اما مصرف تصمیمی آن در Recommendation باید جداگانه اثبات شود. |
| #262 / PR #267 | Research Draft و Evidence Enrichment | پژوهش ورودی ProductKnowledge است، نه جایگزین Product Master یا QA. PR #267 ادغام شده است. |
| #268 | Evidence Trust Trace / Recommendation Explanation | منبع تخصصی برای ردیابی Evidence تا خروجی Recommendation. |
| #283 | Product Intake/G8 | پیش‌نیاز اثبات ورود محصول واقعی و Read-back عملیاتی. |
| #293 / #294 | #293: REC-V1 Recommendation execution plan؛ #294: Skin Discovery / Customer Language Foundation | #293 را با Problem Bank execution یکی نگیرید؛ #294 آخرین گیت ثبت‌شده صفر منبع Customer Language تأییدشده و توقف corpus creation را گزارش می‌کند. |
| #352 | Homepage IA baseline و route audit | منبع نزدیک به مسیر واقعی Homepage؛ باید از Product Management IA و Consultation UI تفکیک شود. |
| #386 | جلوگیری از duplicate assertions و false evidence conflicts | مرتبط با کیفیت Evidence ورودی ProductKnowledge و در نتیجه اعتمادپذیری هر ProductProblemLink. |
| #403/#406 | Roadmapهای Product Knowledge و سه‌دامنه | منابع بالادستی/تاریخی که باید با #683 و قراردادهای دامنه‌ای تطبیق داده شوند. |
| #396/#410 | Source retirement و red-team stale-source audit | کنترل مرجعیت، stale links، و جلوگیری از دوباره‌کاری. |

این جدول فهرست کامل همه Issueهای مخزن نیست؛ منابعی را ثبت می‌کند که از جست‌وجوی چندمرحله‌ای درباره Consultation، ProfileFact، Need، Outcome و Product/Problem به‌دست آمدند و در ممیزی cross-domain باید لحاظ شوند.

---

## 4. مسیرهای واقعی Master — تفکیک فنی

### 4.1 ProfileFact → Consultation → Need → ProductKnowledge compatibility

شواهد Master:
- `app/models/profile_fact.py`: پنج کلید مجاز `skin_profile`, `hair_profile`, `scalp_profile`, `age_range`, `concerns`؛ value_state، provenance و lifecycle status مستقل.
- `app/services/profile_fact_context_service.py`: ورودی جاری مشاوره، ProfileFact فعال و legacy Customer را با trace/conflict/unknown مدیریت می‌کند.
- `app/services/recommendation_service.py`: از `_profile_fact_context` برای provenance و conflict استفاده می‌کند؛ Needها را با `normalize_needs_from_factors` تولید می‌کند.
- `app/services/need_normalization.py`: فهرست canonical Need و نگاشت صریح customer-side phraseها؛ phrase ناشناخته یا مبهم نباید بی‌صدا حدس زده شود.
- `app/services/product_compatibility.py`: نگاشت مستقل product-side از `ProductKnowledge.known_use_cases` به canonical Need ID؛ unknown product phrase unmapped می‌ماند.

نتیجه: یک مسیر مستقل و عملیاتی Product Feature → Need Match در Master وجود دارد. این مسیر ProductProblemLink نیست.

**محدودیت:** این مسیر Needها را از concern/factor مشتری می‌سازد و use-caseهای ProductKnowledge را تطبیق می‌دهد؛ به‌خودی‌خود P-codeهای Problem Bank را مصرف نمی‌کند.

### 4.2 Product → P-code → Candidate → Explainability

شواهد Master:
- `app/models/product_problem_link.py`
- `app/services/product_problem_link_service.py`
- `app/services/product_problem_candidate_retrieval_service.py`
- `app/services/explainable_suitability_service.py`
- `app/api/routers/product_problem_links.py`

وضعیت‌های مجاز Master فقط:
`CANDIDATE`, `NOT_LINKED`, `DEFERRED`.

`SUPPORTED` در constraint و service allowlist موجود مجاز نیست. Candidate retrieval فقط current CANDIDATE revisions را بازیابی می‌کند؛ gateهای Product identity، Product QA، lifecycle، Evidence QA/conflict و Variant را بررسی می‌کند. Explainable Suitability نتیجه را فقط برای human review توضیح می‌دهد و `recommendation_eligible=false` برمی‌گرداند.

**محدودیت:** RecommendationService از ProductProblemLink برای تولید Recommendation استفاده نمی‌کند. ProductProblemLink و Need/ProductKnowledge matching دو مسیر مجزا هستند.

### 4.3 Problem → Need

در Master فعلی، `ProblemNeedMapping` model/service/API به‌عنوان قابلیت اجرایی پیدا نشد. PR #670 شامل proposal/decision ledger و گیت‌های source readiness است، اما OPEN/UNMERGED و branch-only است. allowlistهای readiness در همان branch خالی‌اند؛ بنابراین هیچ P-code به‌طور پیش‌فرض برای پذیرش PO آماده نیست.

### 4.4 Case consultation form → Recommendation

PR #658 ادغام‌شده، مسیر `PUT/GET /cases/{case_id}/consultation` را اضافه می‌کند و داده‌های `consultation_v1` را در envelope فیلد `Case.evidence_gaps` ذخیره و از Consultation Output نمایش می‌دهد.

اما در Master:
- `ExplainableSuitabilityService.consultation_output`، `consultation_v1` را برای نمایش می‌خواند.
- `SkinNextQuestionService.current_input_from_case` فقط answerهای question IDهای `skin.primary_need.v1/v2` را به ورودی جاری تبدیل می‌کند.
- `RecommendationService`، `consultation_v1` را در `_build_decision_state` یا Need normalization مصرف نمی‌کند.

بنابراین فیلدهایی مانند affected_areas، duration، severity، aggravating_factors، current_products و notes در این مسیر ذخیره/نمایش می‌شوند؛ **مصرف آن‌ها در Need/Recommendation در Master بررسی‌شده اثبات نشد.** آن‌ها را نباید بدون WP و تست، input تصمیم Recommendation فرض کرد.

### 4.5 OutcomeAssessment → Consultation Context → Recommendation

Issue #255 و PR #257 قرارداد Longitudinal Outcome Context را ثبت کردند. PR #259 ادغام شد و در router، خروجی `OutcomeAssessmentContextService.build_for_case` را زیر `_outcome_assessment_context` به consultation profile اضافه می‌کند.

اما بررسی کد Master نشان داد:
- `app/api/routers/recommendations.py` این context را می‌سازد و پاس می‌دهد.
- `RecommendationService._build_decision_state`، `_generate_needs_from_decision_state` و `generate_recommendations` فقط profile fact context، factors/concerns، evidence و ProductKnowledge را در مسیر تصمیم مصرف می‌کنند؛ reference به `_outcome_assessment_context` در این مسیر مشاهده نشد.
- PR #259 tests، projection/order/provenance را بررسی می‌کنند؛ این به‌تنهایی اثبات نمی‌کند که نتیجه قبلی بر تصمیم Recommendation اثر می‌گذارد.

**نتیجه:** Outcome history در Consultation payload موجود است، اما مصرف آن به‌عنوان سیگنال تصمیم Recommendation در Master فعلی **NOT PROVEN / GAP** است. این یک موضوع جدا از ProductProblemLink است.

---

## 5. PRهای جاافتاده و disposition

| PR | وضعیت GitHub | یافته و disposition |
|---|---|---|
| #45 | MERGED | F2 Decision State و تولید Need از Factors؛ مبنای تاریخی. Need mapping فعلی باید با GAP-05 L1 و Master جاری خوانده شود. |
| Issue #68 | CLOSED | GAP-05 L1 implementation/verification؛ قواعد deterministic normalization و عدم حدس. |
| #93 | بررسی در زنجیره #90 | Mission B gallery/outcome/override integration؛ پذیرفته‌شده با residualهای runtime در #90. |
| #130 | MERGED | ادغام پروفایل قدیمی با consultation؛ پس از ProfileFact context و اصلاحات #222/#513، منبع تاریخی است. |
| #193/#194 | MERGED | ProfileFact contract و implementation. |
| #198/#199/#200 | عمدتاً audit/documentation | تاریخچه integration/adapter/write-boundary؛ وضعیت هر PR باید با وضعیت جدید Master تطبیق داده شود. |
| #204 | MERGED | consent negative-path tests. |
| #210/#213 | MERGED | Consultation minimal contract و تصمیم‌های Phase 1. |
| #218/#220/#222 | MERGED | ProfileFact write contract، durable write و context adapter/trace. |
| #224/#226 | #224 merged; #226 merged | Evidence Gap/Next Question و Case answer vertical slice. |
| #228/#229/#233/#238 | MERGED | Customer response و outcome contract slices؛ customer response با OutcomeAssessment یکی نیست. |
| #236/#240/#244/#246 | MERGED | Follow-up reality/contract/lifecycle. |
| #251/#253 | MERGED | Outcome Assessment contract و first-class implementation. |
| #257/#259 | MERGED | Longitudinal Outcome Context contract/projection؛ consumption by Recommendation remains unproven as above. |
| #511 | CLOSED / UNMERGED | طرح/گسترش structured Case-owned Skin consultation questions؛ قابلیت Master محسوب نمی‌شود. |
| #513 | MERGED | جداسازی current consultation input از durable Customer fields و تکمیل ProfileFact context semantics. |
| #524 | CLOSED / UNMERGED | گسترش structured Next Question sequence؛ branch proposal، نه Master behavior. |
| #658 | MERGED | Consultation form storage/readback و read-only Problem Bank stage؛ ذخیره/نمایش فرم با مصرف در Recommendation یکی نیست. |
| #660 | MERGED | Explainable Suitability و Consultation Output؛ read-only و human-review-only. |
| #662 | MERGED | E2E/operational handoff tests؛ fixture proof است و ProductProblemLink واقعی یا live production data را ثابت نمی‌کند. |
| #670 | OPEN / UNMERGED | ProblemNeedMapping، human review و PO authorization branch-only؛ آماده‌بودن هیچ P-code برای PO acceptance را ثابت نمی‌کند. |

---

## 6. یافته‌های جدیدی که باید به مرجع اصلی منتقل شوند

1. **#276 را به‌عنوان مرجع راهبردی Skin Intake حفظ کنید**؛ فقط #683 جایگاه cross-domain front door را دارد. #276 را superseded کامل نکنید.
2. **#90 را در ماتریس Issueهای cross-domain اضافه کنید**؛ Mission B پذیرفته شده اما runtime limitations آن پابرجاست.
3. **#65–#68 و #71/#78 را به زنجیره Decision/Need اضافه کنید**؛ مسیر canonical Need فقط با #670 آغاز نشده است.
4. **#201–#226 را به‌عنوان مسیر ProfileFact و Progressive Consultation اضافه کنید**؛ این‌ها منابع مهمی هستند که پیش از ProductProblemLink وجود داشته‌اند.
5. **#249–#259 را به‌عنوان Outcome/Follow-up/Longitudinal Context اضافه کنید**؛ به‌ویژه gap مصرف OutcomeAssessment در Recommendation را ثبت کنید.
6. **#511 و #524 را Draft/Unmerged نگه دارید**؛ آن‌ها نباید به‌عنوان قابلیت Master معرفی شوند.
7. **#658/#660/#662 را به‌عنوان UI/Consultation/Explainability موجود در Master نگه دارید**؛ هیچ‌کدام مجوز Recommendation از روی P-code یا Candidate صادر نمی‌کنند.
8. مسیر ProductKnowledge→Need را مستقل از ProductProblemLink نگه دارید؛ Problem-to-Need در Master هنوز پیاده‌سازی نشده است.

---

## 7. اقدام بعدی پیشنهادی

- این ضمیمه به PR #684 اضافه و در Issue #683 به‌عنوان یافته دور دوم ثبت شود؛ سند اصلی باید پس از بازبینی این اصلاحات را در ماتریس authority و runtime وارد کند.
- پیش از هر PR اجرایی تازه، یک WP محدود برای **reconciliation ورودی‌های Consultation** لازم است: مشخص شود کدام داده‌های Case/consultation_v1، ProfileFact و OutcomeAssessment واقعاً مجاز و لازم است به Decision State برسند؛ سپس فقط با تست‌های traceability و بدون تغییر scoring/weighting، گیت‌های ایمنی، Product eligibility یا Recommendation policy.
- هیچ ProblemNeedMapping یا ProductProblemLink جدیدی صرفاً برای جبران این ورودی‌های Consultation ساخته نشود.
- Product Gallery واقعی، ProductKnowledge/Evidence read-back و QA همچنان پیش‌نیاز mapping جامع باقی می‌مانند.
- هیچ کد، schema، DB، محصول، Evidence، ProductKnowledge، QA، lifecycle، inventory یا Recommendation داده‌ای در این ممیزی تغییر نکرده است.

**Disposition:** SECOND-PASS AUDIT COMPLETE — DOCUMENTATION ADDENDUM PROPOSED; no implementation, merge, or operational data mutation.


---

## 8. تصحیح حاکمیتی تکمیلی — جایگاه #403 و #406

در بازخوانی کامل Issueهای #283، #403 و #406 یک نکته حاکمیتی دیگر روشن شد که باید پیش از Merge در سند اصلی #684 اصلاح شود:

- Issue #283 در متن بالای خود صریحاً می‌گوید **#403 برنامه‌راه بالادستی (program-level roadmap) و مرجع scope و ترتیب فازهای برنامه یکپارچه است**؛ #283 فقط مرجع عملیاتی Product Intake/G8 است.
- Issue #403 نیز خود را مرجع بالادستی دامنه و ترتیب کار Product Knowledge × Skin Problem Space × Evidence-Based Relationships معرفی می‌کند.
- Issue #406 خود را **تنها مرجع جاری نقشه‌راه تیم Product Characteristics & Capabilities** معرفی می‌کند و #403 را مرجع بالادستی هم‌راستایی می‌داند.
- Issue #276 مرجع راهبردی Skin Product Intake است؛ قرارداد v1.1 قواعد اجرایی Intake را تعیین می‌کند.
- بنابراین #683 و سند Canonical آن می‌توانند **Cross-Domain Source Registry / Navigation & Reconciliation Index** باشند، اما شواهد فعلی مجوز نمی‌دهد که #403 به‌عنوان program-level authority یا #406 به‌عنوان roadmap تخصصی Product Knowledge superseded اعلام شوند.

**تصحیح لازم در PR #684 پیش از Merge:**
1. عبارت‌های سند اصلی که می‌گویند #403 از حیث cross-domain authority با #683 جایگزین می‌شود، باید به «#683 مرجع یکپارچه ثبت منابع، تطبیق و وضعیت cross-domain است؛ #403 همچنان مرجع بالادستی برنامه و ترتیب فازها باقی می‌ماند» اصلاح شوند.
2. #406 باید به‌عنوان مرجع جاری تخصصی تیم Product Characteristics & Capabilities حفظ شود؛ #683 نباید نقشه‌راه داخلی آن تیم را جایگزین کند.
3. #276 و #283 نیز به‌ترتیب مرجع راهبردی Skin Intake و tracker عملیاتی Intake/G8 باقی بمانند.
4. در نتیجه، #683 نقش registry و cross-domain reconciliation دارد، نه انتقال blanket authority از مراجع تخصصی موجود.

این تصحیح از متن مستقیم Issue #283/#403/#406 ناشی است و بر برداشت قبلی که #683 را جایگزین #403 معرفی می‌کرد، تقدم دارد. تا اعمال این اصلاح، PR #684 نباید به‌عنوان بسته نهایی authority پذیرفته یا Merge شود.
