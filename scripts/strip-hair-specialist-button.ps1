# Remove «نمای متخصص رنگ مو» from Homepage header (master-safe)
$ErrorActionPreference = "Stop"
$nhp = Join-Path $PSScriptRoot "..\frontend\src\pages\NewHomePage.tsx"
$app = Join-Path $PSScriptRoot "..\frontend\src\App.tsx"
if (-not (Test-Path $nhp)) { throw "NewHomePage.tsx not found: $nhp" }

$t = [System.IO.File]::ReadAllText((Resolve-Path $nhp))
$before = $t.Length
$t = $t.Replace('<Link className="pro-btn-secondary" to="/hair/specialist-preview">نمای متخصص رنگ مو</Link>', '')
$t = [regex]::Replace($t, '<Link[^>]*>\s*نمای متخصص رنگ مو\s*</Link>', '')
[System.IO.File]::WriteAllText((Resolve-Path $nhp), $t, [System.Text.UTF8Encoding]::new($false))
Write-Host ("NewHomePage: {0} -> {1}" -f $before, $t.Length)

if (Test-Path $app) {
  $g = [System.IO.File]::ReadAllText((Resolve-Path $app))
  $g2 = $g.Replace('import HairSpecialistPreviewPage from "./pages/HairSpecialistPreviewPage";', '')
  $g2 = $g2.Replace('<Route path="/hair/specialist-preview" element={<AdminGate><HairSpecialistPreviewPage /></AdminGate>} />', '')
  [System.IO.File]::WriteAllText((Resolve-Path $app), $g2, [System.Text.UTF8Encoding]::new($false))
  Write-Host "App route cleaned"
}

$gone = -not [bool](Select-String -Path $nhp -Pattern "نمای متخصص رنگ مو" -SimpleMatch -Quiet)
Write-Host ("HAIR_GONE=" + $gone)
if (-not $gone) { throw "Failed to remove hair specialist button" }
