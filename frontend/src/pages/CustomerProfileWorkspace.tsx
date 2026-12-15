import { useEffect, useMemo, useRef, useState, type ReactNode } from "react";
import {
  createOperatorCustomer,
  createOperatorCustomerFollowUp,
  getOperatorCustomerProfile,
  saveOperatorCustomerProfile,
  searchOperatorCustomer,
  getProductKnowledge,
  listManageableProducts,
  type OperatorCustomerCaseDTO,
} from "../api/client";
import type { CustomerSearchResult, ProductDTO, ProductKnowledgeDTO } from "../types/api";

type JsonRecord = Record<string, any>;

const PROBLEM_GROUPS = [
  { label: "مشکلات و دغدغه‌های پوستی", options: [
    ["P01", "خشکی پوست"], ["P03", "پوست چرب / سبوره"], ["P05", "پوست حساس"],
    ["P08", "آکنه"], ["P15", "جوش‌های پس از اصلاح"], ["P17", "لک و تیرگی"],
    ["P20", "کاهش رنگدانه پوست"], ["P24", "قرمزی ماندگار"],
    ["P33", "راش یا ضایعه پوستی نامشخص"], ["P43", "ناهمواری بافت پوست"],
  ] },
  { label: "نشانه‌ها و حالت‌های مرتبط", options: [
    ["P02", "کم‌آبی پوست (نشانه مرتبط با خشکی)"], ["P07", "ترک یا شکاف پوستی"],
    ["P09", "زیرنوع آکنه: جوش سرسیاه"], ["P10", "زیرنوع آکنه: جوش سرسفید"],
    ["P11", "زیرنوع آکنه: ضایعات التهابی"], ["P12", "زیرنوع آکنه: ضایعات عمقی / کیستی"],
    ["P13", "تیرگی یا آثار باقی‌مانده از آکنه"], ["P19", "تیرگی پس از التهاب"],
    ["P22", "رنگدانه مرتبط با آفتاب (زمینه مرتبط با لک)"], ["P25", "گرگرفتگی / برافروختگی"],
  ] },
  { label: "عناوین بالینی و موارد نیازمند ارزیابی", options: [
    ["P06", "درماتیت تحریکی"], ["P14", "فولیکولیت"], ["P16", "هیپرپلازی سباسه"],
    ["P18", "ملاسما (عنوان بالینی)"], ["P21", "ویتیلیگو"], ["P23", "پویکیلودرما"],
    ["P26", "روزاسه"], ["P27", "اگزما / درماتیت"], ["P28", "درماتیت آتوپیک"],
    ["P29", "درماتیت تماسی آلرژیک"], ["P30", "درماتیت سبورئیک"],
    ["P31", "پسوریازیس"], ["P32", "کهیر"], ["P34", "عفونت قارچی پوست"],
    ["P35", "تینه‌آ / عفونت قارچی حلقوی"], ["P36", "عفونت باکتریایی پوست"],
    ["P37", "عفونت ویروسی پوست"], ["P38", "تبخال پوستی"],
    ["P39", "زگیل"], ["P40", "زردزخم"], ["P41", "گال"],
    ["P42", "زونا"], ["P44", "هیپرکراتوز"], ["P45", "کراتوز پیلاریس"],
    ["P46", "کراتوز سبورئیک"], ["P47", "اسکین‌تگ / زائده پوستی"],
    ["P48", "خال / نووس"], ["P52", "کراتوز اکتینیک"],
    ["P57", "بیماری خودایمنی یا خودالتهابی پوستی"],
    ["P58", "لوپوس پوستی"], ["P59", "درماتومیوزیت با تظاهرات پوستی"],
    ["P60", "تغییرات پوستی مرتبط با وضعیت سیستمیک"], ["P61", "حساسیت به نور"],
  ] },
  { label: "علائم هشدار و ارجاع", options: [
    ["P49", "تغییر خال"], ["P50", "ضایعه پوستی جدید یا در حال رشد"],
    ["P53", "ضایعه مشکوک به سرطان پوست"], ["P54", "ضایعه مشکوک به ملانوما"],
    ["P55", "ضایعه خونریزی‌دهنده یا ترمیم‌نشونده"],
    ["P56", "تغییر سریع اندازه، شکل یا رنگ ضایعه"],
  ] },
  { label: "زمینه و سابقه مواجهه", options: [
    ["P51", "آسیب مزمن ناشی از UV (زمینه، نه تشخیص یا نیاز مستقل)"],
  ] },
] as const;
const PROBLEM_OPTIONS = PROBLEM_GROUPS.flatMap((group) => group.options);
const SAFETY_PROBLEM_IDS = ["P49", "P50", "P52", "P53", "P54", "P55", "P56"];
const CLINICAL_PROBLEM_IDS = ["P06", "P12", "P14", "P16", "P18", "P21", "P23", "P26", "P27", "P28", "P29", "P30", "P31", "P32", "P33", "P34", "P35", "P36", "P37", "P38", "P39", "P40", "P41", "P42", "P44", "P45", "P46", "P47", "P48", "P57", "P58", "P59", "P60", "P61"];
const AREA_OPTIONS = ["پیشانی", "گونه راست", "گونه چپ", "بینی", "اطراف بینی", "چانه", "خط فک", "دور چشم", "لب", "گردن", "دست‌ها", "بدن", "سایر"];
const SYMPTOM_OPTIONS = ["خارش", "سوزش", "قرمزی", "کشیدگی", "پوسته‌ریزی", "درد یا حساسیت به لمس", "براقیت", "جوش", "زبرشدن", "بدون علامت آزاردهنده"];
const TRIGGER_OPTIONS = ["آفتاب", "گرما", "سرما", "تعریق یا ورزش", "استرس", "اصطکاک یا ماسک", "اصلاح یا اپیلاسیون", "پس از شست‌وشو", "آرایش یا پاک‌کردن آرایش", "شوینده", "عطر و اسانس", "محصول جدید", "غذای خاص", "قبل یا بعد از قاعدگی", "پایان روز", "نامشخص"];
const PRODUCT_CATEGORIES = [
  ["CLEANSING_GEL", "ژل شست‌وشو"], ["MICELLAR", "میسلار"], ["TONER", "تونر"],
  ["HYDRATING_MOISTURIZER", "مرطوب‌کننده / آبرسان"], ["SUNSCREEN", "ضدآفتاب"],
  ["BRIGHTENING_SPOT", "ضدلک / روشن‌کننده"], ["ANTI_ACNE", "ضدجوش"],
  ["EXFOLIANT", "لایه‌بردار"], ["SERUM_TREATMENT", "سرم / درمان هدفمند"],
  ["OTHER_SKIN", "سایر محصولات پوستی"],
] as const;
const FREQUENCY_OPTIONS = ["هر روز صبح", "هر روز شب", "صبح و شب", "چند بار در هفته", "گاه‌به‌گاه", "فقط هنگام نیاز", "مصرف نمی‌کند", "نامشخص"];
const DURATION_OPTIONS = ["کمتر از دو هفته", "۲ تا ۶ هفته", "۱ تا ۳ ماه", "۳ تا ۶ ماه", "بیش از ۶ ماه", "نامشخص"];
const COURSE_OPTIONS = ["تازه شروع شده", "در حال بدترشدن", "بدون تغییر محسوس", "در حال بهترشدن", "عودکننده / دوره‌ای", "نامشخص"];
const TIME_PATTERN_OPTIONS = ["بلافاصله پس از شست‌وشو", "چند ساعت بعد از شست‌وشو", "در پایان روز", "پس از آرایش یا پاک‌کردن آرایش", "پس از مصرف محصول جدید", "پس از آفتاب یا گرما", "در هوای سرد یا خشک", "در روزهای خاص یا دوره‌ای", "زمان مشخصی ندارد", "هنوز پرسیده نشده"];
const IMPACT_OPTIONS = ["فقط از نظر ظاهر آزاردهنده است", "در آرایش یا پوشاندن مشکل اثر دارد", "در شست‌وشو یا اصلاح مشکل ایجاد می‌کند", "باعث خارش، سوزش یا ناراحتی می‌شود", "در کار یا فعالیت روزانه مزاحمت دارد", "فعلاً اثر محسوسی ندارد", "هنوز پرسیده نشده"];
const CONCERN_STATUS_OPTIONS = [
  ["ACTIVE", "فعال / نیازمند پیگیری"], ["IMPROVING", "در حال بهبود"],
  ["RESOLVED", "برطرف‌شده"], ["RECURRING", "عودکننده"], ["UNKNOWN", "نامشخص"],
] as const;
const PROBLEM_PRODUCT_MAP: Record<string, string[]> = {
  P01: ["HYDRATING_MOISTURIZER", "CLEANSING_GEL"],
  P02: ["HYDRATING_MOISTURIZER"],
  P03: ["CLEANSING_GEL", "HYDRATING_MOISTURIZER", "SUNSCREEN"],
  P05: ["CLEANSING_GEL", "HYDRATING_MOISTURIZER", "SUNSCREEN"],
  P07: ["HYDRATING_MOISTURIZER"],
  P08: ["CLEANSING_GEL", "ANTI_ACNE", "HYDRATING_MOISTURIZER", "SUNSCREEN"],
  P09: ["CLEANSING_GEL", "ANTI_ACNE", "EXFOLIANT"],
  P10: ["CLEANSING_GEL", "ANTI_ACNE"],
  P11: ["ANTI_ACNE", "HYDRATING_MOISTURIZER", "SUNSCREEN"],
  P13: ["SUNSCREEN", "BRIGHTENING_SPOT"],
  P15: ["CLEANSING_GEL", "HYDRATING_MOISTURIZER"],
  P17: ["SUNSCREEN", "BRIGHTENING_SPOT"],
  P19: ["SUNSCREEN", "BRIGHTENING_SPOT"],
  P22: ["SUNSCREEN", "BRIGHTENING_SPOT"],
  P24: ["CLEANSING_GEL", "HYDRATING_MOISTURIZER", "SUNSCREEN"],
  P25: ["CLEANSING_GEL", "HYDRATING_MOISTURIZER", "SUNSCREEN"],
  P43: ["CLEANSING_GEL", "EXFOLIANT", "SERUM_TREATMENT"],
  P51: ["SUNSCREEN"],
};
const PRODUCT_FEATURE_OPTIONS = [
  "ترکیبات کلیدی و مواد مؤثره ثبت‌شده",
  "کارکرد اصلی اعلام‌شده برای محصول",
  "ادعاهای سازنده و سطح شواهد آن‌ها",
  "دستور و دفعات مصرف",
  "هشدارها و محدودیت‌های مصرف",
  "بافت و فرم محصول",
  "عطر و مواد حساسیت‌زای احتمالی در فهرست ترکیبات",
  "SPF و محافظت اعلام‌شده در ضدآفتاب",
];
const PROBLEM_FEATURE_MAP: Record<string, string[]> = {
  P01: ["ترکیبات کلیدی و مواد مؤثره ثبت‌شده", "کارکرد اصلی اعلام‌شده برای محصول", "بافت و فرم محصول", "دستور و دفعات مصرف", "هشدارها و محدودیت‌های مصرف"],
  P02: ["ترکیبات کلیدی و مواد مؤثره ثبت‌شده", "کارکرد اصلی اعلام‌شده برای محصول", "بافت و فرم محصول", "دستور و دفعات مصرف"],
  P03: ["کارکرد اصلی اعلام‌شده برای محصول", "بافت و فرم محصول", "دستور و دفعات مصرف", "هشدارها و محدودیت‌های مصرف"],
  P05: ["عطر و مواد حساسیت‌زای احتمالی در فهرست ترکیبات", "هشدارها و محدودیت‌های مصرف", "بافت و فرم محصول", "ترکیبات کلیدی و مواد مؤثره ثبت‌شده"],
  P08: ["ترکیبات کلیدی و مواد مؤثره ثبت‌شده", "دستور و دفعات مصرف", "هشدارها و محدودیت‌های مصرف", "بافت و فرم محصول"],
  P17: ["ترکیبات کلیدی و مواد مؤثره ثبت‌شده", "ادعاهای سازنده و سطح شواهد آن‌ها", "SPF و محافظت اعلام‌شده در ضدآفتاب", "هشدارها و محدودیت‌های مصرف"],
  P19: ["ترکیبات کلیدی و مواد مؤثره ثبت‌شده", "ادعاهای سازنده و سطح شواهد آن‌ها", "SPF و محافظت اعلام‌شده در ضدآفتاب", "هشدارها و محدودیت‌های مصرف"],
  P22: ["ترکیبات کلیدی و مواد مؤثره ثبت‌شده", "ادعاهای سازنده و سطح شواهد آن‌ها", "SPF و محافظت اعلام‌شده در ضدآفتاب", "هشدارها و محدودیت‌های مصرف"],
  P24: ["عطر و مواد حساسیت‌زای احتمالی در فهرست ترکیبات", "هشدارها و محدودیت‌های مصرف", "بافت و فرم محصول", "دستور و دفعات مصرف"],
};
const CUSTOMER_QUESTIONNAIRE = [
  "پرسشنامه مراقبت پوست گالری",
  "نام و نام خانوادگی: ........................................",
  "شماره موبایل: دقیقاً ۱۱ رقم و با ۰۹ شروع شود: ........................................",
  "تاریخ تکمیل: ........................................",
  "راهنما: تکمیل همه سؤال‌ها اجباری نیست. اگر پاسخ را نمی‌دانید خالی بگذارید. برای هر مشکل پوستی، بلوک «شرح جداگانه مشکل» را یک‌بار دیگر کپی و تکمیل کنید.",
  "",
  "بخش اول: شناخت کلی پوست",
  "نوع پوست از نگاه خودتان: □ خشک  □ چرب  □ مختلط  □ معمولی  □ حساس  □ نمی‌دانم",
  "در طول روز کدام حالت را بیشتر تجربه می‌کنید؟ □ کشیدگی  □ چربی و براقیت  □ هر دو در نواحی مختلف  □ قرمزی یا سوزش  □ پوسته‌ریزی  □ حالت خاصی ندارد",
  "دغدغه‌های شما (چند گزینه مجاز): □ خشکی یا کم‌آبی  □ چربی  □ جوش  □ لک و تیرگی  □ قرمزی  □ حساسیت  □ منافذ و ناهمواری  □ خطوط و تغییرات ظاهری  □ مراقبت روزانه  □ مورد دیگر: ........",
  "",
  "بخش دوم: شرح جداگانه هر مشکل پوستی",
  "عنوان مشکل با زبان خودتان: ........................................",
  "محل: □ پیشانی  □ گونه راست  □ گونه چپ  □ بینی  □ اطراف بینی  □ چانه  □ خط فک  □ دور چشم  □ لب  □ گردن  □ دست‌ها  □ سایر: ........",
  "زمان شروع: □ کمتر از ۲ هفته  □ ۲ تا ۶ هفته  □ ۱ تا ۳ ماه  □ ۳ تا ۶ ماه  □ ۶ تا ۱۲ ماه  □ بیش از یک سال  □ از قبل بوده  □ به خاطر ندارم",
  "روند: □ تازه شروع شده  □ بدتر شده  □ بهتر شده  □ بدون تغییر  □ دوره‌ای و عودکننده  □ نامشخص",
  "شدت ناراحتی از ۰ تا ۱۰: .........    اولویت: □ مهم‌ترین دغدغه  □ بالا  □ متوسط  □ پایین",
  "علائم همراه (چند گزینه): □ خارش  □ سوزش  □ قرمزی  □ کشیدگی  □ پوسته‌ریزی  □ درد یا حساسیت به لمس  □ براقیت  □ جوش  □ زبری  □ بدون علامت آزاردهنده",
  "چه چیزهایی آن را بدتر می‌کند؟ □ آفتاب  □ گرما  □ سرما  □ تعریق  □ استرس  □ ماسک یا اصطکاک  □ اصلاح  □ شست‌وشو  □ آرایش یا پاک‌کردن آرایش  □ شوینده  □ عطر  □ محصول جدید  □ مورد دیگر: ........  □ نمی‌دانم",
  "چه چیزی آن را بهتر می‌کند؟ ........................................",
  "چه زمانی بیشتر متوجه آن می‌شوید؟ □ صبح  □ پس از شست‌وشو  □ بعد از مصرف محصول  □ پایان روز  □ پس از آفتاب یا گرما  □ زمان مشخصی ندارد",
  "این مشکل چه اثری در زندگی روزمره دارد؟ □ فقط از نظر ظاهر  □ آرایش یا پوشاندن  □ شست‌وشو یا اصلاح  □ ناراحتی جسمی  □ فعالیت روزانه  □ اثر خاصی ندارد",
  "شرح کوتاه با زبان خودتان: ........................................",
  "برای هر مشکل دیگر، همین بلوک را جداگانه تکرار کنید.",
  "",
  "بخش سوم: محصولات مصرفی فعلی (برای هر محصول یک ردیف جداگانه)",
  "دسته: □ شوینده ژلی  □ میسلار  □ تونر  □ مرطوب‌کننده / آبرسان  □ ضدآفتاب  □ ضدلک  □ ضدجوش  □ لایه‌بردار  □ سرم / درمان هدفمند  □ سایر",
  "نام دقیق روی بسته و برند: ........................................",
  "حجم یا وزن و نوع بافت، اگر می‌دانید: ........................................",
  "دفعات مصرف: □ هر روز صبح  □ هر روز شب  □ صبح و شب  □ چند بار در هفته  □ گاه‌به‌گاه  □ مصرف نمی‌کنم",
  "مدت استفاده: □ کمتر از ۲ هفته  □ ۲ تا ۶ هفته  □ ۱ تا ۳ ماه  □ ۳ تا ۶ ماه  □ بیش از ۶ ماه",
  "هدف مصرف و نتیجه: □ اثر مثبت یا بهبود  □ بدون تغییر  □ اثر نامطلوب  □ هنوز زود است  □ نمی‌دانم",
  "واکنش احتمالی: □ بدون واکنش  □ سوزش  □ قرمزی  □ خشکی  □ جوش  □ چربی یا سنگینی  □ خارش  □ مورد دیگر: ........",
  "",
  "پرسش‌های اختصاصی ضدآفتاب:",
  "SPF درج‌شده: □ کمتر از ۳۰  □ ۳۰ تا ۴۹  □ ۵۰  □ بیشتر از ۵۰  □ نمی‌دانم",
  "دفعات استفاده: □ هر روز  □ بیشتر روزها  □ فقط بیرون از خانه  □ گاهی  □ به‌ندرت",
  "تمدید: □ هنگام مواجهه هر ۲ تا ۳ ساعت  □ پس از شست‌وشو یا تعریق  □ فقط یک‌بار  □ تمدید نمی‌کنم",
  "حس و نمای محصول: □ سبک  □ چرب یا سنگین  □ سفیدک  □ براق  □ مات  □ سوزش چشم",
  "",
  "پرسش‌های اختصاصی شوینده و میسلار:",
  "پس از پاک‌سازی: □ احساس راحتی  □ کشیدگی  □ خشکی یا پوسته‌ریزی  □ سوزش یا قرمزی  □ باقی‌ماندن چربی یا آرایش",
  "",
  "پرسش‌های اختصاصی مرطوب‌کننده و آبرسان:",
  "حس روی پوست: □ سبک و زودجذب  □ چسبناک  □ سنگین یا چرب  □ براق  □ گلوله‌شدن روی پوست  □ احساس راحتی",
  "",
  "پرسش‌های اختصاصی ضدلک، ضدجوش، لایه‌بردار و سرم:",
  "نام ماده مؤثره فقط اگر روی بسته درج شده است: ........................................",
  "آیا هم‌زمان چند محصول درمانی استفاده می‌کنید؟ □ بله  □ خیر  □ مطمئن نیستم",
  "آیا طبق دستور روی بسته مصرف می‌کنید؟ □ بله  □ خیر  □ تا حدی  □ دستور را نمی‌دانم",
  "",
  "بخش چهارم: عادت‌های روزمره و ترجیحات",
  "آرایش: □ هر روز  □ بیشتر روزها  □ گاهی  □ به‌ندرت  □ استفاده نمی‌کنم",
  "پاک‌کردن آرایش: □ پاک‌کننده و سپس شوینده  □ فقط شوینده  □ دستمال مرطوب  □ نامنظم  □ آرایش ندارم",
  "مواجهه با آفتاب: □ کم  □ متوسط  □ زیاد  □ بیشتر در فضای بسته",
  "تعریق و فعالیت بدنی: □ کم  □ متوسط  □ زیاد",
  "اصلاح صورت: □ تیغ  □ بند یا وکس  □ کرم موبر  □ لیزر  □ انجام نمی‌دهم",
  "هدف اصلی: □ کاهش لک  □ کنترل جوش  □ کاهش خشکی  □ کاهش قرمزی و حساسیت  □ بهبود بافت  □ روتین ساده  □ مراقبت روزانه",
  "بافت دلخواه: □ ژلی و سبک  □ کرم  □ فلوئیدی  □ بدون چربی محسوس  □ فرقی ندارد",
  "ترجیح عطر: □ بدون عطر  □ عطر ملایم قابل قبول  □ محدودیتی ندارم  □ به عطر واکنش دارم",
  "بودجه: □ اقتصادی  □ متوسط  □ بالا  □ بسته به کیفیت و شواهد محصول",
  "",
  "بخش پنجم: محصولات و اقدامات قبلی",
  "نام محصول یا اقدام، مدت استفاده، نتیجه و علت قطع مصرف: ........................................",
  "",
  "نکته مهم: اگر ضایعه جدید یا در حال رشد، تغییر خال، خونریزی، زخم ترمیم‌نشونده، درد شدید یا نشانه نگران‌کننده دارید، آن را فقط به‌عنوان دغدغه زیبایی ثبت نکنید و برای ارزیابی پزشکی مناسب اقدام کنید.",
  "اطلاعات دارویی یا پزشکی خصوصی و تصاویر حساس را در گروه یا پیام عمومی ارسال نکنید؛ در صورت ارتباط، آن‌ها را در گفت‌وگوی خصوصی و امن با اپراتور مطرح کنید."
].join("\n");
const SOURCE_OPTIONS = [
  ["CUSTOMER", "اظهار مشتری"], ["OPERATOR_OBSERVATION", "مشاهده اپراتور"],
  ["DOCUMENT", "مدرک یا گزارش ارائه‌شده"], ["PHYSICIAN_DIAGNOSIS", "تشخیص ثبت‌شده پزشک"],
] as const;
const VALUE_LABELS: Record<string, string> = {
  CUSTOMER: "اظهار مشتری",
  OPERATOR_OBSERVATION: "مشاهده اپراتور",
  DOCUMENT: "مدرک ارائه‌شده",
  PHYSICIAN_DIAGNOSIS: "تشخیص ثبت‌شده پزشک",
  CLEANSING_GEL: "ژل شست‌وشو",
  MICELLAR: "میسلار",
  TONER: "تونر",
  HYDRATING_MOISTURIZER: "مرطوب‌کننده / آبرسان",
  SUNSCREEN: "ضدآفتاب",
  BRIGHTENING_SPOT: "ضدلک / روشن‌کننده",
  ANTI_ACNE: "ضدجوش",
  EXFOLIANT: "لایه‌بردار",
  SERUM_TREATMENT: "سرم / درمان هدفمند",
  OTHER_SKIN: "سایر محصولات پوستی",
  TREATMENT: "درمان / اقدام کلینیکی",
  SCHEDULED: "برنامه‌ریزی‌شده",
  COMPLETED: "انجام‌شده",
  CANCELLED: "لغوشده",
  VERIFIED: "بررسی و تأیید شده", PARTIAL: "اطلاعات ناقص", UNKNOWN: "نامشخص",
  PENDING: "در انتظار بررسی", CONFLICT: "دارای تعارض", NOT_AVAILABLE: "دانش محصول در دسترس نیست",
  SKIN: "مشاوره پوست", OPEN: "مراجعه عمومی", KNOWN: "ثبت‌شده",
  ACTIVE: "فعال / نیازمند پیگیری", IMPROVING: "در حال بهبود",
  RESOLVED: "برطرف‌شده", RECURRING: "عودکننده",
};
const FIELD_LABELS: Record<string, string> = {
  basic_identity: "اطلاعات هویتی", name: "نام", family_name: "نام خانوادگی", mobile: "شماره موبایل",
  age_range: "گروه سنی", skin_profile: "مشخصات پوست", created_at: "تاریخ ایجاد پرونده", updated_at: "آخرین به‌روزرسانی",
  skin_baseline: "مشخصات پایه پوست",
  hair_baseline: "مشخصات پایه مو", scalp_baseline: "مشخصات پوست سر",
  hair_texture: "حالت مو", hair_density: "تراکم مو", hair_porosity: "تخلخل مو", hair_condition: "وضعیت ساقه مو",
  hair_color_history: "وضعیت رنگ و دکلره", chemical_treatments: "سابقه اقدامات شیمیایی", heat_styling: "استفاده از حرارت",
  hair_notes: "یادداشت تکمیلی مو", scalp_type: "نوع پوست سر", scalp_flaking: "پوسته‌ریزی", scalp_itching: "خارش",
  scalp_redness: "قرمزی پوست سر", scalp_wash_frequency: "دفعات شست‌وشو", scalp_sensitivity: "حساسیت پوست سر", scalp_notes: "یادداشت تکمیلی پوست سر",
  skin_concerns: "مشکلات و نشانه‌های پوستی", medical_history: "سوابق و محدودیت‌های مرتبط",
  current_routine: "روتین فعلی", previous_products_treatments: "محصولات و درمان‌های قبلی",
  lifestyle_environment: "سبک زندگی و محیط", goals_preferences: "اهداف و ترجیحات",
  photos_documents: "یادداشت تصاویر و مدارک", consultations_followups: "یادداشت مشاوره و پیگیری",
  data_governance: "وضعیت تکمیل اطلاعات", skin_type: "نوع پوست", dehydration: "کم‌آبی",
  oiliness: "میزان چربی", sensitivity: "حساسیت", barrier: "وضعیت سد دفاعی",
  notes: "توضیحات تکمیلی", problem_id: "شناسه موضوع در بانک", title: "موضوع",
  areas: "محل", onset: "زمان شروع", duration: "مدت", course: "روند",
  severity: "شدت از نگاه مشتری", priority: "اولویت از نگاه مشتری", symptoms: "علائم همراه",
  triggers: "عوامل تشدیدکننده احتمالی", reliefs: "عوامل تسکین‌دهنده از نگاه مشتری",
  customer_description: "شرح مشتری", operator_observation: "مشاهده اپراتور",
  information_source: "منشأ اطلاعات", category: "دسته محصول", product_name: "نام محصول",
  brand: "برند", frequency: "دفعات مصرف", usage_duration: "مدت مصرف",
  response: "نتیجه از نگاه مشتری", reaction: "واکنش پوست", amount: "مقدار مصرف", medications: "داروهای مرتبط",
  ingredient: "ترکیب", ingredient_role: "نقش ترکیب", texture: "بافت / بافت ترجیحی", ph: "پی‌اچ",
  fragrance: "عطر / ترجیح درباره عطر", packaging: "بسته‌بندی", product_category: "دسته محصول",
  affected_areas: "مناطق درگیر", aggravating_factors: "عوامل تشدیدکننده", current_products: "محصولات فعلی",
  intake_channel: "روش دریافت اطلاعات", completion_status: "وضعیت تکمیل پرسشنامه",
  completion_state: "وضعیت تکمیل این مورد", appearance: "ظاهر لک", sun_relation: "ارتباط با آفتاب",
  acne_type: "نوع ضایعه آکنه", dryness_pattern: "الگوی خشکی یا حساسیت",
  purpose: "هدف مصرف محصول", active_ingredients: "ترکیبات یا مواد مؤثره ذکرشده",
  used_as_directed: "نحوه مصرف نسبت به دستور محصول", spf_label: "عدد SPF روی بسته",
  reapplication: "تمدید ضدآفتاب", stopped_reason: "علت قطع مصرف",
  diagnosed_conditions: "سوابق تشخیص‌داده‌شده", allergies: "حساسیت‌ها و واکنش‌ها",
  procedures: "اقدامات پوستی اخیر", sun_exposure: "مواجهه با آفتاب",
  sunscreen_use: "دفعات استفاده از ضدآفتاب", sunscreen_reapply: "تمدید ضدآفتاب",
  cleansing_habit: "عادت پاک‌سازی", work_exposure: "شرایط محیط کار",
  makeup_use: "میزان استفاده از آرایش", makeup_removal: "روش پاک‌کردن آرایش",
  sweat_exercise: "تعریق و فعالیت بدنی", climate: "شرایط آب‌وهوایی",
  sleep_stress: "خواب و استرس", shaving_hair_removal: "اصلاح و اپیلاسیون",
  main_goal: "هدف اصلی", budget: "محدوده بودجه",
  routine_complexity: "میزان سادگی روتین",
  time_pattern: "زمان یا موقعیت بروز", impact: "اثر بر زندگی روزمره",
  status: "وضعیت فعلی مشکل", recorded_at: "تاریخ ثبت در پرونده", last_updated_at: "آخرین به‌روزرسانی مشکل", last_confirmed_at: "آخرین تأیید",
  product_categories_to_review: "دسته‌های محصول برای بررسی", product_features_to_check: "ویژگی‌های محصول برای بررسی",
  after_cleanse: "حس پوست پس از پاک‌سازی",
  finish: "بافت و نمای نهایی محصول", white_cast: "سفیدک روی پوست", eye_sting: "سوزش اطراف چشم",
  package_size: "حجم یا وزن محصول",
};

function emptyProfile(): JsonRecord {
  return {
    basic_identity: {}, skin_baseline: {}, hair_baseline: {}, scalp_baseline: {}, skin_concerns: [], medical_history: {},
    current_routine: { morning: [], evening: [] }, previous_products_treatments: [],
    lifestyle_environment: {}, goals_preferences: {}, photos_documents: {},
    consultations_followups: {}, data_governance: { legacy_sections: [] },
  };
}
function digitsOnly(value: string): string {
  const fa = "۰۱۲۳۴۵۶۷۸۹", ar = "٠١٢٣٤٥٦٧٨٩";
  return value.replace(/[۰-۹٠-٩]/g, (digit) => {
    const f = fa.indexOf(digit);
    return String(f >= 0 ? f : ar.indexOf(digit));
  }).replace(/\D/g, "");
}
function faDigits(value: string): string { return value.replace(/[0-9]/g, (digit) => "۰۱۲۳۴۵۶۷۸۹"[Number(digit)]); }
function formatDate(value?: string | null): string {
  if (!value) return "ثبت نشده";
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? "تاریخ نامشخص" : new Intl.DateTimeFormat("fa-IR", { dateStyle: "medium", timeStyle: "short" }).format(date);
}
function readable(value: unknown, depth = 0): string[] {
  if (value === null || value === undefined || value === "") return [];
  if (typeof value === "boolean") return [value ? "بله" : "خیر"];
  if (typeof value === "string" || typeof value === "number") {
    const text = String(value);
    if (VALUE_LABELS[text]) return [VALUE_LABELS[text]];
    if (/^[A-Z][A-Z0-9_]*$/.test(text)) return ["ثبت‌شده"];
    return [text.replace(/[0-9]/g, (digit) => "۰۱۲۳۴۵۶۷۸۹"[Number(digit)])];
  }
  if (Array.isArray(value)) return value.flatMap((item) => readable(item, depth + 1).map((line) => "• " + line));
  if (typeof value === "object" && depth < 5) {
    return Object.entries(value as JsonRecord).flatMap(([key, item]) => {
      if (key === "id" || key.endsWith("_id")) return [];
      const label = FIELD_LABELS[key] ?? "سایر اطلاعات";
      const dateValue = typeof item === "string" && /(?:_at|_date)$/.test(key) ? item : null;
      const lines = dateValue ? [formatDate(dateValue)] : readable(item, depth + 1);
      return lines.length ? [label + ": " + lines.join("؛ ")] : [];
    });
  }
  return [];
}
function readableLegacyText(value: string): string {
  try {
    const parsed = JSON.parse(value);
    if (parsed && typeof parsed === "object") return readable(parsed).join("\n");
  } catch {
    // Preserve legacy plain text, but never expose an unparsed JSON blob.
    if (/^\s*[\[{]/.test(value)) return "یادداشت ساختاریافته قدیمی با قالب ناسازگار، برای حفظ سابقه نگهداری شده است.";
  }
  return value;
}
function ChoiceGrid({ options, value, onChange }: { options: readonly string[]; value: string[]; onChange: (next: string[]) => void }) {
  return <div className="pro-checks">{options.map((option) => (
    <label key={option} className="pro-check-card">
      <input type="checkbox" checked={value.includes(option)} onChange={() => onChange(value.includes(option) ? value.filter((item) => item !== option) : [...value, option])} />
      <span>{option}</span>
    </label>
  ))}</div>;
}
function Field({ label, children }: { label: string; children: ReactNode }) {
  return <div><label className="pro-label">{label}</label>{children}</div>;
}

export default function CustomerProfileWorkspace({ getOperatorToken }: { getOperatorToken: () => Promise<string | null> }) {
  const [searchMobile, setSearchMobile] = useState("");
  const [searchFamily, setSearchFamily] = useState("");
  const [searchCustomerId, setSearchCustomerId] = useState("");
  const [questionnaireCopied, setQuestionnaireCopied] = useState(false);
  const [entryMode, setEntryMode] = useState<"quick" | "full">("quick");
  const [newGuest, setNewGuest] = useState(false);
  const [matches, setMatches] = useState<CustomerSearchResult[]>([]);
  const [duplicateMobileConflict, setDuplicateMobileConflict] = useState(false);
  const [customer, setCustomer] = useState<CustomerSearchResult | null>(null);
  const [profile, setProfile] = useState<JsonRecord>(emptyProfile());
  const [legacyNotes, setLegacyNotes] = useState<string[]>([]);
  const [history, setHistory] = useState<Array<Record<string, any>>>([]);
  const [cases, setCases] = useState<OperatorCustomerCaseDTO[]>([]);
  const [customerFollowups, setCustomerFollowups] = useState<Array<{ follow_up_id: string; customer_id: string; case_id: null; scheduled_at?: string | null; status: string; created_at?: string | null }>>([]);
  const [busy, setBusy] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);
  const [showCreate, setShowCreate] = useState(false);
  const [newName, setNewName] = useState("");
  const [newFamily, setNewFamily] = useState("");
  const [newMobile, setNewMobile] = useState("");
  const [followCaseId, setFollowCaseId] = useState("");
  const [followDate, setFollowDate] = useState("");
  const [catalogProducts, setCatalogProducts] = useState<ProductDTO[]>([]);
  const [catalogLoading, setCatalogLoading] = useState(false);
  const [catalogError, setCatalogError] = useState<string | null>(null);
  const [productKnowledge, setProductKnowledge] = useState<Record<string, ProductKnowledgeDTO>>({});
  const [knowledgeLoading, setKnowledgeLoading] = useState<string[]>([]);
  const customerRequestId = useRef(0);

  const lastVisit = useMemo(() => cases[0] ?? null, [cases]);
  const scheduledFollowUps = useMemo(() => [
    ...cases.flatMap((item) =>
      (item.followups ?? []).map((followup) => ({ ...followup, case_id: item.case_id }))
    ),
    ...customerFollowups,
  ].filter((item) => item.status === "SCHEDULED" && item.scheduled_at)
    .sort((a, b) => new Date(String(a.scheduled_at)).getTime() - new Date(String(b.scheduled_at)).getTime()), [cases, customerFollowups]);
  const nextFollowUp = useMemo(() => scheduledFollowUps.find((item) => new Date(String(item.scheduled_at)).getTime() >= Date.now()) ?? null, [scheduledFollowUps]);
  const followupPlan = (profile.consultations_followups ?? {}) as JsonRecord;
  const displayedNextFollowUp = nextFollowUp?.scheduled_at ?? followupPlan.next_visit_at ?? null;
  const overdueFollowUp = useMemo(() => scheduledFollowUps.find((item) => new Date(String(item.scheduled_at)).getTime() < Date.now()) ?? null, [scheduledFollowUps]);

  async function loadProductCatalog() {
    setCatalogLoading(true);
    setCatalogError(null);
    try {
      const token = await getOperatorToken();
      if (!token) throw new Error("نشست اپراتور برای دریافت کاتالوگ در دسترس نیست.");
      const products = await listManageableProducts(token);
      setCatalogProducts(products.filter((item) => !item.product_line || item.product_line.toUpperCase() === "SKIN"));
    } catch (err) {
      setCatalogError(err instanceof Error ? err.message : "دریافت کاتالوگ محصولات انجام نشد.");
    } finally {
      setCatalogLoading(false);
    }
  }

  async function loadKnowledge(productId: string) {
    if (!productId || productKnowledge[productId] || knowledgeLoading.includes(productId)) return;
    setKnowledgeLoading((previous) => [...previous, productId]);
    try {
      const token = await getOperatorToken();
      if (!token) throw new Error("نشست اپراتور در دسترس نیست.");
      const knowledge = await getProductKnowledge(productId, token);
      setProductKnowledge((previous) => ({ ...previous, [productId]: knowledge }));
    } catch {
      setProductKnowledge((previous) => ({ ...previous, [productId]: {
        product_id: productId,
        product_knowledge_id: "",
        evidence_status: "NOT_AVAILABLE",
      } }));
    } finally {
      setKnowledgeLoading((previous) => previous.filter((item) => item !== productId));
    }
  }

  useEffect(() => {
    void loadProductCatalog();
  }, []);

  function updateSection(key: string, value: unknown) {
    setProfile((previous) => ({ ...previous, [key]: value }));
  }

  async function loadCustomer(selected: CustomerSearchResult, requestId = ++customerRequestId.current, manageBusy = true) {
    if (manageBusy) setBusy(true);
    setError(null); setMessage(null);
    try {
      const token = await getOperatorToken();
      if (!token) throw new Error("نشست اپراتور در دسترس نیست.");
      const result = await getOperatorCustomerProfile(selected.customer_id, token);
      if (requestId !== customerRequestId.current) return;
      const defaults = emptyProfile();
      const legacy: string[] = [];
      const current = result.profile.current ?? {};
      for (const key of Object.keys(defaults)) {
        const value = current[key];
        if (value && typeof value === "object") defaults[key] = value;
        else if (typeof value === "string" && value.trim()) legacy.push((FIELD_LABELS[key] ?? key) + ": " + readableLegacyText(value));
      }
      if (typeof result.profile.legacy_observations === "string" && result.profile.legacy_observations.trim()) {
        legacy.push("یادداشت‌های قدیمی: " + readableLegacyText(result.profile.legacy_observations));
      }
      const governance = (defaults.data_governance ?? {}) as JsonRecord;
      defaults.data_governance = { ...governance, legacy_sections: legacy };
      setCustomer(result.customer); setProfile(defaults); setEntryMode("quick"); setLegacyNotes(legacy);
      setHistory(result.profile.history ?? []); setCases(result.cases ?? []); setCustomerFollowups(result.customer_followups ?? []);
      setFollowCaseId(result.cases?.[0]?.case_id ?? "");
      setMatches([]); setDuplicateMobileConflict(false); setShowCreate(false);
      setMessage("پرونده مشتری از پایگاه داده بازیابی شد. بخش‌های ناقص را می‌توانی در همین مراجعه تکمیل کنی.");
    } catch (err) {
      if (requestId === customerRequestId.current) setError(err instanceof Error ? err.message : "بازیابی پرونده انجام نشد.");
    } finally { if (manageBusy && requestId === customerRequestId.current) setBusy(false); }
  }

  async function search() {
    const requestId = ++customerRequestId.current;
    setError(null); setMessage(null); setCustomer(null); setProfile(emptyProfile()); setHistory([]); setCases([]); setCustomerFollowups([]); setLegacyNotes([]); setMatches([]); setDuplicateMobileConflict(false);
    const mobile = digitsOnly(searchMobile), familyName = searchFamily.trim(), customerId = searchCustomerId.trim();
    if (!mobile && !familyName && !customerId) { setError("شماره موبایل، نام خانوادگی یا شناسه پرونده را وارد کن."); return; }
    if (mobile && (mobile.length !== 11 || !mobile.startsWith("09"))) {
      setError("شماره موبایل باید دقیقاً ۱۱ رقم و با ۰۹ شروع شود."); return;
    }
    setBusy(true);
    try {
      const token = await getOperatorToken();
      if (!token) throw new Error("نشست اپراتور در دسترس نیست.");
      const result = await searchOperatorCustomer({ mobile: mobile || undefined, familyName: familyName || undefined, customerId: customerId || undefined }, token);
      if (requestId !== customerRequestId.current) return;
      if (result.duplicate_mobile) {
        setMatches(result.matches ?? []);
        setDuplicateMobileConflict(true);
        setError("این شماره موبایل در چند پرونده قدیمی تکرار شده است. برای جلوگیری از اتصال اطلاعات به مشتری اشتباه، انتخاب خودکار غیرفعال شد و باید این موارد ابتدا بررسی شوند.");
      } else if (result.found && result.customer) await loadCustomer(result.customer, requestId, false);
      else if (result.matches?.length) {
        setMatches(result.matches); setMessage("چند پرونده با این نام پیدا شد. مشتری درست را از فهرست انتخاب کن.");
      } else {
        setShowCreate(true); setMessage("پرونده‌ای پیدا نشد. در صورت جدید بودن مشتری، مشخصات اولیه را ثبت کن.");
      }
    } catch (err) { if (requestId === customerRequestId.current) setError(err instanceof Error ? err.message : "جست‌وجوی مشتری انجام نشد."); }
    finally { if (requestId === customerRequestId.current) setBusy(false); }
  }

  async function createCustomer() {
    setError(null); setMessage(null);
    if (!newName.trim()) { setError("نام مشتری الزامی است."); return; }
    if (!newGuest && (digitsOnly(newMobile).length !== 11 || !digitsOnly(newMobile).startsWith("09"))) {
      setError("برای ثبت مشتری دارای شماره، موبایل باید دقیقاً ۱۱ رقم و با ۰۹ شروع شود. اگر مشتری شماره ندارد، گزینه پرونده مهمان را فعال کن."); return;
    }
    if (newGuest && newMobile.trim()) {
      setError("برای پرونده مهمان، شماره موبایل را خالی بگذار."); return;
    }
    const requestId = ++customerRequestId.current;
    setBusy(true);
    try {
      const token = await getOperatorToken();
      if (!token) throw new Error("نشست اپراتور در دسترس نیست.");
      const created = await createOperatorCustomer({
        name: newName.trim(), family_name: newFamily.trim() || undefined,
        mobile: newGuest ? undefined : digitsOnly(newMobile),
        guest: newGuest,
      }, token);
      if (requestId !== customerRequestId.current) return;
      await loadCustomer(created, requestId, false);
      setSearchMobile(created.mobile ?? ""); setSearchFamily(created.family_name ?? "");
      setNewName(""); setNewFamily(""); setNewMobile(""); setNewGuest(false);
    } catch (err) { setError(err instanceof Error ? err.message : "ثبت مشتری انجام نشد."); }
    finally { if (requestId === customerRequestId.current) setBusy(false); }
  }

  async function saveProfile() {
    if (!customer) return;
    const customerId = customer.customer_id;
    const requestId = customerRequestId.current;
    const savedSnapshot = profile;
    setSaving(true); setError(null); setMessage(null);
    try {
      const token = await getOperatorToken();
      if (!token) throw new Error("نشست اپراتور در دسترس نیست.");
      const result = await saveOperatorCustomerProfile(customerId, savedSnapshot, token, "ثبت یا تکمیل پرونده مشتری توسط اپراتور");
      if (customerRequestId.current !== requestId || customer?.customer_id !== customerId) return;
      const defaults = emptyProfile();
      const current = result.profile.current ?? savedSnapshot;
      for (const key of Object.keys(defaults)) {
        const value = current[key];
        if (value !== undefined && value !== null) defaults[key] = value;
      }
      setProfile(defaults);
      setHistory(result.profile.history ?? []);
      setMessage("پرونده با موفقیت ذخیره شد و نمای جاری با نسخه ثبت‌شده همگام شد.");
    } catch (err) { if (customer?.customer_id === customerId) setError(err instanceof Error ? err.message : "ذخیره پرونده انجام نشد."); }
    finally { setSaving(false); }
  }

  async function copyPreVisitQuestionnaire() {
    try {
      await navigator.clipboard.writeText(CUSTOMER_QUESTIONNAIRE);
      setQuestionnaireCopied(true);
      setMessage("متن پرسشنامه آماده ارسال کپی شد. می‌توانی آن را در پیام‌رسان یا شبکه اجتماعی گالری ارسال کنی.");
      setError(null);
    } catch {
      setQuestionnaireCopied(false);
      setError("مرورگر اجازه کپی خودکار نداد؛ متن پرسشنامه کپی نشد.");
    }
  }

  async function scheduleFollowUp() {
    if (!customer || !followDate) { setError("تاریخ پیگیری را مشخص کن."); return; }
    setBusy(true); setError(null);
    try {
      const token = await getOperatorToken();
      if (!token) throw new Error("نشست اپراتور در دسترس نیست.");
      await createOperatorCustomerFollowUp(
        customer.customer_id,
        { ...(followCaseId ? { case_id: followCaseId } : {}), scheduled_at: new Date(followDate).toISOString() },
        token
      );
      const refreshed = await getOperatorCustomerProfile(customer.customer_id, token);
      setCases(refreshed.cases ?? []);
      setCustomerFollowups(refreshed.customer_followups ?? []);
      setFollowCaseId(refreshed.cases?.[0]?.case_id ?? "");
      setFollowDate("");
      setMessage("پیگیری در پرونده مشتری ثبت شد.");
    } catch (err) { setError(err instanceof Error ? err.message : "ثبت پیگیری انجام نشد."); }
    finally { setBusy(false); }
  }

  function addConcern() {
    const list = Array.isArray(profile.skin_concerns) ? profile.skin_concerns : [];
    updateSection("skin_concerns", [...list, {
      id: String(Date.now()) + "-" + list.length, problem_id: "", title: "", areas: [],
      recorded_at: new Date().toISOString(), last_updated_at: new Date().toISOString(), status: "ACTIVE",
      onset: "", duration: "", course: "", severity: "", priority: "", symptoms: [],
      triggers: [], reliefs: [], time_pattern: "", impact: "", product_categories_to_review: [], product_features_to_check: [],
      customer_description: "", operator_observation: "",
      information_source: "CUSTOMER", completion_state: "هنوز پرسیده نشده", last_confirmed_at: null,
      appearance: "", sun_relation: "", acne_type: "", dryness_pattern: "",
    }]);
  }
  function updateConcern(id: string, patch: JsonRecord) {
    const list = Array.isArray(profile.skin_concerns) ? profile.skin_concerns : [];
    updateSection("skin_concerns", list.map((item: JsonRecord) => item.id === id ? { ...item, ...patch, last_updated_at: new Date().toISOString() } : item));
  }
  function addPreviousProduct() {
    const list = Array.isArray(profile.previous_products_treatments) ? profile.previous_products_treatments : [];
    updateSection("previous_products_treatments", [...list, {
      id: String(Date.now()) + "-" + list.length,
      product_name: "", brand: "", category: "", usage_duration: "",
      response: "", reaction: "", stopped_reason: "",
    }]);
  }

  function updatePreviousProduct(id: string, patch: JsonRecord) {
    updateSection("previous_products_treatments", previousProducts.map((item) => item.id === id ? { ...item, ...patch } : item));
  }

  function addRoutineProduct(period: "morning" | "evening") {
    const routine = (profile.current_routine ?? { morning: [], evening: [] }) as JsonRecord;
    const entries = Array.isArray(routine[period]) ? routine[period] : [];
    updateSection("current_routine", { ...routine, [period]: [...entries, {
      id: String(Date.now()) + "-" + entries.length, category: "", product_name: "", brand: "",
      frequency: "", usage_duration: "", response: "", reaction: "",
    }] });
  }
  function updateRoutineProduct(period: "morning" | "evening", id: string, patch: JsonRecord) {
    const routine = (profile.current_routine ?? { morning: [], evening: [] }) as JsonRecord;
    const entries = Array.isArray(routine[period]) ? routine[period] : [];
    updateSection("current_routine", { ...routine, [period]: entries.map((item: JsonRecord) => item.id === id ? { ...item, ...patch } : item) });
  }
  function removeRoutineProduct(period: "morning" | "evening", id: string) {
    const routine = (profile.current_routine ?? { morning: [], evening: [] }) as JsonRecord;
    const entries = Array.isArray(routine[period]) ? routine[period] : [];
    updateSection("current_routine", { ...routine, [period]: entries.filter((item: JsonRecord) => item.id !== id) });
  }

  const identity = (profile.basic_identity ?? {}) as JsonRecord;
  const baseline = (profile.skin_baseline ?? {}) as JsonRecord;
  const hair = (profile.hair_baseline ?? {}) as JsonRecord;
  const scalp = (profile.scalp_baseline ?? {}) as JsonRecord;
  const medical = (profile.medical_history ?? {}) as JsonRecord;
  const lifestyle = (profile.lifestyle_environment ?? {}) as JsonRecord;
  const goals = (profile.goals_preferences ?? {}) as JsonRecord;
  const governance = (profile.data_governance ?? {}) as JsonRecord;
  const previousProducts = Array.isArray(profile.previous_products_treatments) ? profile.previous_products_treatments as JsonRecord[] : [];
  const concerns = Array.isArray(profile.skin_concerns) ? profile.skin_concerns as JsonRecord[] : [];
  const routine = (profile.current_routine ?? { morning: [], evening: [] }) as JsonRecord;

  return (
    <section className="pro-panel" dir="rtl">
      <div className="pro-panel-head">
        <div>
          <h1>پرونده دائمی مشتری</h1>
          <p className="pro-lead">پرونده فقط در فضای اپراتور نمایش داده می‌شود. ثبت اطلاعات می‌تواند مرحله‌ای باشد؛ لازم نیست همه سؤال‌ها در یک مراجعه پاسخ داده شوند.</p>
        </div>
        <div className="pro-actions">
          <button type="button" className="pro-btn-secondary" onClick={() => void copyPreVisitQuestionnaire()}>
            {questionnaireCopied ? "پرسشنامه کپی شد" : "کپی پرسشنامه پیش از مراجعه"}
          </button>
          <button type="button" className="pro-btn-secondary" onClick={() => {
            customerRequestId.current += 1;
            setBusy(false); setSaving(false);
            setCustomer(null); setMatches([]); setDuplicateMobileConflict(false); setProfile(emptyProfile()); setHistory([]); setCases([]); setLegacyNotes([]);
            setSearchMobile(""); setSearchFamily(""); setSearchCustomerId(""); setShowCreate(false); setError(null); setMessage(null); setQuestionnaireCopied(false);
          }}>پاک‌کردن انتخاب</button>
        </div>
      </div>

      <fieldset className="pro-fieldset">
        <legend>جست‌وجوی مشتری</legend>
        <div className="pro-grid-2">
          <Field label="شماره موبایل">
            <input className="pro-input" inputMode="numeric" maxLength={20} value={faDigits(searchMobile)} onChange={(e) => { customerRequestId.current += 1; setBusy(false); setSearchMobile(digitsOnly(e.target.value).slice(0, 11)); setSearchCustomerId(""); }} placeholder="۱۱ رقم، مانند ۰۹۱۲..." />
          </Field>
          <Field label="نام خانوادگی">
            <input className="pro-input" value={searchFamily} onChange={(e) => { customerRequestId.current += 1; setBusy(false); setSearchFamily(e.target.value); setSearchCustomerId(""); }} placeholder="نام خانوادگی مشتری" />
          </Field>
          <Field label="شناسه پرونده (برای بازیابی مستقیم)">
            <input className="pro-input" value={searchCustomerId} onChange={(e) => { customerRequestId.current += 1; setBusy(false); setSearchCustomerId(e.target.value); }} placeholder="CUST_..." />
          </Field>
        </div>
        <p className="pro-muted">جست‌وجو با هرکدام به‌تنهایی ممکن است. واردکردن هر دو، نتایج را دقیق‌تر می‌کند.</p>
        <div className="pro-actions">
          <button type="button" className="pro-btn-primary" disabled={busy} onClick={() => void search()}>{busy ? "در حال جست‌وجو..." : "جست‌وجو و بازکردن پرونده"}</button>
          <button type="button" className="pro-btn-secondary" onClick={() => { customerRequestId.current += 1; setBusy(false); setCustomer(null); setProfile(emptyProfile()); setHistory([]); setCases([]); setLegacyNotes([]); setShowCreate(true); setMatches([]); setDuplicateMobileConflict(false); setNewGuest(false); setNewName(""); setNewFamily(""); setNewMobile(""); }}>ثبت مشتری جدید</button>
        </div>
      </fieldset>

      {matches.length > 0 ? (
        <section className="pro-panel" style={{ marginTop: "1rem" }}>
          <h2>نتایج جست‌وجو</h2>
          <div className="pro-product-grid">
            {matches.map((item) => (
              <article className="pro-product-card" key={item.customer_id}>
                <h3>{item.name} {item.family_name ?? ""}</h3>
                <p className="pro-muted">موبایل: {faDigits(item.mobile ?? "ثبت نشده")}</p>
                {duplicateMobileConflict ? <p className="pro-alert">به علت تکرار شماره، این پرونده از این فهرست قابل انتخاب نیست.</p> : <button type="button" className="pro-btn-primary" disabled={busy} onClick={() => { const requestId = ++customerRequestId.current; void loadCustomer(item, requestId); }}>بازکردن این پرونده</button>}
              </article>
            ))}
          </div>
        </section>
      ) : null}

      {showCreate && !customer ? (
        <fieldset className="pro-fieldset" style={{ marginTop: "1rem" }}>
          <legend>ثبت هویت مشتری جدید</legend>
          <div className="pro-grid-2">
            <Field label="نام"><input className="pro-input" value={newName} onChange={(e) => setNewName(e.target.value)} placeholder="نام" /></Field>
            <Field label="نام خانوادگی"><input className="pro-input" value={newFamily} onChange={(e) => setNewFamily(e.target.value)} placeholder="نام خانوادگی" /></Field>
            <Field label="شماره موبایل (۱۱ رقم و یکتا)"><input className="pro-input" inputMode="numeric" maxLength={20} value={faDigits(newMobile)} onChange={(e) => setNewMobile(digitsOnly(e.target.value).slice(0, 11))} placeholder="۰۹۱۲۳۴۵۶۷۸۹" /></Field>
          </div>
          <label className="pro-check-card" style={{ margin: "0.5rem 0" }}>
            <input type="checkbox" checked={newGuest} onChange={(e) => { setNewGuest(e.target.checked); if (e.target.checked) setNewMobile(""); }} />
            <span>این مراجعه بدون شماره موبایل است؛ پرونده مهمان بساز.</span>
          </label>
          <p className="pro-muted">{newGuest ? "پرونده مهمان با شناسه ثابت ساخته می‌شود و بعداً با نام خانوادگی یا شناسه پرونده قابل بازیابی است." : "شماره موبایل برای ثبت مشتری الزامی است و باید دقیقاً ۱۱ رقم و یکتا باشد."}</p>
          <button type="button" className="pro-btn-primary" disabled={busy} onClick={() => void createCustomer()}>{busy ? "در حال ثبت..." : "ایجاد پرونده مشتری"}</button>
        </fieldset>
      ) : null}

      {error ? <div className="pro-alert" role="alert">{error}</div> : null}
      {message ? <div className="pro-summary" role="status">{message}</div> : null}

      {customer ? (
        <>
          <section className="pro-panel" style={{ marginTop: "1rem" }}>
            <h2>{customer.name} {customer.family_name ?? ""}</h2>
            <p className="pro-muted">موبایل: {faDigits(customer.mobile ?? "ثبت نشده")}</p>
            <div className="pro-grid-2">
              <div><strong>آخرین مراجعه:</strong><p>{formatDate(lastVisit?.created_at)}</p></div>
              <div><strong>پیگیری / مراجعه بعدی:</strong><p>{displayedNextFollowUp ? formatDate(displayedNextFollowUp) : "هنوز تعیین نشده"}</p>{followupPlan.next_visit_note ? <p className="pro-muted">{String(followupPlan.next_visit_note)}</p> : null}</div>
              {overdueFollowUp ? <div><strong>پیگیری سررسیدگذشته:</strong><p className="pro-error">{formatDate(overdueFollowUp.scheduled_at)}</p></div> : null}
            </div>
            <p className="pro-muted">تاریخ ایجاد پرونده: {formatDate(customer.created_at)} · تعداد مراجعات: {cases.length} · نسخه‌های پرونده: {history.length}</p>
          </section>

          <div className="pro-actions" role="group" aria-label="حالت تکمیل پرونده" style={{ marginTop: "1rem" }}>
            <button type="button" className={entryMode === "quick" ? "pro-btn-primary" : "pro-btn-secondary"} onClick={() => setEntryMode("quick")}>ثبت سریع در مراجعه</button>
            <button type="button" className={entryMode === "full" ? "pro-btn-primary" : "pro-btn-secondary"} onClick={() => setEntryMode("full")}>تکمیل کامل پرونده</button>
          </div>
          <p className="pro-muted">{entryMode === "quick" ? "حالت سریع: مشخصات پایه، مشکلات فعلی، روتین و هدف مشتری در دسترس است. سایر بخش‌ها هر زمان لازم شد از حالت تکمیل کامل باز می‌شوند." : "حالت کامل: تمام سوابق، محدودیت‌ها، عادت‌ها و ترجیحات برای تکمیل تدریجی نمایش داده می‌شوند."}</p>
          {legacyNotes.length > 0 ? (
            <details className="pro-product-card" style={{ marginTop: "1rem" }}>
              <summary>اطلاعات قدیمی حفظ‌شده از پرونده قبلی</summary>
              {legacyNotes.map((line, index) => <p key={index}>{line}</p>)}
            </details>
          ) : null}

          <fieldset className="pro-fieldset">
            <legend>اطلاعات تکمیلی هویت (اختیاری)</legend>
            <Field label="گروه سنی">
              <select className="pro-input" value={identity.age_range ?? ""} onChange={(e) => updateSection("basic_identity", { ...identity, age_range: e.target.value })}>
                <option value="">ثبت نشده</option>
                {["زیر ۱۸ سال", "۱۸ تا ۲۴ سال", "۲۵ تا ۳۴ سال", "۳۵ تا ۴۴ سال", "۴۵ تا ۵۴ سال", "۵۵ سال و بیشتر", "ترجیح می‌دهد اعلام نکند"].map((option) => <option key={option}>{option}</option>)}
              </select>
            </Field>
          </fieldset>

          <fieldset className="pro-fieldset">
            <legend>۱) مشخصات پایه پوست</legend>
            <div className="pro-grid-2">
              <Field label="نوع پوست">
                <select className="pro-input" value={baseline.skin_type ?? ""} onChange={(e) => updateSection("skin_baseline", { ...baseline, skin_type: e.target.value })}>
                  <option value="">هنوز مشخص نشده</option>
                  {["خشک", "چرب", "مختلط", "معمولی", "حساس", "متغیر / فصلی"].map((item) => <option key={item}>{item}</option>)}
                </select>
              </Field>
              <Field label="کم‌آبی پوست">
                <select className="pro-input" value={baseline.dehydration ?? ""} onChange={(e) => updateSection("skin_baseline", { ...baseline, dehydration: e.target.value })}>
                  <option value="">ثبت نشده</option>
                  {["ندارد", "خفیف", "متوسط", "زیاد", "نامشخص"].map((item) => <option key={item}>{item}</option>)}
                </select>
              </Field>
              <Field label="میزان چربی">
                <select className="pro-input" value={baseline.oiliness ?? ""} onChange={(e) => updateSection("skin_baseline", { ...baseline, oiliness: e.target.value })}>
                  <option value="">ثبت نشده</option>
                  {["کم", "متعادل", "زیاد", "فقط ناحیه T", "متغیر", "نامشخص"].map((item) => <option key={item}>{item}</option>)}
                </select>
              </Field>
              <Field label="وضعیت سد دفاعی پوست">
                <select className="pro-input" value={baseline.barrier ?? ""} onChange={(e) => updateSection("skin_baseline", { ...baseline, barrier: e.target.value })}>
                  <option value="">ثبت نشده</option>
                  {["بدون نشانه مشخص", "احتمال اختلال / نیازمند بررسی", "آسیب‌دیده طبق ارزیابی ثبت‌شده", "نامشخص"].map((item) => <option key={item}>{item}</option>)}
                </select>
              </Field>
            </div>
            <Field label="حساسیت‌ها یا واکنش‌های شناخته‌شده">
              <input className="pro-input" value={baseline.sensitivity ?? ""} onChange={(e) => updateSection("skin_baseline", { ...baseline, sensitivity: e.target.value })} placeholder="مثلاً عطر، الکل، بعضی شوینده‌ها" />
            </Field>
            <Field label="توضیحات تکمیلی پوست">
              <textarea className="pro-input pro-textarea" rows={2} value={baseline.notes ?? ""} onChange={(e) => updateSection("skin_baseline", { ...baseline, notes: e.target.value })} placeholder="ویژگی‌هایی که در گزینه‌ها پوشش داده نشده‌اند..." />
            </Field>
          </fieldset>

          {entryMode === "full" ? (
            <>
              <fieldset className="pro-fieldset">
                <legend>۲) مشخصات پایه مو</legend>
                <div className="pro-grid-2">
                  <Field label="حالت مو">
                    <select className="pro-input" value={hair.hair_texture ?? ""} onChange={(e) => updateSection("hair_baseline", { ...hair, hair_texture: e.target.value })}>
                      <option value="">ثبت نشده</option>
                      {["صاف", "موج‌دار", "فر", "بسیار فر / مجعد", "ترکیبی", "نامشخص"].map((item) => <option key={item}>{item}</option>)}
                    </select>
                  </Field>
                  <Field label="تراکم مو">
                    <select className="pro-input" value={hair.hair_density ?? ""} onChange={(e) => updateSection("hair_baseline", { ...hair, hair_density: e.target.value })}>
                      <option value="">ثبت نشده</option>
                      {["کم", "متوسط", "زیاد", "نامشخص"].map((item) => <option key={item}>{item}</option>)}
                    </select>
                  </Field>
                  <Field label="تخلخل مو">
                    <select className="pro-input" value={hair.hair_porosity ?? ""} onChange={(e) => updateSection("hair_baseline", { ...hair, hair_porosity: e.target.value })}>
                      <option value="">ثبت نشده</option>
                      {["کم", "متوسط", "زیاد", "نامشخص"].map((item) => <option key={item}>{item}</option>)}
                    </select>
                  </Field>
                  <Field label="وضعیت ساقه مو">
                    <select className="pro-input" value={hair.hair_condition ?? ""} onChange={(e) => updateSection("hair_baseline", { ...hair, hair_condition: e.target.value })}>
                      <option value="">ثبت نشده</option>
                      {["بدون نشانه مشخص", "خشک یا زبر", "شکننده", "موخوره", "آسیب حرارتی یا شیمیایی", "ترکیبی", "نامشخص"].map((item) => <option key={item}>{item}</option>)}
                    </select>
                  </Field>
                  <Field label="وضعیت رنگ و دکلره">
                    <select className="pro-input" value={hair.hair_color_history ?? ""} onChange={(e) => updateSection("hair_baseline", { ...hair, hair_color_history: e.target.value })}>
                      <option value="">ثبت نشده</option>
                      {["طبیعی", "رنگ‌شده", "دکلره‌شده", "رنگ گیاهی / حنا", "ترکیبی", "نامشخص"].map((item) => <option key={item}>{item}</option>)}
                    </select>
                  </Field>
                  <Field label="سابقه اقدامات شیمیایی">
                    <input className="pro-input" value={hair.chemical_treatments ?? ""} onChange={(e) => updateSection("hair_baseline", { ...hair, chemical_treatments: e.target.value })} placeholder="مثلاً کراتین، ریباندینگ، رنگ یا دکلره و تاریخ تقریبی" />
                  </Field>
                  <Field label="استفاده از سشوار و ابزار حرارتی">
                    <input className="pro-input" value={hair.heat_styling ?? ""} onChange={(e) => updateSection("hair_baseline", { ...hair, heat_styling: e.target.value })} placeholder="دفعات و نوع ابزار" />
                  </Field>
                </div>
                <Field label="یادداشت تکمیلی مو">
                  <textarea className="pro-input pro-textarea" rows={2} value={hair.hair_notes ?? ""} onChange={(e) => updateSection("hair_baseline", { ...hair, hair_notes: e.target.value })} />
                </Field>
              </fieldset>
              <fieldset className="pro-fieldset">
                <legend>۳) مشخصات پوست سر</legend>
                <div className="pro-grid-2">
                  <Field label="نوع پوست سر">
                    <select className="pro-input" value={scalp.scalp_type ?? ""} onChange={(e) => updateSection("scalp_baseline", { ...scalp, scalp_type: e.target.value })}>
                      <option value="">ثبت نشده</option>
                      {["خشک", "چرب", "معمولی", "مختلط", "حساس", "نامشخص"].map((item) => <option key={item}>{item}</option>)}
                    </select>
                  </Field>
                  <Field label="پوسته‌ریزی">
                    <select className="pro-input" value={scalp.scalp_flaking ?? ""} onChange={(e) => updateSection("scalp_baseline", { ...scalp, scalp_flaking: e.target.value })}>
                      <option value="">ثبت نشده</option>
                      {["ندارد", "خشک", "چرب", "متناوب", "نامشخص"].map((item) => <option key={item}>{item}</option>)}
                    </select>
                  </Field>
                  <Field label="خارش">
                    <select className="pro-input" value={scalp.scalp_itching ?? ""} onChange={(e) => updateSection("scalp_baseline", { ...scalp, scalp_itching: e.target.value })}>
                      <option value="">ثبت نشده</option>
                      {["ندارد", "خفیف", "متوسط", "شدید", "نامشخص"].map((item) => <option key={item}>{item}</option>)}
                    </select>
                  </Field>
                  <Field label="قرمزی پوست سر">
                    <select className="pro-input" value={scalp.scalp_redness ?? ""} onChange={(e) => updateSection("scalp_baseline", { ...scalp, scalp_redness: e.target.value })}>
                      <option value="">ثبت نشده</option>
                      {["ندارد", "دارد", "نامشخص"].map((item) => <option key={item}>{item}</option>)}
                    </select>
                  </Field>
                  <Field label="دفعات شست‌وشوی مو">
                    <select className="pro-input" value={scalp.scalp_wash_frequency ?? ""} onChange={(e) => updateSection("scalp_baseline", { ...scalp, scalp_wash_frequency: e.target.value })}>
                      <option value="">ثبت نشده</option>
                      {["روزانه", "یک روز در میان", "۲ تا ۳ بار در هفته", "هفته‌ای یک‌بار یا کمتر", "متغیر"].map((item) => <option key={item}>{item}</option>)}
                    </select>
                  </Field>
                  <Field label="حساسیت یا واکنش پوست سر">
                    <input className="pro-input" value={scalp.scalp_sensitivity ?? ""} onChange={(e) => updateSection("scalp_baseline", { ...scalp, scalp_sensitivity: e.target.value })} />
                  </Field>
                </div>
                <Field label="یادداشت تکمیلی پوست سر">
                  <textarea className="pro-input pro-textarea" rows={2} value={scalp.scalp_notes ?? ""} onChange={(e) => updateSection("scalp_baseline", { ...scalp, scalp_notes: e.target.value })} />
                </Field>
              </fieldset>
            </>
          ) : null}

          <fieldset className="pro-fieldset">
            <legend>۴) مشکلات و نشانه‌های پوستی</legend>
            <p className="pro-muted">هر مشکل را جداگانه اضافه کن. شناسه‌های بانک صرفاً برای اتصال به فهرست کاری HBI هستند و به‌تنهایی تشخیص پزشکی یا تأیید تناسب محصول محسوب نمی‌شوند.</p>
            {concerns.map((item, index) => (
              <article className="pro-product-card" key={item.id} style={{ marginBottom: "0.75rem" }}>
                <div className="pro-panel-head">
                  <div>
                    <h3>مشکل {faDigits(String(index + 1))}: {item.title || "موضوع پوستی جدید"}</h3>
                    <p className="pro-muted">ثبت در پرونده: {formatDate(item.recorded_at)} · آخرین به‌روزرسانی: {formatDate(item.last_updated_at)}</p>
                  </div>
                  <button type="button" className="pro-btn-secondary" onClick={() => updateSection("skin_concerns", concerns.filter((entry) => entry.id !== item.id))}>حذف این مورد</button>
                </div>
                {SAFETY_PROBLEM_IDS.includes(item.problem_id) ? (
                  <p className="pro-alert" role="note">این مورد در بانک HBI در گروه علائم هشدار یا ارجاع قرار دارد. پیش از هر پیشنهاد محصول، ارزیابی بالینی و تصمیم مناسب درباره ارجاع انجام شود.</p>
                ) : CLINICAL_PROBLEM_IDS.includes(item.problem_id) ? (
                  <p className="pro-muted">این گزینه یک عنوان بالینی یا وضعیت نیازمند ارزیابی است؛ انتخاب آن به‌تنهایی تشخیص قطعی یا مجوز پیشنهاد محصول نیست.</p>
                ) : null}
                <div className="pro-grid-2">
                  <Field label="وضعیت فعلی این مشکل">
                    <select className="pro-input" value={item.status ?? ""} onChange={(e) => updateConcern(item.id, { status: e.target.value })}>
                      <option value="">هنوز ثبت نشده</option>
                      {CONCERN_STATUS_OPTIONS.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
                    </select>
                  </Field>
                  <Field label="موضوع در بانک مشکلات">
                    <select className="pro-input" value={item.problem_id ?? ""} onChange={(e) => {
                      const option = PROBLEM_OPTIONS.find((entry) => entry[0] === e.target.value);
                      updateConcern(item.id, { problem_id: e.target.value, title: option?.[1] ?? item.title });
                    }}>
                      <option value="">انتخاب نشده</option>
                      {PROBLEM_GROUPS.map((group) => (
                        <optgroup key={group.label} label={group.label}>
                          {group.options.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
                        </optgroup>
                      ))}
                      <option value="OTHER">موضوع دیگر / هنوز دسته‌بندی نشده</option>
                    </select>
                  </Field>
                  <Field label="عنوان با زبان خود مشتری">
                    <input className="pro-input" value={item.title ?? ""} onChange={(e) => updateConcern(item.id, { title: e.target.value })} placeholder="مثلاً لک گونه یا جوش چانه" />
                  </Field>
                  <Field label="زمان شروع">
                    <select className="pro-input" value={item.onset ?? ""} onChange={(e) => updateConcern(item.id, { onset: e.target.value })}>
                      <option value="">پرسیده نشده</option>
                      {["کمتر از دو هفته", "۲ تا ۶ هفته", "۱ تا ۳ ماه", "۳ تا ۶ ماه", "۶ تا ۱۲ ماه", "بیش از یک سال", "از قبل وجود داشته", "به خاطر ندارد"].map((option) => <option key={option}>{option}</option>)}
                    </select>
                  </Field>
                  <Field label="مدت / تداوم">
                    <select className="pro-input" value={item.duration ?? ""} onChange={(e) => updateConcern(item.id, { duration: e.target.value })}>
                      <option value="">پرسیده نشده</option>
                      {["مداوم", "گاهی ظاهر می‌شود", "فصلی", "پس از عامل مشخص", "نامشخص"].map((option) => <option key={option}>{option}</option>)}
                    </select>
                  </Field>
                  <Field label="روند تغییر">
                    <select className="pro-input" value={item.course ?? ""} onChange={(e) => updateConcern(item.id, { course: e.target.value })}>
                      <option value="">ثبت نشده</option>
                      {COURSE_OPTIONS.map((option) => <option key={option}>{option}</option>)}
                    </select>
                  </Field>
                  <Field label="شدت از نگاه مشتری (۰ تا ۱۰)">
                    <select className="pro-input" value={item.severity ?? ""} onChange={(e) => updateConcern(item.id, { severity: e.target.value })}>
                      <option value="">نپرسیده‌ایم</option>
                      {Array.from({ length: 11 }, (_, index) => <option key={index} value={String(index)}>{faDigits(String(index))}</option>)}
                    </select>
                  </Field>
                  <Field label="اولویت از نگاه مشتری">
                    <select className="pro-input" value={item.priority ?? ""} onChange={(e) => updateConcern(item.id, { priority: e.target.value })}>
                      <option value="">مشخص نشده</option>
                      {["مهم‌ترین دغدغه امروز", "اولویت بالا", "اولویت متوسط", "فعلاً اولویت پایین", "صرفاً جهت ثبت سابقه"].map((option) => <option key={option}>{option}</option>)}
                    </select>
                  </Field>
                  <Field label="منشأ اصلی اطلاعات">
                    <select className="pro-input" value={item.information_source ?? "CUSTOMER"} onChange={(e) => updateConcern(item.id, { information_source: e.target.value })}>
                      {SOURCE_OPTIONS.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
                    </select>
                  </Field>
                  <Field label="وضعیت تکمیل این مورد">
                    <select className="pro-input" value={item.completion_state ?? "در حال تکمیل"} onChange={(e) => updateConcern(item.id, { completion_state: e.target.value })}>
                      {["هنوز پرسیده نشده", "در حال تکمیل", "اطلاعات ناقص", "پاسخ نامشخص", "فعلاً قابل پاسخ نیست", "تکمیل اولیه", "نیازمند پیگیری"].map((option) => <option key={option}>{option}</option>)}
                    </select>
                  </Field>
                  <Field label="وضعیت فعلی مشکل نسبت به مراجعه‌های قبلی">
                    <select className="pro-input" value={item.status ?? "ACTIVE"} onChange={(e) => updateConcern(item.id, { status: e.target.value })}>
                      <option value="ACTIVE">هنوز وجود دارد</option>
                      <option value="IMPROVING">در حال بهبود</option>
                      <option value="RESOLVED">برطرف شده</option>
                      <option value="RECURRING">عودکننده / دوره‌ای</option>
                    </select>
                  </Field>
                  {["P17", "P18", "P19", "P22"].includes(item.problem_id) ? (
                    <>
                      <Field label="رنگ / ظاهر لک از نگاه مشتری">
                        <select className="pro-input" value={item.appearance ?? ""} onChange={(e) => updateConcern(item.id, { appearance: e.target.value })}>
                          <option value="">پرسیده نشده</option>
                          {["قهوه‌ای", "قهوه‌ای تیره", "خاکستری یا آبی‌خاکستری", "قرمز یا صورتی", "ترکیبی", "نامشخص"].map((option) => <option key={option}>{option}</option>)}
                        </select>
                      </Field>
                      <Field label="ارتباطی که مشتری با آفتاب گزارش می‌کند">
                        <select className="pro-input" value={item.sun_relation ?? ""} onChange={(e) => updateConcern(item.id, { sun_relation: e.target.value })}>
                          <option value="">پرسیده نشده</option>
                          {["پس از آفتاب بیشتر می‌شود", "در فصل آفتابی پررنگ‌تر است", "تغییر مشخصی ندارد", "مطمئن نیست"].map((option) => <option key={option}>{option}</option>)}
                        </select>
                      </Field>
                    </>
                  ) : null}
                  {["P08", "P09", "P10", "P11", "P12"].includes(item.problem_id) ? (
                    <Field label="نوع ضایعه یا جوش گزارش‌شده">
                      <select className="pro-input" value={item.acne_type ?? ""} onChange={(e) => updateConcern(item.id, { acne_type: e.target.value })}>
                        <option value="">پرسیده نشده</option>
                        {["سرسیاه", "سرسفید", "قرمز و ملتهب", "عمقی یا دردناک", "ترکیبی", "جای جوش / تیرگی پس از جوش", "نامشخص"].map((option) => <option key={option}>{option}</option>)}
                      </select>
                    </Field>
                  ) : null}
                  {["P01", "P02", "P05", "P24", "P25", "P27"].includes(item.problem_id) ? (
                    <Field label="الگوی خشکی / حساسیت / قرمزی">
                      <select className="pro-input" value={item.dryness_pattern ?? ""} onChange={(e) => updateConcern(item.id, { dryness_pattern: e.target.value })}>
                        <option value="">پرسیده نشده</option>
                        {["پس از شست‌وشو", "در هوای سرد یا خشک", "پس از بعضی محصولات", "در گرما یا تعریق", "در بیشتر روزها", "دوره‌ای", "نامشخص"].map((option) => <option key={option}>{option}</option>)}
                      </select>
                    </Field>
                  ) : null}
                </div>
                <div className="pro-grid-2" style={{ alignItems: "center" }}>
                  <p className="pro-muted">تاریخ ثبت این مورد: {formatDate(item.recorded_at)}</p>
                  <p className="pro-muted">آخرین تأیید در مراجعه: {formatDate(item.last_confirmed_at)}</p>
                </div>
                <button type="button" className="pro-btn-secondary" onClick={() => updateConcern(item.id, { last_confirmed_at: new Date().toISOString() })}>تأیید مجدد این اطلاعات در مراجعه امروز</button>
                <Field label="محل درگیری">
                  <ChoiceGrid options={AREA_OPTIONS} value={item.areas ?? []} onChange={(next) => updateConcern(item.id, { areas: next })} />
                </Field>
                <details className="pro-product-card" open={entryMode === "full"}>
                  <summary>علائم، عوامل مؤثر و جزئیات تکمیلی این مشکل</summary>
                <Field label="علائم همراه">
                  <ChoiceGrid options={SYMPTOM_OPTIONS} value={item.symptoms ?? []} onChange={(next) => updateConcern(item.id, { symptoms: next })} />
                </Field>
                <div className="pro-grid-2">
                  <Field label="چه زمان یا در چه موقعیتی بیشتر متوجه مشکل می‌شوید؟">
                    <select className="pro-input" value={item.time_pattern ?? ""} onChange={(e) => updateConcern(item.id, { time_pattern: e.target.value })}>
                      <option value="">هنوز پرسیده نشده</option>
                      {TIME_PATTERN_OPTIONS.map((option) => <option key={option}>{option}</option>)}
                    </select>
                  </Field>
                  <Field label="این مشکل در زندگی روزمره چه اثری دارد؟">
                    <select className="pro-input" value={item.impact ?? ""} onChange={(e) => updateConcern(item.id, { impact: e.target.value })}>
                      <option value="">هنوز پرسیده نشده</option>
                      {IMPACT_OPTIONS.map((option) => <option key={option}>{option}</option>)}
                    </select>
                  </Field>
                </div>
                <Field label="عوامل احتمالی تشدیدکننده">
                  <ChoiceGrid options={TRIGGER_OPTIONS} value={item.triggers ?? []} onChange={(next) => updateConcern(item.id, { triggers: next })} />
                </Field>
                <Field label="دسته‌های محصولی که برای این مشکل باید بررسی شوند (راهنمای اپراتور، نه پیشنهاد خودکار)">
                  {PROBLEM_PRODUCT_MAP[item.problem_id] ? (
                    <div className="pro-checks">
                      {PROBLEM_PRODUCT_MAP[item.problem_id].map((category) => {
                        const option = PRODUCT_CATEGORIES.find(([value]) => value === category);
                        if (!option) return null;
                        const selected = (item.product_categories_to_review ?? []) as string[];
                        return <label key={category} className="pro-check-card">
                          <input type="checkbox" checked={selected.includes(category)} onChange={() => updateConcern(item.id, { product_categories_to_review: selected.includes(category) ? selected.filter((value) => value !== category) : [...selected, category] })} />
                          <span>{option[1]}</span>
                        </label>;
                      })}
                    </div>
                  ) : <p className="pro-muted">{!item.problem_id ? "ابتدا موضوع پوستی را از بانک انتخاب کن." : SAFETY_PROBLEM_IDS.includes(item.problem_id) || CLINICAL_PROBLEM_IDS.includes(item.problem_id) ? "برای این مورد ابتدا ارزیابی یا ارجاع لازم است؛ انتخاب محصول جایگزین آن نیست." : "برای این موضوع نگاشت محصولی تأییدشده‌ای تعریف نشده است؛ دسته محصول را خودکار حدس نمی‌زنیم."}</p>}
                </Field>
                <Field label="ویژگی‌های اطلاعات محصول که هنگام بررسی باید کنترل شوند (بر اساس مشکل انتخاب‌شده)">
                  {item.problem_id && !SAFETY_PROBLEM_IDS.includes(item.problem_id) && !CLINICAL_PROBLEM_IDS.includes(item.problem_id) ? (
                    <ChoiceGrid
                      options={PROBLEM_FEATURE_MAP[item.problem_id] ?? PRODUCT_FEATURE_OPTIONS}
                      value={item.product_features_to_check ?? []}
                      onChange={(next) => updateConcern(item.id, { product_features_to_check: next })}
                    />
                  ) : <p className="pro-muted">ابتدا یک دغدغه قابل بررسی انتخاب کن. موارد بالینی یا هشدار، مسیر ارزیابی و ارجاع جداگانه دارند.</p>}
                </Field>
                <div className="pro-grid-2">
                  <Field label="شرح مشتری">
                    <textarea className="pro-input pro-textarea" rows={2} value={item.customer_description ?? ""} onChange={(e) => updateConcern(item.id, { customer_description: e.target.value })} placeholder="با عبارت‌های خود مشتری..." />
                  </Field>
                  <Field label="مشاهده اپراتور">
                    <textarea className="pro-input pro-textarea" rows={2} value={item.operator_observation ?? ""} onChange={(e) => updateConcern(item.id, { operator_observation: e.target.value })} placeholder="آنچه واقعاً مشاهده شده؛ بدون حدس..." />
                  </Field>
                </div>
                <Field label="عوامل تسکین‌دهنده از نگاه مشتری">
                  <textarea className="pro-input pro-textarea" rows={2} value={(item.reliefs ?? []).join("، ")} onChange={(e) => updateConcern(item.id, { reliefs: e.target.value.split(/[،,\n]/).map((part) => part.trim()).filter(Boolean) })} placeholder="اختیاری..." />
                </Field>
                </details>
              </article>
            ))}
            <button type="button" className="pro-btn-secondary" onClick={addConcern}>افزودن مشکل / نشانه جدید</button>
          </fieldset>

          <fieldset className="pro-fieldset">
            <legend>۵) روتین فعلی و محصولات مصرفی</legend>
            <p className="pro-muted">دسته‌ها با قالب‌های محصولات پوستی HBI هم‌راستا هستند. می‌توانی محصول گالری را انتخاب کنی تا ترکیبات، ادعاها، دستور مصرف و محدودیت‌های ثبت‌شده آن را ببینی؛ محصول خارج از کاتالوگ نیز قابل ثبت است.</p>
            {catalogLoading ? <p className="pro-muted">در حال دریافت کاتالوگ محصولات...</p> : null}
            {catalogError ? <p className="pro-muted">{catalogError}</p> : null}
            {(["morning", "evening"] as const).map((period) => (
              <section key={period} className="pro-product-card" style={{ marginBottom: "0.75rem" }}>
                <h3>{period === "morning" ? "روتین صبح" : "روتین شب"}</h3>
                {(Array.isArray(routine[period]) ? routine[period] : []).map((item: JsonRecord) => (
                  <article key={item.id} className="pro-panel" style={{ marginBottom: "0.5rem" }}>
                    <div className="pro-grid-2">
                      <Field label="محصول ثبت‌شده در کاتالوگ گالری (اختیاری)">
                        <select className="pro-input" value={item.product_id ?? ""} onChange={(e) => {
                          const selected = catalogProducts.find((product) => product.product_id === e.target.value);
                          updateRoutineProduct(period, item.id, {
                            product_id: selected?.product_id ?? "",
                            product_name: selected?.product_name ?? item.product_name,
                            brand: selected?.brand ?? item.brand,
                          });
                          if (selected) void loadKnowledge(selected.product_id);
                        }}>
                          <option value="">محصول خارج از کاتالوگ / هنوز تطبیق نشده</option>
                          {catalogProducts.map((product) => (
                            <option key={product.product_id} value={product.product_id}>
                              {product.brand} · {product.product_name}
                            </option>
                          ))}
                        </select>
                      </Field>
                      <Field label="دسته محصول">
                        <select className="pro-input" value={item.category ?? ""} onChange={(e) => updateRoutineProduct(period, item.id, { category: e.target.value })}>
                          <option value="">انتخاب نشده</option>
                          {PRODUCT_CATEGORIES.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
                        </select>
                      </Field>
                      <Field label="نام دقیق محصول">
                        <input className="pro-input" value={item.product_name ?? ""} onChange={(e) => updateRoutineProduct(period, item.id, { product_name: e.target.value })} placeholder="نام روی بسته‌بندی" />
                      </Field>
                      <Field label="برند">
                        <input className="pro-input" value={item.brand ?? ""} onChange={(e) => updateRoutineProduct(period, item.id, { brand: e.target.value })} />
                      </Field>
                      <Field label="بافت یا فرم محصول">
                        <select className="pro-input" value={item.texture ?? ""} onChange={(e) => updateRoutineProduct(period, item.id, { texture: e.target.value })}>
                          <option value="">ثبت نشده</option>
                          {["ژل", "فلوئید", "کرم سبک", "کرم غلیظ", "لوسیون", "محلول", "اسپری", "بالم", "نامشخص"].map((option) => <option key={option}>{option}</option>)}
                        </select>
                      </Field>
                      <Field label="حجم یا وزن درج‌شده روی بسته">
                        <input className="pro-input" value={item.package_size ?? ""} onChange={(e) => updateRoutineProduct(period, item.id, { package_size: e.target.value })} placeholder="مثلاً ۵۰ میلی‌لیتر؛ در صورت اطلاع" />
                      </Field>
                      <Field label="دفعات مصرف">
                        <select className="pro-input" value={item.frequency ?? ""} onChange={(e) => updateRoutineProduct(period, item.id, { frequency: e.target.value })}>
                          <option value="">ثبت نشده</option>
                          {FREQUENCY_OPTIONS.map((option) => <option key={option}>{option}</option>)}
                        </select>
                      </Field>
                      <Field label="مدت استفاده">
                        <select className="pro-input" value={item.usage_duration ?? ""} onChange={(e) => updateRoutineProduct(period, item.id, { usage_duration: e.target.value })}>
                          <option value="">ثبت نشده</option>
                          {DURATION_OPTIONS.map((option) => <option key={option}>{option}</option>)}
                        </select>
                      </Field>
                      <Field label="مقدار مصرف معمول">
                        <select className="pro-input" value={item.amount ?? ""} onChange={(e) => updateRoutineProduct(period, item.id, { amount: e.target.value })}>
                          <option value="">ثبت نشده</option>
                          {["کمتر از مقدار توصیه‌شده", "طبق مقدار توصیه‌شده", "بیشتر از مقدار توصیه‌شده", "مقدار متغیر", "نمی‌داند"].map((option) => <option key={option}>{option}</option>)}
                        </select>
                      </Field>
                      <Field label="نتیجه از نگاه مشتری">
                        <select className="pro-input" value={item.response ?? ""} onChange={(e) => updateRoutineProduct(period, item.id, { response: e.target.value })}>
                          <option value="">ثبت نشده</option>
                          {["اثر مثبت یا بهبود", "بدون تغییر محسوس", "اثر نامطلوب", "هنوز زود است", "نامشخص"].map((option) => <option key={option}>{option}</option>)}
                        </select>
                      </Field>
                    </div>
                    <div className="pro-grid-2">
                      <Field label="هدف مصرف از نگاه مشتری">
                        <input className="pro-input" value={item.purpose ?? ""} onChange={(e) => updateRoutineProduct(period, item.id, { purpose: e.target.value })} placeholder="مثلاً لک، جوش، خشکی یا محافظت" />
                      </Field>
                      <Field label="مصرف طبق دستور روی محصول">
                        <select className="pro-input" value={item.used_as_directed ?? ""} onChange={(e) => updateRoutineProduct(period, item.id, { used_as_directed: e.target.value })}>
                          <option value="">ثبت نشده</option>
                          {["بله", "خیر", "تا حدی", "دستور محصول در دسترس نیست", "نامشخص"].map((option) => <option key={option}>{option}</option>)}
                        </select>
                      </Field>
                    </div>
                    {["SERUM_TREATMENT", "EXFOLIANT", "ANTI_ACNE", "BRIGHTENING_SPOT"].includes(item.category) ? (
                      <Field label="ترکیبات یا مواد مؤثره‌ای که روی بسته ذکر شده">
                        <input className="pro-input" value={item.active_ingredients ?? ""} onChange={(e) => updateRoutineProduct(period, item.id, { active_ingredients: e.target.value })} placeholder="فقط موارد خوانده‌شده از بسته یا منبع محصول؛ در غیر این صورت خالی" />
                      </Field>
                    ) : null}
                    {item.category === "CLEANSING_GEL" || item.category === "MICELLAR" ? (
                      <Field label="حس پوست پس از پاک‌سازی">
                        <select className="pro-input" value={item.after_cleanse ?? ""} onChange={(e) => updateRoutineProduct(period, item.id, { after_cleanse: e.target.value })}>
                          <option value="">ثبت نشده</option>
                          {["راحت و متعادل", "احساس کشیدگی", "خشکی یا پوسته‌ریزی", "چربی یا باقی‌مانده روی پوست", "سوزش یا قرمزی", "نامشخص"].map((option) => <option key={option}>{option}</option>)}
                        </select>
                      </Field>
                    ) : null}
                    {item.category === "HYDRATING_MOISTURIZER" ? (
                      <Field label="حس محصول مرطوب‌کننده روی پوست">
                        <select className="pro-input" value={item.finish ?? ""} onChange={(e) => updateRoutineProduct(period, item.id, { finish: e.target.value })}>
                          <option value="">ثبت نشده</option>
                          {["سبک و زودجذب", "غلیظ و محافظ", "چسبناک یا سنگین", "براق", "روی پوست گلوله می‌شود", "نامشخص"].map((option) => <option key={option}>{option}</option>)}
                        </select>
                      </Field>
                    ) : null}
                    {item.category === "SUNSCREEN" ? (
                      <div className="pro-grid-2">
                        <Field label="عدد SPF روی بسته">
                          <select className="pro-input" value={item.spf_label ?? ""} onChange={(e) => updateRoutineProduct(period, item.id, { spf_label: e.target.value })}>
                            <option value="">ثبت نشده</option>
                            {["کمتر از ۳۰", "۳۰ تا ۴۹", "۵۰", "بیشتر از ۵۰", "نامشخص"].map((option) => <option key={option}>{option}</option>)}
                          </select>
                        </Field>
                        <Field label="تمدید در طول روز">
                          <select className="pro-input" value={item.reapplication ?? ""} onChange={(e) => updateRoutineProduct(period, item.id, { reapplication: e.target.value })}>
                            <option value="">ثبت نشده</option>
                            {["هر ۲ تا ۳ ساعت هنگام مواجهه", "یک‌بار در روز", "پس از شست‌وشو یا تعریق", "تمدید نمی‌کند", "نامشخص"].map((option) => <option key={option}>{option}</option>)}
                          </select>
                        </Field>
                        <Field label="سفیدک روی پوست">
                          <select className="pro-input" value={item.white_cast ?? ""} onChange={(e) => updateRoutineProduct(period, item.id, { white_cast: e.target.value })}>
                            <option value="">ثبت نشده</option>
                            {["ندارد", "کم", "واضح", "نامشخص"].map((option) => <option key={option}>{option}</option>)}
                          </select>
                        </Field>
                        <Field label="سوزش اطراف چشم">
                          <select className="pro-input" value={item.eye_sting ?? ""} onChange={(e) => updateRoutineProduct(period, item.id, { eye_sting: e.target.value })}>
                            <option value="">ثبت نشده</option>
                            {["ندارد", "گاهی", "هر بار مصرف", "نامشخص"].map((option) => <option key={option}>{option}</option>)}
                          </select>
                        </Field>
                        <Field label="نمای نهایی ضدآفتاب">
                          <select className="pro-input" value={item.finish ?? ""} onChange={(e) => updateRoutineProduct(period, item.id, { finish: e.target.value })}>
                            <option value="">ثبت نشده</option>
                            {["مات", "طبیعی", "براق", "چرب یا سنگین", "نامشخص"].map((option) => <option key={option}>{option}</option>)}
                          </select>
                        </Field>
                      </div>
                    ) : null}
                    {item.product_id ? (
                      <details className="pro-product-card" style={{ marginTop: "0.5rem" }}>
                        <summary>ویژگی‌ها و دانش ثبت‌شده این محصول در HBI</summary>
                        {knowledgeLoading.includes(item.product_id) ? <p className="pro-muted">در حال دریافت اطلاعات ثبت‌شده محصول...</p> : null}
                        {productKnowledge[item.product_id] ? (
                          <>
                            <p><strong>وضعیت دانش محصول:</strong> {VALUE_LABELS[productKnowledge[item.product_id].evidence_status ?? productKnowledge[item.product_id].domain_evidence_status ?? "UNKNOWN"] ?? "وضعیت ثبت‌شده"}</p>
                            {productKnowledge[item.product_id].ingredients ? <p><strong>ترکیبات ثبت‌شده:</strong> {readableLegacyText(productKnowledge[item.product_id].ingredients)}</p> : null}
                            {productKnowledge[item.product_id].ingredient_roles ? <p><strong>نقش ترکیبات:</strong> {readableLegacyText(productKnowledge[item.product_id].ingredient_roles)}</p> : null}
                            {productKnowledge[item.product_id].known_use_cases ? <p><strong>کاربردهای ثبت‌شده:</strong> {readableLegacyText(productKnowledge[item.product_id].known_use_cases)}</p> : null}
                            {productKnowledge[item.product_id].claimed_benefits ? <p><strong>مزایای ادعاشده:</strong> {readableLegacyText(productKnowledge[item.product_id].claimed_benefits)}</p> : null}
                            {productKnowledge[item.product_id].manufacturer_claims ? <p><strong>ادعاهای سازنده:</strong> {readableLegacyText(productKnowledge[item.product_id].manufacturer_claims)}</p> : null}
                            {productKnowledge[item.product_id].usage_instructions ? <p><strong>دستور مصرف ثبت‌شده:</strong> {readableLegacyText(productKnowledge[item.product_id].usage_instructions)}</p> : null}
                            {productKnowledge[item.product_id].contraindications ? <p><strong>محدودیت‌ها و هشدارهای ثبت‌شده:</strong> {readableLegacyText(productKnowledge[item.product_id].contraindications)}</p> : null}
                            {productKnowledge[item.product_id].other_attributes ? <p><strong>ویژگی‌های دیگر:</strong> {readableLegacyText(productKnowledge[item.product_id].other_attributes)}</p> : null}
                            {!productKnowledge[item.product_id].ingredients && !productKnowledge[item.product_id].known_use_cases && !productKnowledge[item.product_id].claimed_benefits && !productKnowledge[item.product_id].manufacturer_claims && !productKnowledge[item.product_id].usage_instructions && !productKnowledge[item.product_id].contraindications ? <p className="pro-muted">برای این محصول هنوز دانش قابل نمایش ثبت نشده است.</p> : null}
                            <p className="pro-muted">ادعاهای سازنده از اطلاعات قطعی و شواهد مستقل جدا نگه داشته می‌شوند؛ این نمایش به‌تنهایی تناسب محصول برای مشتری را تأیید نمی‌کند.</p>
                          </>
                        ) : null}
                      </details>
                    ) : null}
                    <Field label="واکنش یا نکته مصرف">
                      <input className="pro-input" value={item.reaction ?? ""} onChange={(e) => updateRoutineProduct(period, item.id, { reaction: e.target.value })} placeholder="مثلاً سوزش، خشکی، جوش یا بدون واکنش" />
                    </Field>
                    <button type="button" className="pro-btn-secondary" onClick={() => removeRoutineProduct(period, item.id)}>حذف از روتین</button>
                  </article>
                ))}
                <button type="button" className="pro-btn-secondary" onClick={() => addRoutineProduct(period)}>افزودن محصول به {period === "morning" ? "روتین صبح" : "روتین شب"}</button>
              </section>
            ))}
          </fieldset>

          {entryMode === "full" ? (
          <>
<fieldset className="pro-fieldset">
            <legend>۶) محصولات و درمان‌های قبلی</legend>
            <p className="pro-muted">محصولات قبلی، درمان‌های انجام‌شده، مدت استفاده و نتیجه را جداگانه ثبت کن تا با روتین فعلی اشتباه نشوند.</p>
            {previousProducts.map((item) => (
              <article className="pro-product-card" key={item.id} style={{ marginBottom: "0.75rem" }}>
                <div className="pro-grid-2">
                  <Field label="نام محصول یا درمان">
                    <input className="pro-input" value={item.product_name ?? ""} onChange={(e) => updatePreviousProduct(item.id, { product_name: e.target.value })} />
                  </Field>
                  <Field label="برند / مرکز ارائه‌دهنده">
                    <input className="pro-input" value={item.brand ?? ""} onChange={(e) => updatePreviousProduct(item.id, { brand: e.target.value })} />
                  </Field>
                  <Field label="دسته محصول">
                    <select className="pro-input" value={item.category ?? ""} onChange={(e) => updatePreviousProduct(item.id, { category: e.target.value })}>
                      <option value="">انتخاب نشده</option>
                      {PRODUCT_CATEGORIES.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
                      <option value="TREATMENT">درمان / اقدام کلینیکی</option>
                    </select>
                  </Field>
                  <Field label="مدت استفاده یا زمان انجام">
                    <select className="pro-input" value={item.usage_duration ?? ""} onChange={(e) => updatePreviousProduct(item.id, { usage_duration: e.target.value })}>
                      <option value="">ثبت نشده</option>
                      {DURATION_OPTIONS.map((option) => <option key={option}>{option}</option>)}
                    </select>
                  </Field>
                  <Field label="نتیجه از نگاه مشتری">
                    <select className="pro-input" value={item.response ?? ""} onChange={(e) => updatePreviousProduct(item.id, { response: e.target.value })}>
                      <option value="">ثبت نشده</option>
                      {["اثر مثبت یا بهبود", "بدون تغییر محسوس", "اثر نامطلوب", "بهبود موقت", "نامشخص"].map((option) => <option key={option}>{option}</option>)}
                    </select>
                  </Field>
                  <Field label="واکنش یا عارضه گزارش‌شده">
                    <input className="pro-input" value={item.reaction ?? ""} onChange={(e) => updatePreviousProduct(item.id, { reaction: e.target.value })} />
                  </Field>
                </div>
                <Field label="علت قطع مصرف یا پایان درمان">
                  <input className="pro-input" value={item.stopped_reason ?? ""} onChange={(e) => updatePreviousProduct(item.id, { stopped_reason: e.target.value })} />
                </Field>
                <button type="button" className="pro-btn-secondary" onClick={() => updateSection("previous_products_treatments", previousProducts.filter((entry) => entry.id !== item.id))}>حذف این سابقه</button>
              </article>
            ))}
            <button type="button" className="pro-btn-secondary" onClick={addPreviousProduct}>افزودن سابقه محصول یا درمان</button>
          </fieldset>
          </>
        ) : null}

          {entryMode === "full" ? (
          <>
<fieldset className="pro-fieldset">
            <legend>۷) سوابق و محدودیت‌های مرتبط</legend>
            <p className="pro-muted">این بخش اختیاری است. فقط اطلاعاتی ثبت شود که برای مراقبت پوستی یا ایمنی مصرف محصول ارتباط دارد.</p>
            <div className="pro-grid-2">
              <Field label="داروهای موضعی یا خوراکی مرتبط"><textarea className="pro-input pro-textarea" rows={2} value={medical.medications ?? ""} onChange={(e) => updateSection("medical_history", { ...medical, medications: e.target.value })} /></Field>
              <Field label="سوابق پزشکی یا تشخیص ثبت‌شده مرتبط"><textarea className="pro-input pro-textarea" rows={2} value={medical.diagnosed_conditions ?? ""} onChange={(e) => updateSection("medical_history", { ...medical, diagnosed_conditions: e.target.value })} /></Field>
              <Field label="حساسیت‌ها یا واکنش‌های شناخته‌شده"><textarea className="pro-input pro-textarea" rows={2} value={medical.allergies ?? ""} onChange={(e) => updateSection("medical_history", { ...medical, allergies: e.target.value })} /></Field>
              <Field label="اقدامات پوستی اخیر"><textarea className="pro-input pro-textarea" rows={2} value={medical.procedures ?? ""} onChange={(e) => updateSection("medical_history", { ...medical, procedures: e.target.value })} placeholder="مثلاً لایه‌برداری کلینیکی یا لیزر؛ در صورت ارتباط" /></Field>
            </div>
          </fieldset>
          </>
        ) : null}

          {entryMode === "full" ? (
          <>
<fieldset className="pro-fieldset">
            <legend>۸) سبک زندگی و محیط</legend>
            <div className="pro-grid-2">
              <Field label="مواجهه روزانه با آفتاب">
                <select className="pro-input" value={lifestyle.sun_exposure ?? ""} onChange={(e) => updateSection("lifestyle_environment", { ...lifestyle, sun_exposure: e.target.value })}>
                  <option value="">ثبت نشده</option>
                  {["کم", "متوسط", "زیاد", "بیشتر در فضای بسته", "متغیر"].map((item) => <option key={item}>{item}</option>)}
                </select>
              </Field>
              <Field label="استفاده از ضدآفتاب">
                <select className="pro-input" value={lifestyle.sunscreen_use ?? ""} onChange={(e) => updateSection("lifestyle_environment", { ...lifestyle, sunscreen_use: e.target.value })}>
                  <option value="">ثبت نشده</option>
                  {["هر روز", "بیشتر روزها", "فقط بیرون از خانه", "گاهی", "به‌ندرت یا هرگز"].map((item) => <option key={item}>{item}</option>)}
                </select>
              </Field>
              <Field label="تمدید ضدآفتاب">
                <select className="pro-input" value={lifestyle.sunscreen_reapply ?? ""} onChange={(e) => updateSection("lifestyle_environment", { ...lifestyle, sunscreen_reapply: e.target.value })}>
                  <option value="">ثبت نشده</option>
                  {["هر ۲ تا ۳ ساعت در زمان مواجهه", "یک‌بار در روز", "فقط در صورت شست‌وشو", "تمدید نمی‌کند", "نامشخص"].map((item) => <option key={item}>{item}</option>)}
                </select>
              </Field>
              <Field label="عادت پاک‌سازی">
                <select className="pro-input" value={lifestyle.cleansing_habit ?? ""} onChange={(e) => updateSection("lifestyle_environment", { ...lifestyle, cleansing_habit: e.target.value })}>
                  <option value="">ثبت نشده</option>
                  {["یک‌بار در روز", "صبح و شب", "فقط شب", "پس از ورزش یا تعریق", "نامنظم"].map((item) => <option key={item}>{item}</option>)}
                </select>
              </Field>
              <Field label="میزان استفاده از آرایش">
                <select className="pro-input" value={lifestyle.makeup_use ?? ""} onChange={(e) => updateSection("lifestyle_environment", { ...lifestyle, makeup_use: e.target.value })}>
                  <option value="">ثبت نشده</option>
                  {["هر روز", "بیشتر روزها", "گاهی", "به‌ندرت", "استفاده نمی‌کند"].map((item) => <option key={item}>{item}</option>)}
                </select>
              </Field>
              <Field label="روش پاک‌کردن آرایش">
                <select className="pro-input" value={lifestyle.makeup_removal ?? ""} onChange={(e) => updateSection("lifestyle_environment", { ...lifestyle, makeup_removal: e.target.value })}>
                  <option value="">ثبت نشده</option>
                  {["پاک‌کننده مخصوص و سپس شوینده", "فقط شوینده", "دستمال مرطوب", "نامنظم", "آرایش ندارد"].map((item) => <option key={item}>{item}</option>)}
                </select>
              </Field>
              <Field label="تعریق و فعالیت بدنی">
                <select className="pro-input" value={lifestyle.sweat_exercise ?? ""} onChange={(e) => updateSection("lifestyle_environment", { ...lifestyle, sweat_exercise: e.target.value })}>
                  <option value="">ثبت نشده</option>
                  {["کم", "متوسط", "زیاد / ورزش منظم", "کار بدنی و تعریق زیاد", "متغیر"].map((item) => <option key={item}>{item}</option>)}
                </select>
              </Field>
              <Field label="شرایط آب‌وهوایی محل زندگی یا کار">
                <select className="pro-input" value={lifestyle.climate ?? ""} onChange={(e) => updateSection("lifestyle_environment", { ...lifestyle, climate: e.target.value })}>
                  <option value="">ثبت نشده</option>
                  {["گرم و خشک", "گرم و مرطوب", "سرد و خشک", "سرد و مرطوب", "متغیر"].map((item) => <option key={item}>{item}</option>)}
                </select>
              </Field>
              <Field label="خواب و استرس (از نگاه مشتری)">
                <select className="pro-input" value={lifestyle.sleep_stress ?? ""} onChange={(e) => updateSection("lifestyle_environment", { ...lifestyle, sleep_stress: e.target.value })}>
                  <option value="">ثبت نشده</option>
                  {["خواب منظم / استرس کم", "خواب نامنظم", "استرس زیاد", "هر دو نامنظم / زیاد", "ترجیح می‌دهد مطرح نکند"].map((item) => <option key={item}>{item}</option>)}
                </select>
              </Field>
              <Field label="اصلاح یا اپیلاسیون ناحیه صورت">
                <select className="pro-input" value={lifestyle.shaving_hair_removal ?? ""} onChange={(e) => updateSection("lifestyle_environment", { ...lifestyle, shaving_hair_removal: e.target.value })}>
                  <option value="">ثبت نشده</option>
                  {["تیغ", "وکس یا بند", "کرم موبر", "لیزر", "روش دیگر", "انجام نمی‌دهد"].map((item) => <option key={item}>{item}</option>)}
                </select>
              </Field>
            </div>
            <Field label="شرایط محیط کار، تعریق، آلودگی یا تماس با شوینده‌ها">
              <textarea className="pro-input pro-textarea" rows={2} value={lifestyle.work_exposure ?? ""} onChange={(e) => updateSection("lifestyle_environment", { ...lifestyle, work_exposure: e.target.value })} />
            </Field>
          </fieldset>
          </>
        ) : null}

          <fieldset className="pro-fieldset">
            <legend>۹) اهداف و ترجیحات مشتری</legend>
            <div className="pro-grid-2">
              <Field label="هدف اصلی">
                <select className="pro-input" value={goals.main_goal ?? ""} onChange={(e) => updateSection("goals_preferences", { ...goals, main_goal: e.target.value })}>
                  <option value="">مشخص نشده</option>
                  {["کاهش لک و تیرگی", "کنترل جوش", "کاهش خشکی و کم‌آبی", "کاهش حساسیت و قرمزی", "بهبود بافت پوست", "پیشگیری و مراقبت روزانه", "سادگی روتین", "سایر"].map((item) => <option key={item}>{item}</option>)}
                </select>
              </Field>
              <Field label="محدوده بودجه">
                <select className="pro-input" value={goals.budget ?? ""} onChange={(e) => updateSection("goals_preferences", { ...goals, budget: e.target.value })}>
                  <option value="">ثبت نشده</option>
                  {["اقتصادی", "متوسط", "بالا", "بسته به اثربخشی و شواهد", "ترجیح می‌دهد فعلاً اعلام نکند"].map((item) => <option key={item}>{item}</option>)}
                </select>
              </Field>
              <Field label="بافت ترجیحی">
                <select className="pro-input" value={goals.texture ?? ""} onChange={(e) => updateSection("goals_preferences", { ...goals, texture: e.target.value })}>
                  <option value="">ثبت نشده</option>
                  {["ژلی و سبک", "کرم", "فلوئیدی", "بدون چربی محسوس", "فرقی ندارد"].map((item) => <option key={item}>{item}</option>)}
                </select>
              </Field>
              <Field label="ترجیح درباره عطر">
                <select className="pro-input" value={goals.fragrance ?? ""} onChange={(e) => updateSection("goals_preferences", { ...goals, fragrance: e.target.value })}>
                  <option value="">ثبت نشده</option>
                  {["بدون عطر را ترجیح می‌دهد", "عطر ملایم قابل قبول است", "محدودیتی ندارد", "به عطر واکنش دارد"].map((item) => <option key={item}>{item}</option>)}
                </select>
              </Field>
              <Field label="میزان سادگی روتین">
                <select className="pro-input" value={goals.routine_complexity ?? ""} onChange={(e) => updateSection("goals_preferences", { ...goals, routine_complexity: e.target.value })}>
                  <option value="">ثبت نشده</option>
                  {["حداکثر ۲ تا ۳ محصول", "روتین متوسط", "روتین چندمرحله‌ای را می‌پذیرد", "هنوز مشخص نیست"].map((item) => <option key={item}>{item}</option>)}
                </select>
              </Field>
            </div>
          </fieldset>

          {entryMode === "full" ? (
          <>
<fieldset className="pro-fieldset">
            <legend>۱۰) یادداشت‌های تکمیلی و وضعیت اطلاعات</legend>
            <Field label="یادداشت اپراتور / توضیح تصاویر و مدارک">
              <textarea className="pro-input pro-textarea" rows={3} value={(profile.photos_documents as JsonRecord)?.notes ?? ""} onChange={(e) => updateSection("photos_documents", { ...(profile.photos_documents as JsonRecord), notes: e.target.value })} />
            </Field>
            <Field label="روش دریافت اطلاعات این نسخه">
              <select className="pro-input" value={governance.intake_channel ?? ""} onChange={(e) => updateSection("data_governance", { ...governance, intake_channel: e.target.value })}>
                <option value="">ثبت نشده</option>
                {["مصاحبه حضوری با اپراتور", "پرسشنامه تکمیل‌شده پیش از مراجعه", "تماس تلفنی", "پیام شبکه اجتماعی", "پیگیری پس از مراجعه", "انتقال از پرونده قبلی"].map((option) => <option key={option}>{option}</option>)}
              </select>
            </Field>
            <Field label="وضعیت تکمیل پرسشنامه">
              <select className="pro-input" value={governance.completion_status ?? ""} onChange={(e) => updateSection("data_governance", { ...governance, completion_status: e.target.value })}>
                <option value="">ثبت نشده</option>
                {["شروع نشده", "در حال تکمیل", "تکمیل اولیه", "نیازمند تکمیل در مراجعه بعدی", "تکمیل‌شده برای این مرحله"].map((option) => <option key={option}>{option}</option>)}
              </select>
            </Field>
            <p className="pro-muted">خالی‌بودن یک پاسخ به معنی پاسخ منفی نیست. سؤال‌هایی که هنوز مطرح نشده‌اند خالی می‌مانند؛ «نامشخص» فقط وقتی انتخاب شود که سؤال مطرح شده ولی پاسخ روشن نیست.</p>
          </fieldset>
          </>
        ) : null}

          <section className="pro-fieldset">
            <h2>۱۱) تاریخچه مراجعه و پیگیری</h2>
            <div className="pro-panel" style={{ marginTop: "1rem" }}>
              <h3>برنامه مراجعه بعدی</h3>
              <p className="pro-muted">تاریخ را اپراتور ثبت می‌کند. این یادداشت حتی اگر هنوز جلسه مشاوره‌ای ساخته نشده باشد، در پرونده مشتری حفظ می‌شود.</p>
              <div className="pro-grid-2">
                <Field label="تاریخ و ساعت مراجعه یا پیگیری بعدی">
                  <input className="pro-input" type="datetime-local" value={followupPlan.next_visit_at ? String(followupPlan.next_visit_at).slice(0, 16) : ""} onChange={(e) => updateSection("consultations_followups", { ...followupPlan, next_visit_at: e.target.value || null })} />
                </Field>
                <Field label="یادداشت پیگیری">
                  <input className="pro-input" value={followupPlan.next_visit_note ?? ""} onChange={(e) => updateSection("consultations_followups", { ...followupPlan, next_visit_note: e.target.value })} placeholder="مثلاً بررسی تحمل محصول پس از دو هفته" />
                </Field>
              </div>
            </div>
            {cases.length ? (
              <div className="pro-product-grid">
                {cases.map((item) => (
                  <article className="pro-product-card" key={item.case_id}>
                    <h3>مراجعه {formatDate(item.created_at)}</h3>
                    <p className="pro-muted">نوع مراجعه: {item.case_type === "SKIN" ? "مشاوره پوست" : item.case_type === "OPEN" ? "مراجعه عمومی" : "ثبت نشده"}</p>
                    {item.consultation_context ? readable(item.consultation_context).map((line, index) => <p key={index}>{line}</p>) : <p className="pro-muted">شرح ساختاریافته‌ای برای این مراجعه ثبت نشده است.</p>}
                    {(item.followups ?? []).map((followup) => <p key={followup.follow_up_id}>پیگیری: {formatDate(followup.scheduled_at)} · {followup.status === "SCHEDULED" ? "برنامه‌ریزی‌شده" : followup.status === "COMPLETED" ? "انجام‌شده" : "لغوشده"}</p>)}
                  </article>
                ))}
              </div>
            ) : <p className="pro-muted">هنوز جلسه مشاوره‌ای به این پرونده متصل نشده است.</p>}
            {customerFollowups.length ? (
              <div className="pro-product-card">
                <h3>پیگیری‌های مستقل از جلسه مشاوره</h3>
                {customerFollowups.map((item) => (
                  <p key={item.follow_up_id}>
                    پیگیری مشتری: {formatDate(item.scheduled_at)} · {item.status === "SCHEDULED" ? "برنامه‌ریزی‌شده" : item.status === "COMPLETED" ? "انجام‌شده" : "لغوشده"}
                  </p>
                ))}
              </div>
            ) : null}
            <div className="pro-panel" style={{ marginTop: "1rem" }}>
              <h3>ثبت پیگیری مشتری</h3>
              <p className="pro-muted">می‌توان پیگیری را به یکی از جلسات قبلی متصل کرد یا پیش از اولین جلسه، مستقیماً به پرونده مشتری افزود.</p>
              <div className="pro-grid-2">
                <Field label="جلسه مرتبط (اختیاری)">
                  <select className="pro-input" value={followCaseId} onChange={(e) => setFollowCaseId(e.target.value)}>
                    <option value="">پیگیری مستقل از جلسه</option>
                    {cases.map((item) => <option key={item.case_id} value={item.case_id}>{formatDate(item.created_at)}</option>)}
                  </select>
                </Field>
                <Field label="تاریخ و ساعت پیگیری">
                  <input className="pro-input" type="datetime-local" value={followDate} onChange={(e) => setFollowDate(e.target.value)} />
                </Field>
              </div>
              <button type="button" className="pro-btn-secondary" disabled={busy} onClick={() => void scheduleFollowUp()}>ثبت پیگیری</button>
            </div>
          </section>

          <div className="pro-actions">
            <button type="button" className="pro-btn-primary" disabled={saving} onClick={() => void saveProfile()}>{saving ? "در حال ذخیره..." : "ذخیره / تکمیل پرونده"}</button>
          </div>

          {history.length > 0 ? (
            <section className="pro-panel" style={{ marginTop: "1rem" }}>
              <h2>تاریخچه نسخه‌های پرونده</h2>
              {history.slice().reverse().map((entry, index) => (
                <details className="pro-product-card" key={String(entry.profile_version_id ?? index)} style={{ marginBottom: "0.5rem" }}>
                  <summary>{formatDate(entry.saved_at)} · ثبت توسط اپراتور · {!entry.reason ? "بدون توضیح" : /[A-Za-z]/.test(String(entry.reason)) ? "به‌روزرسانی پرونده توسط اپراتور" : String(entry.reason)}</summary>
                  {readable(entry.profile).map((line, lineIndex) => <p key={lineIndex}>{line}</p>)}
                </details>
              ))}
            </section>
          ) : null}
        </>
      ) : null}
    </section>
  );
}
