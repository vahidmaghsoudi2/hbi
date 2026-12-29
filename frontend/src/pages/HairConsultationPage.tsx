import { FormEvent, useState } from "react";
import { Link } from "react-router-dom";

const API_BASE = import.meta.env.VITE_API_BASE || "";

type ConsultationResult = {
  diagnosis_fa: string;
  feasibility_fa: string;
  scenarios: Array<{
    key: string;
    title_fa: string;
    description_fa: string;
    is_primary: boolean;
  }>;
  primary_key: string;
  warnings: string[];
  missing_fields: string[];
  zone_formulation_needed: boolean;
  requires_operator_approval: boolean;
  next_action_fa: string;
  engine_state: string;
};

type ApiResponse = {
  consultation: ConsultationResult;
  consultation_text_fa: string;
  case_id: string;
  request_id: string;
  synthetic: boolean;
};

const initialForm = {
  case_id: "SYNTHETIC-CONSULT-001",
  previous_color: "شرابی",
  target_shade: "7.53",
  target_level: "7",
  current_level: "5",
  gray_percent: "30",
  porosity: "medium",
  last_color_days_ago: "20",
  notes: "سومین رنگ شکلاتی کاتالوگ",
};

export default function HairConsultationPage() {
  const [form, setForm] = useState(initialForm);
  const [result, setResult] = useState<ApiResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const adminToken = sessionStorage.getItem("hbi_admin_access_token");

  function update(field: string, value: string) {
    setForm((prev) => ({ ...prev, [field]: value }));
  }

  async function onSubmit(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError(null);
    setResult(null);

    const body = {
      case_id: form.case_id.trim(),
      hair: {
        previous_color: form.previous_color.trim() || null,
        target_shade: form.target_shade.trim() || null,
        target_level: form.target_level ? Number(form.target_level) : null,
        current_level: form.current_level ? Number(form.current_level) : null,
        gray_percent: form.gray_percent ? Number(form.gray_percent) : null,
        porosity: form.porosity || "medium",
        last_color_days_ago: form.last_color_days_ago
          ? Number(form.last_color_days_ago)
          : null,
        notes: form.notes.trim() || null,
      },
    };

    try {
      const res = await fetch(`${API_BASE}/api/v1/hair/consultation/evaluate`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          ...(adminToken ? { Authorization: `Bearer ${adminToken}` } : {}),
        },
        body: JSON.stringify(body),
      });

      if (!res.ok) {
        const text = await res.text();
        throw new Error(`${res.status}: ${text}`);
      }

      const data = (await res.json()) as ApiResponse;
      setResult(data);
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : String(cause));
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="main hair-consultation-page" dir="rtl">
      <div className="row" style={{ justifyContent: "space-between" }}>
        <div>
          <p className="meta">HBI / رنگ مو / مشاوره نسخه ۱</p>
          <h1>مشاوره ترکیب رنگ مو</h1>
          <p className="lead">
            تشخیص ریسک، سه سناریو، و هشدار جدی. تصمیم نهایی با اپراتور است.
          </p>
        </div>
        <Link className="btn secondary" to="/">
          بازگشت به صفحه اصلی
        </Link>
      </div>

      <div className="alert" role="note">
        <strong>محدودیت:</strong> فقط داده مصنوعی (SYNTHETIC-) مجاز است. این صفحه
        دستور اجرای شیمیایی صادر نمی‌کند.
      </div>

      {!adminToken && (
        <div className="alert error" role="alert">
          نشست مدیر موجود نیست. ابتدا وارد سامانه شوید.
        </div>
      )}

      <form className="card" onSubmit={onSubmit}>
        <h2>اطلاعات کیس</h2>
        <div className="hair-specialist-fields">
          <label>
            شناسه پرونده مصنوعی
            <input
              value={form.case_id}
              onChange={(e) => update("case_id", e.target.value)}
              required
              pattern="SYNTHETIC-.+"
              title="باید با SYNTHETIC- شروع شود"
            />
          </label>
          <label>
            رنگ قبلی
            <input
              value={form.previous_color}
              onChange={(e) => update("previous_color", e.target.value)}
              placeholder="مثلاً شرابی"
            />
          </label>
          <label>
            رنگ / شماره هدف
            <input
              value={form.target_shade}
              onChange={(e) => update("target_shade", e.target.value)}
              placeholder="مثلاً 7.53 یا شکلاتی"
            />
          </label>
          <label>
            سطح هدف
            <input
              type="number"
              min={1}
              max={10}
              value={form.target_level}
              onChange={(e) => update("target_level", e.target.value)}
            />
          </label>
          <label>
            سطح فعلی
            <input
              type="number"
              min={1}
              max={10}
              value={form.current_level}
              onChange={(e) => update("current_level", e.target.value)}
            />
          </label>
          <label>
            درصد سفیدی
            <input
              type="number"
              min={0}
              max={100}
              value={form.gray_percent}
              onChange={(e) => update("gray_percent", e.target.value)}
            />
          </label>
          <label>
            تخلخل
            <select
              value={form.porosity}
              onChange={(e) => update("porosity", e.target.value)}
            >
              <option value="low">کم</option>
              <option value="medium">متوسط</option>
              <option value="high">بالا</option>
            </select>
          </label>
          <label>
            روز از آخرین رنگ
            <input
              type="number"
              min={0}
              value={form.last_color_days_ago}
              onChange={(e) => update("last_color_days_ago", e.target.value)}
            />
          </label>
          <label>
            یادداشت
            <input
              value={form.notes}
              onChange={(e) => update("notes", e.target.value)}
            />
          </label>
        </div>

        <div className="row">
          <button type="submit" disabled={busy || !adminToken}>
            {busy ? "در حال دریافت مشاوره…" : "دریافت مشاوره"}
          </button>
          <button
            type="button"
            className="secondary"
            disabled={busy}
            onClick={() => {
              setForm(initialForm);
              setResult(null);
              setError(null);
            }}
          >
            بازنشانی نمونه
          </button>
        </div>
      </form>

      {error && (
        <div className="alert error" role="alert">
          <strong>مشاوره دریافت نشد.</strong>
          <pre>{error}</pre>
        </div>
      )}

      {result && (
        <section aria-live="polite">
          <div className="card">
            <h2>پاسخ مشاوره</h2>
            <pre
              style={{
                whiteSpace: "pre-wrap",
                direction: "rtl",
                textAlign: "right",
                background: "#f8f8f8",
                padding: "1rem",
                borderRadius: "8px",
                lineHeight: 1.7,
              }}
            >
              {result.consultation_text_fa}
            </pre>
          </div>

          <div className="card">
            <h2>جزئیات ساخت‌یافته</h2>
            <dl className="hair-specialist-dl">
              <div>
                <dt>حالت موتور</dt>
                <dd>{result.consultation.engine_state}</dd>
              </div>
              <div>
                <dt>سناریوی اصلی</dt>
                <dd>{result.consultation.primary_key}</dd>
              </div>
              <div>
                <dt>Zone Formulation</dt>
                <dd>
                  {result.consultation.zone_formulation_needed ? "بله" : "خیر"}
                </dd>
              </div>
              <div>
                <dt>تأیید اپراتور</dt>
                <dd>الزامی</dd>
              </div>
              <div>
                <dt>Request ID</dt>
                <dd>{result.request_id}</dd>
              </div>
            </dl>
          </div>
        </section>
      )}
    </main>
  );
}
