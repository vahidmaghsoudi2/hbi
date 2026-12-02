import { FormEvent, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { listManageableProducts, stockInInventory, getCurrentFx } from "../api/client";
import type { ProductDTO } from "../types/api";

type StockInResult = {
  inventory?: Record<string, unknown>;
  movement?: Record<string, unknown>;
  before_quantity?: number;
};

export default function PurchasePage() {
  const [adminToken, setAdminToken] = useState<string | null>(() =>
    sessionStorage.getItem("hbi_admin_access_token")
  );
  const [products, setProducts] = useState<ProductDTO[]>([]);
  const [productId, setProductId] = useState("");
  const [quantity, setQuantity] = useState(1);
  const [purchasePriceUsd, setPurchasePriceUsd] = useState("");
  const [fxRate, setFxRate] = useState<number | null>(null);
  const [manualFx, setManualFx] = useState("");
  const [fxBusy, setFxBusy] = useState(false);
  const [note, setNote] = useState("");
  const [referenceId, setReferenceId] = useState("");
  const [loading, setLoading] = useState(false);
  const [loadingProducts, setLoadingProducts] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [status, setStatus] = useState<string | null>(null);
  const [result, setResult] = useState<StockInResult | null>(null);

  async function load() {
    const token = sessionStorage.getItem("hbi_admin_access_token");
    setAdminToken(token);
    if (!token) return;
    setLoadingProducts(true);
    setError(null);
    try {
      const [items, fx] = await Promise.all([
        listManageableProducts(token),
        getCurrentFx(),
      ]);
      setProducts(Array.isArray(items) ? items : []);
      setFxRate(fx.fx_rate_usd_to_irr);
      if (fx.fx_rate_usd_to_irr == null) {
        setError("نرخ ارز در سیستم ثبت نشده؛ می‌توانید زیر فرم نرخ دستی بدهید.");
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
      setProducts([]);
      setFxRate(null);
    } finally {
      setLoadingProducts(false);
    }
  }

  useEffect(() => {
    void load();
  }, []);


  function resolveFxRate(): number | null {
    if (fxRate != null && fxRate > 0) return fxRate;
    const n = Number(manualFx);
    return Number.isFinite(n) && n > 0 ? n : null;
  }

  async function saveOperationalFx() {
    setError(null);
    setStatus(null);
    const token = sessionStorage.getItem("hbi_admin_access_token");
    if (!token) {
      setError("برای ثبت نرخ ارز نشست Admin لازم است.");
      return;
    }
    const n = Number(manualFx);
    if (!Number.isFinite(n) || n <= 0) {
      setError("نرخ ارز معتبر وارد کنید (مثلاً 600000).");
      return;
    }
    setFxBusy(true);
    try {
      const res = await fetch((import.meta.env?.VITE_API_BASE ?? "/api/v1") + "/fx/operational", {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: "Bearer " + token },
        body: JSON.stringify({ fx_rate_usd_to_irr: n, note: "set from purchase page" }),
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        const detail = data && data.detail != null ? String(data.detail) : "ثبت نرخ ارز ناموفق بود";
        throw new Error(detail);
      }
      setFxRate(n);
      setStatus("نرخ عملیاتی ارز ثبت شد: " + n.toLocaleString("en-US"));
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setFxBusy(false);
    }
  }

  async function submit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setStatus(null);
    setResult(null);

    const token = sessionStorage.getItem("hbi_admin_access_token");
    if (!token) {
      setError("برای ثبت خرید نشست Admin لازم است.");
      return;
    }
    if (!productId) {
      setError("محصول را انتخاب کنید.");
      return;
    }
    const quantityValue = Number(quantity);
    const priceValue = Number(purchasePriceUsd);
    if (!Number.isInteger(quantityValue) || quantityValue <= 0) {
      setError("تعداد باید یک عدد صحیح مثبت باشد.");
      return;
    }
    if (!Number.isFinite(priceValue) || priceValue < 0) {
      setError("قیمت خرید دلاری نامعتبر است.");
      return;
    }
    const effectiveFx = resolveFxRate();
    if (effectiveFx == null) {
      setError("نرخ ارز لازم است: یا از سیستم بیاید یا در کادر زیر وارد و ثبت کنید.");
      return;
    }

    setLoading(true);
    try {
      const response = await stockInInventory(
        {
          product_id: productId,
          quantity: quantityValue,
          purchase_price_usd: priceValue,
          fx_rate_usd_to_irr: effectiveFx,
          note: note.trim() || undefined,
          reference_type: referenceId.trim() ? "PURCHASE" : undefined,
          reference_id: referenceId.trim() || undefined,
        },
        token
      );
      setResult(response);
      setStatus("خرید/ورود کالا با موفقیت ثبت شد.");
      setQuantity(1);
      setPurchasePriceUsd("");
      setNote("");
      setReferenceId("");
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="home-root pro-home">
      <header className="pro-header">
        <div className="pro-header-inner">
          <div className="pro-brand">
            <span className="pro-brand-mark">HBI</span>
            <div>
              <div className="pro-brand-title">گالری مقصودی</div>
              <div className="pro-brand-sub">ثبت خرید و ورود کالا</div>
            </div>
          </div>
          <nav className="pro-nav" aria-label="بخش‌های خرید">
            <Link to="/" className="pro-nav-btn">بازگشت به مرکز عملیات روزانه</Link>
            <Link to="/inventory?section=inventory" className="pro-nav-btn">کالا و موجودی</Link>
          </nav>
        </div>
      </header>

      <main className="pro-main">
        <section className="pro-panel">
          <div className="pro-panel-head">
            <div>
              <h1>خرید / ورود کالا</h1>
              <p className="pro-lead">
                دو مرحله جدا: ۱) تعریف هویت کالا (اگر جدید است) ۲) ورود تعداد به انبار.
              </p>
            </div>
            <span className="pro-status-msg">{adminToken ? "Admin فعال" : "Admin لازم است"}</span>
          </div>

          {!adminToken ? (
            <div className="pro-alert" role="alert">
              نشست Admin در این مرورگر وجود ندارد. ابتدا نشست مدیریتی را ایجاد کنید، سپس این صفحه را نوسازی کنید.
            </div>
          ) : null}

          {error ? <div className="pro-alert" role="alert">{error}</div> : null}
          {status ? <div className="pro-status-bar"><span className="dot on" /><span className="pro-status-msg">{status}</span></div> : null}

          <form className="pro-form" onSubmit={submit}>
            <fieldset className="pro-fieldset">
              <legend>۱) کالا</legend>
              <label className="pro-label" htmlFor="purchase-product">محصول *</label>
              <select
                id="purchase-product"
                className="pro-input"
                value={productId}
                onChange={(e) => setProductId(e.target.value)}
                disabled={!adminToken || loadingProducts || loading}
              >
                <option value="">انتخاب محصول…</option>
                {products.map((p) => (
                  <option key={p.product_id} value={p.product_id}>
                    {p.product_name} · {p.brand} · {p.product_id}
                  </option>
                ))}
              </select>
              {!loadingProducts && adminToken && products.length === 0 ? (
                <p className="pro-muted">هنوز محصولی در سیستم تعریف نشده است.</p>
              ) : null}
              <div className="pro-product-grid" style={{ marginTop: "0.75rem" }}>
                <article className="pro-product-card">
                  <h3>مرحله ۱ — کالای جدید؟</h3>
                  <p className="pro-muted">نام یا توضیح را در ورود محصول بدهید، پیشنهاد سیستم را بپذیرید یا ویرایش کنید. هنوز موجودی ثبت نمی‌شود.</p>
                  <Link
                    to="/"
                    className="pro-btn-secondary"
                    onClick={() => sessionStorage.setItem("hbi_goto", "product-intake")}
                  >
                    رفتن به تعریف هوشمند محصول
                  </Link>
                </article>
                <article className="pro-product-card">
                  <h3>مرحله ۲ — ورود به انبار</h3>
                  <p className="pro-muted">از لیست زیر کالای ازقبل‌تعریف‌شده را انتخاب کنید، تعداد و قیمت خرید را بزنید، ثبت کنید.</p>
                </article>
              </div>
            </fieldset>

            <fieldset className="pro-fieldset">
              <legend>۲) خرید</legend>
              <div className="pro-grid-2">
                <div>
                  <label className="pro-label" htmlFor="purchase-quantity">تعداد *</label>
                  <input
                    id="purchase-quantity"
                    className="pro-input"
                    type="number"
                    min="1"
                    step="1"
                    value={quantity}
                    onChange={(e) => setQuantity(Number(e.target.value))}
                    disabled={!adminToken || loading}
                  />
                </div>
                <div>
                  <label className="pro-label" htmlFor="purchase-price">قیمت خرید هر واحد (USD) *</label>
                  <input
                    id="purchase-price"
                    className="pro-input"
                    type="number"
                    min="0"
                    step="0.01"
                    value={purchasePriceUsd}
                    onChange={(e) => setPurchasePriceUsd(e.target.value)}
                    placeholder="مثلاً 12.50"
                    disabled={!adminToken || loading}
                  />
                </div>
              </div>
              <p className="pro-summary">
                <div>
                  <p className="pro-muted">نرخ عملیاتی سیستم: <strong>{fxRate == null ? "ثبت نشده" : fxRate.toLocaleString("en-US") + " IRR / USD"}</strong></p>
                  {fxRate == null ? (
                    <div className="pro-grid-2" style={{ marginTop: "0.5rem" }}>
                      <div>
                        <label className="pro-label" htmlFor="manual-fx">نرخ دستی (IRR برای ۱ USD)</label>
                        <input id="manual-fx" className="pro-input" type="number" min="1" step="1" value={manualFx} onChange={(e) => setManualFx(e.target.value)} placeholder="مثال: 600000" />
                      </div>
                      <div style={{ alignSelf: "end" }}>
                        <button type="button" className="pro-btn-secondary" disabled={fxBusy || !adminToken} onClick={() => void saveOperationalFx()}>
                          {fxBusy ? "در حال ثبت نرخ…" : "ثبت نرخ در سیستم"}
                        </button>
                      </div>
                    </div>
                  ) : null}
                </div>
              </p>
            </fieldset>

            <fieldset className="pro-fieldset">
              <legend>۳) ثبت مرجع</legend>
              <div className="pro-grid-2">
                <div>
                  <label className="pro-label" htmlFor="purchase-reference">شناسه فاکتور / مرجع</label>
                  <input
                    id="purchase-reference"
                    className="pro-input"
                    value={referenceId}
                    onChange={(e) => setReferenceId(e.target.value)}
                    placeholder="اختیاری"
                    disabled={!adminToken || loading}
                  />
                </div>
                <div>
                  <label className="pro-label" htmlFor="purchase-note">یادداشت</label>
                  <input
                    id="purchase-note"
                    className="pro-input"
                    value={note}
                    onChange={(e) => setNote(e.target.value)}
                    placeholder="اختیاری"
                    disabled={!adminToken || loading}
                  />
                </div>
              </div>
            </fieldset>

            <div className="pro-actions">
              <button type="submit" className="pro-btn-primary" disabled={!adminToken || loading || resolveFxRate() == null}>
                {loading ? "در حال ثبت…" : "ثبت خرید"}
              </button>
              <button type="button" className="pro-btn-secondary" onClick={() => void load()} disabled={loading}>
                نوسازی
              </button>
            </div>
          </form>

          {result ? (
            <section className="pro-panel" style={{ marginTop: "1rem" }}>
              <h2>نتیجه ثبت</h2>
              <p className="pro-muted">
                موجودی قبل از خرید: {String(result.before_quantity ?? "—")} ·
                موجودی بعد از خرید: {String(result.inventory?.quantity_available ?? "—")}
              </p>
              <p className="pro-muted">
                حرکت انبار: {String(result.movement?.movement_type ?? "—")} ·
                مبلغ تومان: {String(result.movement?.amount_toman ?? "—")}
              </p>
            </section>
          ) : null}
        </section>
      </main>
    </div>
  );
}
