import { FormEvent, useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

const API_BASE = import.meta.env?.VITE_API_BASE ?? "/api/v1";

export default function AdminLoginPage() {
  const navigate = useNavigate();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [status, setStatus] = useState("در حال ورود مستقیم محلی...");

  function persistSession(accessToken: string, refreshToken?: string) {
    sessionStorage.setItem("hbi_admin_access_token", accessToken);
    if (refreshToken) {
      sessionStorage.setItem("hbi_admin_refresh_token", refreshToken);
    }
    sessionStorage.setItem("hbi_operator_access_token", accessToken);
  }

  async function enterLocalWithoutPassword() {
    setBusy(true);
    setError("");
    setStatus("در حال دریافت نشست محلی...");
    try {
      const response = await fetch(`${API_BASE}/auth/pilot-operator-token`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: "{}",
      });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) {
        const detail = typeof data?.detail === "string" ? data.detail : JSON.stringify(data?.detail || data);
        throw new Error(detail || "ورود مستقیم محلی ناموفق بود.");
      }
      if (!data.access_token) {
        throw new Error("پاسخ سرور توکن نداشت.");
      }
      persistSession(data.access_token, data.refresh_token);
      setStatus("ورود موفق — انتقال به Homepage...");
      navigate("/");
    } catch (err) {
      setError(err instanceof Error ? err.message : "ورود مستقیم ناموفق بود.");
      setStatus("ورود خودکار انجام نشد. می‌توانید دوباره تلاش کنید.");
    } finally {
      setBusy(false);
    }
  }

  // Single-operator local: enter automatically; no username/password required.
  useEffect(() => {
    const existing = sessionStorage.getItem("hbi_admin_access_token");
    if (existing) {
      navigate("/");
      return;
    }
    void enterLocalWithoutPassword();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  async function submit(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {
      const response = await fetch(`${API_BASE}/auth/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username, password }),
      });
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data?.detail || "ورود ناموفق بود.");
      }
      persistSession(data.access_token, data.refresh_token);
      navigate("/");
    } catch (err) {
      setError(err instanceof Error ? err.message : "ورود ناموفق بود.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main style={{ maxWidth: 480, margin: "60px auto", padding: 24 }}>
      <h1>ورود به Homepage</h1>
      <p style={{ lineHeight: 1.6 }}>
        محیط تک‌اپراتوری: ورود مستقیم محلی بدون نام کاربری و رمز.
      </p>
      <p style={{ fontWeight: 600 }}>{status}</p>

      <button
        type="button"
        onClick={() => void enterLocalWithoutPassword()}
        disabled={busy}
        style={{
          width: "100%",
          padding: "12px 16px",
          marginTop: 12,
          marginBottom: 20,
          fontWeight: 600,
          cursor: busy ? "wait" : "pointer",
        }}
      >
        {busy ? "در حال ورود..." : "تلاش دوباره — ورود مستقیم محلی"}
      </button>

      <details>
        <summary style={{ cursor: "pointer", marginBottom: 12 }}>ورود با نام کاربری و رمز (اختیاری)</summary>
        <form onSubmit={submit} noValidate>
          <label style={{ display: "block", marginBottom: 12 }}>
            نام کاربری
            <input
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              autoComplete="username"
              style={{ display: "block", width: "100%", marginTop: 4 }}
            />
          </label>
          <label style={{ display: "block", marginBottom: 12 }}>
            رمز عبور
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              autoComplete="current-password"
              style={{ display: "block", width: "100%", marginTop: 4 }}
            />
          </label>
          <button type="submit" disabled={busy}>
            {busy ? "در حال ورود..." : "ورود با رمز"}
          </button>
        </form>
      </details>

      {error && (
        <p role="alert" style={{ color: "#b91c1c", marginTop: 16 }}>
          {error}
        </p>
      )}
    </main>
  );
}
