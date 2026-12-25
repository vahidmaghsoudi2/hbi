# FORCE apply on LOCAL tree. Run ONLY on Homepage work branch (not after start-hbi master reset).
# NOTE: never use $HOME — it is a read-only automatic variable in PowerShell.
$ErrorActionPreference = "Stop"
Set-Location E:\HBI_GitHub_Current

$branch = "agent/grok/homepage-v1.1-alignment-no-guess-smart-complete/20261212"
git fetch origin
git checkout $branch
git pull origin $branch

$nhp = "frontend\src\pages\NewHomePage.tsx"
$api = "frontend\src\api\client.ts"
$app = "frontend\src\App.tsx"

function ReadUtf8([string]$path) {
  return [System.IO.File]::ReadAllText((Resolve-Path $path), [System.Text.UTF8Encoding]::new($false))
}
function WriteUtf8([string]$path, [string]$text) {
  $utf8 = New-Object System.Text.UTF8Encoding $false
  [System.IO.File]::WriteAllText((Join-Path (Get-Location) $path), $text, $utf8)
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
  $fn = @"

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
"@
  $a = $a.TrimEnd() + "`r`n" + $fn + "`r`n"
  WriteUtf8 $api $a
  Write-Host "client: archiveProduct appended"
} else {
  Write-Host "client: archiveProduct already present"
}

# ---- NewHomePage ----
$t = ReadUtf8 $nhp
$before = $t.Length

$t = [regex]::Replace($t, '<Link[^>]*>\s*نمای متخصص رنگ مو\s*</Link>', '')
$t = $t.Replace('to="/hair/specialist-preview"', 'to="/"')

if ($t -notmatch 'archiveProduct') {
  $t = $t.Replace('listManageableProducts,', "listManageableProducts,`r`n  archiveProduct,")
  Write-Host "home: import archiveProduct"
}

if ($t -notmatch 'operator_delete_from_catalog') {
  $pattern = '(setEditProduct\(p\);\s*setReturnToCatalog\(true\);\s*go\("intake"\);\s*\}\s*>\s*ویرایش\s*</button>)'
  $replacement = '${1}' + @"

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
"@
  $t2 = [regex]::Replace($t, $pattern, $replacement, 1)
  if ($t2 -eq $t) {
    Write-Host "WARN: could not inject delete button — pattern miss"
  } else {
    $t = $t2
    Write-Host "home: delete button injected"
  }
} else {
  Write-Host "home: delete already present"
}

WriteUtf8 $nhp $t
Write-Host ("home size: {0} -> {1}" -f $before, $t.Length)

Write-Host "`n=== VERIFY ==="
if (-not (Select-String -Path $nhp -Pattern "نمای متخصص رنگ مو" -SimpleMatch -Quiet)) { "hair button: GONE" } else { "hair button: STILL THERE" }
if (Select-String -Path $nhp -Pattern "operator_delete_from_catalog" -SimpleMatch -Quiet) { "delete button: OK" } else { "delete button: MISSING" }
if (Select-String -Path $api -Pattern "export function archiveProduct" -SimpleMatch -Quiet) { "API: OK" } else { "API: MISSING" }
if (-not (Select-String -Path $app -Pattern "specialist-preview" -SimpleMatch -Quiet)) { "route: GONE" } else { "route: STILL THERE" }

Write-Host "`nDo NOT use start-hbi.bat now. Start Backend/Frontend with Start-Process cmd.exe (see chat)."
