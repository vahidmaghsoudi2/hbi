# Inject «حذف» beside ویرایش in product catalog (CRLF-safe, no $HOME)
$ErrorActionPreference = "Stop"
Set-Location E:\HBI_GitHub_Current

$nhp = "frontend\src\pages\NewHomePage.tsx"
$api = "frontend\src\api\client.ts"
$path = (Resolve-Path $nhp).Path
$t = [System.IO.File]::ReadAllText($path)

# Ensure archiveProduct import
if ($t -notmatch "archiveProduct") {
  $t = $t.Replace("listManageableProducts,", "listManageableProducts,`r`n  archiveProduct,")
  Write-Host "import archiveProduct added"
}

# Ensure API helper exists
$apiPath = (Resolve-Path $api).Path
$a = [System.IO.File]::ReadAllText($apiPath)
if ($a -notmatch "export function archiveProduct") {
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
  [System.IO.File]::WriteAllText($apiPath, $a.TrimEnd() + "`r`n" + $fn + "`r`n", [System.Text.UTF8Encoding]::new($false))
  Write-Host "API archiveProduct added"
}

if ($t -match "operator_delete_from_catalog") {
  Write-Host "delete already present"
} else {
  $deleteBtn = @"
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

  # Unique anchor: the review button right after edit
  $anchors = @(
    'sessionStorage.setItem("hbi_review_product_id", p.product_id);',
    "sessionStorage.setItem('hbi_review_product_id', p.product_id);"
  )
  $done = $false
  foreach ($anchor in $anchors) {
    $idx = $t.IndexOf($anchor)
    if ($idx -lt 0) { continue }
    # Walk back to the start of this <button
    $btnStart = $t.LastIndexOf("<button", $idx)
    if ($btnStart -lt 0) { continue }
    $t = $t.Insert($btnStart, $deleteBtn)
    $done = $true
    Write-Host "delete button inserted before review button at $btnStart"
    break
  }
  if (-not $done) {
    # Fallback: after text ویرایش closing button once in catalog grid
    $marker = ">`r`n                      ویرایش`r`n                    </button>"
    $idx = $t.IndexOf($marker)
    if ($idx -lt 0) {
      $marker = ">`n                      ویرایش`n                    </button>"
      $idx = $t.IndexOf($marker)
    }
    if ($idx -ge 0) {
      $insertAt = $idx + $marker.Length
      $t = $t.Insert($insertAt, "`r`n" + $deleteBtn)
      $done = $true
      Write-Host "delete button inserted after ویرایش marker"
    }
  }
  if (-not $done) { throw "Could not find catalog edit/review anchor for delete button" }
}

# Remove hair specialist link if any remain
$t = [regex]::Replace($t, '<Link[^>]*>\s*نمای متخصص رنگ مو\s*</Link>', '')

[System.IO.File]::WriteAllText($path, $t, [System.Text.UTF8Encoding]::new($false))

Write-Host "=== VERIFY ==="
"HAIR_GONE=" + (-not (Select-String -Path $nhp -Pattern "نمای متخصص رنگ مو" -SimpleMatch -Quiet))
"DELETE_OK=" + [bool](Select-String -Path $nhp -Pattern "operator_delete_from_catalog" -SimpleMatch -Quiet)
"API_OK=" + [bool](Select-String -Path $api -Pattern "export function archiveProduct" -SimpleMatch -Quiet)
