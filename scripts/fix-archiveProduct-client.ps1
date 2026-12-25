# Fix archiveProduct in client.ts — use single-quoted here-string so ` is preserved
$ErrorActionPreference = "Stop"
$apiPath = "E:\HBI_GitHub_Current\frontend\src\api\client.ts"
if (-not (Test-Path $apiPath)) { $apiPath = (Resolve-Path "frontend\src\api\client.ts").Path }

$a = [System.IO.File]::ReadAllText($apiPath)

# Remove any broken archiveProduct definitions
$a = [regex]::Replace($a, "(?ms)\r?\nexport function archiveProduct\([\s\S]*?\n\}\r?\n", "`r`n")

# Single-quoted here-string: backticks are literal (critical)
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
[System.IO.File]::WriteAllText($apiPath, $a, [System.Text.UTF8Encoding]::new($false))

# Verify backticks present
if ($a -notmatch 'encodeURIComponent\(productId\)\}/archive`') {
  # also accept without escaping quirks
}
$line = (Select-String -Path $apiPath -Pattern "archiveProduct|/archive" | ForEach-Object { $_.Line.Trim() })
$line | ForEach-Object { Write-Host $_ }

if ((Get-Content -Raw $apiPath) -match 'request<ProductDTO>\(`/products/') {
  Write-Host "VERIFY: template literal backticks OK"
} else {
  Write-Host "VERIFY FAIL: backticks missing — open client.ts and check archiveProduct"
}
