# Remove ONLY the global Homepage header link to hair specialist preview.
# Does NOT remove the page or /hair/specialist-preview route.
$ErrorActionPreference = "Stop"

$root = Split-Path (Split-Path $PSScriptRoot -Parent) -ErrorAction SilentlyContinue
if (-not $root) { $root = "E:\HBI_GitHub_Current" }
# $PSScriptRoot is .../scripts → parent is repo root
$root = Split-Path $PSScriptRoot -Parent
$nhp = Join-Path $root "frontend\src\pages\NewHomePage.tsx"

if (-not (Test-Path $nhp)) {
  Write-Host "ERROR: missing $nhp"
  exit 1
}

$t = [System.IO.File]::ReadAllText($nhp)
$before = $t.Contains([char]0x0646) -and $t.Contains("specialist-preview")

# Exact known header link on master
$exact = '<Link className="pro-btn-secondary" to="/hair/specialist-preview">نمای متخصص رنگ مو</Link>'
$t = $t.Replace($exact, "")

# Fallback regex
$t = [regex]::Replace($t, '<Link[^>]*to="/hair/specialist-preview"[^>]*>\s*نمای متخصص رنگ مو\s*</Link>', "")
$t = [regex]::Replace($t, '<Link[^>]*specialist-preview[^>]*>\s*نمای متخصص رنگ مو\s*</Link>', "")

[System.IO.File]::WriteAllText($nhp, $t, [System.Text.UTF8Encoding]::new($false))

if ($t -match 'نمای متخصص رنگ مو') {
  Write-Host "STRIP FAIL: header text still present"
  exit 1
}

Write-Host "STRIP OK: global hair header link removed"
exit 0
