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


---

## 9. ممیزی تکمیلی دور سوم — Homepage، Product Intake، Evidence و Stock Admission

**مبنای کد:** Master فعلی `31ff501d5751872638be985630060d93955bb766`؛ فایل‌های خوانده‌شده از شاخه Master در زمان این ممیزی.  
**روش:** بررسی Issueها و comment timeline، metadata واقعی PRها، compare شاخه‌ها با Master، و خواندن فایل‌های فعال کد/قرارداد.  
**محدودیت:** این دور source/repository audit است؛ هیچ اجرای محلی یا live DB/runtime در این مرحله انجام نشده است.

### 9.1 منابع جدید و مهم که باید در رجیستری باشند

| مرجع | موضوع واقعی | جایگاه |
|---|---|---|
| #175 | Homepage E2E mission: بررسی هر منو، API، AuthZ، mutation و زنجیره customer→consultation→recommendation→product→sale/accounting | مرجع E2E تاریخی؛ آخرین verdict ثبت‌شده برای SHA قدیمی است و تست مجدد روی Master فعلی لازم است |
| #266 | Unified Seller Workflow Contract: Customer→Consultation→Need→Recommendation→Decision→Sale→Inventory/Accounting→Feedback→Follow-up→Outcome | قرارداد طراحی‌شده در comment/branch؛ implementation authorization ندارد؛ role seller، decision surface و unified audit timeline در آن gapهای مشخص بوده‌اند |
| #321 / PR #322 | Recommendation candidate admission با sellable stock، نه صرفاً quantity_available | PR #322 ادغام‌شده؛ قاعده تجاری stock admission موجود است، اما positive stock به‌تنهایی suitability یا Product eligibility نیست |
| #340 | شش product-line gallery route و نسبت Product.product_line با Category.category_id و گزارش مالی هر line | Issue باز؛ mapping unresolved، implementation/financial attribution را نباید فرض کرد |
| #352 / PR #395 | Homepage IA، مرجع عملیاتی Homepage و HP-05/HP-07 | #352 pointer و تصمیم‌های PO؛ PR #395 هنوز OPEN/UNMERGED و branch-only است |
| #386 / PR #387 | جلوگیری از false high-severity conflict برای عبارت‌های متفاوت از یک source | PR #387 ادغام‌شده؛ ambiguity فقط REVIEW_REQUIRED می‌شود، اما persisted CONFLICT باقی می‌ماند و readiness fail-closed است |
| #398 / PR #429 / PR #431 | GTIN identity lookup در Product Master و اتصال آن به Product Intake UI | backend read-only exact GTIN در #429 merged؛ UI follow-through در #431 OPEN/UNMERGED |
| #402 | Product registration، Stock-In، purchase/accounting و مرزهای موجودی | منبع تجاری مستقل؛ Stock-In replay/idempotency و receipt identity نیازمند پیگیری جداگانه است |
| #396 | روش ممیزی/retirement و inventory source disposition | قواعد ممیزی معتبر؛ PO صریحاً بازیابی checklist قدیمی 8-category/92-item را supersede کرده و جست‌وجوی مجدد آن بدون بازگشایی PO ممنوع است |

### 9.2 Homepage: مرجع، کد و شاخه‌ها را یکی نکنید

- Master فعال Homepage همچنان `frontend/src/pages/NewHomePage.tsx` است. این فایل در Master فعلی importهای `ProductIntakePanel`, `ProductReviewPanel`, `SkinProductEncyclopedia` و `SkinProblemBank` را دارد.
- `docs/homepage/README.md` و `docs/homepage/menu-structure.json` اسناد/داده پیش‌نمایش‌اند؛ خودشان اجرای منو را تغییر نمی‌دهند.
- در `menu-structure.json`، `observed_commit` برابر `388f4977261cc37588389bf78a73f7014254d5e6` ثبت شده، درحالی‌که فایل فعلی `NewHomePage.tsx` در Master در این ممیزی blob SHA `0bdaa1233a1b0ab307e1609c1d26699ab3f39805` داشت. این دو SHA از یک نوع نیستند (commit در برابر blob)، پس برابری آن‌ها قابل انتظار نیست؛ اما مقدار source metadata باید با commit واقعیِ مورد مشاهده و تاریخ آخرین sync تطبیق داده شود. فایل JSON صرفاً canonical data برای prototype است، نه runtime.
- Issue #352 می‌گوید مرجع اجرایی Homepage در فایل `docs/HBI_HOMEPAGE_SINGLE_SOURCE_OF_TRUTH.md` روی شاخه PR #395 است. این فایل در Master فعلی یافت نشد؛ PR #395 هنوز OPEN/DRAFT/UNMERGED است. بنابراین آن سند هنوز Master authority نیست.
- Compare فعلی PR #395 با Master: **25 ahead / 352 behind، diverged**؛ سه فایل در diff: homepage ledger (added)، `NewHomePage.tsx`، و تست HP-05. این شاخه را مستقیم merge/replay نکنید؛ اگر HP-05 یا بخش‌های یکتای ledger لازم‌اند، فقط پس از تعیین scope و port/reconciliation روی Master فعلی.
- PR #431 وضعیت OPEN/UNMERGED دارد؛ exact-GTIN UI و تست browser در branch آن هستند. Compare فعلی: **11 ahead / 354 behind، diverged**. CI/browser proof ثبت‌شده در PR برای head قدیمی `30de698a08a25fed84a77c4a5fd890546afd61cd` است، نه head فعلی `fbb4c9123733a89fd1f1e5a9f944326564e8bf27`. بنابراین UI lookup در Master فعلی تأیید نشده است.
- PR #647 (Stage 4 Product Dossier UI) در GitHub **CLOSED / UNMERGED** است؛ compare شاخه آن با Master فعلی **42 ahead / 85 behind، diverged**. تست‌های آن mock-based هستند و read-only UI proposal را نشان می‌دهند، نه live dossier یا UI جاری Master. PR #602 و #647 را یکی نگیرید: #602 merged IA است؛ #647 بسته/ادغام‌نشده.
- PR #175 آخرین Homepage full E2E report را روی SHA قدیمی `7e4aeb171d665438a2f24a429b989fce8215c565` ثبت کرده است. Issue خودش هشدار می‌دهد D1/D2 verdictها تاریخی‌اند و باید روی Master فعلی همه منوها و cross-flowها دوباره اجرا شوند. تست‌های targeted یا وجود handler، runtime acceptance کامل Homepage نیستند.

### 9.3 Product Intake: چه چیزی واقعاً در Master است؟

از `ProductIntakePanel.tsx` در Master:
- Product Line options فعلی فقط پنج مقدارند: `SKIN`, `HAIR`, `BEAUTY`, `TOOLS`, `OTHER`.
- نه template پوستی در UI وجود دارد: `HYDRATING_MOISTURIZER`, `SUNSCREEN`, `BRIGHTENING_SPOT`, `MICELLAR`, `TONER`, `CLEANSING_GEL`, `ANTI_ACNE`, `EXFOLIANT`, `OTHER_SKIN`. هیچ template مستقل SERUM وجود ندارد؛ serum در form/descriptor قابل ثبت است. این با تصمیم PO ثبت‌شده در پروژه (serum = form، نه taxonomy مستقل) سازگار است.
- این ۹ template با تصمیم جاری PO درباره mapping سرم همسو است؛ دسته جدید serum نباید اضافه شود.
- `Product.product_line` و `Category.category_id` دو قرارداد مستقل‌اند. مدل Product مقادیر Product Line را محدود می‌کند؛ مدل Category مقادیر دیگری از جمله `BOOST` و `PERFUME` دارد. Issue #340 اختلاف را حل نکرده است. تا تصمیم صریح درباره شش line گالری، `BOOST` را به SKIN و `PERFUME` را به product_line نگاشت نکنید.
- Issue #398 کامنت‌هایش مسیر exact GTIN را تفکیک کرده: PR #429 backend GET read-only را به Master اضافه کرده؛ DuplicateCheckService جایگزین lookup نیست چون audit row می‌نویسد. اما PR #431 UI هنوز unmerged است. هیچ scan-to-prefill/camera/OCR در scope فعلی اثبات نشده است.
- Product creation از مسیر DuplicateCheck، وضعیت DRAFT/NEEDS_REVIEW/PENDING و Inventory anchor صفر عبور می‌کند؛ Stock-In مستقل است و Product Master creation به معنی دریافت فیزیکی کالا نیست.

### 9.4 Evidence conflict و Knowledge readiness

- Issue #386 به PR #387 منجر شد و PR #387 در 2026-10-15 merge شد.
- اختلاف متن در claims از یک source یکسان، فقط به `REVIEW_REQUIRED / NEEDS_REVIEW` طبقه‌بندی می‌شود؛ `conflict_status=CONFLICT` ذخیره‌شده همچنان باقی می‌ماند.
- منبع نامشخص یا تفاوت بین sourceها همچنان unresolved/conflict باقی می‌ماند.
- `EvidenceReadinessService` در Master هر conflict، pending/needs_review یا rejected QA را blocker می‌داند. `ProductKnowledgeService` فقط evidence دارای QA قابل قبول و بدون conflict را مصرف می‌کند.
- بنابراین PR #387 false positive classification را بهتر کرده، اما conflict را پاک نمی‌کند و ProductKnowledge/Recommendation readiness را باز نمی‌کند. Issue #386 و G8 همچنان از نظر پذیرش واقعی/پایلوت جداگانه‌اند.

### 9.5 Recommendation، stock و downstream commerce

- PR #322 ادغام‌شده، candidate admission را بر اساس `max(0, quantity_available - quantity_reserved)` و `OUT_OF_STOCK` کنترل می‌کند؛ RecommendationService هم guard دفاعی دارد.
- این یک **stock admission gate** است، نه suitability gate. موجودی مثبت هیچ مجوز علمی، QA یا ProductProblemLink/SUPPORTED ایجاد نمی‌کند.
- Issue #321 متن فعلی‌اش هنوز «READY FOR PO AUTHORIZATION» دارد، درحالی‌که PR #322 merge شده و comment #6080842096 merge پس از PO authorization را ثبت می‌کند. این Issue status/body از implementation chronology عقب است؛ provenance آن حفظ شود، اما نباید به‌عنوان کار اجرا نشده تلقی شود.
- Issue #340 line-level gallery/accounting را از نظر line mapping و COGS جداگانه نگه می‌دارد. Product Line ≠ Accounting Category و سود ناخالص بدون cost/returns/discount attribution و policy تأییدشده نباید محاسبه/نمایش داده شود.
- Issue #402 readback موجود در comments یک gap مستقل را ثبت می‌کند: `StockInService.stock_in()` reference fields را اختیاری می‌پذیرد و idempotency/replay guard مشابه SaleService در آن مشاهده نشده؛ تست موجود 10+5-2 integration scenario را نیز اثبات نمی‌کند. این فقط source-level finding/comment audit است، نه اثبات فعلی live runtime؛ پیگیری باید در مسیر #402 باشد، نه در Product Master یا ProductProblemLink.
- Issue #266 قرارداد Seller workflow یکپارچه را پیشنهاد کرده، اما خودش implementation authorization نمی‌دهد؛ role Seller، decision surface و unified persistent Case audit timeline در audit آن unresolved بوده‌اند. این‌ها cross-domain operational concerns هستند، نه بخشی از مدل ProductProblemLink.

### 9.6 ماتریس دقیق وضعیت شاخه‌ها

| PR | وضعیت GitHub فعلی | Compare با Master فعلی | نتیجه |
|---|---|---|---|
| #395 | OPEN / DRAFT / UNMERGED | 25 ahead / 352 behind; diverged | homepage ledger و HP-05 branch-only؛ Master authority نیست |
| #429 | CLOSED / MERGED | merged into Master | backend exact GTIN lookup موجود |
| #431 | OPEN / UNMERGED | 11 ahead / 354 behind; diverged | UI exact GTIN lookup در Master نیست |
| #647 | CLOSED / UNMERGED | 42 ahead / 85 behind; diverged | Product Dossier UI در Master اثبات نشده |
| #387 | CLOSED / MERGED | merged into Master | same-source ambiguity classification موجود؛ conflict همچنان blocking |
| #322 | CLOSED / MERGED | merged into Master | sellable-stock candidate gate موجود |

### 9.7 مواردی که نباید دوباره از صفر ساخته شوند

1. Product Line/Category mapping از قبل Issue #340 را دارد؛ فقط تصمیم/واقعیت ذخیره‌شده باید تعیین تکلیف شود.
2. exact GTIN backend از PR #429 در Master موجود است؛ مسیر lookup جدید یا DuplicateCheck endpoint موازی نسازید.
3. same-source evidence ambiguity fix از PR #387 در Master موجود است؛ conflict semantics جدید را بدون بررسی این اصلاح نسازید.
4. sellable-stock admission از PR #322 در Master موجود است؛ stock gate موازی نسازید.
5. Homepage menu/IA، Product Management IA و Product Dossier UI سه موضوع جدا هستند؛ #602 merged، #395 open/unmerged و #647 closed/unmerged.
6. G8 full acceptance و homepage end-to-end operational acceptance با تست‌های unit یا mock-based browser جایگزین نمی‌شوند.

**Disposition دور سوم:** SOURCE AUDIT COMPLETE FOR THE ABOVE PATHS; additional authority/status corrections required in the canonical registry; no code, schema, DB, product, Evidence, QA, Inventory, Recommendation, or runtime data changed.


---

## 10. ممیزی دور چهارم — Smart Product Intake، V1.1 و PRهای جدید/جاافتاده

این دور با جست‌وجوی مجدد PRهای ProductIntakePanel، Smart Completion، Skin template UI، Homepage product dossier و no-guess defaults انجام شد. چند منبع مهم دیگر پیدا شد که باید در رجیستری اصلی ثبت شوند.

### 10.1 مرجع مرکزی واقعی Smart Product Intake: PR #677

- PR #677 با عنوان «ورود هوشمند محصولات — مرجع مرکزی استانداردسازی» یک workspace زنده و 870 خطی دارد:
  `docs/homepage/product-management/SMART_PRODUCT_INTAKE/README.md`.
- دستور ثبت‌شده در PR صریح است: Draft بماند، Merge نشود، و مراحل بعدی در همان سند/همان PR انجام شوند؛ برای هر مرحله Issue/PR جدید ساخته نشود.
- دامنه فاز اول SKIN و HAIR COLOR است؛ HAIR غیررنگ، BEAUTY، TOOLS و OTHER فعلاً skeleton-only هستند.
- این سند، مرجع مرکزی اختصاصی استانداردسازی Product Intake است؛ PR #684 نباید آن را کپی، جایگزین یا با یک مرجع Intake موازی کند. نقش PR #684 فقط registry/reconciliation بین Product Intake، Problem Bank و Consultation است و باید به #677 لینک بدهد.
- PR #677 بر مبنای Master قدیمی‌تر `73c31587dd9fd6559b8180a0b7832330f494513a` همگام شده بود. Compare فعلی با Master `31ff501d...`: **25 ahead / 1 behind، diverged**. محتوای آن مفید و زنده است، اما status/branch metadata آن باید هنگام ادامه همان PR تازه‌سازی شود؛ این ممیزی مجوز rebase یا merge نمی‌دهد.
- این سند تأیید می‌کند: Product Line فعلی پنج مقدار دارد؛ category field فعلی متن آزاد است؛ taxonomy کنترل‌شده گالری هنوز VERIFIED نیست؛ Category model شش ID دارد ولی مسیر router/service/repository/endpoint آن در مسیرهای بررسی‌شده پیدا نشده؛ actual Gallery category rows هم هنوز read-back نشده‌اند.
- این سند همچنین فیلدهای مشترک intake، source/claim/evidence boundaries، template matrix، Hair Color identity/taxonomy draft، operator runbook، و unknown/conflict gates را یکجا ثبت کرده است. جزئیات باید در همان مرجع نگهداری شود، نه در اسناد موازی.

### 10.2 No-guess identity defaults — سه PR با وضعیت متفاوت

**PR #680 — focused implementation candidate**
- OPEN / DRAFT / UNMERGED.
- Branch compare فعلی: **4 ahead / 1 behind**؛ diverged از Master.
- فقط دو فایل: `ProductIntakePanel.tsx` و browser test مخصوص nullable identity.
- تغییرات: blank variant، null size، حفظ null در legacy edit، clear-to-null، DuplicateCheck snapshot nullable، create/update payload nullable.
- استثنای مهم: preset مشخص SKIN1004 با 50 ml حفظ می‌شود.
- exact-head `e9d55c46738503ebe7015267ffbba1858222dc2b` دارای HBI CI، Auto Tasks و Browser Proof موفق (1087 passed / 32 browser tests) بوده است؛ این evidence مربوط به همان SHA است و branch هنوز از Master فعلی عقب است.
- Issue #283 برای WP محدود nullable defaults مجوز implementation ثبت کرده، اما merge authorization جداست و PR #680 صریحاً Draft/Do not merge است.
- **Disposition:** بهترین مبنای فنیِ محدود برای ادامه، پس از reconcile/rebase مجاز و اجرای مجدد تست‌ها؛ نه قابلیت موجود در Master و نه مجوز Merge.

**PR #685 — proposal هم‌پوشان با اشکال معنایی**
- OPEN / DRAFT؛ HEAD فعلی `fbd2175284c3db647f4d71f1299af2cdf6aee984`، 9 ahead / 0 behind.
- HBI CI و Pilot Browser Proof روی همین HEAD هر دو SUCCESS هستند؛ شکست Browser در SHA قدیمی‌تر `873057c9d267743a965b0fbe7796efc9b7c290af` (4 failure / 25 pass) دیگر وضعیت HEAD فعلی نیست.
- بدنه PR هنوز هشدار می‌دهد فایل ProductIntakePanel ناقص/truncated است؛ اما diff فعلی فقط 16 addition و 16 deletion در این فایل دارد، پس آن هشدار از آخرین diff عقب است.
- اشکال معنایی همچنان پابرجاست: EMPTY و legacy hydration از `size_value=0` استفاده می‌کنند؛ buildIdentitySnapshot صفر را مقدار معتبر می‌گیرد؛ create/update payload مقدار 0 را می‌فرستد و blank unit را به `ml` تبدیل می‌کند. در نتیجه UNKNOWN به صفر میلی‌لیتر تبدیل می‌شود، نه null.
- P4 research preset، متن intro را با 50 ml پر می‌کند اما فیلدهای Draft را با size_value=0 و size_unit خالی می‌گذارد؛ بنابراین 50 ml مستند در identity payload حفظ نمی‌شود.
- پس از حذف فهرست برندهای سخت‌کدشده، fallback هنوز اولین عبارت لاتین Capitalized را به‌عنوان Brand می‌گیرد؛ این heuristic هویت قطعی نیست و باید suggestion-only/اپراتورمحور باشد.
- این scope با #680 و #677 همپوشانی دارد. **Disposition:** سبز بودن تست‌ها، صحت معنایی را ثابت نمی‌کند؛ #685 را به‌عنوان راه‌حل no-guess نپذیرید و کدش را transplant نکنید. #680 مبنای فنی محدودتر است، پس از rebase/retest مجاز و حفظ 50 ml مستند P4.

**PR #669 — mixed-scope branch**
- OPEN / DRAFT؛ compare فعلی **40 ahead / 26 behind** و 17 فایل در diff.
- شامل homepage rewrite، customer/sales/purchase/FX، launcher scripts، ProductIntakePanel و taxonomy است؛ قابل Merge به‌صورت یکپارچه نیست.
- کامنت‌های خود PR هشدار می‌دهند ProductIntakePanel آن نباید wholesale جایگزین Master شود؛ ProductCreate schema فعلی market_region ندارد؛ taxonomy doc/config در شاخه با 9 template رسمی Skin ناسازگاری دارد؛ launcher نیز ایراد و رفتار destructive دارد.
- HP-06 در PR #674 جداگانه ادغام شده و نباید از #669 دوباره وارد شود.
- **Disposition:** حفظ به‌عنوان branch/history؛ Merge یا cherry-pick wholesale ممنوع. برای no-guess defaults از #680 به‌عنوان scope محدودتر استفاده شود.

### 10.3 Homepage HP-05 / HP-06 — تعارض شماره‌گذاری و status قدیمی

- PR #596، HP-05 به معنی حذف دکمه logout مدیر را در Master ادغام کرده است.
- PR #674، HP-06 داشبورد را در 2026-12-10 merge کرده است؛ merge commit آن `73c31587dd9fd6559b8180a0b7832330f494513a` و Master فعلی شامل آن است.
- `docs/HOMEPAGE_COMPLETION_LEDGER.md` در Master هنوز می‌گوید HP-06 merge pending؛ این status stale است و باید در مسیر مرجع Homepage اصلاح شود.
- PR #395 از HP-05 برای موضوع متفاوتی استفاده می‌کند: جداسازی state جست‌وجوی مشتری در Sales از جست‌وجوی تاریخچه مشتری. این با HP-05 logout removal یکی نیست؛ **HP-05 label collision** است و شماره به‌تنهایی برای ارجاع کافی نیست.
- PR #395 هنوز OPEN/DRAFT/UNMERGED و 25 ahead / 352 behind است. فایل Homepage SSOT آن در Master نیست.
- PR #674 metadata واقعی GitHub = MERGED؛ متن بدنه و ledger قدیمی که «no merge / merge pending» می‌گویند به‌روزرسانی نشده‌اند. برای status از GitHub metadata و merge commit استفاده شود.

### 10.4 Skin template UI و محصول/دانشنامه — lineage تکمیل‌شده‌تر

| PR | وضعیت | واقعیت و مرز |
|---|---|---|
| #452 | MERGED | سند canonical 9 template V1؛ documentation contract |
| #455 | MERGED | selector و UI skeleton برای 9 template در ProductIntakePanel؛ template selection local state است و به API payload/persistence ارسال نمی‌شود؛ boxها disabled هستند |
| #456–#464 | MERGED docs | field contracts تکمیلی templateها؛ نه runtime persistence |
| #466 | CLOSED / UNMERGED | mapping مستندات box→form؛ نه قابلیت Master مستقل |
| #468 | CLOSED / UNMERGED | پیشنهاد اولیه P1c؛ توسط #469 superseded |
| #469 | MERGED | P1c source-bound boxes فقط برای Product موجود با ID دقیق `TEST-P1C-001` و Product Line=SKIN؛ فقط matrix-OK fields؛ no Product create/QA/activation؛ live POST/read-back در PR اثبات نشده |
| #474 | MERGED | read-only Skin Product Encyclopedia detail؛ Product selector، identity، Evidence و ProductKnowledge نمایش؛ fixture/browser evidence، نه real runtime acceptance |
| #478 | MERGED | Evidence draft به Product انتخاب‌شده bind؛ pending-only Evidence، ProductKnowledge را mutate نمی‌کند |
| #537 | MERGED | Encyclopedia GET را read-only کرد؛ GET missing ProductKnowledge row نباید ایجاد کند |
| #598 | OPEN / DRAFT / UNMERGED | Stage 3 target documentation؛ list-first product dossier target، نه runtime |
| #602 | MERGED | Product Management IA navigation/labels؛ صریحاً full dossier UI را خارج از scope می‌داند |
| #647 | CLOSED / UNMERGED | Stage 4 Product Dossier UI branch؛ Master behavior نیست |

نتیجه: در Master، Skin template selector/skeleton و مسیر read-only Encyclopedia وجود دارد؛ اما P1c Evidence submit path در PR #469 به test-only product محدود بوده و نباید به‌عنوان جریان عمومی ثبت/تکمیل Evidence برای تمام محصولات تلقی شود. Product Dossier target در #598 و تلاش UI در #647 را با read-only Encyclopedia #474 یکی نگیرید.

### 10.5 تصمیم برای ادامه بدون ساخت مسیر موازی

1. #677 مرجع زنده Smart Product Intake باقی بماند؛ هر یافته اختصاصی intake و template/field matrix در همان PR ثبت شود.
2. #680 تنها کاندیدای محدود برای nullable identity defaults است؛ پیش از هر merge باید با Master فعلی reconcile و exact-head checks دوباره اجرا شود.
3. #685 فایل ناقص/تکراری است؛ Merge یا transplant کد آن ممنوع.
4. #669 branch mixed-scope است؛ حفظ شود اما wholesale استفاده نشود.
5. Homepage ledger برای HP-06 باید در مسیر Homepage به‌روز شود؛ PR #684 فقط stale status را در registry اعلام می‌کند و سند Homepage را موازی ویرایش نمی‌کند.
6. Product dossier، Encyclopedia read-only، Intake UI skeleton و P1c test-only Evidence submit چهار قابلیت متفاوت‌اند؛ هیچ‌کدام جای دیگری را پر نمی‌کند.

**Disposition دور چهارم:** SOURCE AUDIT COMPLETE FOR THE ABOVE PR LINEAGE; no code, schema, DB, product, ProductKnowledge, Evidence, QA, Inventory, Recommendation, lifecycle, merge, or deployment action performed.


### 10.6 Exact-head test read-back — اصلاح وضعیت #680/#685/#669

نتایج GitHub Actions برای SHAهای دقیق branchها نیز خوانده شد؛ متن بدنه PR به‌تنهایی مبنا قرار نگرفت:

- **PR #680 / SHA `e9d55c46738503ebe7015267ffbba1858222dc2b`:** HBI CI SUCCESS، Auto Tasks SUCCESS، Pilot Browser Proof SUCCESS. این نتیجه دقیقاً برای همان SHA است؛ branch فعلی همچنان 4 ahead / 1 behind است و نتیجه به SHA بعد از rebase منتقل نمی‌شود.
- **PR #685 / SHA `873057c9d267743a965b0fbe7796efc9b7c290af` (prior):** Browser Proof FAILED (4/29). **Current SHA `fbd2175284c3db647f4d71f1299af2cdf6aee984`:** HBI CI و Browser Proof هر دو SUCCESS؛ با این حال کد هنوز صفر/میلی‌لیتر و brand heuristic را به‌عنوان داده وارد می‌کند و preset P4=50 ml را در فیلد نگه نمی‌دارد. پس green tests آن را قابل پذیرش نمی‌کند.
- **PR #669 / SHA `0fdb2d1948b7b8edf148dc96b9b9937861df5ea0`:** HBI CI SUCCESS و Auto Tasks SUCCESS، اما Pilot Browser Proof **FAILURE**؛ 12 تست موفق و 16 تست ناموفق، شامل Homepage navigation/customer isolation، Product Intake، Skin Encyclopedia و Skin Problem Bank. این شکست‌ها متعلق به branch mixed-scope و SHA آن هستند؛ نباید به‌عنوان وضعیت Master تعبیر شوند، اما خطر Merge کل branch را تأیید می‌کنند.

**نتیجه اصلاح‌شده:** #680 تنها مسیر محدود با nullable semantics درست و exact-head CI/Browser موفق است، اما هنوز 4 ahead / 1 behind و نیازمند reconcile/retest است؛ #685 exact-head سبز اما از نظر داده‌ای نادرست است؛ #669 mixed-scope و browser-failing است. هیچ‌کدام را به‌جای Master یا مجوز Merge فرض نکنید.


### 10.7 Lifecycle gate discovered in PR #599 — Product approval is not stock receipt

PR #599 is MERGED and its implementation is part of Master:
- Product DRAFT creation with zero-quantity Inventory is permitted as a working record; it is not sellable and not a consultation candidate.
- QA_REVIEW + PO APPROVE transitions directly to ACTIVE; a separate manual Activate action/endpoint was removed.
- Stock-In rejects any Product not ACTIVE.
- PR #322 separately gates candidate admission on sellable quantity (available minus reserved).
- ACTIVE and sellable stock are commercial/lifecycle eligibility gates only. They do not prove ProductKnowledge completeness, Evidence QA, ProductProblemLink SUPPORTED, clinical suitability, or Recommendation eligibility.
- The full target in PR #598 is still Draft/unmerged; PR #599 implements only the lifecycle/Stock-In portion, not the whole dossier-first target.

This source closes an important gap in the previous source inventory: the product-to-consultation path has lifecycle and stock admission gates in addition to ProductKnowledge, Evidence and ProductProblemLink gates.


### 10.8 Evidence packaging-version provenance — a critical Product ↔ claim boundary

A further cross-check of PR #571 and PR #582 exposes a limitation directly relevant to linking product claims to a problem:
- The current Evidence model has no independent packaging/formula-version scope field.
- Product.packaging_version does not establish which historical package/formula an Evidence row belongs to.
- Acceptance Report reports version scope UNKNOWN and blocks eligibility instead of inferring it from Product packaging metadata.
- PR #571 explicitly deferred any Evidence-level schema/migration; no such change is authorized by the current audit.
- PR #678 made market metadata non-authoritative for decision gating, but that does not make variant/formula/package-version distinctions irrelevant.

Therefore a product/problem assertion cannot be treated as evidence-supported for a current variant solely because an Evidence row exists for the same Product ID. Exact version applicability must be known or remain UNKNOWN/blocked under current policy.


### 10.9 Issue #585 / PR #589 — bulk identity intake is not consultation completion

- Issue #585 is CLOSED and explicitly clarifies that 100–500 rows is a future scalability requirement, not an instruction to import 100–500 products now.
- PR #589 is MERGED: operator-run resumable Skin-only Product identity intake through existing APIs, with DuplicateCheck, snapshot-bound human decisions, dry-run, per-row checkpointing, and fail-closed UNKNOWN_OUTCOME recovery.
- It creates only Product DRAFT/PENDING/NEEDS_REVIEW with zero-stock anchor; it does not import Evidence, approve ProductKnowledge, perform QA, activate, create recommendation eligibility, Stock-In or change stock quantity.
- Issue #585 explicitly says this utility does not complete or replace the seven-product Product Intake → Research/Evidence → ProductKnowledge → Skin Consultation path; governing mission remains #283.
- Use #589 only as an existing authorized utility; it is not a second Homepage intake system and not Product↔Problem mapping.



---

## 9. ممیزی دور سوم — Homepage، Product Gallery، Evidence و چرخه‌عمر محصول

**دامنه:** تطبیق Issueهای #340/#352/#386/#398/#402/#406 و PRهای #322/#387/#395/#429/#431/#452/#493/#599 با کد Master و وضعیت فعلی GitHub.

### 9.1 شش لاین تجاری گالری با شش محصول فعال پوست یکی نیست

Issue #340 شش لاین تجاری موردنظر PO را ثبت می‌کند: پوست، مو، آرایشی، ادکلن و عطر، ابزار و متفرقه. اما مدل‌های فعلی Master قرارداد یکسانی ندارند:

- `Product.product_line`: فقط `SKIN, HAIR, BEAUTY, TOOLS, OTHER`؛ nullable برای legacy، اما در مسیر ایجاد محصول operator باید انتخاب کند.
- `Category.category_id`: فقط `BOOST, HAIR, BEAUTY, TOOLS, PERFUME, OTHER`.
- بنابراین `Product Line` و `Category` دو مفهوم و دو allowlist مستقل‌اند؛ `BOOST → SKIN` یا `PERFUME → product_line` را نمی‌توان بدون تصمیم/قرارداد صریح فرض کرد.
- UI Intake فعلی پنج Product Line دارد و انتخاب آن را از متن/AI/category حدس نمی‌زند.
- Issue #340 همچنان OPEN است. شواهد کامنت‌های آن هنوز نگاشت شش لاین، فیلترهای شش‌گانه، دادهٔ واقعی runtime و policy محاسبه COGS را اثبات نمی‌کنند. Gross Profit تا تعیین مبنای هزینه/مرجوعی/تخفیف و attribution معتبر باید unavailable بماند.

این شش لاین تجاری با «شش محصول فعال Skin V1» که در تصمیم #406 ثبت شده‌اند، دو شمارش مستقل‌اند و نباید با هم خلط شوند.

### 9.2 Homepage: کد Master فعال است، اما مرجع اجرایی یکپارچه branch-only مانده

- Homepage فعال Master، `frontend/src/pages/NewHomePage.tsx` است؛ Home قدیمی نباید دوباره فعال/ممیزی اجرایی شود.
- کد Master مسیرهای Product Intake، Product Review، Skin Product Encyclopedia و Skin Problem Bank را mount/import می‌کند.
- Issue #352 فقط pointer و تاریخچه تصمیم‌های PO است؛ مرجع اجرایی واحد را به سندی در PR #395 ارجاع می‌دهد.
- PR #395 اکنون OPEN/DRAFT/UNMERGED است؛ HEAD `d55eec509af6807dabf5e1f2e15a2c139653486f` در برابر Master `31ff501d5751872638be985630060d93955bb766`، 25 ahead / 352 behind و diverged است. فایل Homepage SSOT در Master نیست. CI/Auto Tasks/Browser روی همین head موفق‌اند، اما به‌دلیل divergence شدید، آن نتایج merge-readiness یا current-master runtime proof نیستند.
- در PR #395 بدنه، HP-05 فقط جداسازی state جست‌وجوی مشتری در Sales است؛ HP-07 نیز فقط source/service contract دارد و endpoint runtime تأیید نشده است. شماره HP-05 در PRهای دیگر معنای متفاوت دارد؛ ارجاع فقط با شماره کافی نیست.

**Disposition:** از ساخت Homepage SSOT یا issue/branch موازی خودداری شود. مسیر مجاز، reconciliation همان PR #395 با Master جاری و تصمیم PO است؛ این ممیزی آن را rebase یا merge نکرده است.

### 9.3 Barcode / GTIN: Backend موجود، UI رسمی هنوز متصل نیست

- PR #429 MERGED: endpoint نقش‌محافظت‌شدهٔ exact GTIN lookup در Product Master موجود است؛ MATCH / NO_MATCH / INVALID و بدون Product/QA/lifecycle/Inventory/DuplicateCheckAudit mutation.
- Master فعلی `ProductIntakePanel.tsx` فیلد دستی `barcode_gtin` و DuplicateCheck دارد، اما در فایل فعلی فراخوانی endpoint `/products/by-gtin/{gtin}` یا helper کلاینتی آن یافت نشد.
- PR #431 OPEN/UNMERGED: UI lookup را به همان فرم Intake متصل می‌کند؛ HEAD `fbb4c9123733a89fd1f1e5a9f944326564e8bf27`، 11 ahead / 354 behind و diverged. نتایج سبز ثبت‌شده برای HEAD قدیمی `30de698a08a25fed84a77c4a5fd890546afd61cd` است و برای HEAD فعلی قابل استفاده نیست.

**نتیجه:** ورود دستی GTIN و DuplicateCheck در Master موجود است؛ جست‌وجوی read-only GTIN از UI فعلی هنوز اثبات نشده. Camera/OCR/visual recognition نیز در دامنهٔ این مسیر پیاده‌سازی نشده است.

### 9.4 Evidence conflict: اصلاح PR #387 درست fail-closed باقی مانده

- Issue #386 هنوز OPEN و G8 آن BLOCKED / NOT VERIFIED است.
- PR #387 MERGED؛ تفاوت متن ادعاها از همان URL/source type/claim type را به `REVIEW_REQUIRED / NEEDS_REVIEW` طبقه‌بندی می‌کند، اما `conflict_status=CONFLICT` را حفظ می‌کند.
- Master فعلی `EvidenceService.detect_conflicts()` همین رفتار را دارد: یکسان بودن منبع، اثبات semantic equivalence نیست؛ گروه مبهم برای review علامت می‌خورد و downstream ProductKnowledge/EvidenceReadiness همچنان blocked می‌ماند.
- برای source reference خالی یا منبع متفاوت، وضعیت HIGH / UNRESOLVED حفظ می‌شود.
- PR #387 هیچ Evidence زندهٔ پایلوت را اصلاح یا رد نکرده و Issue #386 نیز مجوز پاک‌سازی داده یا QA promotion نیست.

**نتیجه:** PR #387 کد طبقه‌بندی را اصلاح کرده، اما G8 pilot و رکوردهای Evidence مربوطه همچنان NOT VERIFIED هستند. این مورد را نباید به‌عنوان نقص حل‌نشدهٔ کد تشخیص تکرار گزارش کرد؛ residual عملیاتی/داده‌ای جداگانه است.

### 9.5 Product lifecycle و ورود به Consultation candidate — مرجع جدیدتر PR #599

PR #599 MERGED و در Master است:
- Product DRAFT با Inventory anchor صفر، رکورد کاری است؛ sellable یا consultation candidate نیست.
- تصمیم PO در #406: `QA_REVIEW + APPROVE → ACTIVE`؛ مرحله Activate جداگانه حذف شده است.
- Stock-In فقط برای Product با `status=ACTIVE` مجاز است.
- PR #322 نیز candidate admission را بر اساس sellable quantity (available minus reserved) محدود می‌کند.
- این گیت تجاری فقط اجازه ورود به ارزیابی را می‌دهد؛ نه ProductKnowledge را تأیید می‌کند، نه ProductProblemLink را SUPPORTED، و نه suitability را ثابت می‌کند.

### 9.6 اصلاح وضعیت Clinique P6 و تعارض tracker هفت‌محصولی

تصمیم جدیدتر PO در Issue #406، کامنت 2026-12-09، دامنه فعال Skin Consultation V1 را **P1–P5 و P7 (شش محصول)** تعیین می‌کند و P6 Clinique را از active gallery/catalog/consultation بازنشسته می‌داند. این تصمیم از یادداشت قدیمی‌تر که P6 را صرفاً dossier تاریخی با صفر assertion توصیف می‌کرد، دقیق‌تر است:

- P6 به‌عنوان هویت/دossier تاریخی برای audit قابل نگهداری است؛ اما active product scope نیست.
- PR #594 OPEN/DRAFT/UNMERGED، manifest پیشنهادی 25 assertion برای P1–P5/P7 و صفر assertion برای P6 دارد. در متن PR هنوز dossier تاریخی را canonical نگه می‌دارد؛ این با retired بودن از active scope تعارض ندارد.
- PR #594 HEAD فعلی `6b5840a1a2f2ef9153f7634a47a921e790a926ac`، 21 ahead / 86 behind و diverged است؛ HBI CI و Auto Tasks روی همین HEAD FAILURE و Pilot Browser Proof SUCCESS است. نتایج قدیمی‌تر سبز، این HEAD را تأیید نمی‌کنند.
- یادداشت محلی 2026-12-10 همان PR، فایل محلی را 24 assertion و سه assertion P6 نشان می‌دهد؛ اجرای query دیتابیس شکست خورده و هیچ read-back موفقی وجود ندارد. این فایل محلی، manifest canonical یا DB عملیاتی محسوب نمی‌شود.
- PR #504 همچنان tracker پذیرش هفت‌محصولی است؛ باید با تصمیم جدیدتر شش محصول فعال در #406 reconciliation شود. تا آن زمان، هیچ‌یک از trackerهای هفت‌محصولی را معادل پذیرش فعال شش‌محصولی نگیرید.
- PR #650 یک baseline تاریخی هفت Product ID است، نه مجوز فعال نگه‌داشتن P6 در Gallery یا مشاوره.

### 9.7 Skin Problem Bank UI: داخلی و read-only؛ اما Product link نیست

- PR #493 MERGED و کد فعلی `SkinProblemBank.tsx` از Map و Working Records داخل repository استفاده می‌کند؛ parser همهٔ رکوردهای P01–P61 را می‌خواند، جست‌وجو/فیلتر و نمایش read-only دارد و در runtime برای دریافت داده به GitHub/API درخواست نمی‌فرستد.
- فایل component، SHAهای blob منبع Map و Working Records را pin می‌کند؛ این SHAها با blobهای فعلی Master تطبیق دارند.
- متن قدیمی PR #493 که UI را فقط شش مورد پایلوت معرفی می‌کرد، با کد فعلی که `parsed.records` کامل را فیلتر و نمایش می‌دهد یکسان نیست؛ برای قابلیت جاری، کد Master ملاک است. با این حال parser/fixture test جایگزین Browser/Admin Runtime Acceptance نیست.
- `SkinProductEncyclopedia.tsx` پرونده‌های Product/ProductKnowledge/Evidence/Completeness را نمایش می‌دهد؛ مسیر UI فعلی، صفحهٔ مستقل بانک مشکلات است. PR #489 نیز صریحاً گفته UI زندهٔ ProductProblemLink در آن PR نیست.

**نتیجه:** دو مقصد در Homepage وجود دارند، اما وجود هر دو صفحه، اتصال عملیاتی Product ↔ P-code یا مسیر Recommendation را اثبات نمی‌کند.

### 9.8 منابع و وضعیت‌هایی که باید به مرجع Canonical اضافه/اصلاح شوند

| منبع | نتیجه دور سوم |
|---|---|
| #340 | شش لاین تجاری؛ mapping Product Line/Category و COGS unresolved |
| #352 / #395 | Homepage pointer موجود؛ SSOT branch-only، PR diverged |
| #386 / #387 | طبقه‌بندی ambiguity اصلاح‌شده؛ conflict همچنان blocking و G8 NOT VERIFIED |
| #398 / #429 / #431 | backend GTIN موجود؛ UI lookup در PR باز و بسیار stale |
| #452 / #493 / #489 | templates و Problem Bank UI در Master؛ ProductProblemLink UI وجودش اثبات نشده |
| #599 / #322 | PO approval → ACTIVE؛ Stock-In و sellable stock گیت‌های جدا |
| #406 / #594 / #504 / #650 | شش محصول فعال P1–P5/P7؛ P6 تاریخی/بازنشسته؛ manifest/tracker هفت‌محصولی نیازمند reconciliation |

**Disposition دور سوم:** مستندات ممیزی تکمیل شد؛ هیچ کد، schema، API، DB، Product، Evidence، ProductKnowledge، QA، lifecycle، Inventory، Recommendation یا داده عملیاتی تغییر نکرده است. PRها merge نشده‌اند و هیچ وضعیت عملیاتی جدیدی تأیید نشده است.


### 10.10 PR #489 — adjacent Homepage destinations do not implement Product↔Problem links

PR #489 is MERGED and fixes navigation to Encyclopedia → Skin Knowledge → Product Features / Skin Problems. It explicitly states:
- product-feature research and the P01–P61 Problem Bank remain separate sources;
- ProductProblemLink is the sole relationship source; known_use_cases and skin_goals are not substitutes;
- live ProductProblemLink relationship rendering is outside that PR's scope.

Therefore the Homepage having separate Product Features and Skin Problems destinations is navigation only. It does not prove a live product↔problem relationship view/editor. PR #471 product characteristics detail, #493/#509 read-only Problem Bank and #489 navigation are separate surfaces, not one completed link-management workflow.


### 9.9 Living Smart Product Intake workspace — #677 and no-guess branch #685

A further GitHub inventory check found a newer, explicit Product Owner workspace that was not in the earlier source list:

- **PR #677 — «ورود هوشمند محصولات — مرجع مرکزی استانداردسازی»** is OPEN/DRAFT/UNMERGED by explicit PO instruction. Its only PR diff is two documentation files: the new 94 KB living guide at `docs/homepage/product-management/SMART_PRODUCT_INTAKE/README.md` and one link in the existing Product Management README. It is the central working document for SKIN and HAIR COLOR intake, with other lines only at skeleton stage. It explicitly requires all future Intake-specific findings to be appended to this same guide/PR; do not create another Intake workspace or duplicate its field matrices. Current HEAD `f56bea6e5e8c72361c14c31bafeb2f8f0cccf07c` is 25 ahead / 1 behind Master; its HBI CI and Browser Proof passed, but the PO explicitly says keep Draft and do not merge.
- PR #677 section 40.2 confirms a real current-Master identity defect: generic new drafts default to `variant=clear`, `size_value=50`, `size_unit=ml`; edit hydration also converts null/absent values to `clear / 50 ml`; create/update send the default values. These are not facts about an arbitrary product. Backend ProductCreate and frontend request contracts already permit nullable identity values, so this is not evidence that a new schema/API is required.
- The guide records a product-specific exception: the existing SKIN1004 preset has a sourced 50 ml value and must not be erased by removing generic defaults.
- **PR #685** is the no-guess patch proposal, OPEN/DRAFT/UNMERGED. Its current patch changes unknown size from 50 ml to numeric `0` and blank unit; save() still sends `size_value: draft.size_value` and substitutes `"ml"` for a blank unit. Thus zero/blank are still sent as a fabricated size/unit, not NULL/omission. It also removes the SKIN1004 50 ml preset, contrary to #677's explicit preservation rule. Its brand parser still falls back to the first capitalized Latin token when no explicit brand marker exists. These are semantic defects in the candidate patch even though exact-head CI and Browser workflows report success. Do not merge or transplant #685 as-is.
- #685 current HEAD `fbd2175284c3db647f4d71f1299af2cdf6aee984`, 9 ahead / 0 behind; exact-head CI and Browser succeeded. Green tests do not resolve the data-contract defects above.
- The current authorized workstream is #677; #685 is a bounded implementation candidate only. PR #684 remains a cross-domain registry and must only point to #677, not duplicate its intake specification or continue its implementation.

**Required next step for the Intake workstream:** continue in PR #677's existing guide. Reconcile the no-guess implementation proposal with nullable ProductCreate/ProductUpdate semantics, preserve the known SKIN1004 preset, prove duplicate-fingerprint behavior for NULL/blank values, and require explicit PO authorization before any runtime code change. This audit made no such code change.


### 9.10 Cross-domain workflow and Encyclopedia decision sources

- **#406 comment #6989651765 (2026-11-18)** is an explicit PO decision: the Encyclopedia is the primary editable, curated reference for approved product knowledge; its material must remain traceable to original package/manufacturer/scientific sources; Evidence is traceability/support for ProductKnowledge, not a fourth pillar or parallel bank; ProductKnowledge remains the single operational runtime product-knowledge store. The target information flow is `Approved Encyclopedia → Evidence / Source Traceability → ProductKnowledge → Consultation`. This is a binding decision even though the documentation alignment PR #608 is still OPEN/DRAFT/UNMERGED.
- **PR #608** updates the decision log, Knowledge Base index, Evidence index, and Encyclopedia documentation. Current HEAD `40706fd1c947f924a26645f26f767f9828e2a5e6`, 8 ahead / 85 behind and diverged; HBI CI SUCCESS but Pilot Browser Proof FAILURE. It is documentation-only; the PO decision is valid, but the branch's proposed documentation alignment is not yet in Master.
- **#175 — HOMEPAGE-E2E-001** remains OPEN. Its accepted runtime report tested an old Master SHA `7e4aeb171d665438a2f24a429b989fce8215c565` and an empty local SQLite runtime. D1/D2 fixes were merged later (#176/#177), so the old D1/D2 failures are historical; however, no fresh full current-Master 0→100 runtime journey is established by those two fixes. Current Home operational acceptance remains unproven.
- **#266 — G-O1 Unified Seller Workflow** has a later Reality Audit and contract draft in comment #5836416697; the old body is marked historical draft. The contract identifies missing seller role, unified seller/customer decision entity, persistent unified Case audit timeline and seller-facing decision surface. It explicitly does not authorize implementation. Keep it as cross-domain workflow provenance; do not treat it as a live implemented state machine.
- **#321 / PR #322**: sellable-stock candidate admission is implemented and merged. It is a commercial availability gate; it must not be confused with ProductProblemLink, evidence fit, suitability, or clinical acceptance.

**Disposition:** the Encyclopedia decision, cross-domain seller workflow contract and current-master E2E verification are separate governance/runtime layers. They belong in the source map but must not be combined into a new intake or relationship implementation.


### 9.10 PO decision reconciliation — P6 retirement, six active products, and COSRX size CONFLICT

- Issue #406 comment 7562945071 is the controlling PO decision: active Skin V1 scope is P1–P5 and P7 (six products). Clinique P6 is RETIRED from active gallery/catalog/consultation because it has been sold and will not return.
- P6 may retain minimum historical identity/audit trace only. It is not an active ProductKnowledge completion target; do not continue its historical dossier or transfer replacement-product claims/formula. PR #594's P6=0 assertion row is historical trace, not active scope.
- The branch `work/skin-v1-retired-catalog-20261209` was recorded as an unmerged code proposal without CI; no production lifecycle/archive transition was performed. Thus removal from active views is a target decision, not verified Master/runtime completion.
- PR #504 remains OPEN as a seven-product E2E acceptance tracker and must be reconciled to six active products. It must not be closed until a fresh read-only snapshot and isolated E2E acceptance are complete.
- **COSRX size — PO CORRECTION (2026-12-13):** Product Owner explicitly reconfirmed that COSRX The 6 Peptide Skin Booster Serum is **150 ml**. This current instruction supersedes the older #406 comments 7562945071 and 7563677367 that recorded 200 ml. Do not describe 150 ml as a live PO conflict. The actual physical package/GTIN/market match remains a separate identity-verification question; do not infer it from the web page.
- PR #594's historical exact-head result (`6b5840a1a2f2ef9153f7634a47a921e790a926ac`) recorded a stale assertion mismatch (manifest 150 ml vs test expectation 200 ml; 1 failed / 1080 passed). After the PO's 2026-12-13 correction, **150 ml is the controlling value** and the 200 ml test expectation is stale and requires correction in the existing PR #594 before its checks can be treated as current. PR #594 remains OPEN/DRAFT/UNMERGED; no live DB read-back is implied.


### 9.11 Seven-product acceptance and Encyclopedia alignment branches — exact current compare

- **PR #504** is OPEN/UNMERGED, 9 ahead / 205 behind, diverged. Its exact-head CI/Auto/Browser checks are green on an old branch, but its seven-product E2E scope is stale against the six-active-product decision in #406.
- **PR #523** read-only seven-product snapshot exporter is OPEN/UNMERGED, 13 ahead / 86 behind, diverged. HBI CI and Auto Tasks pass on its exact head; Pilot Browser Proof fails. The script is branch-only, not in current Master. Do not assume it is available locally or use its seven-product scope without reconciliation.
- **PR #411** seven-product research continuity ledger is OPEN/UNMERGED, 5 ahead / 196 behind, diverged; preserve as history only.
- **PR #608** documentation alignment for the Approved Encyclopedia decision is OPEN/DRAFT/UNMERGED, 8 ahead / 85 behind, diverged. HBI CI passes; Pilot Browser Proof fails. The PO decision #406 comment 6989651765 is binding regardless of this unmerged documentation branch.
- Do not merge/replay these branches wholesale. The six-product acceptance path and source-of-truth language must be reconciled under #406/#283 before local snapshot or runtime actions.


### 9.12 P7 Anua scope exception and ProductKnowledge claim-reference mapping

- Issue #406 execution update 2026-12-09 explicitly keeps P7 Anua in active consultation scope under current conditions. Preserve existing Evidence rows and QA/conflict states; do not reopen the earlier representation discussion or perform cleanup. This is a PO scope decision, not a bypass of runtime ACTIVE/identity/QA/stock gates and not authorization to mutate Evidence.
- The same #406 update states ProductKnowledge.evidence_refs stores claim_id values. Correct read-back path is Evidence ID → claim_id → ProductKnowledge reference; do not compare Evidence IDs alone.
- Current completeness reporter evaluates only five fields: ingredients, known_use_cases, usage_instructions, contraindications and evidence_refs. It does not certify every ProductKnowledge field, all Evidence rows or consultation readiness.
- PR #594 P5 ISDIN now uses the current Mexico manufacturer page: 22% visible spot-intensity reduction and a 30-subject evaluation (ages 35–65, 84 days). Previous 31-subject / 15%-area wording is not present on the current page and is superseded. These are still MANUFACTURER_CLAIM / UNVERIFIED, not independent evidence.
- PR #594 P1 COSRX PO reference is 200 ml; its manifest still says 150 ml while its contract test expects 200 ml. Physical package/GTIN/formula match remains UNKNOWN until the actual unit is checked.
