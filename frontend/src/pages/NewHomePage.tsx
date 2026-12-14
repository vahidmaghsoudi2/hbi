import { FormEvent, useCallback, useEffect, useMemo, useRef, useState } from "react";
import { Link } from "react-router-dom";
import {
  listSellableProducts,
  listManageableProducts,
  pilotToken,
  pilotOperatorToken,
  pilotPoToken,
  customerIntake,
  saveCaseConsultation,
  getCaseConsultation,
  createGuest,
  generateRecommendations,
  getSkinNextQuestion,
  answerSkinNextQuestion,
  listRecommendationsByCase,
  listInternalEvaluationsByCase,
  createSale,
  getTotalSales,
  getCustomerById,
  searchCustomers,
  searchOperatorCustomer,
  getOperatorCustomerProfile,
  getInventoryByProduct,
  getCurrentFx,
  listSalesByCustomer,
  getSalesPeriod,
  getInventoryReport,
  getLowStockReport,
  getStockMovements,
} from "../api/client";
import ProductIntakePanel from "./ProductIntakePanel";
import ProductReviewPanel from "./ProductReviewPanel";
import CustomerProfileWorkspace from "./CustomerProfileWorkspace";
import SkinProductEncyclopedia from "./SkinProductEncyclopedia";
import SkinProblemBank from "./SkinProblemBank";
import type {
  ProductDTO,
  RecommendationDTO,
  PilotTokenRequest,
  CustomerIntakeRequest,
  SkinConsultationContext,
  GuestCreateRequest,
  CustomerSearchResult,
  SaleDTO,
  SalesReportDTO,
  InventoryReportRow,
  StockMovementDTO,
} from "../types/api";

const CONCERN_OPTIONS = [
  { id: "spf", value: "ضدآفتاب", label: "ضدآفتاب / SPF" },
  { id: "hydrate", value: "آبرسان", label: "آبرسانی پوست" },
  { id: "dryness", value: "خشکی پوست", label: "خشکی و کم‌آبی پوست" },
  { id: "spot", value: "لک صورت", label: "لک و تیرگی" },
  { id: "sensitive", value: "پوست حساس", label: "حساسیت / قرمزی" },
  { id: "antiage", value: "ضدچروک", label: "خطوط ریز و چین‌وچروک" },
  { id: "oil", value: "کنترل چربی", label: "کنترل چربی و براقیت" },
  { id: "acne", value: "جوش", label: "جوش و آکنه" },
  { id: "barrier", value: "ترمیم سد پوستی", label: "تقویت سد دفاعی پوست" },
  { id: "cleansing", value: "پاکسازی", label: "پاکسازی پوست" },
] as const;

const SKIN_OPTIONS = ["خشک", "چرب", "مختلط", "معمولی", "حساس"] as const;
const CONSULTATION_LINES = [{ id: "SKIN", label: "پوست" }] as const;
const INITIAL_RECOMMENDATION_LIMIT = 5;

const CUSTOMER_PROFILE_SECTIONS = [
  { key: "basic_identity", title: "۱. اطلاعات پایه مشتری", help: "نام، موبایل، تاریخ تولد، سن، جنسیت در صورت ارتباط، محل زندگی، شغل، تاریخ مراجعه اول و شناسه پرونده." },
  { key: "skin_baseline", title: "۲. مشخصات پایه پوست", help: "نوع پوست، کم‌آبی، حساسیت، قرمزی، آکنه، لک، خشکی، منافذ، بافت، نواحی صورت، تیپ فیتزپاتریک، واکنش به آفتاب و تغییرات فصلی." },
  { key: "hair_baseline", title: "۳. مشخصات پایه مو", help: "حالت، تراکم، تخلخل، وضعیت ساقه، رنگ و دکلره، اقدامات شیمیایی و استفاده از حرارت." },
  { key: "scalp_baseline", title: "۴. مشخصات پوست سر", help: "نوع پوست سر، پوسته‌ریزی، خارش، قرمزی، دفعات شست‌وشو و واکنش‌های شناخته‌شده." },
  { key: "skin_concerns", title: "۵. مشکلات پوست", help: "برای هر مشکل: شرح مشتری، محل، اولویت، شروع و مدت، روند، شدت از ۰ تا ۱۰، علائم، ظاهر، عوامل تشدید/تسکین، سابقه، درمان‌ها و نتیجه." },
  { key: "medical_history", title: "۶. سابقه پزشکی و محدودیت‌ها", help: "تشخیص‌های پزشک، بیماری‌های مرتبط، آلرژی و واکنش، حساسیت به ترکیبات، داروهای فعلی/قبلی، اقدامات کلینیکی، بارداری/شیردهی در صورت ارتباط و سابقه خانوادگی." },
  { key: "current_routine", title: "۷. روتین فعلی", help: "صبح و شب، دسته محصول، نام و برند، شروع مصرف، دفعات، مقدار، ترتیب، واکنش، نتیجه و وضعیت مصرف." },
  { key: "previous_products_treatments", title: "۸. محصولات و درمان‌های قبلی", help: "محصول یا درمان، برند، مواد کلیدی، مشکل هدف، مدت و دفعات، پایبندی، نتیجه، عارضه و دلیل قطع." },
  { key: "lifestyle_environment", title: "۹. سبک زندگی و محیط", help: "آفتاب، کار بیرون، ضدآفتاب و تمدید، آب‌وهوا، آلودگی، محرک شغلی، تماس با آب و شوینده، تعریق، اصطکاک، خواب، استرس و فصل." },
  { key: "goals_preferences", title: "۱۰. اهداف و ترجیحات", help: "اولویت، نتیجه مطلوب، زمان مورد انتظار، بودجه، بافت، عطر، ترکیبات ممنوع، سادگی روتین، برندهای ترجیحی، تجربه خوب/بد و محدودیت‌ها." },
  { key: "photos_documents", title: "۱۱. عکس‌ها و اسناد", help: "توضیح عکس روبرو، نیم‌رخ‌ها، کلوزآپ مشکلات، ناحیه، تاریخ، شرح، اسناد و مقایسه تصاویر قبلی. فایل‌ها جداگانه پیوست شوند." },
  { key: "consultations_followups", title: "۱۲. مشاوره و پیگیری", help: "تاریخ جلسه، مشکلات بررسی‌شده، اطلاعات ناقص، محصولات بررسی/پیشنهاد/انتخاب، منطق، روش مصرف، پرهیزها، ارجاع، پیگیری، پایبندی، نتیجه و واکنش." },
  { key: "data_governance", title: "۱۳. منشأ و حاکمیت داده", help: "برای هر داده منشأ را مشخص کن: اظهار مشتری، مشاهده اپراتور، سند یا تشخیص پزشک. موارد نامشخص را UNKNOWN بنویس؛ برداشت مشتری را تشخیص پزشکی ثبت نکن؛ تعارض‌ها را جدا نگه دار." },
] as const;

type Panel = "home" | "consult" | "previous" | "profile" | "catalog" | "review" | "intake" | "results" | "sales" | "about" | "skin-encyclopedia" | "skin-problems";
type MainSection = "home" | "customers" | "consultation" | "sales" | "products" | "inventory" | "purchases" | "reports" | "encyclopedia" | "skin-knowledge";
type PageView = "main" | "section" | "content";

export default function NewHomePage() {
  const [active, setActive] = useState<Panel>("home");
  const [pageView, setPageView] = useState<PageView>("main");
  const [mainSection, setMainSection] = useState<MainSection>("home");
  const [returnToDashboard, setReturnToDashboard] = useState(false);
  const [returnToCatalog, setReturnToCatalog] = useState(false);
  const [token, setToken] = useState<string | null>(() => sessionStorage.getItem("hbi_access_token"));
  const [customerId, setCustomerId] = useState<string | null>(() => sessionStorage.getItem("hbi_customer_id"));
  const [caseId, setCaseId] = useState<string | null>(() => sessionStorage.getItem("hbi_case_id"));
  const [name, setName] = useState("");
  const [familyName, setFamilyName] = useState("");
  const [mobile, setMobile] = useState("");
  const [consultationGuest, setConsultationGuest] = useState(false);
  const [consultationCustomerId, setConsultationCustomerId] = useState<string | null>(null);
  const [consultationCustomerMatches, setConsultationCustomerMatches] = useState<CustomerSearchResult[]>([]);
  const [consultationLine, setConsultationLine] = useState<string>("SKIN");
  const [concerns, setConcerns] = useState<string[]>([]);
  const [skin, setSkin] = useState<string[]>([]);
  const [note, setNote] = useState("");
  const [affectedAreas, setAffectedAreas] = useState("");
  const [symptomDuration, setSymptomDuration] = useState("");
  const [symptomSeverity, setSymptomSeverity] = useState<number | "">("");
  const [aggravatingFactors, setAggravatingFactors] = useState("");
  const [currentProducts, setCurrentProducts] = useState("");
  const [busy, setBusy] = useState(false);
  const [statusMsg, setStatusMsg] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [products, setProducts] = useState<ProductDTO[]>([]);
  const [sellableProducts, setSellableProducts] = useState<ProductDTO[]>([]);
  const [saleProductsError, setSaleProductsError] = useState<string | null>(null);
  const [saleProductsLoading, setSaleProductsLoading] = useState(true);
  const [saleCustomerSearch, setSaleCustomerSearch] = useState("");
  const [saleCustomerId, setSaleCustomerId] = useState<string | null>(null);
  const [saleCustomerLabel, setSaleCustomerLabel] = useState<string | null>(null);
  const [catalogError, setCatalogError] = useState<string | null>(null);
  const [catalogLoading, setCatalogLoading] = useState(true);
  const [recs, setRecs] = useState<RecommendationDTO[]>([]);
  const [recDone, setRecDone] = useState(false);
  const [showAllRecommendations, setShowAllRecommendations] = useState(false);
  const [saleProductId, setSaleProductId] = useState("");
  const [saleQty, setSaleQty] = useState(1);
  const [salePrice, setSalePrice] = useState<number | null>(null);
  const [saleStock, setSaleStock] = useState<number | null>(null);
  const [saleFxRate, setSaleFxRate] = useState<number | null>(null);
  const [saleBusy, setSaleBusy] = useState(false);
  const [lastSale, setLastSale] = useState<SaleDTO | null>(null);
  const [totalSales, setTotalSales] = useState<number | null>(null);
  const [editProduct, setEditProduct] = useState<ProductDTO | null>(null);
  const [profileSaving, setProfileSaving] = useState(false);
  const [consultationProfileValues, setConsultationProfileValues] = useState<Record<string, string>>({});
  const [consultationProfileLoaded, setConsultationProfileLoaded] = useState(false);
  const [consultationProfileBusy, setConsultationProfileBusy] = useState(false);
  const [consultationProfileReviewed, setConsultationProfileReviewed] = useState(false);
  const [customerSearch, setCustomerSearch] = useState("");
  const [customerSearchResults, setCustomerSearchResults] = useState<CustomerSearchResult[]>([]);
  const [purchaseHistory, setPurchaseHistory] = useState<SaleDTO[]>([]);
  const [customerSearchBusy, setCustomerSearchBusy] = useState(false);
  const customerSearchRequestId = useRef(0);
  const [dashboardLoading, setDashboardLoading] = useState(false);
  const [dashboardError, setDashboardError] = useState<string | null>(null);
  const [dashboardSales, setDashboardSales] = useState<SalesReportDTO | null>(null);
  const [dashboardSalesMonth, setDashboardSalesMonth] = useState<SalesReportDTO | null>(null);
  const [dashboardInventory, setDashboardInventory] = useState<InventoryReportRow[] | null>(null);
  const [dashboardLowStock, setDashboardLowStock] = useState<InventoryReportRow[] | null>(null);
  const [dashboardMovements, setDashboardMovements] = useState<StockMovementDTO[] | null>(null);
  const lastHomepageHistorySnapshot = useRef<string | null>(null);

  // Keep the browser's Back/Forward stack aligned with the in-page navigation.
  // The URL stays stable; each entry stores only the visible homepage location.
  useEffect(() => {
    const initialNavigation = {
      active: "home" as Panel,
      pageView: "main" as PageView,
      mainSection: "home" as MainSection,
      returnToDashboard: false,
      returnToCatalog: false,
    };
    window.history.replaceState(
      { ...(window.history.state ?? {}), hbiHomepageNavigation: initialNavigation },
      "",
    );

    function restoreHomepageNavigation(event: PopStateEvent) {
      const saved = event.state?.hbiHomepageNavigation as {
        active?: Panel;
        pageView?: PageView;
        mainSection?: MainSection;
        returnToDashboard?: boolean;
        returnToCatalog?: boolean;
      } | undefined;
      const next = saved ?? initialNavigation;
      const snapshot = {
        active: next.active ?? "home",
        pageView: next.pageView ?? "main",
        mainSection: next.mainSection ?? "home",
        returnToDashboard: next.returnToDashboard ?? false,
        returnToCatalog: next.returnToCatalog ?? false,
      };
      lastHomepageHistorySnapshot.current = JSON.stringify(snapshot);
      setActive(snapshot.active);
      setPageView(snapshot.pageView);
      setMainSection(snapshot.mainSection);
      setReturnToDashboard(snapshot.returnToDashboard);
      setReturnToCatalog(snapshot.returnToCatalog);
      setError(null);
      setStatusMsg(null);
    }

    window.addEventListener("popstate", restoreHomepageNavigation);
    return () => window.removeEventListener("popstate", restoreHomepageNavigation);
  }, []);

  useEffect(() => {
    const snapshot = { active, pageView, mainSection, returnToDashboard, returnToCatalog };
    const serialized = JSON.stringify(snapshot);
    if (lastHomepageHistorySnapshot.current === null) {
      lastHomepageHistorySnapshot.current = serialized;
      return;
    }
    if (lastHomepageHistorySnapshot.current === serialized) return;
    window.history.pushState(
      { ...(window.history.state ?? {}), hbiHomepageNavigation: snapshot },
      "",
    );
    lastHomepageHistorySnapshot.current = serialized;
  }, [active, pageView, mainSection, returnToDashboard, returnToCatalog]);

  const loadProducts = useCallback(async () => {
    setCatalogLoading(true);
    setCatalogError(null);
    try {
      const operatorToken = await ensureProductSession();
      if (!operatorToken) throw new Error("نشست اپراتور برای مشاهده محصولات در دسترس نیست.");
      const data = await listManageableProducts(operatorToken);
      setProducts(Array.isArray(data) ? data : []);
    } catch (e) {
      setCatalogError(e instanceof Error ? e.message : String(e));
      setProducts([]);
    } finally {
      setCatalogLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadProducts();
  }, [loadProducts]);

  const loadSellableProducts = useCallback(async () => {
    setSaleProductsLoading(true);
    setSaleProductsError(null);
    try {
      const adminToken = sessionStorage.getItem("hbi_admin_access_token");
      if (!adminToken) throw new Error("برای دریافت کاتالوگ فروش، نشست مدیر لازم است.");
      const data = await listSellableProducts(adminToken);
      setSellableProducts(Array.isArray(data) ? data : []);
      if (!Array.isArray(data) || data.length === 0) {
        setSaleProductsError("محصول فعال، تأییدشده، دارای موجودی و قیمت فروش در دسترس نیست.");
      }
    } catch (err) {
      setSellableProducts([]);
      setSaleProductsError(err instanceof Error ? err.message : "دریافت کاتالوگ فروش ناموفق بود.");
    } finally {
      setSaleProductsLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadSellableProducts();
  }, [loadSellableProducts]);

  const refreshSalesTotal = useCallback(async () => {
    if (!token) {
      setTotalSales(null);
      return;
    }
    try {
      const res = await getTotalSales(token);
      setTotalSales(res.total_sales ?? 0);
    } catch {
      setTotalSales(null);
    }
  }, [token]);

  useEffect(() => {
    if (active === "sales") void refreshSalesTotal();
  }, [active, refreshSalesTotal]);

  const refreshDashboard = useCallback(async () => {
    const adminToken = sessionStorage.getItem("hbi_admin_access_token");
    if (!adminToken) {
      setDashboardSales(null);
      setDashboardSalesMonth(null);
      setDashboardInventory(null);
      setDashboardLowStock(null);
      setDashboardMovements(null);
      setDashboardError("نشست مدیر موجود نیست؛ ابتدا وارد حساب مدیر شوید.");
      return;
    }

    setDashboardLoading(true);
    setDashboardError(null);
    const results = await Promise.allSettled([
      getSalesPeriod("today", adminToken),
      getSalesPeriod("month", adminToken),
      getInventoryReport(adminToken),
      getLowStockReport(5, adminToken),
      getStockMovements(adminToken, { limit: 8 }),
    ]);
    let failed = 0;
    if (results[0].status === "fulfilled") setDashboardSales(results[0].value);
    else { setDashboardSales(null); failed += 1; }
    if (results[1].status === "fulfilled") setDashboardSalesMonth(results[1].value);
    else { setDashboardSalesMonth(null); failed += 1; }
    if (results[2].status === "fulfilled") setDashboardInventory(results[2].value);
    else { setDashboardInventory(null); failed += 1; }
    if (results[3].status === "fulfilled") setDashboardLowStock(results[3].value);
    else { setDashboardLowStock(null); failed += 1; }
    if (results[4].status === "fulfilled") setDashboardMovements(results[4].value);
    else { setDashboardMovements(null); failed += 1; }
    setDashboardError(failed ? `${failed} بخش از خلاصه عملیاتی بارگذاری نشد؛ جزئیات را در گزارش‌ها بررسی کنید.` : null);
    setDashboardLoading(false);
  }, []);

  useEffect(() => {
    if (active === "home") void refreshDashboard();
  }, [active, refreshDashboard]);

  const concernsText = useMemo(() => concerns.join(", "), [concerns]);

  useEffect(() => {
    if (active !== "consult" || !caseId || !token) return;
    let cancelled = false;
    getCaseConsultation(caseId, token).then(({ consultation_context }) => {
      if (cancelled || !consultation_context) return;
      setAffectedAreas(consultation_context.affected_areas.join(", "));
      setSymptomDuration(consultation_context.duration ?? "");
      setSymptomSeverity(consultation_context.severity ?? "");
      setAggravatingFactors(consultation_context.aggravating_factors.join(", "));
      setCurrentProducts(consultation_context.current_products.join(", "));
      setNote(consultation_context.notes ?? "");
    }).catch(() => {
      // A missing/older consultation payload must not block the intake form.
    });
    return () => { cancelled = true; };
  }, [active, caseId, token]);

  function toggleIn(list: string[], value: string, setter: (v: string[]) => void) {
    setter(list.includes(value) ? list.filter((x) => x !== value) : [...list, value]);
  }

  function formatOperatorProfileValue(value: unknown, depth = 0): string {
    if (value === null || value === undefined || value === "") return "";
    const valueLabels: Record<string, string> = {
      CUSTOMER: "اظهار مشتری", OPERATOR_OBSERVATION: "مشاهده اپراتور",
      DOCUMENT: "مدرک ارائه‌شده", PHYSICIAN_DIAGNOSIS: "تشخیص ثبت‌شده پزشک",
      CLEANSING_GEL: "ژل شست‌وشو", MICELLAR: "میسلار", TONER: "تونر",
      HYDRATING_MOISTURIZER: "مرطوب‌کننده / آبرسان", SUNSCREEN: "ضدآفتاب",
      BRIGHTENING_SPOT: "ضدلک / روشن‌کننده", ANTI_ACNE: "ضدجوش",
      EXFOLIANT: "لایه‌بردار", SERUM_TREATMENT: "سرم / درمان هدفمند",
      OTHER_SKIN: "سایر محصولات پوستی", TREATMENT: "درمان / اقدام کلینیکی",
      SCHEDULED: "برنامه‌ریزی‌شده", COMPLETED: "انجام‌شده", CANCELLED: "لغوشده",
      VERIFIED: "بررسی و تأیید شده", PARTIAL: "اطلاعات ناقص", UNKNOWN: "نامشخص",
      ACTIVE: "هنوز وجود دارد", IMPROVING: "در حال بهبود", RESOLVED: "برطرف شده", RECURRING: "عودکننده / دوره‌ای",
      PENDING: "در انتظار بررسی", CONFLICT: "دارای تعارض",
      SKIN: "مشاوره پوست", OPEN: "مراجعه عمومی",
    };
    if (typeof value === "string") {
      const trimmed = value.trim();
      if (depth < 5 && (trimmed.startsWith("{") || trimmed.startsWith("["))) {
        try {
          const parsed = JSON.parse(trimmed);
          if (parsed && typeof parsed === "object") return formatOperatorProfileValue(parsed, depth + 1);
        } catch {
          return "یادداشت ساختاریافته قدیمی با قالب ناسازگار، برای حفظ سابقه نگهداری شده است.";
        }
      }
      if (valueLabels[trimmed]) return valueLabels[trimmed];
      if (/^[A-Z][A-Z0-9_]*$/.test(trimmed)) return "ثبت‌شده";
      return value.replace(/[0-9]/g, (digit) => "۰۱۲۳۴۵۶۷۸۹"[Number(digit)]);
    }
    if (typeof value === "number") return new Intl.NumberFormat("fa-IR").format(value);
    if (typeof value === "boolean") return value ? "بله" : "خیر";
    if (Array.isArray(value)) return value.map((item) => formatOperatorProfileValue(item, depth + 1)).filter(Boolean).map((item) => "• " + item).join("\n");
    if (typeof value === "object" && depth < 5) {
      const labels: Record<string, string> = {
        basic_identity: "اطلاعات هویتی", name: "نام", family_name: "نام خانوادگی", mobile: "شماره موبایل",
        skin_type: "نوع پوست", dehydration: "کم‌آبی", oiliness: "میزان چربی",
        hair_baseline: "مشخصات پایه مو", hair_texture: "حالت مو", hair_density: "تراکم مو", hair_porosity: "تخلخل مو",
        hair_condition: "وضعیت ساقه مو", hair_color_history: "وضعیت رنگ و دکلره", chemical_treatments: "سابقه اقدامات شیمیایی", heat_styling: "استفاده از حرارت", hair_notes: "یادداشت مو",
        scalp_baseline: "مشخصات پوست سر", scalp_type: "نوع پوست سر", scalp_flaking: "پوسته‌ریزی", scalp_itching: "خارش", scalp_redness: "قرمزی پوست سر",
        scalp_wash_frequency: "دفعات شست‌وشو", scalp_sensitivity: "حساسیت پوست سر", scalp_notes: "یادداشت پوست سر",
        sensitivity: "حساسیت", barrier: "وضعیت سد دفاعی", notes: "توضیحات تکمیلی",
        skin_baseline: "مشخصات پایه پوست", skin_concerns: "مشکلات و نشانه‌های پوستی",
        medical_history: "سوابق و محدودیت‌های مرتبط", current_routine: "روتین فعلی",
        previous_products_treatments: "محصولات و درمان‌های قبلی",
        lifestyle_environment: "سبک زندگی و محیط", goals_preferences: "اهداف و ترجیحات",
        photos_documents: "یادداشت تصاویر و مدارک", consultations_followups: "مشاوره و پیگیری",
        data_governance: "وضعیت تکمیل اطلاعات", title: "موضوع", areas: "محل درگیری",
        onset: "زمان شروع", duration: "مدت", course: "روند تغییر",
        severity: "شدت از نگاه مشتری", priority: "اولویت از نگاه مشتری",
        symptoms: "علائم همراه", triggers: "عوامل تشدیدکننده احتمالی",
        reliefs: "عوامل تسکین‌دهنده از نگاه مشتری", time_pattern: "زمان یا موقعیت بروز",
        impact: "اثر بر زندگی روزمره", customer_description: "شرح مشتری",
        operator_observation: "مشاهده اپراتور", information_source: "منشأ اطلاعات",
        product_categories_to_review: "دسته‌های محصول برای بررسی",
        product_features_to_check: "ویژگی‌های محصول برای بررسی",
        product_name: "نام دقیق محصول", brand: "برند", category: "دسته محصول",
        frequency: "دفعات مصرف", usage_duration: "مدت مصرف", response: "نتیجه از نگاه مشتری",
        reaction: "واکنش پوست", purpose: "هدف مصرف", active_ingredients: "ترکیبات مؤثره درج‌شده",
        used_as_directed: "مصرف طبق دستور محصول", spf_label: "عدد SPF روی بسته",
        reapplication: "تمدید ضدآفتاب", after_cleanse: "حس پوست پس از پاک‌سازی",
        finish: "بافت و نمای نهایی محصول", white_cast: "سفیدک روی پوست",
        eye_sting: "سوزش اطراف چشم", package_size: "حجم یا وزن محصول",
        appearance: "ظاهر لک", sun_relation: "ارتباط گزارش‌شده با آفتاب",
        acne_type: "نوع ضایعه یا جوش", dryness_pattern: "الگوی خشکی یا حساسیت",
        medications: "داروهای مرتبط", allergies: "حساسیت‌ها و واکنش‌ها",
        diagnosed_conditions: "سوابق تشخیص‌داده‌شده", procedures: "اقدامات پوستی اخیر",
        sun_exposure: "مواجهه با آفتاب", sunscreen_use: "دفعات استفاده از ضدآفتاب",
        sunscreen_reapply: "تمدید ضدآفتاب", cleansing_habit: "عادت پاک‌سازی",
        work_exposure: "شرایط محیط کار", makeup_use: "میزان استفاده از آرایش",
        makeup_removal: "روش پاک‌کردن آرایش", sweat_exercise: "تعریق و فعالیت بدنی",
        climate: "شرایط آب‌وهوایی", sleep_stress: "خواب و استرس",
        shaving_hair_removal: "اصلاح و اپیلاسیون", main_goal: "هدف اصلی",
        budget: "محدوده بودجه", texture: "بافت ترجیحی", fragrance: "ترجیح درباره عطر",
        routine_complexity: "میزان سادگی روتین", intake_channel: "روش دریافت اطلاعات",
        completion_status: "وضعیت تکمیل پرسشنامه", status: "وضعیت فعلی مشکل",
        recorded_at: "تاریخ ثبت مشکل", last_updated_at: "آخرین ویرایش", last_confirmed_at: "آخرین تأیید",
      };
      return Object.entries(value as Record<string, unknown>).map(([key, item]) => {
        if (key === "id" || key.endsWith("_id")) return "";
        const dateValue = typeof item === "string" && /(?:_at|_date)$/.test(key) ? new Date(item) : null;
        const formatted = dateValue && !Number.isNaN(dateValue.getTime())
          ? new Intl.DateTimeFormat("fa-IR", { dateStyle: "medium", timeStyle: "short" }).format(dateValue)
          : formatOperatorProfileValue(item, depth + 1);
        return formatted ? (labels[key] ?? "سایر اطلاعات") + ": " + formatted : "";
      }).filter(Boolean).join("\n");
    }
    return "";
  }
  async function applyConsultationCustomerProfile(customer: CustomerSearchResult, operatorToken: string) {
    const loaded = await getOperatorCustomerProfile(customer.customer_id, operatorToken);
    const values: Record<string, string> = {};
    for (const section of CUSTOMER_PROFILE_SECTIONS) {
      values[section.key] = formatOperatorProfileValue(loaded.profile.current?.[section.key]);
    }
    setConsultationProfileValues(values);
    setConsultationProfileLoaded(true);
    setConsultationCustomerId(customer.customer_id);
    setName(customer.name ?? "");
    setFamilyName(customer.family_name ?? "");
    setMobile(customer.mobile ?? "");
    setConsultationGuest(false);
    const populated = Object.values(values).filter((value) => value.trim()).length;
    setStatusMsg(populated
      ? "پرونده دائمی بازیابی شد؛ سوابق قبلی را مرور کن و وضعیت امروز را جداگانه ثبت کن."
      : "مشتری شناسایی شد، اما هنوز اطلاعاتی در پروفایل دائمی ثبت نشده است.");
    return populated;
  }

  async function loadConsultationCustomerProfile() {
    setError(null);
    setStatusMsg(null);
    if (!mobile.trim() && !familyName.trim()) {
      setError("برای بازیابی پرونده، شماره موبایل یا نام خانوادگی را وارد کن.");
      return;
    }
    if (mobile.trim()) {
      const digits = mobile.replace(/[۰-۹٠-٩]/g, (digit) => {
        const fa = "۰۱۲۳۴۵۶۷۸۹", ar = "٠١٢٣٤٥٦٧٨٩";
        const f = fa.indexOf(digit);
        return String(f >= 0 ? f : ar.indexOf(digit));
      }).replace(/\D/g, "");
      if (digits.length !== 11 || !digits.startsWith("09")) {
        setError("شماره موبایل باید دقیقاً ۱۱ رقم و با ۰۹ شروع شود.");
        return;
      }
    }
    setConsultationProfileBusy(true);
    setConsultationProfileReviewed(false);
    setConsultationCustomerMatches([]);
    try {
      const operatorToken = await ensureProductSession();
      if (!operatorToken) throw new Error("نشست اپراتور برای بازیابی پرونده در دسترس نیست.");
      const match = await searchOperatorCustomer({
        mobile: mobile.trim() || undefined,
        familyName: familyName.trim() || undefined,
      }, operatorToken);
      if (match.duplicate_mobile) {
        throw new Error("این شماره موبایل در چند پرونده تکرار شده است؛ ابتدا باید تعارض شماره‌ها برطرف شود.");
      } else if (match.found && match.customer) {
        await applyConsultationCustomerProfile(match.customer, operatorToken);
      } else if (match.matches?.length) {
        setConsultationCustomerMatches(match.matches);
        setConsultationProfileValues({});
        setConsultationProfileLoaded(false);
        setStatusMsg("چند مشتری با این نام پیدا شد. پرونده درست را انتخاب کن.");
      } else {
        setConsultationProfileValues({});
        setConsultationProfileLoaded(false);
        setConsultationCustomerId(null);
        setStatusMsg("پرونده‌ای پیدا نشد؛ در صورت جدید بودن مشتری، مشاوره جدید ایجاد می‌شود.");
      }
    } catch (err) {
      setConsultationProfileValues({});
      setConsultationProfileLoaded(false);
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setConsultationProfileBusy(false);
    }
  }

  async function searchPreviousCustomers() {
    setError(null);
    setStatusMsg(null);
    const requestId = ++customerSearchRequestId.current;
    const query = customerSearch.trim();
    if (!query) {
      setCustomerSearchResults([]);
      setCustomerSearchBusy(false);
      return;
    }
    setCustomerSearchBusy(true);
    try {
      const operatorToken = await ensureProductSession();
      if (!operatorToken) throw new Error("نشست جست‌وجوی مشتری در دسترس نیست.");
      const found = await searchCustomers(query, operatorToken);
      if (requestId === customerSearchRequestId.current) setCustomerSearchResults(Array.isArray(found) ? found : []);
    } catch (err) {
      if (requestId === customerSearchRequestId.current) {
        setCustomerSearchResults([]);
        setError(err instanceof Error ? err.message : String(err));
      }
    } finally {
      if (requestId === customerSearchRequestId.current) setCustomerSearchBusy(false);
    }
  }

  async function searchSaleCustomers() {
    setStatusMsg(null);
    const requestId = ++customerSearchRequestId.current;
    const query = saleCustomerSearch.trim();
    if (!query) {
      setCustomerSearchResults([]);
      setCustomerSearchBusy(false);
      setError("برای اتصال طرف‌حساب، نام خانوادگی را وارد کنید.");
      return;
    }
    setError(null);
    setCustomerSearchBusy(true);
    try {
      const operatorToken = await ensureProductSession();
      if (!operatorToken) throw new Error("نشست مدیر برای جست‌وجوی مشتری در دسترس نیست.");
      const found = await searchCustomers(query, operatorToken);
      if (requestId === customerSearchRequestId.current) {
        setCustomerSearchResults(Array.isArray(found) ? found : []);
        if (!Array.isArray(found) || found.length === 0) setStatusMsg("مشتری مطابق جست‌وجو پیدا نشد؛ فروش مستقیم همچنان ممکن است.");
      }
    } catch (err) {
      if (requestId === customerSearchRequestId.current) {
        setCustomerSearchResults([]);
        setError(err instanceof Error ? err.message : String(err));
      }
    } finally {
      if (requestId === customerSearchRequestId.current) setCustomerSearchBusy(false);
    }
  }

  function chooseSaleCustomer(customer: CustomerSearchResult) {
    setSaleCustomerId(customer.customer_id);
    setSaleCustomerLabel(customer.family_name?.trim() || customer.customer_id);
    setCustomerSearchResults([]);
    setSaleCustomerSearch("");
    setError(null);
    setStatusMsg("طرف‌حساب فقط به این فاکتور متصل شد؛ مشاوره شروع نشد.");
  }

  async function selectPreviousCustomer(customer: CustomerSearchResult) {
    setError(null);
    setStatusMsg(null);
    setBusy(true);
    try {
      const pair = await pilotToken({ customer_id: customer.customer_id });
      sessionStorage.setItem("hbi_access_token", pair.access_token);
      sessionStorage.setItem("hbi_refresh_token", pair.refresh_token);
      sessionStorage.setItem("hbi_customer_id", customer.customer_id);
      sessionStorage.removeItem("hbi_case_id");
      setToken(pair.access_token);
      setCustomerId(customer.customer_id);
      setCaseId(null);
      setName(customer.name ?? "");
      setFamilyName(customer.family_name ?? "");
      setMobile(customer.mobile ?? "");
    setConsultationGuest(false);
      setConsultationCustomerId(customer.customer_id);
      setConcerns(customer.concerns ? customer.concerns.split(",").map((x) => x.trim()).filter(Boolean) : []);
      setSkin(customer.skin_profile ? customer.skin_profile.split(",").map((x) => x.trim()).filter(Boolean) : []);
      setNote("");
    setAffectedAreas("");
    setSymptomDuration("");
    setSymptomSeverity("");
    setAggravatingFactors("");
    setCurrentProducts("");
      setConsultationProfileValues({});
      setConsultationProfileLoaded(false);
      setConsultationProfileReviewed(false);
      setRecs([]);
      setRecDone(false);
      setShowAllRecommendations(false);
      setSaleProductId("");
      setLastSale(null);
      const history = await listSalesByCustomer(customer.customer_id, pair.access_token);
      setPurchaseHistory(Array.isArray(history) ? history : []);
      // Load the permanent operator-owned profile alongside purchase history.
      // Profile retrieval is additive: a profile-service failure must not block consultation.
      try {
        const operatorToken = await ensureProductSession();
        if (operatorToken) {
          const savedProfile = await getOperatorCustomerProfile(customer.customer_id, operatorToken);
          const values: Record<string, string> = {};
          for (const section of CUSTOMER_PROFILE_SECTIONS) {
            const value = savedProfile.profile.current?.[section.key];
            values[section.key] = formatOperatorProfileValue(value);
          }
          setConsultationProfileValues(values);
          setConsultationProfileLoaded(true);
        }
      } catch {
        // Keep the customer and purchase history usable if profile retrieval is unavailable.
      }
      setStatusMsg(`مشتری انتخاب شد؛ ${history.length} خرید قبلی بارگذاری شد و پرونده دائمی برای مرور در فرم مشاوره آماده است.`);
      setCustomerSearchResults([]);
      setActive("previous");
      setPageView("content");
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setBusy(false);
    }
  }

  function go(panel: Panel) {
    // Customer search results are shared by the customer-history and optional
    // sale-account selectors. Never carry matches from one context into the other.
    if (panel === "sales" || panel === "previous") {
      customerSearchRequestId.current += 1;
      setCustomerSearchResults([]);
      setCustomerSearchBusy(false);
      setCustomerSearch("");
      setSaleCustomerSearch("");
    }
    setActive(panel);
    setPageView("content");
    setError(null);
    setStatusMsg(null);
  }

  function openMainSection(next: MainSection) {
    setReturnToDashboard(false);
    setReturnToCatalog(false);
    setMainSection(next);
    setError(null);
    setStatusMsg(null);
    if (next === "home") {
      setActive("home");
      setPageView("content");
    } else {
      setPageView("section");
    }
  }

  function backToNavigation() {
    setError(null);
    if (returnToDashboard) {
      setReturnToDashboard(false);
      setActive("home");
      setPageView("content");
      return;
    }
    if (returnToCatalog) {
      setReturnToCatalog(false);
      setActive("catalog");
      setPageView("content");
      return;
    }
    setPageView(mainSection === "home" ? "main" : "section");
  }

  async function ensureSession(displayName: string, concernsForGuest: string, existingCustomerId?: string) {
    let currentToken = token;
    const activeCustomerId = sessionStorage.getItem("hbi_customer_id");
    if (!currentToken || (existingCustomerId && activeCustomerId !== existingCustomerId)) {
      let targetCustomerId = existingCustomerId;
      if (!targetCustomerId) {
        const guest = (await createGuest({
          name: displayName,
          concerns: concernsForGuest || undefined,
        })) as { customer_id?: string };
        if (!guest?.customer_id) throw new Error("ایجاد پرونده مشتری ناموفق بود.");
        targetCustomerId = guest.customer_id;
      }
      sessionStorage.setItem("hbi_customer_id", targetCustomerId);
      setCustomerId(targetCustomerId);
      const pair = await pilotToken({ customer_id: targetCustomerId } as PilotTokenRequest);
      sessionStorage.setItem("hbi_access_token", pair.access_token);
      sessionStorage.setItem("hbi_refresh_token", pair.refresh_token);
      currentToken = pair.access_token;
      setToken(currentToken);
    }
    return currentToken as string;
  }

  async function ensureProductSession(): Promise<string | null> {
    const cached = sessionStorage.getItem("hbi_operator_access_token");
    if (cached) return cached;
    const pair = await pilotOperatorToken();
    sessionStorage.setItem("hbi_operator_access_token", pair.access_token);
    return pair.access_token;
  }

  async function ensureReviewSession(): Promise<string | null> {
    const cached = sessionStorage.getItem("hbi_po_access_token");
    if (cached) return cached;
    const pair = await pilotPoToken();
    sessionStorage.setItem("hbi_po_access_token", pair.access_token);
    return pair.access_token;
  }

  async function loadActiveCustomerProfile() {
    if (!token || !customerId) return;
    try {
      const profile = (await getCustomerById(customerId, token)) as { name?: string; family_name?: string | null; mobile?: string | null; concerns?: string | null; skin_profile?: string | null };
      if (profile.name) setName(profile.name);
      if (profile.family_name) setFamilyName(profile.family_name);
      if (profile.mobile) {
        setMobile(profile.mobile);
      }
      if (profile.concerns) {
        const saved = profile.concerns.split(",").map((x) => x.trim()).filter(Boolean);
        setConcerns((prev) => prev.length ? prev : CONCERN_OPTIONS.filter((x) => saved.includes(x.value)).map((x) => x.value));
      }
      if (profile.skin_profile) {
        setSkin((prev) => prev.length ? prev : profile.skin_profile!.split(",").map((x) => x.trim()).filter(Boolean));
      }
    } catch {
      // The active session remains usable even if profile hydration fails.
    }
  }

  useEffect(() => {
    void loadActiveCustomerProfile();
  }, [token, customerId]);

  useEffect(() => {
    if (active !== "results") return;
    const storedCaseId = sessionStorage.getItem("hbi_case_id");
    if (storedCaseId && storedCaseId !== caseId) setCaseId(storedCaseId);
    if (!token || !storedCaseId) {
      setRecs([]);
      setRecDone(false);
      return;
    }
    let cancelled = false;
    void (async () => {
      try {
        // Customer-visible recommendations are authoritative for the results view.
        const publicList = await listRecommendationsByCase(storedCaseId, token);
        if (cancelled) return;
        setRecs(Array.isArray(publicList) ? publicList : []);
        setRecDone(true);

        // Operator evaluations are optional enrichment; failures must preserve public results.
        try {
          const operatorToken = await ensureProductSession();
          if (!operatorToken) return;
          const evaluations = await listInternalEvaluationsByCase(storedCaseId, operatorToken);
          if (cancelled) return;
          if (Array.isArray(evaluations)) setRecs(evaluations);
        } catch {
          // Keep the customer-visible list when operator access is unavailable.
        }
      } catch {
        if (cancelled) return;
        setRecs([]);
        setRecDone(false);
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [active, token, caseId]);

  async function saveActiveProfile() {
    setError(null);
    setStatusMsg(null);
    if (!name.trim()) return setError("نام مشتری الزامی است.");
    if (!consultationGuest && !mobile.trim() && !(consultationCustomerId ?? customerId)) return setError("برای ثبت مشتری جدید، شماره موبایل ۱۱ رقمی لازم است؛ برای مشتری قبلی با نام خانوادگی جست‌وجو کن یا در صورت نداشتن شماره، پرونده مهمان را فعال کن.");
    if (consultationGuest && mobile.trim()) return setError("برای پرونده مهمان، شماره موبایل را خالی بگذار.");
    if (mobile.trim()) {
      const digits = mobile.replace(/[۰-۹٠-٩]/g, (digit) => { const fa = "۰۱۲۳۴۵۶۷۸۹", ar = "٠١٢٣٤٥٦٧٨٩"; const f = fa.indexOf(digit); return String(f >= 0 ? f : ar.indexOf(digit)); }).replace(/\D/g, "");
      if (digits.length !== 11 || !digits.startsWith("09")) return setError("شماره موبایل باید دقیقاً ۱۱ رقم و با ۰۹ شروع شود.");
    }
    setProfileSaving(true);
    try {
      const currentToken = await ensureSession(name.trim(), concernsText, consultationCustomerId ?? customerId ?? undefined);
      const intake = (await customerIntake({
        name: name.trim(),
        family_name: familyName.trim() || undefined,
        mobile: mobile.trim() || undefined,
        concerns: concernsText || undefined,
        skin_profile: skin.length ? skin.join(",") : undefined,
        guest: consultationGuest,
        open_case: false,
      } as CustomerIntakeRequest, currentToken)) as { customer?: { customer_id?: string } };
      const resolvedId = intake?.customer?.customer_id ?? sessionStorage.getItem("hbi_customer_id");
      if (resolvedId) {
        sessionStorage.setItem("hbi_customer_id", resolvedId);
        setCustomerId(resolvedId);
      }
      sessionStorage.setItem("hbi_concerns", concernsText);
      setStatusMsg("پروفایل مشتری فعال ذخیره شد. برای اتصال مشتری به فروش، او را جداگانه در فرم فروش انتخاب کنید.");
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setProfileSaving(false);
    }
  }

  function startNewCustomer() {
    ["hbi_access_token", "hbi_refresh_token", "hbi_customer_id", "hbi_case_id", "hbi_concerns"].forEach((k) => sessionStorage.removeItem(k));
    setConsultationProfileValues({});
    setConsultationProfileLoaded(false);
    setConsultationProfileReviewed(false);
    setToken(null);
    setCustomerId(null);
    setCaseId(null);
    setName("");
    setFamilyName("");
    setMobile("");
    setConsultationGuest(false);
    setConsultationCustomerId(null);
    setConsultationCustomerMatches([]);
    setConsultationLine("SKIN");
    setConcerns([]);
    setSkin([]);
    setNote("");
    setRecs([]);
    setRecDone(false);
    setPurchaseHistory([]);
    setStatusMsg("مشتری جدید آماده ثبت است. نشست محصولات/اپراتور دست‌نخورده باقی ماند.");
    setActive("profile");
  }

  async function runFullFlow(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setStatusMsg(null);
    setRecDone(false);
    setRecs([]);
    setShowAllRecommendations(false);
    if (!name.trim()) return setError("نام مشتری الزامی است.");
    if (!consultationGuest && !mobile.trim() && !familyName.trim() && !(consultationCustomerId ?? customerId)) return setError("شماره موبایل یا نام خانوادگی مشتری را وارد کن؛ برای مراجعه بدون شماره، پرونده مهمان را فعال کن.");
    if (consultationGuest && mobile.trim()) return setError("برای پرونده مهمان، شماره موبایل را خالی بگذار.");
    if (mobile.trim()) {
      const digits = mobile.replace(/[۰-۹٠-٩]/g, (digit) => { const fa = "۰۱۲۳۴۵۶۷۸۹", ar = "٠١٢٣٤٥٦٧٨٩"; const f = fa.indexOf(digit); return String(f >= 0 ? f : ar.indexOf(digit)); }).replace(/\D/g, "");
      if (digits.length !== 11 || !digits.startsWith("09")) return setError("شماره موبایل باید دقیقاً ۱۱ رقم و با ۰۹ شروع شود.");
    }
    if (!consultationLine) return setError("ابتدا لاین مشاوره را انتخاب کنید.");
    if (!concernsText) return setError("حداقل یک موضوع مشاوره را انتخاب کنید.");
    if (consultationProfileLoaded && Object.values(consultationProfileValues).some((value) => value.trim()) && !consultationProfileReviewed) {
      return setError("پرونده قبلی مشتری را مرور و تأیید کنید؛ سپس مشاوره را ثبت کنید.");
    }
    setBusy(true);
    try {
      // Resolve an existing record first; never create a second customer for an already-used mobile.
      let targetCustomerId = consultationCustomerId ?? customerId ?? undefined;
      let resolvedFamilyName = familyName.trim();
      let resolvedMobile = mobile.trim();
      if (!consultationGuest && !targetCustomerId && (resolvedMobile || resolvedFamilyName)) {
        const operatorToken = await ensureProductSession();
        if (!operatorToken) throw new Error("نشست اپراتور برای شناسایی مشتری در دسترس نیست.");
        const match = await searchOperatorCustomer({
          mobile: resolvedMobile || undefined,
          familyName: resolvedFamilyName || undefined,
        }, operatorToken);
        if (match.duplicate_mobile) {
          throw new Error("این شماره موبایل در چند پرونده تکرار شده است؛ برای جلوگیری از ثبت روی مشتری اشتباه، ابتدا تعارض را برطرف کن.");
        } else if (match.found && match.customer) {
          targetCustomerId = match.customer.customer_id;
          resolvedFamilyName = resolvedFamilyName || match.customer.family_name || "";
          resolvedMobile = resolvedMobile || match.customer.mobile || "";
          const populated = await applyConsultationCustomerProfile(match.customer, operatorToken);
          if (populated > 0) {
            throw new Error("پرونده قبلی مشتری بازیابی شد. ابتدا خلاصه سوابق را مرور و تأیید کن، سپس ثبت مشاوره را دوباره اجرا کن.");
          }
        } else if (match.matches?.length) {
          setConsultationCustomerMatches(match.matches);
          throw new Error("چند مشتری با این مشخصات پیدا شد. ابتدا پرونده درست را از فهرست انتخاب کن.");
        }
      }
      if (!consultationGuest && !targetCustomerId && !resolvedMobile) throw new Error("مشتری جدید باید شماره موبایل ۱۱ رقمی داشته باشد؛ برای مراجعه بدون شماره، پرونده مهمان را انتخاب کن.");
      const currentToken = await ensureSession(name.trim(), "", targetCustomerId);
      sessionStorage.setItem("hbi_concerns", concernsText);
      const intake = (await customerIntake(
        {
          name: name.trim(),
          family_name: resolvedFamilyName || undefined,
          mobile: resolvedMobile || undefined,
          concerns: concernsText,
          skin_profile: skin.length ? skin.join(",") : undefined,
          case_type: consultationLine,
          guest: consultationGuest,
          open_case: true,
        } as CustomerIntakeRequest,
        currentToken
      )) as { case?: { case_id?: string }; customer?: { customer_id?: string } };
      if (intake?.customer?.customer_id) {
        sessionStorage.setItem("hbi_customer_id", intake.customer.customer_id);
        setCustomerId(intake.customer.customer_id);
      }
      const newCaseId = intake?.case?.case_id;
      if (!newCaseId) throw new Error("پرونده مشاوره ساخته نشد.");
      sessionStorage.setItem("hbi_case_id", newCaseId);
      setCaseId(newCaseId);
      const consultationContext: SkinConsultationContext = {
        affected_areas: affectedAreas.split(/[،,\n]/).map((value) => value.trim()).filter(Boolean),
        duration: symptomDuration.trim() || null,
        severity: symptomSeverity === "" ? null : symptomSeverity,
        aggravating_factors: aggravatingFactors.split(/[،,\n]/).map((value) => value.trim()).filter(Boolean),
        current_products: currentProducts.split(/[،,\n]/).map((value) => value.trim()).filter(Boolean),
        notes: note.trim() || null,
      };
      await saveCaseConsultation(newCaseId, consultationContext, currentToken);
      setStatusMsg("اطلاعات مراجعه در پرونده ذخیره شد. در حال دریافت پیشنهاد…");
      // Every selected Need must first be captured as explicit Case-owned evidence.
      const nextQuestion = await getSkinNextQuestion(newCaseId, currentToken);
      if (nextQuestion.status !== "QUESTION_REQUIRED" || !nextQuestion.question) {
        throw new Error("سؤال ثبت شواهد مشاوره برای این پرونده در دسترس نیست.");
      }
      await answerSkinNextQuestion(
        newCaseId,
        nextQuestion.question.question_id,
        concerns,
        currentToken
      );
      const list = await generateRecommendations(
        {
          case_id: newCaseId,
          customer_profile: {
            concerns: concernsText,
            skin_profile: skin.join(",") || undefined,
            operator_notes: note.trim() || undefined,
          },
        },
        currentToken
      );
      const publicList = Array.isArray(list) ? list : [];
      const eligibleCount = publicList.filter(
        (r) => (r.eligibility_status ?? r.eligibility ?? "").trim().toUpperCase() === "ELIGIBLE"
      ).length;

      // Publish customer-visible results immediately; operator access is optional.
      setRecs(publicList);
      setShowAllRecommendations(false);
      setRecDone(true);
      setStatusMsg(eligibleCount ? `${eligibleCount} پیشنهاد واجد شرایط آماده است.` : "پیشنهاد واجد شرایطی با شواهد کافی یافت نشد.");
      setActive("results");

      try {
        const operatorToken = await ensureProductSession();
        if (operatorToken) {
          const evaluations = await listInternalEvaluationsByCase(newCaseId, operatorToken);
          if (Array.isArray(evaluations)) setRecs(evaluations);
        }
      } catch {
        // Operator enrichment must not fail a completed customer consultation.
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setBusy(false);
    }
  }

  function clearSession() {
    startNewCustomer();
    setStatusMsg("نشست مشتری پاک شد. نشست اپراتور محصولات حفظ شده است.");
  }

  useEffect(() => {
    if (!saleProductId) {
      setSalePrice(null);
      setSaleStock(null);
      return;
    }
    let cancelled = false;
    // Sale inventory reads use the Admin session, never a customer/pilot token.
    setSalePrice(null);
    setSaleFxRate(null);
    void Promise.resolve(sessionStorage.getItem("hbi_admin_access_token"))
      .then(async (adminToken) => {
        if (cancelled || !adminToken) throw new Error("برای دریافت قیمت و موجودی، نشست مدیر لازم است.");
        const [inv, fx] = await Promise.all([
          getInventoryByProduct(saleProductId, adminToken),
          getCurrentFx(),
        ]);
        if (fx.fx_rate_usd_to_irr == null) throw new Error("نرخ عملیاتی ارز در دسترس نیست؛ فروش متوقف شد.");
        if (inv.sale_price_usd == null) throw new Error("قیمت فروش دلاری محصول ثبت نشده است؛ فروش متوقف شد.");
        const priceToman = Math.round((inv.sale_price_usd * fx.fx_rate_usd_to_irr) / 10);
        return { inv, fxRate: fx.fx_rate_usd_to_irr, priceToman };
      })
      .then(({ inv, fxRate, priceToman }) => {
        if (cancelled) return;
        setSaleFxRate(fxRate);
        setSalePrice(priceToman);
        setSaleStock(Math.max(0, (inv.quantity_available ?? 0) - (inv.quantity_reserved ?? 0)));
      })
      .catch((err) => {
        if (cancelled) return;
        setSalePrice(null);
        setSaleFxRate(null);
        setSaleStock(null);
        setError(err instanceof Error ? err.message : String(err));
      });
    return () => {
      cancelled = true;
    };
  }, [saleProductId]);

  async function onSaleSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setStatusMsg(null);
    if (!sessionStorage.getItem("hbi_admin_access_token")) return setError("برای ثبت فروش ابتدا با حساب مدیر وارد شوید.");
    if (!saleProductId.trim()) return setError("محصول را انتخاب کنید.");
    if (saleQty < 1) return setError("تعداد نامعتبر است.");
    if (salePrice == null) return setError("قیمت فروش این محصول در دسترس نیست.");
    if (saleStock != null && saleQty > saleStock) return setError(`موجودی قابل فروش: ${saleStock}`);
    setSaleBusy(true);
    try {
      const fx = await getCurrentFx();
      if (fx.fx_rate_usd_to_irr == null) throw new Error("نرخ عملیاتی ارز در دسترس نیست؛ فروش متوقف شد.");
      const currentFxRate = fx.fx_rate_usd_to_irr;
      setSaleFxRate(currentFxRate);
      const adminToken = sessionStorage.getItem("hbi_admin_access_token");
      if (!adminToken) throw new Error("برای ثبت فروش ابتدا با حساب مدیر وارد شوید.");
      const sale = await createSale(
        {
          // Customer association is an explicit choice on this sale form, never session carry-over.
          customer_id: saleCustomerId,
          items: [{ product_id: saleProductId.trim(), quantity: saleQty }],
          fx_rate_usd_to_irr: currentFxRate,
        },
        adminToken
      );
      setLastSale(sale);
      setSaleProductId("");
      setSaleCustomerId(null);
      setSaleCustomerLabel(null);
      setStatusMsg(`فروش ثبت شد: ${sale.sale_id ?? "OK"}`);
      await refreshSalesTotal();
      try {
        if (!customerId || !token) return;
        const updatedHistory = await listSalesByCustomer(customerId, token);
        setPurchaseHistory(Array.isArray(updatedHistory) ? updatedHistory : []);
      } catch {
        // The sale is already committed; history refresh is best-effort.
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setSaleBusy(false);
    }
  }

  function formatExclusionReason(value: string | null | undefined) {
    const labels: Record<string, string> = {
      CRITICAL_PRODUCT_UNKNOWN: "اطلاعات حیاتی محصول نامشخص است",
      CRITICAL_CASE_UNKNOWN: "اطلاعات حیاتی پرونده نامشخص است",
      MEDICAL_CONTEXT_REVIEW_REQUIRED: "وجود زمینه پزشکی؛ نیازمند بررسی تخصصی",
      CLAIM_BOUNDARY_VIOLATION: "محدودیت ادعا نقض شده است",
      HIGH_CRITICAL_CONFLICT: "تعارض مهم یا بحرانی در شواهد",
      NO_CANONICAL_NEED: "نیاز استاندارد قابل تشخیص نیست",
      SKIN_CONSULTATION_EVIDENCE_MISSING: "شواهد مشاوره پوست کامل نیست",
      NO_APPROVED_EVIDENCE: "شواهد تأییدشده برای پیشنهاد وجود ندارد",
      INELIGIBLE_REASON_UNRESOLVED: "علت دقیق ردشدن نیازمند بررسی است",
    };
    const code = (value ?? "").trim();
    return (labels[code] ?? code) || "دلیل ثبت نشده";
  }

  function formatRecommendationStatus(value: string | null | undefined) {
    const normalized = (value ?? "").trim().toUpperCase();
    if (normalized === "ELIGIBLE") return "مناسب برای ادامه بررسی";
    if (normalized === "INELIGIBLE") return "برای این نیاز مناسب نیست";
    if (normalized === "READY") return "پیشنهاد آماده است";
    return value ?? "وضعیت مشخص نیست";
  }

  function formatRecommendationAvailability(value: string | null | undefined) {
    const normalized = (value ?? "").trim().toUpperCase();
    if (normalized === "AVAILABLE") return "موجود";
    if (normalized === "UNAVAILABLE") return "ناموجود";
    return value ?? "وضعیت موجودی مشخص نیست";
  }

  function formatMatchLevel(score: number | null | undefined) {
    if (score == null) return "ثبت نشده";
    if (score >= 0.8) return "بالا";
    if (score >= 0.5) return "متوسط";
    return "پایین";
  }

  function formatConfidenceLevel(score: number | null | undefined) {
    if (score == null) return "ثبت نشده";
    if (score >= 0.8) return "بالا";
    if (score >= 0.5) return "متوسط";
    return "محدود";
  }
  return (
    <div className="home-root pro-home">
      <header className="pro-header">
        <div className="pro-header-inner">
          <div className="pro-brand">
            <span className="pro-brand-mark">HBI</span>
            <div>
              <div className="pro-brand-title">گالری مقصودی</div>
              <div className="pro-brand-sub">هوش زیبایی و مراقبت · فضای کاری مدیر</div>
            </div>
          </div>
          <div className="pro-actions" style={{ alignItems: "center", justifyContent: "flex-end" }}>
            <Link className="pro-btn-secondary" to="/hair/specialist-preview">نمای متخصص رنگ مو</Link>
            {pageView !== "main" ? (
              <button type="button" className="pro-btn-secondary" onClick={() => { setError(null); setReturnToDashboard(false); setReturnToCatalog(false); setPageView("main"); }}>منوی اصلی</button>
            ) : null}
            {pageView === "content" && !(mainSection === "home" && active === "home" && !returnToDashboard) ? (
              <button type="button" className="pro-btn-secondary" onClick={backToNavigation}>
                {returnToDashboard ? "بازگشت به داشبورد" : returnToCatalog ? "بازگشت به فهرست محصولات" : mainSection === "home" ? "بازگشت به منوی اصلی" : "بازگشت به بخش"}
              </button>
            ) : null}
          </div>
        </div>
      </header>

      <main className="pro-main">
        {pageView === "content" ? (
        <div className="pro-status-bar">
          <span className={sessionStorage.getItem("hbi_admin_access_token") ? "dot on" : "dot"} />
          <span>{sessionStorage.getItem("hbi_admin_access_token") ? "نشست مدیر فعال" : "نشست مدیر ندارد"}</span>
          <span className="sep">|</span>
          <span>مشتری: {customerId ?? "—"}</span>
          <span className="sep">|</span>
          <span>پرونده: {caseId ?? "—"}</span>
          {statusMsg ? (
            <>
              <span className="sep">|</span>
              <span className="pro-status-msg">{statusMsg}</span>
            </>
          ) : null}
        </div>
        ) : null}

        {error ? (
          <div className="pro-alert" role="alert">
            {error}
          </div>
        ) : null}

        {pageView === "main" && (
          <section className="pro-panel" aria-labelledby="main-menu-title">
            <h1 id="main-menu-title">فضای کاری مدیر</h1>
            <p className="pro-lead">یک حوزه را انتخاب کنید. زیرمنوها فقط پس از ورود به همان حوزه نمایش داده می‌شوند.</p>
            <div className="pro-product-grid">
              <article className="pro-product-card"><h2>خانه و داشبورد</h2><p className="pro-muted">نمای کلی عملیات و هشدارهای قابل اقدام.</p><button type="button" className="pro-btn-primary" onClick={() => openMainSection("home")}>بازکردن داشبورد</button></article>
              <article className="pro-product-card"><h2>مشتریان</h2><p className="pro-muted">پروفایل، جست‌وجو و سابقهٔ خرید مشتری.</p><button type="button" className="pro-btn-primary" onClick={() => openMainSection("customers")}>ورود به مشتریان</button></article>
              <article className="pro-product-card"><h2>مشاوره</h2><p className="pro-muted">ثبت مسئله، بررسی نیاز و مشاهده پیشنهادهای واجد شرایط.</p><button type="button" className="pro-btn-primary" onClick={() => openMainSection("consultation")}>ورود به مشاوره</button></article>
              <article className="pro-product-card"><h2>فروش</h2><p className="pro-muted">ثبت فروش؛ مشاوره پیش‌نیاز فروش مستقیم نیست.</p><button type="button" className="pro-btn-primary" onClick={() => openMainSection("sales")}>ورود به فروش</button></article>
              <article className="pro-product-card"><h2>مدیریت محصولات</h2><p className="pro-muted">فهرست کالاها نقطهٔ شروع است؛ ورود، تکمیل ویژگی‌ها و پروندهٔ همان محصول در یک جریان واحد — جدا از ورود فیزیکی موجودی.</p><button type="button" className="pro-btn-primary" onClick={() => openMainSection("products")}>ورود به مدیریت محصولات</button></article>
              <article className="pro-product-card"><h2>کالا و موجودی</h2><p className="pro-muted">عملیات انبار و گردش موجودی؛ تعریف و تکمیل مشخصات محصول در «مدیریت محصولات» انجام می‌شود.</p><button type="button" className="pro-btn-primary" onClick={() => openMainSection("inventory")}>ورود به کالا و موجودی</button></article>
              <article className="pro-product-card"><h2>خرید</h2><p className="pro-muted">جریان تأمین و ورود فیزیکی موجودی؛ مشخصات محصول اینجا تعریف نمی‌شود. Stock-In طبق Backend فقط برای محصول تأییدشده مجاز است.</p><button type="button" className="pro-btn-primary" onClick={() => openMainSection("purchases")}>ورود به خرید</button></article>
              <article className="pro-product-card"><h2>حسابداری و گزارش‌ها</h2><p className="pro-muted">گزارش فروش و مالی؛ گزارش موجودی و گردش کالا در بخش «کالا و موجودی» قرار دارد.</p><button type="button" className="pro-btn-primary" onClick={() => openMainSection("reports")}>ورود به حسابداری و گزارش‌ها</button></article>
              <article className="pro-product-card"><h2>دانشنامه</h2><p className="pro-muted">دسترسی مرکزی به دانش پوست، مو، ادکلن، رنگ مو، آرایش، ابزار و سایر موضوعات.</p><button type="button" className="pro-btn-primary" onClick={() => openMainSection("encyclopedia")}>ورود به دانشنامه</button></article>
            </div>
          </section>
        )}

        {pageView === "section" && (
          <section className="pro-panel" aria-labelledby="section-menu-title">
            <div className="pro-section-head">
              <h1 id="section-menu-title">{({
                customers: "مشتریان", consultation: "مشاوره", sales: "فروش",
                products: "مدیریت محصولات", inventory: "کالا و موجودی", purchases: "خرید",
                reports: "حسابداری و گزارش‌ها", home: "خانه و داشبورد", encyclopedia: "دانشنامه", "skin-knowledge": "دانش پوست",
              } as Record<MainSection, string>)[mainSection]}</h1>
            </div>
            <p className="pro-lead">{mainSection === "skin-knowledge" ? "ویژگی محصولات پوستی و مشکلات پوستی دو مرجع مستقل‌اند؛ رابطهٔ مستند میان آن‌ها فقط از ProductProblemLink موجود پیروی می‌کند. این صفحه صرفاً مسیر دسترسی را سامان می‌دهد و داده‌ها را تکثیر نمی‌کند." : "فقط عملیات مربوط به این حوزه در این صفحه قرار دارد."}</p>
            <div className="pro-product-grid">
              {mainSection === "customers" ? <>
                <article className="pro-product-card"><h2>جست‌وجو و سابقه</h2><p className="pro-muted">یافتن مشتری و مشاهدهٔ سابقهٔ خرید.</p><button type="button" className="pro-btn-primary" onClick={() => go("previous")}>بازکردن جست‌وجوی مشتری</button></article>
                <article className="pro-product-card"><h2>پروفایل مشتری</h2><p className="pro-muted">ثبت یا تکمیل اطلاعات مشتری.</p><button type="button" className="pro-btn-primary" onClick={() => go("profile")}>بازکردن پروفایل مشتری</button></article>
              </> : null}
              {mainSection === "consultation" ? <>
                <article className="pro-product-card"><h2>مشاوره جدید</h2><p className="pro-muted">ثبت واقعیت مراجعه و مسئلهٔ مشتری.</p><button type="button" className="pro-btn-primary" onClick={() => go("consult")}>شروع مشاوره</button></article>
                <article className="pro-product-card"><h2>نتایج مشاوره جاری</h2><p className="pro-muted">مشاهده نتایج تولیدشده در همین نشست؛ تاریخچه و ثبت تصمیم نهایی اپراتور در این مسیر هنوز در دسترس نیست.</p><button type="button" className="pro-btn-primary" onClick={() => go("results")}>مشاهده نتایج همین نشست</button></article>
              </> : null}
              {mainSection === "sales" ? <article className="pro-product-card"><h2>ثبت فروش مستقیم</h2><p className="pro-muted">ثبت فروش بدون الزام به مشاورهٔ قبلی؛ نمایش آخرین فروش پس از ثبت.</p><button type="button" className="pro-btn-primary" onClick={() => go("sales")}>بازکردن ثبت فروش</button></article> : null}
              {mainSection === "products" ? <>
                <article className="pro-product-card"><h2>فهرست کالاها</h2><p className="pro-muted">نقطهٔ شروع مدیریت محصول: مشاهدهٔ کالاها و ورود به پرونده یا تکمیل همان محصول. منوی مستقل QA وجود ندارد.</p><button type="button" className="pro-btn-primary" onClick={() => go("catalog")}>بازکردن فهرست کالاها</button></article>
                <article className="pro-product-card"><h2>ورود محصول جدید</h2><p className="pro-muted">ایجاد پیش‌نویس کاری (DRAFT) با مشخصات و ویژگی‌های همان محصول؛ موجودی فیزیکی اینجا ثبت نمی‌شود.</p><button type="button" className="pro-btn-primary" onClick={() => { setEditProduct(null); go("intake"); }}>شروع ورود محصول</button></article>
              </> : null}
              {mainSection === "inventory" ? <>
                <article className="pro-product-card"><h2>موجودی کالا</h2><p className="pro-muted">موجودی قابل مشاهده و ارزش‌گذاری‌شده بر پایه آخرین قیمت خرید ثبت‌شده.</p><Link to="/inventory?section=inventory" className="pro-btn-primary">بازکردن گزارش موجودی</Link></article>
                <article className="pro-product-card"><h2>کمبود موجودی</h2><p className="pro-muted">کالاهایی که مقدار ثبت‌شدهٔ موجودی آن‌ها به آستانهٔ هشدار رسیده است.</p><Link to="/inventory?section=low-stock" className="pro-btn-primary">بازکردن کمبود موجودی</Link></article>
                <article className="pro-product-card"><h2>گردش کالا</h2><p className="pro-muted">بررسی گردش‌های ثبت‌شدهٔ ورود و خروج کالا.</p><Link to="/inventory?section=stock-flow" className="pro-btn-primary">بازکردن گردش کالا</Link></article>
              </> : null}
              {mainSection === "purchases" ? <article className="pro-product-card"><h2>خرید / ورود موجودی</h2><p className="pro-muted">ثبت خرید و ورود فیزیکی کالا.</p><Link to="/purchase" className="pro-btn-primary">بازکردن خرید و موجودی</Link></article> : null}
              {mainSection === "reports" ? <>
                <article className="pro-product-card"><h2>گزارش فروش</h2><p className="pro-muted">خلاصه فروش روز جاری.</p><Link to="/accounting?section=sales" className="pro-btn-primary">بازکردن گزارش فروش</Link></article>
                <article className="pro-product-card"><h2>گزارش مالی</h2><p className="pro-muted">خلاصه گزارش مالی موجود.</p><Link to="/accounting?section=finance-report" className="pro-btn-primary">بازکردن گزارش مالی</Link></article>
              </> : null}
              {mainSection === "encyclopedia" ? <>
                <article className="pro-product-card"><h2>دانش پوست</h2><p className="pro-muted">ورود به دو مسیر مستقل و مرتبط: ویژگی محصولات پوستی و مشکلات پوستی. داده‌های هیچ‌کدام در این منو کپی یا بازسازی نمی‌شوند.</p><button type="button" className="pro-btn-primary" onClick={() => openMainSection("skin-knowledge")}>ورود به دانش پوست</button></article>
                <article className="pro-product-card"><h2>دانش مو</h2><p className="pro-muted">صفحهٔ مستقل دانش مو هنوز آماده نیست.</p><button type="button" className="pro-btn-secondary" disabled>هنوز صفحه ندارد</button></article>
                <article className="pro-product-card"><h2>دانش ادکلن</h2><p className="pro-muted">صفحهٔ دانش ادکلن هنوز آماده نیست.</p><button type="button" className="pro-btn-secondary" disabled>هنوز صفحه ندارد</button></article>
                <article className="pro-product-card"><h2>رنگ مو</h2><p className="pro-muted">موضوع رنگ مو از دانش عمومی مو جدا نگه داشته می‌شود؛ صفحه هنوز آماده نیست.</p><button type="button" className="pro-btn-secondary" disabled>هنوز صفحه ندارد</button></article>
                <article className="pro-product-card"><h2>آرایش</h2><p className="pro-muted">صفحهٔ دانش آرایش هنوز آماده نیست.</p><button type="button" className="pro-btn-secondary" disabled>هنوز صفحه ندارد</button></article>
                <article className="pro-product-card"><h2>ابزار</h2><p className="pro-muted">صفحهٔ دانش ابزار هنوز آماده نیست.</p><button type="button" className="pro-btn-secondary" disabled>هنوز صفحه ندارد</button></article>
                <article className="pro-product-card"><h2>سایر</h2><p className="pro-muted">موضوعات دانشنامه‌ای خارج از دسته‌های بالا؛ این مورد با نوع محصول OTHER یکی نیست.</p><button type="button" className="pro-btn-secondary" disabled>هنوز صفحه ندارد</button></article>
              </> : null}
              {mainSection === "skin-knowledge" ? <>
                <article className="pro-product-card"><h2>ویژگی محصولات پوستی</h2><p className="pro-muted">فهرست مرکزی پژوهش هفت محصول، ترکیبات اعلام‌شده، ادعاهای سازنده، محدودیت شواهد و موارد نیازمند بررسی. این پرونده‌ها به معنی ثبت محصول در سیستم یا تأیید QA نیستند.</p><button type="button" className="pro-btn-primary" onClick={() => { setActive("skin-encyclopedia"); setPageView("content"); }}>مشاهده ویژگی محصولات</button><p><a href="https://github.com/vahidmaghsoudi2/hbi/blob/master/docs/homepage/encyclopedia/skin/PRODUCTS.md" target="_blank" rel="noreferrer">دفتر پژوهش هفت محصول P1–P7</a></p></article>
                <article className="pro-product-card"><h2>مشکلات پوستی</h2><p className="pro-muted">مرور داخلی و فقط‌خواندنی شش مدخل منتخب پایلوت از بانک مرجع P01–P61؛ Map و Working Records منبع اصلی باقی می‌مانند.</p><button type="button" className="pro-btn-primary" onClick={() => { setActive("skin-problems"); setPageView("content"); }}>ورود به بانک مشکلات پوستی</button><p><a href="https://github.com/vahidmaghsoudi2/hbi/blob/master/docs/product-intake-knowledge-registry/SKIN_PROBLEM_BANK_WORKSPACE_INDEX.md" target="_blank" rel="noreferrer">فهرست عملیاتی و سوابق بانک در GitHub</a></p></article>
                </> : null}
            </div>
          </section>
        )}

        {pageView === "content" && active === "skin-encyclopedia" && <SkinProductEncyclopedia onBack={() => { setActive("home"); setPageView("section"); setMainSection("skin-knowledge"); }} />}
        {pageView === "content" && active === "skin-problems" && <SkinProblemBank onBack={() => { setActive("home"); setPageView("section"); setMainSection("skin-knowledge"); }} />}

        {pageView === "content" && active === "home" && (
          <section className="pro-panel">
            <h1>صفحه اول (داشبورد) - نمای کلی</h1>
            <p className="pro-lead">میانبرهای عملیات در اولویت‌اند. خلاصه‌ها و هشدارها فقط از دادهٔ زندهٔ API مدیریتی خوانده می‌شوند؛ عدد ساختگی نمایش داده نمی‌شود.</p>

            {/* وضعیت عملیات - KPI cards matching diagram */}
            <section aria-labelledby="dashboard-kpi-title">
              <div className="pro-section-head">
                <h2 id="dashboard-kpi-title">وضعیت عملیات</h2>
                <button type="button" className="pro-btn-secondary" onClick={() => void refreshDashboard()} disabled={dashboardLoading}>
                  {dashboardLoading ? "در حال دریافت…" : "نوسازی داده‌ها"}
                </button>
              </div>
              {dashboardError && <p className="pro-error" role="status">{dashboardError}</p>}
              <div className="pro-product-grid">
                <article className="pro-product-card">
                  <h3>فروش امروز</h3>
                  <p className="pro-summary">
                    {dashboardSales ? dashboardSales.revenue_toman.toLocaleString("fa-IR") : "—"}{" "}
                    <span className="pro-muted">تومان</span>
                  </p>
                  <p className="pro-muted">
                    {dashboardSales ? `${dashboardSales.sale_count.toLocaleString("fa-IR")} تراکنش` : "دادهٔ فروش در دسترس نیست."}
                  </p>
                </article>
                <article className="pro-product-card">
                  <h3>فروش این ماه</h3>
                  <p className="pro-summary">
                    {dashboardSalesMonth ? dashboardSalesMonth.revenue_toman.toLocaleString("fa-IR") : "—"}{" "}
                    <span className="pro-muted">تومان</span>
                  </p>
                  <p className="pro-muted">
                    {dashboardSalesMonth ? `${dashboardSalesMonth.sale_count.toLocaleString("fa-IR")} تراکنش` : "دادهٔ فروش ماهانه در دسترس نیست."}
                  </p>
                </article>
                <article className="pro-product-card">
                  <h3>موجودی کم</h3>
                  <p className="pro-summary">
                    {dashboardLowStock ? dashboardLowStock.length.toLocaleString("fa-IR") : "—"}{" "}
                    <span className="pro-muted">کالا</span>
                  </p>
                  <p className="pro-muted">
                    {dashboardLowStock === null
                      ? "گزارش موجودی کم در دسترس نیست."
                      : dashboardLowStock.length === 0
                        ? "طبق آستانهٔ ۵ موردی ثبت نشده است."
                        : "قلم با موجودی ≤ ۵"}
                  </p>
                </article>
                <article className="pro-product-card">
                  <h3>ردیف موجودی</h3>
                  <p className="pro-summary">
                    {dashboardInventory ? dashboardInventory.length.toLocaleString("fa-IR") : "—"}
                  </p>
                  <p className="pro-muted">
                    {dashboardInventory ? "بر اساس گزارش موجودی فعلی." : "دادهٔ موجودی در دسترس نیست."}
                  </p>
                </article>
              </div>
            </section>

            {/* میانبرهای عملیات سریع */}
            <section aria-labelledby="dashboard-actions-title" style={{ marginTop: "1.5rem" }}>
              <h2 id="dashboard-actions-title">میانبرهای عملیات سریع</h2>
              <div className="pro-product-grid">
                <article className="pro-product-card">
                  <h3>ثبت فروش مستقیم</h3>
                  <p className="pro-muted">ثبت فروش مستقل از مشاوره.</p>
                  <button type="button" className="pro-btn-primary" onClick={() => { setReturnToDashboard(true); go("sales"); }}>ثبت فروش</button>
                </article>
                <article className="pro-product-card">
                  <h3>مشاوره جدید</h3>
                  <p className="pro-muted">ثبت مسئله و بررسی نیاز مشتری.</p>
                  <button type="button" className="pro-btn-primary" onClick={() => { setReturnToDashboard(true); go("consult"); }}>شروع مشاوره</button>
                </article>
                <article className="pro-product-card">
                  <h3>ثبت مشتری جدید</h3>
                  <p className="pro-muted">ایجاد پروفایل مشتری.</p>
                  <button type="button" className="pro-btn-primary" onClick={() => { setReturnToDashboard(true); startNewCustomer(); }}>مشتری جدید</button>
                </article>
                <article className="pro-product-card">
                  <h3>ثبت خرید / ورود کالا</h3>
                  <p className="pro-muted">ورود فیزیکی موجودی.</p>
                  <Link to="/purchase" className="pro-btn-primary">بازکردن خرید</Link>
                </article>
              </div>
            </section>

            {/* نیازمند توجه */}
            <section aria-labelledby="dashboard-alerts-title" style={{ marginTop: "1.5rem" }}>
              <h2 id="dashboard-alerts-title">نیازمند توجه</h2>
              <div className="pro-product-card">
                <ul className="pro-ol" style={{ marginBottom: "0.75rem" }}>
                  {dashboardLowStock && dashboardLowStock.length > 0 ? (
                    <li>{dashboardLowStock.length.toLocaleString("fa-IR")} کالای با موجودی کم (≤ ۵)</li>
                  ) : (
                    <li className="pro-muted">کالای با موجودی کم ثبت نشده است.</li>
                  )}
                  <li className="pro-muted">مشاوره‌های ناتمام و محصولات در انتظار QA در این نسخه عددگذاری نشده‌اند (API تجمیعی تأییدشده هنوز موجود نیست).</li>
                </ul>
                {dashboardLowStock && dashboardLowStock.length > 0 ? (
                  <Link to="/inventory?section=low-stock" className="pro-btn-primary">بازکردن کمبود موجودی</Link>
                ) : null}
              </div>
            </section>

            {/* فعالیت‌های اخیر */}
            <section aria-labelledby="dashboard-activity-title" style={{ marginTop: "1.5rem" }}>
              <h2 id="dashboard-activity-title">فعالیت‌های اخیر</h2>
              <div className="pro-product-card">
                {dashboardMovements === null ? (
                  <p className="pro-muted">گردش اخیر در دسترس نیست؛ گزارش گردش کالا را در بخش «کالا و موجودی» بررسی کنید.</p>
                ) : dashboardMovements.length === 0 ? (
                  <p className="pro-muted">گردشی برای نمایش ثبت نشده است.</p>
                ) : (
                  <div style={{ overflowX: "auto" }}>
                    <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "0.92rem" }}>
                      <thead>
                        <tr style={{ textAlign: "right", borderBottom: "1px solid #dce2eb" }}>
                          <th style={{ padding: "6px 8px" }}>نوع</th>
                          <th style={{ padding: "6px 8px" }}>عنوان</th>
                          <th style={{ padding: "6px 8px" }}>تاریخ</th>
                          <th style={{ padding: "6px 8px" }}>وضعیت</th>
                        </tr>
                      </thead>
                      <tbody>
                        {dashboardMovements.map((movement) => (
                          <tr key={movement.movement_id} style={{ borderBottom: "1px solid #eef1f6" }}>
                            <td style={{ padding: "6px 8px" }}>{movement.movement_type || "گردش"}</td>
                            <td style={{ padding: "6px 8px" }}>
                              {movement.product_id} · تغییر {movement.quantity_delta?.toLocaleString("fa-IR")}
                            </td>
                            <td style={{ padding: "6px 8px" }}>
                              {movement.created_at ? new Date(movement.created_at).toLocaleDateString("fa-IR") : "—"}
                            </td>
                            <td style={{ padding: "6px 8px" }}>
                              موجودی پس از: {movement.quantity_after?.toLocaleString("fa-IR") ?? "—"}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                )}
                <div style={{ marginTop: "0.75rem" }}>
                  <Link to="/inventory?section=stock-flow" className="pro-btn-secondary">مشاهده همه گردش‌ها</Link>
                </div>
              </div>
            </section>
          </section>
        )}

        {pageView === "content" && active === "previous" && (
          <section className="pro-panel">
            <h1>مشتری قبلی / جست‌وجو</h1>
            <p className="pro-lead">مشتری را پیدا کنید، سابقه او را بارگذاری کنید و سپس مشکل امروز را در یک پرونده جدید ثبت کنید.</p>
            <form className="pro-actions" onSubmit={(e) => { e.preventDefault(); void searchPreviousCustomers(); }}>
              <input
                className="pro-input"
                value={customerSearch}
                onChange={(e) => setCustomerSearch(e.target.value)}
                placeholder="نام خانوادگی یا شماره موبایل مشتری…"
                aria-label="جست‌وجوی مشتری قبلی با نام خانوادگی یا موبایل"
              />
              <button type="submit" className="pro-btn-primary" disabled={customerSearchBusy}>
                {customerSearchBusy ? "در حال جست‌وجو…" : "جست‌وجو"}
              </button>
            </form>
            {purchaseHistory.length > 0 ? (
              <div className="pro-panel" style={{ marginTop: "1rem" }}>
                <h2>سابقه خرید</h2>
                <div className="pro-product-grid">
                  {purchaseHistory.map((sale) => (
                    <article key={sale.sale_id} className="pro-product-card">
                      <h3>{sale.sale_id}</h3>
                      {(sale.items ?? []).map((item) => (
                        <p key={item.sale_item_id} className="pro-muted">
                          محصول: {item.product_id} · تعداد: {item.quantity} · Recommendation: {item.recommendation_id ?? "—"}
                        </p>
                      ))}
                    </article>
                  ))}
                </div>
              </div>
            ) : null}
            {customerSearchResults.length > 0 ? (
              <div className="pro-product-grid" style={{ marginTop: "1rem" }}>
                {customerSearchResults.map((customer) => (
                  <article key={customer.customer_id} className="pro-product-card">
                    <h3>{customer.family_name ?? "نام خانوادگی ثبت نشده"}</h3>
                    <p className="pro-muted">{customer.mobile ?? "موبایل ثبت نشده"}</p>
                    <p className="pro-muted">{customer.concerns ?? "سابقه دغدغه ثبت نشده"}</p>
                    <button type="button" className="pro-btn-primary" onClick={() => void selectPreviousCustomer(customer)} disabled={busy}>
                      انتخاب مشتری
                    </button>
                  </article>
                ))}
              </div>
            ) : customerSearch.trim() && !customerSearchBusy && !error ? (
              <div className="pro-empty" role="status"><strong>مشتری مطابق این جست‌وجو پیدا نشد.</strong></div>
            ) : null}
          </section>
        )}

        {pageView === "content" && active === "consult" && (
          <section className="pro-panel">
            {purchaseHistory.length > 0 ? (
              <div className="pro-panel" style={{ marginBottom: "1rem" }}>
                <h2>سابقه خرید مشتری</h2>
                <div className="pro-product-grid">
                  {purchaseHistory.map((sale) => (
                    <article key={sale.sale_id} className="pro-product-card">
                      <h3>{sale.sale_id}</h3>
                      {(sale.items ?? []).map((item) => (
                        <p key={item.sale_item_id} className="pro-muted">
                          محصول: {item.product_id} · تعداد: {item.quantity} · Recommendation: {item.recommendation_id ?? "—"}
                        </p>
                      ))}
                    </article>
                  ))}
                </div>
              </div>
            ) : null}
            <h1>فرم مشاوره سریع</h1>
            <p className="pro-lead">پروفایل، پرونده و پیشنهاد روی همین صفحه ساخته می‌شود.</p>
            <form className="pro-form" onSubmit={runFullFlow}>
              <fieldset className="pro-fieldset">
                <legend>۱) هویت</legend>
                <div className="pro-grid-2">
                  <div>
                    <label className="pro-label" htmlFor="name">نام *</label>
                    <input id="name" className="pro-input" value={name} onChange={(e) => { setName(e.target.value); setConsultationProfileValues({}); setConsultationProfileLoaded(false); setConsultationProfileReviewed(false); setConsultationCustomerId(null); }} placeholder="نام مشتری" />
                  </div>
                  <div>
                    <label className="pro-label" htmlFor="family-name">نام خانوادگی</label>
                    <input id="family-name" className="pro-input" value={familyName} onChange={(e) => { setFamilyName(e.target.value); setConsultationProfileValues({}); setConsultationProfileLoaded(false); setConsultationProfileReviewed(false); setConsultationCustomerId(null); }} placeholder="نام خانوادگی مشتری" />
                  </div>
                  <div>
                    <label className="pro-label" htmlFor="mobile">موبایل (۱۱ رقم و یکتا)</label>
                    <input id="mobile" className="pro-input" inputMode="numeric" maxLength={20} value={mobile} onChange={(e) => { setMobile(e.target.value); setConsultationGuest(false); setConsultationProfileValues({}); setConsultationProfileLoaded(false); setConsultationProfileReviewed(false); setConsultationCustomerId(null); }} placeholder="۱۱ رقم، ۰۹..." />
                    <label className="pro-check-card" style={{ marginTop: "0.5rem" }}>
                      <input type="checkbox" checked={consultationGuest} onChange={(e) => { setConsultationGuest(e.target.checked); if (e.target.checked) { setMobile(""); setConsultationCustomerId(null); setConsultationProfileValues({}); setConsultationProfileLoaded(false); setConsultationProfileReviewed(false); } }} />
                      <span>مراجعه بدون شماره موبایل؛ پرونده مهمان بساز.</span>
                    </label>
                  </div>
                </div>
                <div className="pro-actions">
                  <button type="button" className="pro-btn-secondary" onClick={() => void loadConsultationCustomerProfile()} disabled={consultationProfileBusy || busy}>
                    {consultationProfileBusy ? "در حال بازیابی پرونده…" : "بازیابی سابقه و پروفایل دائمی"}
                  </button>
                </div>
                {consultationCustomerMatches.length > 0 ? (
                  <div className="pro-product-grid" style={{ marginTop: "0.75rem" }}>
                    {consultationCustomerMatches.map((candidate) => (
                      <article key={candidate.customer_id} className="pro-product-card">
                        <strong>{candidate.name} {candidate.family_name ?? ""}</strong>
                        <p className="pro-muted">{candidate.mobile ?? "بدون موبایل"} · {candidate.customer_id}</p>
                        <button type="button" className="pro-btn-secondary" disabled={consultationProfileBusy} onClick={async () => {
                          const operatorToken = await ensureProductSession();
                          if (operatorToken) await applyConsultationCustomerProfile(candidate, operatorToken);
                          setConsultationCustomerMatches([]);
                        }}>انتخاب این مشتری</button>
                      </article>
                    ))}
                  </div>
                ) : null}
                {consultationProfileLoaded ? (
                  <div className="pro-panel" style={{ marginTop: "0.75rem" }}>
                    <h3>خلاصه پرونده قبلی برای اپراتور</h3>
                    <p className="pro-muted">این اطلاعات مرجع مرور اپراتور هستند، نه تشخیص پزشکی یا پاسخ قطعی. وضعیت امروز مشتری باید جداگانه ثبت شود.</p>
                    {CUSTOMER_PROFILE_SECTIONS.filter((section) => (consultationProfileValues[section.key] ?? "").trim()).map((section) => (
                      <details key={section.key} className="pro-product-card" style={{ marginBottom: "0.5rem" }}>
                        <summary>{section.title}</summary>
                        <p style={{ whiteSpace: "pre-wrap", overflowWrap: "anywhere", marginBottom: 0 }}>{consultationProfileValues[section.key]}</p>
                      </details>
                    ))}
                    {Object.values(consultationProfileValues).some((value) => value.trim()) ? (
                      <label className="pro-check-card" style={{ marginTop: "0.75rem" }}>
                        <input type="checkbox" checked={consultationProfileReviewed} onChange={(e) => setConsultationProfileReviewed(e.target.checked)} />
                        <span>سوابق قبلی را مرور کردم و وضعیت فعلی را مستقل از سوابق ثبت می‌کنم.</span>
                      </label>
                    ) : <p className="pro-muted">اطلاعات قبلی برای نمایش وجود ندارد.</p>}
                  </div>
                ) : null}
                </fieldset>
              <fieldset className="pro-fieldset">
                <legend>۲) لاین مشاوره</legend>
                <div className="pro-checks pro-checks-inline">
                  {CONSULTATION_LINES.map((line) => (
                    <label key={line.id} className="pro-check-card sm">
                      <input
                        type="checkbox"
                        checked={consultationLine === line.id}
                        onChange={() => setConsultationLine(consultationLine === line.id ? "" : line.id)}
                      />
                      <span>{line.label}</span>
                    </label>
                  ))}
                </div>
                <p className="pro-muted">این انتخاب محدوده همین مشاوره را مشخص می‌کند.</p>
              </fieldset>
              <fieldset className="pro-fieldset">
                <legend>۳) موضوع مشاوره</legend>
                <div className="pro-checks">
                  {CONCERN_OPTIONS.map((c) => (
                    <label key={c.id} className="pro-check-card">
                      <input type="checkbox" checked={concerns.includes(c.value)} onChange={() => toggleIn(concerns, c.value, setConcerns)} />
                      <span>{c.label}</span>
                    </label>
                  ))}
                </div>
              </fieldset>
              <fieldset className="pro-fieldset">
                <legend>۴) نوع پوست</legend>
                <div className="pro-checks pro-checks-inline">
                  {SKIN_OPTIONS.map((s) => (
                    <label key={s} className="pro-check-card sm">
                      <input type="checkbox" checked={skin.includes(s)} onChange={() => toggleIn(skin, s, setSkin)} />
                      <span>{s}</span>
                    </label>
                  ))}
                </div>
              </fieldset>
              <fieldset className="pro-fieldset">
                <legend>۵) جزئیات مشکل پوستی</legend>
                <div className="pro-grid-2">
                  <div>
                    <label className="pro-label" htmlFor="affected-areas">محل درگیری</label>
                    <input id="affected-areas" className="pro-input" value={affectedAreas} onChange={(e) => setAffectedAreas(e.target.value)} placeholder="مثلاً گونه، پیشانی، چانه" />
                  </div>
                  <div>
                    <label className="pro-label" htmlFor="symptom-duration">مدت مشاهده مشکل</label>
                    <input id="symptom-duration" className="pro-input" value={symptomDuration} onChange={(e) => setSymptomDuration(e.target.value)} placeholder="مثلاً دو هفته، چند ماه" />
                  </div>
                  <div>
                    <label className="pro-label" htmlFor="symptom-severity">شدت از نگاه مشتری (۰ تا ۱۰)</label>
                    <select id="symptom-severity" className="pro-input" value={symptomSeverity} onChange={(e) => setSymptomSeverity(e.target.value === "" ? "" : Number(e.target.value))}>
                      <option value="">ثبت نشده</option>
                      {Array.from({ length: 11 }, (_, index) => <option key={index} value={index}>{index}</option>)}
                    </select>
                  </div>
                  <div>
                    <label className="pro-label" htmlFor="aggravating-factors">عوامل تشدیدکننده</label>
                    <input id="aggravating-factors" className="pro-input" value={aggravatingFactors} onChange={(e) => setAggravatingFactors(e.target.value)} placeholder="با ویرگول جدا کنید" />
                  </div>
                </div>
                <label className="pro-label" htmlFor="current-products">محصولات فعلی مصرفی</label>
                <textarea id="current-products" className="pro-input pro-textarea" value={currentProducts} onChange={(e) => setCurrentProducts(e.target.value)} rows={2} placeholder="نام محصولات را با ویرگول جدا کنید" />
              </fieldset>
              <fieldset className="pro-fieldset">
                <legend>۶) توضیحات تکمیلی</legend>
                <textarea className="pro-input pro-textarea" value={note} onChange={(e) => setNote(e.target.value)} rows={3} placeholder="نکته اختیاری…" />
                {concernsText ? (
                  <p className="pro-summary">
                    خلاصه: <strong>{concernsText}</strong>
                  </p>
                ) : null}
              </fieldset>
              <div className="pro-actions">
                <button type="submit" className="pro-btn-primary" disabled={busy}>
                  {busy ? "در حال اجرا…" : "ثبت مراجعه + دریافت پیشنهاد"}
                </button>
              </div>
            </form>
          </section>
        )}

        {pageView === "content" && active === "profile" && (
          <CustomerProfileWorkspace getOperatorToken={ensureProductSession} />
        )}

        {pageView === "content" && active === "catalog" && (
          <section className="pro-panel">
            <div className="pro-panel-head">
              <h1>فهرست کالاها</h1>
              <button type="button" className="pro-btn-secondary" onClick={() => void loadProducts()}>
                نوسازی
              </button>
            </div>
            {catalogLoading && <p className="pro-muted">بارگذاری…</p>}
            {catalogError && <div className="pro-alert" role="alert">{catalogError}</div>}
            {!catalogLoading && !catalogError && products.length === 0 ? (
              <div className="pro-empty" role="status">
                <strong>محصولی برای نمایش در فهرست مدیریتی وجود ندارد.</strong>
                <p>فهرست خالی است؛ این موضوع به‌تنهایی به معنی خطای بارگذاری نیست.</p>
              </div>
            ) : null}
            <div className="pro-product-grid">
              {products.map((p) => (
                <article key={p.product_id} className="pro-product-card">
                  <h3>{p.product_name}</h3>
                  <p className="pro-muted">{p.brand}</p>
                  <div className="pro-tags">
                    <span className="pro-tag">{p.identity_status}</span>
                  </div>
                  <code className="pro-code">{p.product_id}</code>
                  <div className="pro-actions" style={{ marginTop: "0.6rem" }}>
                    <button
                      type="button"
                      className="pro-btn-secondary"
                      onClick={() => {
                        setEditProduct(p);
                        setReturnToCatalog(true);
                        go("intake");
                      }}
                    >
                      ویرایش
                    </button>
                    <button
                      type="button"
                      className="pro-btn-primary"
                      onClick={() => {
                        sessionStorage.setItem("hbi_review_product_id", p.product_id);
                        setReturnToCatalog(true);
                        go("review");
                      }}
                    >
                      پرونده و بررسی
                    </button>
                  </div>
                </article>
              ))}
            </div>
          </section>
        )}

        {pageView === "content" && active === "review" && (
          <ProductReviewPanel
            token={sessionStorage.getItem("hbi_po_access_token")}
            productId={sessionStorage.getItem("hbi_review_product_id")}
            onEnsureSession={ensureReviewSession}
            onProductChanged={() => void loadProducts()}
          />
        )}

        {pageView === "content" && active === "intake" && (
          <ProductIntakePanel
            token={token}
            onEnsureSession={ensureProductSession}
            editProduct={editProduct}
            onCancelEdit={() => { setEditProduct(null); setReturnToCatalog(false); go("catalog"); }}
            onRegistered={() => {
              setEditProduct(null);
              void loadProducts();
            }}
          />
        )}

        {pageView === "content" && active === "results" && (
          <section className="pro-panel">
            <h1>نتایج ارزیابی برای اپراتور</h1>
            {(() => {
              const eligibleRecs = recs.filter((r) => (r.eligibility_status ?? r.eligibility ?? "").trim().toUpperCase() === "ELIGIBLE");
              const rejectedRecs = recs.filter((r) => (r.eligibility_status ?? r.eligibility ?? "").trim().toUpperCase() !== "ELIGIBLE");
              return (
                <>
            {!recDone && <p className="pro-muted">هنوز پیشنهادی گرفته نشده — از مشاوره شروع کنید.</p>}
            {recDone && eligibleRecs.length === 0 && (
              <div className="pro-empty">
                <strong>پیشنهاد واجد شرایطی یافت نشد.</strong>
                <p>موارد ردشده، در صورت وجود، در بخش داخلی زیر برای بررسی ثبت شده‌اند.</p>
              </div>
            )}
            <div className="pro-rec-list">
              {eligibleRecs.slice(0, showAllRecommendations ? eligibleRecs.length : INITIAL_RECOMMENDATION_LIMIT).map((r, i) => {
                const product = sellableProducts.find((p) => p.product_id === r.product_id);
                return (
                  <article key={r.recommendation_id || `${r.product_id}-${i}`} className="pro-rec-card">
                    <div className="pro-rec-rank">#{i + 1}</div>
                    <div>
                      <h3>{product?.product_name ?? r.product_id}</h3>
                      {product?.brand ? <p className="pro-muted">{product.brand}</p> : null}
                      <p className="pro-lead">طبق ارزیابی فعلی، این محصول با نیاز ثبت‌شده در این مشاوره سازگار تشخیص داده شده است.</p>
                      <div className="pro-tags">
                        <span className="pro-tag">تطابق با نیاز: {formatMatchLevel(r.need_match_score)}</span>
                        <span className="pro-tag">وضعیت پیشنهاد: {formatRecommendationStatus(r.eligibility_status ?? r.eligibility)}</span>
                        <span className="pro-tag">موجودی: {formatRecommendationAvailability(r.availability)}</span>
                      </div>
                      <p className="pro-muted">اطمینان سیستم: {formatConfidenceLevel(r.confidence)}</p>
                      <details className="pro-technical-details">
                        <summary>جزئیات فنی</summary>
                        <dl className="pro-dl">
                          <div><dt>شناسه محصول</dt><dd>{r.product_id}</dd></div>
                          <div><dt>شناسه پیشنهاد</dt><dd>{r.recommendation_id}</dd></div>
                          {r.need_match_score != null ? <div><dt>Need Match</dt><dd>{r.need_match_score.toFixed(2)}</dd></div> : null}
                          {r.evidence_score != null ? <div><dt>Evidence</dt><dd>{r.evidence_score.toFixed(2)}</dd></div> : null}
                          {r.ranking_score != null ? <div><dt>Ranking</dt><dd>{r.ranking_score.toFixed(2)}</dd></div> : null}
                          {r.final_score != null ? <div><dt>Final</dt><dd>{r.final_score.toFixed(2)}</dd></div> : null}
                          {r.reasoning ? <div><dt>ReasoningEngine</dt><dd>{r.reasoning}</dd></div> : null}
                        </dl>
                      </details>
                    </div>
                  </article>
                );
              })}
            </div>
            {eligibleRecs.length > INITIAL_RECOMMENDATION_LIMIT && !showAllRecommendations ? (
              <div className="pro-actions">
                <button type="button" className="pro-btn-secondary" onClick={() => setShowAllRecommendations(true)}>
                  نمایش همه پیشنهادها ({eligibleRecs.length})
                </button>
              </div>
            ) : null}
            {rejectedRecs.length > 0 ? (
              <section className="pro-panel" style={{ marginTop: "1rem" }} aria-label="موارد ارزیابی‌شده و ردشده">
                <h2>سوابق داخلی محصولات ردشده</h2>
                <p className="pro-muted">این موارد برای بررسی تیم نگهداری می‌شوند و پیشنهاد نهایی نیستند؛ از این بخش امکان انتخاب برای فروش وجود ندارد.</p>
                <div className="pro-rec-list">
                  {rejectedRecs.map((r) => (
                    <article key={r.recommendation_id} className="pro-rec-card">
                      <div><h3>{sellableProducts.find((p) => p.product_id === r.product_id)?.product_name ?? r.product_id}</h3>
                        <p className="pro-muted">شناسه محصول: {r.product_id}</p>
                        <p><strong>دلیل اصلی:</strong> {formatExclusionReason(r.exclusion_reasons?.[0])}</p>
                        <p className="pro-muted">وضعیت: {formatRecommendationStatus(r.eligibility_status ?? r.eligibility)}</p>
                        {r.warnings?.length ? <p className="pro-muted">تذکرها: {r.warnings.map((w) => String(w)).join("؛ ")}</p> : null}
                        <p className="pro-muted">تعداد ارجاعات شواهد: {r.evidence_refs?.length ?? 0}</p>
                      </div>
                    </article>
                  ))}
                </div>
              </section>
            ) : null}
                </>
              );
            })()}
          </section>
        )}

        {pageView === "content" && active === "sales" && (
          <section className="pro-panel" id="sales">
            <h1>ثبت فروش</h1>
            <p className="pro-lead">الگوی صندوق فروش: ابتدا کالا و مبلغ. مشتری اجباری نیست — فروش حضوری بدون طرف‌حساب مجاز است.</p>
            <form className="pro-form" onSubmit={onSaleSubmit}>
                <fieldset className="pro-fieldset">
                  <legend>اقلام فاکتور</legend>
                  <label className="pro-label" htmlFor="sale-product">محصول</label>
                  {saleProductsError ? <p className="pro-error" role="status">{saleProductsError}</p> : null}
                  <select id="sale-product" className="pro-input" value={saleProductId} onChange={(e) => {
                      setSaleProductId(e.target.value);
                    }}>
                    <option value="">— انتخاب از کاتالوگ —</option>
                    {sellableProducts.map((p) => (
                      <option key={p.product_id} value={p.product_id}>
                        {p.product_name} ({p.brand})
                      </option>
                    ))}
                  </select>
                  <div className="pro-actions">
                    <button type="button" className="pro-btn-secondary" onClick={() => void loadSellableProducts()} disabled={saleProductsLoading}>
                      {saleProductsLoading ? "در حال بارگذاری کاتالوگ…" : "نوسازی کاتالوگ فروش"}
                    </button>
                  </div>
                  {saleProductsLoading ? <p className="pro-muted" role="status">در حال دریافت کاتالوگ فروش…</p> : null}
                  {!saleProductsLoading && sellableProducts.length === 0 && !saleProductsError ? (
                    <p className="pro-muted" role="status">هنوز محصول قابل انتخابی در کاتالوگ فروش موجود نیست.</p>
                  ) : null}
                  <div className="pro-grid-2">
                    <div>
                      <label className="pro-label" htmlFor="sale-qty">تعداد</label>
                      <input id="sale-qty" className="pro-input" type="number" min={1} value={saleQty} onChange={(e) => setSaleQty(Number(e.target.value) || 1)} />
                    </div>
                    <div>
                      <span className="pro-label">قیمت واحد (تومان)</span>
                      <p className="pro-input" aria-live="polite">
                        {!saleProductId ? "پس از انتخاب محصول" : salePrice == null ? "در حال دریافت…" : salePrice.toLocaleString("fa-IR")}
                      </p>
                    </div>
                  </div>
                  <p className="pro-muted">
                    موجودی قابل فروش: {!saleProductId ? "پس از انتخاب محصول" : saleStock == null ? "در حال دریافت…" : saleStock.toLocaleString("fa-IR")}
                  </p>
                  <p className="pro-summary">
                    مبلغ: <strong>{salePrice == null ? "—" : (saleQty * salePrice).toLocaleString("fa-IR")}</strong> تومان
                  </p>
                </fieldset>

                <fieldset className="pro-fieldset">
                  <legend>طرف‌حساب (اختیاری)</legend>
                  <p className="pro-muted">
                    پیش‌فرض این فاکتور «فروش حضوری بدون مشتری» است. شماره موبایل فیلد فرم فروش نیست؛ هویت مشتری در بخش مشتریان مدیریت می‌شود.
                  </p>
                  {saleCustomerId ? (
                    <div className="pro-actions">
                      <p>متصل به: <strong>{saleCustomerLabel}</strong> <span className="pro-muted">({saleCustomerId})</span></p>
                      <button
                        type="button"
                        className="pro-btn-secondary"
                        onClick={() => { setSaleCustomerId(null); setSaleCustomerLabel(null); }}
                      >
                        فروش بدون طرف‌حساب
                      </button>
                    </div>
                  ) : (
                    <>
                      <label className="pro-label" htmlFor="sale-customer-search">جست‌وجوی طرف‌حساب با نام خانوادگی</label>
                      <input
                        id="sale-customer-search"
                        className="pro-input"
                        value={saleCustomerSearch}
                        onChange={(e) => setSaleCustomerSearch(e.target.value)}
                        placeholder="نام خانوادگی…"
                        autoComplete="off"
                      />
                      <button type="button" className="pro-btn-secondary" onClick={() => void searchSaleCustomers()} disabled={customerSearchBusy}>
                        {customerSearchBusy ? "در حال جست‌وجو…" : "یافتن طرف‌حساب"}
                      </button>
                      {customerSearchResults.map((customer) => (
                        <button key={customer.customer_id} type="button" className="pro-btn-secondary" onClick={() => chooseSaleCustomer(customer)}>
                          {customer.family_name ?? "بدون نام خانوادگی"} · {customer.customer_id}
                        </button>
                      ))}
                    </>
                  )}
                </fieldset>

                <div className="pro-actions">
                  <button type="submit" className="pro-btn-primary" disabled={saleBusy}>
                    {saleBusy ? "در حال ثبت…" : "ثبت فروش"}
                  </button>
                  <button type="button" className="pro-btn-secondary" onClick={() => void refreshSalesTotal()}>
                    بروزرسانی جمع
                  </button>
                </div>
                <p className="pro-muted">جمع فروش نشست: {totalSales === null ? "—" : totalSales.toLocaleString("fa-IR")}</p>
            </form>
            {lastSale && (
              <div className="pro-rec-card" style={{ marginTop: "1rem" }}>
                <div className="pro-rec-rank">✓</div>
                <div>
                  <h3>آخرین فروش</h3>
                  <p className="pro-muted">
                    {String(lastSale.sale_id ?? "—")} · {Number(lastSale.total_amount_toman ?? 0).toLocaleString("fa-IR")} تومان
                  </p>
                </div>
              </div>
            )}
          </section>
        )}

        {pageView === "content" && active === "about" && (
          <section className="pro-panel">
            <h1>مسیر HBI روی این صفحه</h1>
            <ol className="pro-ol">
              <li>پروفایل مشتری (intake)</li>
              <li>پرونده Case</li>
              <li>موتور توصیه generate</li>
              <li>کاتالوگ محصولات</li>
              <li>ثبت فروش و کنترل موجودی</li>
            </ol>
          </section>
        )}
      </main>
      <footer className="pro-footer">HBI · گالری مقصودی · فضای کاری مدیر</footer>
    </div>
  );
}

