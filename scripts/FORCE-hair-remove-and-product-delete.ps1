# FORCE apply on LOCAL tree. Run ONLY on Homepage work branch (not after start-hbi master reset).
$ErrorActionPreference = "Stop"
Set-Location E:\HBI_GitHub_Current

$branch = "agent/grok/homepage-v1.1-alignment-no-guess-smart-complete/20261212"
git fetch origin
git checkout $branch
git pull origin $branch

$home = "frontend\src\pages\NewHomePage.tsx"
$api  = "frontend\src\api\client.ts"
$app  = "frontend\src\App.tsx"

function ReadUtf8([string]$path) {
  return [System.IO.File]::ReadAllText((Resolve-Path $path), [System.Text.UTF8Encoding]::new($false))
}
function WriteUtf8([string]$path, [string]$text) {
  $utf8 = New-Object System.Text.UTF8Encoding $false
  [System.IO.File]::WriteAllText((Resolve-Path $path), $text, $utf8)
}

# ---- App.tsx: drop hair route ----
$g = ReadUtf8 $app
$g2 = $g.Replace('import HairSpecialistPreviewPage from "./pages/HairSpecialistPreviewPage";', '')
$g2 = $g2.Replace('<Route path="/hair/specialist-preview" element={<AdminGate><HairSpecialistPreviewPage /></AdminGate>} />', '')
if ($g2 -eq $g) { Write-Host "App: patterns already gone or different" } else { Write-Host "App: hair route removed" }
WriteUtf8 $app $g2

# ---- client.ts: archiveProduct ----
$a = ReadUtf8 $api
if ($a -notmatch 'export function archiveProduct') {
  $fn = @'

export function archiveProduct(
  productId: string,
  token: string,
  reason?: string | null
): Promise<ProductDTO> {
  return request<ProductDTO>(`/products/${encodeURIComponent(productId)}/archive`, {
    method: "POST",
    body: JSON.stringify({ reason: reason ?? null }),
  }, token);
}
'@
  if ($a -match 'export function rejectProduct\([\s\S]*?\n\}') {
    $a = $a -replace '(export function rejectProduct\([\s\S]*?\n\})', "`$1$fn"
    Write-Host "client: archiveProduct inserted after rejectProduct"
  } else {
    $a = $a + $fn
    Write-Host "client: archiveProduct appended"
  }
  WriteUtf8 $api $a
} else {
  Write-Host "client: archiveProduct already present"
}

# ---- NewHomePage ----
$t = ReadUtf8 $home
$before = $t.Length

# 1 hair button (all variants)
$t = [regex]::Replace($t, '<Link[^>]*>\s*نمای متخصص رنگ مو\s*</Link>', '')
$t = $t.Replace('to="/hair/specialist-preview"', 'to="/"')

# 2 import
if ($t -notmatch 'archiveProduct') {
  $t = $t.Replace('listManageableProducts,', "listManageableProducts,`r`n  archiveProduct,")
  Write-Host "home: import archiveProduct"
}

# 3 delete button after first ویرایش in catalog map
if ($t -notmatch 'operator_delete_from_catalog') {
  $pattern = '(setEditProduct\(p\);\s*setReturnToCatalog\(true\);\s*go\("intake"\);\s*\}\s*>\s*ویرایش\s*</button>)'
  $replacement = @'
$1
                    <button
                      type="button"
                      className="pro-btn-secondary"
                      style={{ borderColor: "#b91c1c", color: "#b91c1c" }}
                      onClick={() => {
                        void (async () => {
                          const ok = window.confirm(
                            `حذف/بایگانی محصول «${p.product_name}»؟\nاین عمل محصول را از فهرست عملیاتی خارج می‌کند.`
                          );
                          if (!ok) return;
                          try {
                            const token =
                              sessionStorage.getItem("hbi_po_access_token") ||
                              sessionStorage.getItem("hbi_admin_access_token") ||
                              sessionStorage.getItem("hbi_operator_access_token");
                            if (!token) throw new Error("نشست برای حذف محصول در دسترس نیست.");
                            await archiveProduct(p.product_id, token, "operator_delete_from_catalog");
                            setStatusMsg(`محصول بایگانی شد: ${p.product_id}`);
                            await loadProducts();
                          } catch (e) {
                            setCatalogError(e instanceof Error ? e.message : String(e));
                          }
                        })();
                      }}
                    >
                      حذف
                    </button>
'@
  $t2 = [regex]::Replace($t, $pattern, $replacement, 1)
  if ($t2 -eq $t) {
    Write-Host "WARN: could not inject حذف button — pattern miss"
  } else {
    $t = $t2
    Write-Host "home: حذف button injected"
  }
} else {
  Write-Host "home: delete already present"
}

WriteUtf8 $home $t
Write-Host ("home size: {0} -> {1}" -f $before, $t.Length)

Write-Host "`n=== VERIFY ==="
Select-String -Path $home -Pattern "نمای متخصص رنگ مو" -SimpleMatch | ForEach-Object { "STILL HAS HAIR BTN: $($_.LineNumber)" }
if (-not (Select-String -Path $home -Pattern "نمای متخصص رنگ مو" -SimpleMatch)) { "hair button: GONE" }
if (Select-String -Path $home -Pattern "operator_delete_from_catalog" -SimpleMatch) { "delete button: OK" } else { "delete button: MISSING" }
if (Select-String -Path $api -Pattern "export function archiveProduct" -SimpleMatch) { "API: OK" } else { "API: MISSING" }
if (-not (Select-String -Path $app -Pattern "specialist-preview" -SimpleMatch)) { "route: GONE" } else { "route: STILL THERE" }

Write-Host "`nIMPORTANT: Do NOT start via start-hbi.bat (resets to master)."
Write-Host "Start frontend on THIS branch:"
Write-Host '  start "HBI-Backend" cmd /k "cd /d E:\HBI_GitHub_Current && python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload"'
Write-Host '  start "HBI-Frontend" cmd /k "cd /d E:\HBI_GitHub_Current\frontend && npm run dev -- --host 127.0.0.1 --port 5173"'
Write-Host "Then open http://127.0.0.1:5173/ and Ctrl+F5"
