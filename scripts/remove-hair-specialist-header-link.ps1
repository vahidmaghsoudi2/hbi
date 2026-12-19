# Remove always-visible «نمای متخصص رنگ مو» from Homepage header
$ErrorActionPreference = "Stop"
$path = "frontend/src/pages/NewHomePage.tsx"
if (-not (Test-Path $path)) { throw "Missing $path" }
$t = Get-Content -Raw -Encoding UTF8 $path
$needle = '<Link className="pro-btn-secondary" to="/hair/specialist-preview">نمای متخصص رنگ مو</Link>'
if (-not $t.Contains($needle)) {
  Write-Host "Link not found (already removed?)."
  exit 0
}
$t = $t.Replace($needle, "")
Set-Content -Path $path -Value $t -Encoding UTF8
Write-Host "Removed: نمای متخصص رنگ مو from header"
