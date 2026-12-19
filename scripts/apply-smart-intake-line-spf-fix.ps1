# Fixes:
# 1) runComplete was overwriting completed.product_line with empty draft.product_line
# 2) SPF capture missed "SPF: 50" labeled form
$ErrorActionPreference = "Stop"
$panel = "frontend/src/pages/ProductIntakePanel.tsx"
if (-not (Test-Path $panel)) { throw "Missing $panel" }
$t = Get-Content -Raw -Encoding UTF8 $panel

# --- SPF capture in suggestSkinBoxValuesFromText ---
$t = $t.Replace(
  'const spf = capture(/SPF\s*(\d+\+?)/i);',
  'const spf = capture(/SPF\s*[:：]?\s*(\d+\+?)/i) || capture(/(?:^|\n)\s*SPF\s*[:：]?\s*(\d+\+?)/im);'
)

# --- completeFromIntro SPF ---
$t = $t.Replace(
  'const spfM = text.match(/SPF\s*(\d+\+?)/i);',
  'const spfM = text.match(/SPF\s*[:：]?\s*(\d+\+?)/i);'
)

# --- runComplete: do not wipe product_line; force SKIN+SUNSCREEN from text ---
$oldRun = @'
  function runComplete() {
    if (!intro.trim()) {
      setErr("ابتدا خلاصه معرفی محصول را بنویسید.");
      return;
    }
    const completed = completeFromIntro(intro);
    if (editing) completed.product_id = draft.product_id;
    completed.product_line = draft.product_line;
    setDraft(completed);
    if (draft.product_line === "SKIN" || !String(draft.product_line || "").trim()) {
      const tmpl = suggestSkinTemplateFromText(intro);
      try { if (!isApprovedSevenProduct) setSkinTemplate(tmpl); } catch {}
      const boxes = suggestSkinBoxValuesFromText(intro, tmpl);
      setSkinBoxValues(boxes);
    }clearDuplicateState();
    setErr(null);
    setMsg("پیشنهاد تکمیل شد — نیاز به تأیید اپراتور. قالب و خانه‌های ویژگی پوست (در صورت کاربرد) پیشنهادی پر شدند؛ «پیدا نشد» را دستی کامل کنید.");
  }
'@

$newRun = @'
  function runComplete() {
    if (!intro.trim()) {
      setErr("ابتدا خلاصه معرفی محصول را بنویسید.");
      return;
    }
    const completed = completeFromIntro(intro);
    if (editing) completed.product_id = draft.product_id;
    // Prefer line inferred from paste; only fall back to current draft
    if (!String(completed.product_line || "").trim()) {
      completed.product_line = draft.product_line;
    }
    if (!String(completed.product_line || "").trim() && /ضد\s*آفتاب|ضدآفتاب|sunscreen|\bspf\b/i.test(intro)) {
      completed.product_line = "SKIN";
    }
    setDraft(completed);
    const line = String(completed.product_line || "").trim().toUpperCase();
    if (line === "SKIN" || !line) {
      const tmpl = suggestSkinTemplateFromText(intro);
      try { if (!isApprovedSevenProduct) setSkinTemplate(tmpl); } catch {}
      const boxes = suggestSkinBoxValuesFromText(intro, tmpl);
      // Ensure SPF box filled from labeled "SPF: 50"
      if (tmpl === "SUNSCREEN" && (!boxes["SPF"] || boxes["SPF"] === "پیدا نشد")) {
        const m = intro.match(/SPF\s*[:：]?\s*(\d+\+?)/i);
        if (m) boxes["SPF"] = `SPF ${m[1]}`;
      }
      if (completed.spf && tmpl === "SUNSCREEN") {
        boxes["SPF"] = completed.spf.startsWith("SPF") ? completed.spf : `SPF ${completed.spf}`;
      }
      setSkinBoxValues(boxes);
    }
    clearDuplicateState();
    setErr(null);
    const priceHint = (completed as { purchase_price_toman?: number }).purchase_price_toman;
    const qtyHint = (completed as { stock_quantity?: number }).stock_quantity;
    const buyHint =
      priceHint || qtyHint
        ? ` | بعداً در منوی خرید: تعداد ${qtyHint ?? "—"} × ${priceHint ?? "—"} تومان`
        : "";
    setMsg("پیشنهاد تکمیل شد — لاین/قالب/SPF را یک‌بار چشم بزنید." + buyHint);
  }
'@

if (-not $t.Contains('completed.product_line = draft.product_line;')) {
  Write-Host "runComplete may already be patched or diverged"
} else {
  if ($t.Contains($oldRun)) {
    $t = $t.Replace($oldRun, $newRun)
    Write-Host "runComplete replaced"
  } else {
    # fallback: only fix the wipe line
    $t = $t.Replace(
      "    completed.product_line = draft.product_line;",
      "    if (!String(completed.product_line || `"`").trim()) completed.product_line = draft.product_line;`r`n    if (!String(completed.product_line || `"`").trim() && /ضد\s*آفتاب|ضدآفتاب|sunscreen|\bspf\b/i.test(intro)) completed.product_line = `"SKIN`";"
    )
    Write-Host "product_line wipe fixed (fallback)"
  }
}

Set-Content -Path $panel -Value $t -Encoding UTF8
Write-Host "Saved $panel"
