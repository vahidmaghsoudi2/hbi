import type { InventoryReportRow, SalesReportDTO, StockMovementDTO } from "../../types/api";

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
  dashboardSalesMonth: SalesReportDTO | null;
  dashboardLowStock: InventoryReportRow[] | null;
  dashboardInventory: InventoryReportRow[] | null;
  dashboardMovements: StockMovementDTO[] | null;
  dashboardLoading: boolean;
  dashboardError: string | null;
  detailsOpen: boolean;
  onToggleDetails: () => void;
  onRefreshDashboard: () => void;
  onOpenSection: (section: HomeMainSection) => void;
};

/** صفحه اول یکپارچه: نوار وضعیت + دسترسی سریع + منوها + جزئیات بازشو */
export function HomeQuickShell({
  dashboardSales,
  dashboardSalesMonth,
  dashboardLowStock,
  dashboardInventory,
  dashboardMovements,
  dashboardLoading,
  dashboardError,
  detailsOpen,
  onToggleDetails,
  onRefreshDashboard,
  onOpenSection,
}: HomeQuickShellProps) {
  return (
    <section className="pro-panel" aria-labelledby="main-menu-title">
      <h1 id="main-menu-title">مرکز عملیات روزانه گالری</h1>
      <p className="pro-lead">چهار مسیر اصلی روزمره؛ جزئیات داشبورد در همین صفحه باز می‌شود.</p>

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
              onClick={onToggleDetails}
            >
              {detailsOpen ? "بستن جزئیات" : "جزئیات بیشتر"}
            </button>
          </div>
        </div>
        {dashboardError ? (
          <p className="pro-error" style={{ marginTop: "0.5rem" }}>
            {dashboardError}
          </p>
        ) : null}
      </div>

      {detailsOpen ? (
        <div className="pro-product-card" style={{ marginBottom: "1.25rem" }} aria-label="جزئیات داشبورد">
          <div className="pro-product-grid">
            <div>
              <div className="pro-muted">فروش این ماه</div>
              <div className="pro-summary">
                {dashboardSalesMonth
                  ? dashboardSalesMonth.revenue_toman.toLocaleString("fa-IR") + " تومان"
                  : "—"}
              </div>
              <div className="pro-muted">
                {dashboardSalesMonth
                  ? dashboardSalesMonth.sale_count.toLocaleString("fa-IR") + " تراکنش"
                  : ""}
              </div>
            </div>
            <div>
              <div className="pro-muted">نیازمند توجه</div>
              <div className="pro-summary">
                {dashboardLowStock && dashboardLowStock.length > 0
                  ? dashboardLowStock.length.toLocaleString("fa-IR") + " کمبود موجودی"
                  : "مورد فوری موجودی ثبت نشده"}
              </div>
              {dashboardLowStock && dashboardLowStock.length > 0 ? (
                <button
                  type="button"
                  className="pro-btn-secondary"
                  style={{ marginTop: "0.35rem" }}
                  onClick={() => onOpenSection("inventory")}
                >
                  کالا و موجودی
                </button>
              ) : null}
            </div>
          </div>
          <div style={{ marginTop: "0.75rem" }}>
            <div className="pro-muted" style={{ marginBottom: "0.35rem" }}>
              گردش اخیر
            </div>
            {dashboardMovements === null ? (
              <p className="pro-muted">گردش اخیر در دسترس نیست.</p>
            ) : dashboardMovements.length === 0 ? (
              <p className="pro-muted">گردشی برای نمایش ثبت نشده است.</p>
            ) : (
              <ul className="pro-ol" style={{ marginBottom: 0 }}>
                {dashboardMovements.slice(0, 5).map((m) => (
                  <li key={m.movement_id}>
                    {m.movement_type || "گردش"} · {m.product_id} ·{" "}
                    {m.quantity_delta?.toLocaleString("fa-IR")}
                  </li>
                ))}
              </ul>
            )}
          </div>
        </div>
      ) : null}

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
          <p className="pro-muted">هویت و دانش محصول (نه انبار).</p>
          <button type="button" className="pro-btn-primary" onClick={() => onOpenSection("products")}>
            بازکردن
          </button>
        </article>
        <article className="pro-product-card">
          <h2>فروش و صندوق</h2>
          <p className="pro-muted">فاکتور فروش حضوری.</p>
          <button type="button" className="pro-btn-primary" onClick={() => onOpenSection("sales")}>
            بازکردن
          </button>
        </article>
        <article className="pro-product-card">
          <h2>گزارش و حسابداری</h2>
          <p className="pro-muted">گزارش فروش و مالی.</p>
          <button type="button" className="pro-btn-primary" onClick={() => onOpenSection("reports")}>
            بازکردن
          </button>
        </article>
      </div>

      <h2 style={{ marginTop: "0.5rem" }}>منوهای عملیاتی</h2>
      <div className="pro-product-grid">
        <article className="pro-product-card">
          <h2>مشتریان</h2>
          <p className="pro-muted">پروفایل و سابقه خرید.</p>
          <button type="button" className="pro-btn-primary" onClick={() => onOpenSection("customers")}>
            مشتریان
          </button>
        </article>
        <article className="pro-product-card">
          <h2>هویت محصول</h2>
          <p className="pro-muted">فهرست و ورود محصول.</p>
          <button type="button" className="pro-btn-primary" onClick={() => onOpenSection("products")}>
            مدیریت محصولات
          </button>
        </article>
        <article className="pro-product-card">
          <h2>تعداد و گردش</h2>
          <p className="pro-muted">موجودی و کمبود.</p>
          <button type="button" className="pro-btn-primary" onClick={() => onOpenSection("inventory")}>
            کالا و موجودی
          </button>
        </article>
        <article className="pro-product-card">
          <h2>ورود فیزیکی</h2>
          <p className="pro-muted">خرید / Stock-In.</p>
          <button type="button" className="pro-btn-primary" onClick={() => onOpenSection("purchases")}>
            خرید
          </button>
        </article>
        <article className="pro-product-card">
          <h2>گزارش‌ها</h2>
          <p className="pro-muted">فروش و مالی.</p>
          <button type="button" className="pro-btn-primary" onClick={() => onOpenSection("reports")}>
            حسابداری
          </button>
        </article>
        <article className="pro-product-card">
          <h2>دانشنامه</h2>
          <p className="pro-muted">مراجع پوست و سایر.</p>
          <button type="button" className="pro-btn-primary" onClick={() => onOpenSection("encyclopedia")}>
            دانشنامه
          </button>
        </article>
      </div>
    </section>
  );
}
