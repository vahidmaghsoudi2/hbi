# Archive requires ROLE_PO. ensureProductSession = Editor; ensureReviewSession = PO.
$ErrorActionPreference = "Stop"
Set-Location E:\HBI_GitHub_Current
$nhpPath = "frontend\src\pages\NewHomePage.tsx"
$t = [System.IO.File]::ReadAllText((Resolve-Path $nhpPath))

$t2 = $t.Replace(
  'const token = await ensureProductSession();`r`n                            if (!token) throw new Error("نشست PO برای حذف محصول در دسترس نیست.");`r`n                            await archiveProduct(p.product_id, token, "operator_delete_from_catalog");',
  'const token = await ensureReviewSession();`r`n                            if (!token) throw new Error("نشست PO برای حذف محصول در دسترس نیست.");`r`n                            await archiveProduct(p.product_id, token, "operator_delete_from_catalog");'
)

if ($t2 -eq $t) {
  $t2 = $t.Replace(
    "const token = await ensureProductSession();",
    "const token = await ensureReviewSession();"
  )
  # Only the delete block should change — if multiple ensureProductSession near archive, do targeted:
  $idx = $t.IndexOf('await archiveProduct(p.product_id, token, "operator_delete_from_catalog")')
  if ($idx -lt 0) { throw "archiveProduct call not found" }
  $window = $t.Substring([Math]::Max(0, $idx - 250), [Math]::Min(300, $t.Length - [Math]::Max(0, $idx - 250)))
  if ($window -match 'ensureReviewSession') {
    Write-Host "Already using ensureReviewSession near archiveProduct"
    $t2 = $t
  } else {
    $start = $t.LastIndexOf("ensureProductSession", $idx)
    if ($start -ge 0 -and ($idx - $start) -lt 200) {
      $t2 = $t.Remove($start, "ensureProductSession".Length).Insert($start, "ensureReviewSession")
      Write-Host "Replaced ensureProductSession -> ensureReviewSession before archiveProduct"
    } else {
      throw "Could not locate ensureProductSession before archiveProduct. Window=`n$window"
    }
  }
} else {
  Write-Host "Replaced full token block to ensureReviewSession"
}

[System.IO.File]::WriteAllText((Resolve-Path $nhpPath), $t2, [System.Text.UTF8Encoding]::new($false))

Select-String -Path $nhpPath -Pattern "ensureReviewSession|archiveProduct\(p" | ForEach-Object { "$($_.LineNumber): $($_.Line.Trim())" }
