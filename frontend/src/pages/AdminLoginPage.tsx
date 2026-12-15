import { FormEvent, useState } from "react";
import { useNavigate } from "react-router-dom";

const API_BASE = import.meta.env?.VITE_API_BASE ?? "/api/v1";

export default function AdminLoginPage() {
  const navigate = useNavigate();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  function persistSession(accessToken: string, refreshToken?: string) {
    sessionStorage.setItem("hbi_admin_access_token", accessToken);
    if (refreshToken) {
      sessionStorage.setItem("hbi_admin_refresh_token", refreshToken);
    }
    sessionStorage.setItem("hbi_operator_access_token", accessToken);
  }

  /** Single-operator local entry — no username/password. Backend disables this in production. */
  async function enterLocalWithoutPassword() {
    setBusy(true);
    setError("");
    try {
      const response = await fetch(`${API_BASE}/auth/pilot-operator-token`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: "{}",
      });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) {
        throw new Error(
          data?.detail ||
            "ورود مستقیم محلی در دسترس نیست. Backend را بررسی کنید یا با نام کاربری وارد شوید.",
        );
      }
      persistSession(data.access_token, data.refresh_token);
      navigate("/");
    } catch (err) {
      setError(err instanceof Error ? err.message : "ورود مستقیم ناموفق بود.");
    } finally {
      setBusy(false);
    }
  }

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
    <main style={{ maxWidth: 420, margin: "60px auto", padding: 24 }}>
      <h1>ورود به Homepage</h1>
      <p style={{ lineHeight: 1.6 }}>
        این سیستم برای اپراتور واحد پیکربندی شده است. در محیط محلی می‌توانید بدون نام کاربری و رمز وارد شوید.
      </p>

      <button
        type="button"
        onClick={() => void enterLocalWithoutPassword()}
        disabled={busy}
        style={{
          width: "100%",
          padding: "12px 16px",
          marginBottom: 20,
          fontWeight: 600,
          cursor: busy ? "wait" : "pointer",
        }}
      >
        {busy ? "در حال ورود..." : "ورود مستقیم محلی (بدون رمز)"}
      </button>

      <details>
        <summary style={{ cursor: "pointer", marginBottom: 12 }}>ورود با نام کاربری و رمز (اختیاری)</summary>
        <form onSubmit={submit}>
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
