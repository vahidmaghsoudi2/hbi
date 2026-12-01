import type { SalesReportDTO } from "../../types/api";

export type HomeMainSection =
  | "home"
  | "customers"
  | "consultation"
  | "sales"
  | "products"
  | "inventory"
  | "purchases"
  | "reports"
  | "encyclopedia"
  | "skin-knowledge";

export type HomeQuickShellProps = {
  dashboardSales: SalesReportDTO | null;
  dashboardLowStock: unknown[] | null;
  dashboardInventory: unknown[] | null;
  dashboardLoading: boolean;
  dashboardError: string | null;
  onRefreshDashboard: () => void;
  onOpenSection: (section: HomeMainSection) => void;
};

/** نوار وضعیت روز + دسترسی سریع + منوهای عملیاتی (استخراج ایمن از NewHomePage) */
export function HomeQuickShell({
  dashboardSales,
  dashboardLowStock,
  dashboardInventory,
  dashboardLoading,
  dashboardError,
  onRefreshDashboard,
  onOpenSection,
}: HomeQuickShellProps) {
  return (
    <section className="pro-panel" aria-labelledby="main-menu-title">
      <h1 id="main-menu-title">مرکز عملیات روزانه گالری</h1>
      <p className="pro-lead">دسترسی سریع به مشاوره و فروش؛ منوهای عملیاتی در ادامه.</p>

      <div className="pro-product-card" style={{ marginBottom: "1rem" }} aria-label="نوار وضعیت روز">
        <div className="pro-product-grid" style={{ marginBottom: 0 }}>
          <div>
            <div className="pro-muted">فروش امروز</div>
            <div className="pro-summary">
              {dashboardSales ? dashboardSales.revenue_toman.toLocaleString("fa-IR") + " تومان" : "—"}
            </div>
            <div className="pro-muted">
              {dashboardSales ? dashboardSales.sale_count.toLocaleString("fa-IR") + " فاکتور" : ""}
            </div>
          </div>
          <div>
            <div className="pro-muted">موجودی کم</div>
            <div className="pro-summary">
              {dashboardLowStock ? dashboardLowStock.length.toLocaleString("fa-IR") : "—"}
            </div>
          </div>
          <div>
            <div className="pro-muted">ردیف موجودی</div>
            <div className="pro-summary">
              {dashboardInventory ? dashboardInventory.length.toLocaleString("fa-IR") : "—"}
            </div>
          </div>
          <div>
            <button
              type="button"
              className="pro-btn-secondary"
              onClick={() => void onRefreshDashboard()}
              disabled={dashboardLoading}
            >
              {dashboardLoading ? "..." : "نوسازی"}
            </button>
            <button
              type="button"
              className="pro-btn-secondary"
              style={{ marginInlineStart: "0.5rem" }}
              onClick={() => onOpenSection("home")}
            >
              داشبورد کامل
            </button>
          </div>
        </div>
        {dashboardError ? (
          <p className="pro-error" style={{ marginTop: "0.5rem" }}>
            {dashboardError}
          </p>
        ) : null}
      </div>

      <div className="pro-product-grid" style={{ marginBottom: "1.25rem" }} aria-label="دسترسی سریع">
        <article className="pro-product-card">
          <h2>مشاوره جدید</h2>
          <p className="pro-muted">شروع مسیر مشاوره روی فرایند موجود.</p>
          <button type="button" className="pro-btn-primary" onClick={() => onOpenSection("consultation")}>
            مشاوره جدید
          </button>
        </article>
        <article className="pro-product-card">
          <h2>مدیریت محصولات</h2>
          <p className="pro-muted">فقط تعریف و پرونده کالا (نه انبار فیزیکی).</p>
          <button type="button" className="pro-btn-primary" onClick={() => onOpenSection("products")}>
            بازکردن
          </button>
        </article>
        <article className="pro-product-card">
          <h2>فروش و صندوق</h2>
          <p className="pro-muted">صدور فاکتور فروش حضوری.</p>
          <button type="button" className="pro-btn-primary" onClick={() => onOpenSection("sales")}>
            بازکردن
          </button>
        </article>
        <article className="pro-product-card">
          <h2>گزارش و حسابداری</h2>
          <p className="pro-muted">گزارش فروش و مالی — جدا از صندوق.</p>
          <button type="button" className="pro-btn-primary" onClick={() => onOpenSection("reports")}>
            بازکردن
          </button>
        </article>
      </div>

      <h2 style={{ marginTop: "0.5rem" }}>منوهای عملیاتی</h2>
      <div className="pro-product-grid">
        <article className="pro-product-card">
          <h2>مشتریان</h2>
          <p className="pro-muted">پروفایل، جست‌وجو و سابقهٔ خرید مشتری.</p>
          <button type="button" className="pro-btn-primary" onClick={() => onOpenSection("customers")}>
            ورود به مشتریان
          </button>
        </article>
        <article className="pro-product-card">
          <h2>هویت و دانش محصول</h2>
          <p className="pro-muted">فهرست و پرونده کالا — جدا از ورود فیزیکی موجودی.</p>
          <button type="button" className="pro-btn-primary" onClick={() => onOpenSection("products")}>
            مدیریت محصولات
          </button>
        </article>
        <article className="pro-product-card">
          <h2>تعداد و گردش کالا</h2>
          <p className="pro-muted">موجودی، کمبود و گردش؛ تعریف محصول اینجا نیست.</p>
          <button type="button" className="pro-btn-primary" onClick={() => onOpenSection("inventory")}>
            کالا و موجودی
          </button>
        </article>
        <article className="pro-product-card">
          <h2>ورود فیزیکی موجودی</h2>
          <p className="pro-muted">خرید / Stock-In فقط برای محصول از پیش تعریف‌شده.</p>
          <button type="button" className="pro-btn-primary" onClick={() => onOpenSection("purchases")}>
            خرید
          </button>
        </article>
        <article className="pro-product-card">
          <h2>حسابداری و گزارش‌ها</h2>
          <p className="pro-muted">گزارش فروش و مالی.</p>
          <button type="button" className="pro-btn-primary" onClick={() => onOpenSection("reports")}>
            گزارش‌ها
          </button>
        </article>
        <article className="pro-product-card">
          <h2>دانشنامه</h2>
          <p className="pro-muted">دانش پوست، مو، عطر و سایر مراجع.</p>
          <button type="button" className="pro-btn-primary" onClick={() => onOpenSection("encyclopedia")}>
            دانشنامه
          </button>
        </article>
      </div>
    </section>
  );
}
