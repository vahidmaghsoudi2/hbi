import { ReactNode, useEffect, useState } from "react";
import { Routes, Route, Navigate } from "react-router-dom";
import NewHomePage from "./pages/NewHomePage";
import PilotPage from "./pages/PilotPage";
import RecommendationPage from "./pages/RecommendationPage";
import AccountingHomePage from "./pages/AccountingHomePage";
import InventoryHomePage from "./pages/InventoryHomePage";
import PurchasePage from "./pages/PurchasePage";
import AdminLoginPage from "./pages/AdminLoginPage";
import HairSpecialistPreviewPage from "./pages/HairSpecialistPreviewPage";

const API_BASE = import.meta.env?.VITE_API_BASE ?? "/api/v1";

/**
 * Single-operator local Homepage: obtain pilot-operator-token automatically.
 * Backend disables this endpoint when HBI_ENV=production.
 */
async function ensureLocalOperatorSession(): Promise<boolean> {
  const existing =
    sessionStorage.getItem("hbi_admin_access_token") ||
    sessionStorage.getItem("hbi_operator_access_token");
  if (existing) {
    sessionStorage.setItem("hbi_admin_access_token", existing);
    sessionStorage.setItem("hbi_operator_access_token", existing);
    return true;
  }
  try {
    const response = await fetch(`${API_BASE}/auth/pilot-operator-token`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: "{}",
    });
    if (!response.ok) return false;
    const data = await response.json();
    if (!data?.access_token) return false;
    sessionStorage.setItem("hbi_admin_access_token", data.access_token);
    sessionStorage.setItem("hbi_operator_access_token", data.access_token);
    if (data.refresh_token) {
      sessionStorage.setItem("hbi_admin_refresh_token", data.refresh_token);
    }
    return true;
  } catch {
    return false;
  }
}

function AdminGate({ children }: { children: ReactNode }) {
  const [state, setState] = useState<"loading" | "in" | "out">("loading");

  useEffect(() => {
    let cancelled = false;
    void (async () => {
      const ok = await ensureLocalOperatorSession();
      if (!cancelled) setState(ok ? "in" : "out");
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  if (state === "loading") {
    return (
      <main style={{ maxWidth: 480, margin: "60px auto", padding: 24 }}>
        <p>در حال ورود خودکار به Homepage...</p>
      </main>
    );
  }
  if (state === "out") {
    return <Navigate to="/login" replace />;
  }
  return <>{children}</>;
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<AdminLoginPage />} />
      <Route path="/hair/specialist-preview" element={<AdminGate><HairSpecialistPreviewPage /></AdminGate>} />
      <Route path="/" element={<AdminGate><NewHomePage /></AdminGate>} />
      <Route path="/catalog" element={<Navigate to="/" replace />} />
      {/* HBI has one system user: the Admin/Operator. Customer records do not
          grant browser access to operational pages. API authorization remains
          independently enforced by the backend. */}
      <Route path="/pilot" element={<AdminGate><PilotPage /></AdminGate>} />
      <Route path="/recommendation" element={<AdminGate><RecommendationPage /></AdminGate>} />
      <Route path="/accounting" element={<AdminGate><AccountingHomePage /></AdminGate>} />
      <Route path="/inventory" element={<AdminGate><InventoryHomePage /></AdminGate>} />
      <Route path="/purchase" element={<AdminGate><PurchasePage /></AdminGate>} />
    </Routes>
  );
}
