# 1) Ensure archiveProduct client syntax is valid
# 2) Product delete must use PO token (backend requires ROLE_PO)
$ErrorActionPreference = "Stop"
Set-Location E:\HBI_GitHub_Current

$apiPath = "frontend\src\api\client.ts"
$nhpPath = "frontend\src\pages\NewHomePage.tsx"

# --- Fix client archiveProduct with literal backticks (single-quoted here-string) ---
$a = [System.IO.File]::ReadAllText((Resolve-Path $apiPath))
$a = [regex]::Replace($a, "(?ms)\r?\nexport function archiveProduct\([\s\S]*?\n\}\r?\n", "`r`n")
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
$a = $a.TrimEnd() + "`r`n" + $fn + "`r`n"
[System.IO.File]::WriteAllText((Resolve-Path $apiPath), $a, [System.Text.UTF8Encoding]::new($false))
Write-Host "client archiveProduct rewritten"

# --- Replace delete token block to always ensure PO session ---
$t = [System.IO.File]::ReadAllText((Resolve-Path $nhpPath))

$old = @'
                            const token =
                              sessionStorage.getItem("hbi_po_access_token") ||
                              sessionStorage.getItem("hbi_admin_access_token") ||
                              sessionStorage.getItem("hbi_operator_access_token");
                            if (!token) throw new Error("نشست برای حذف محصول در دسترس نیست.");
                            await archiveProduct(p.product_id, token, "operator_delete_from_catalog");
'@

$new = @'
                            const token = await ensureProductSession();
                            if (!token) throw new Error("نشست PO برای حذف محصول در دسترس نیست.");
                            await archiveProduct(p.product_id, token, "operator_delete_from_catalog");
'@

if ($t.Contains($old)) {
  $t = $t.Replace($old, $new)
  Write-Host "delete handler: now uses ensureProductSession (PO)"
} elseif ($t -match "operator_delete_from_catalog") {
  # flexible replace around archiveProduct call
  $t2 = [regex]::Replace(
    $t,
    '(?ms)const token\s*=\s*sessionStorage\.getItem\("hbi_po_access_token"\)[\s\S]{0,400}?await archiveProduct\(p\.product_id, token, "operator_delete_from_catalog"\);',
    "const token = await ensureProductSession();`r`n                            if (!token) throw new Error(""نشست PO برای حذف محصول در دسترس نیست."");`r`n                            await archiveProduct(p.product_id, token, "operator_delete_from_catalog");",
    1
  )
  if ($t2 -eq $t) { Write-Host "WARN: token block pattern not found; manual check needed" } else { $t = $t2; Write-Host "delete handler: regex PO fix applied" }
} else {
  throw "delete button block not found in NewHomePage"
}

[System.IO.File]::WriteAllText((Resolve-Path $nhpPath), $t, [System.Text.UTF8Encoding]::new($false))

Write-Host "=== VERIFY ==="
Select-String -Path $nhpPath -Pattern "ensureProductSession\(\)|operator_delete_from_catalog" | ForEach-Object { $_.Line.Trim() }
Select-String -Path $apiPath -Pattern "export function archiveProduct|request<ProductDTO>" | Select-Object -First 5 | ForEach-Object { $_.Line.Trim() }
