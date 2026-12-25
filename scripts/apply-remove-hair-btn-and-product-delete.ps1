# 1) Remove «نمای متخصص رنگ مو» from Homepage header and route
# 2) Add حذف next to ویرایش in product catalog (calls POST /products/{id}/archive)
$ErrorActionPreference = "Stop"

# --- NewHomePage: remove header link ---
$home = "frontend/src/pages/NewHomePage.tsx"
$t = Get-Content -Raw -Encoding UTF8 $home
$hairLink = '<Link className="pro-btn-secondary" to="/hair/specialist-preview">نمای متخصص رنگ مو</Link>'
if ($t.Contains($hairLink)) {
  $t = $t.Replace($hairLink, "")
  Write-Host "Removed hair specialist header link"
} else {
  Write-Host "Hair header link already absent"
}

# Ensure archiveProduct import from client
if ($t -notmatch "archiveProduct") {
  if ($t -match "listManageableProducts") {
    $t = $t -replace "listManageableProducts,", "listManageableProducts,`r`n  archiveProduct,"
    Write-Host "Added archiveProduct to imports (attempt)"
  }
  # broader: add after updateProduct import line if present
  if ($t -match 'updateProduct,') {
    $t = $t.Replace("updateProduct,", "updateProduct,`r`n  archiveProduct,")
  }
}

# Inject archive handler + delete button next to edit if not present
if ($t -notmatch "حذف محصول") {
  $oldBtn = @'
                    <button
                      type="button"
                      className="pro-btn-secondary"
                      onClick={() => {
                        setEditProduct(p);
                        setReturnToCatalog(true);
                        go("intake");
                      }}
                    >
                      ویرایش
                    </button>
'@
  $newBtn = @'
                    <button
                      type="button"
                      className="pro-btn-secondary"
                      onClick={() => {
                        setEditProduct(p);
                        setReturnToCatalog(true);
                        go("intake");
                      }}
                    >
                      ویرایش
                    </button>
                    <button
                      type="button"
                      className="pro-btn-secondary"
                      style={{ borderColor: "#b91c1c", color: "#b91c1c" }}
                      onClick={() => {
                        void (async () => {
                          const ok = window.confirm(
                            `حذف/بایگانی محصول «${p.product_name}»؟\nاین عمل محصول را از فهرست عملیاتی خارج می‌کند (archive).`
                          );
                          if (!ok) return;
                          try {
                            const token =
                              sessionStorage.getItem("hbi_po_access_token") ||
                              sessionStorage.getItem("hbi_admin_access_token") ||
                              sessionStorage.getItem("hbi_operator_access_token") ||
                              (await ensureProductSession());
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
  if ($t.Contains($oldBtn)) {
    $t = $t.Replace($oldBtn, $newBtn)
    Write-Host "Added حذف button beside ویرایش"
  } else {
    Write-Host "WARN: edit button block not found — check catalog UI manually"
  }
}

Set-Content -Path $home -Value $t -Encoding UTF8

# --- client.ts: archiveProduct ---
$api = "frontend/src/api/client.ts"
$a = Get-Content -Raw -Encoding UTF8 $api
if ($a -notmatch "export function archiveProduct") {
  $insertAfter = "export function rejectProduct(productId: string, reason: string, token: string): Promise<ProductDTO> {
  return request<ProductDTO>(`/products/${encodeURIComponent(productId)}/reject`, {
    method: "POST",
    body: JSON.stringify({ reason }),
  }, token);
}"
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
  if ($a.Contains($insertAfter)) {
    $a = $a.Replace($insertAfter, $insertAfter + $fn)
  } else {
    $a = $a.TrimEnd() + $fn + "`r`n"
  }
  Set-Content -Path $api -Value $a -Encoding UTF8
  Write-Host "Added archiveProduct API client"
} else {
  Write-Host "archiveProduct already in client"
}

# --- App.tsx: remove hair route ---
$app = "frontend/src/App.tsx"
$g = Get-Content -Raw -Encoding UTF8 $app
$g = $g.Replace('import HairSpecialistPreviewPage from "./pages/HairSpecialistPreviewPage";', '')
$g = $g.Replace('<Route path="/hair/specialist-preview" element={<AdminGate><HairSpecialistPreviewPage /></AdminGate>} />', '')
Set-Content -Path $app -Value $g -Encoding UTF8
Write-Host "Removed hair specialist route from App.tsx"

# Fix NewHomePage imports more carefully if archiveProduct missing
$t2 = Get-Content -Raw -Encoding UTF8 $home
if ($t2 -match "archiveProduct" -and $t2 -notmatch "archiveProduct,") {
  # used but maybe not imported
}
if ($t2 -match "await archiveProduct" -and $t2 -notmatch "archiveProduct,") {
  $t2 = $t2.Replace(
    "listManageableProducts,",
    "listManageableProducts,`r`n  archiveProduct,"
  )
  Set-Content -Path $home -Value $t2 -Encoding UTF8
  Write-Host "Ensured archiveProduct import"
}

Write-Host "Done. Restart frontend + Ctrl+F5."
