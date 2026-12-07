$ErrorActionPreference = "Continue"
$Root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
Set-Location $Root
$HomeUrl = "http://127.0.0.1:5173/"
$Branch = "agent/grok/homepage-hp05-close-hp06-start/20261127"
$Pin = Join-Path $PSScriptRoot "hbi-home-branch.txt"
if (Test-Path $Pin) {
  $b = (Get-Content $Pin -TotalCount 1).Trim()
  if ($b) { $Branch = $b }
}

Write-Host "========================================"
Write-Host " HBI Home — همیشه آخرین نسخه"
Write-Host " Root: $Root"
Write-Host "========================================"

function Test-Port([int]$Port) {
  try {
    $c = New-Object System..Net.Sockets.TcpClient
    $iar = $c.BeginConnect("127.0.0.1", $Port, $null, $null)
    $ok = $iar.AsyncWaitHandle.WaitOne(500, $false) -and $c.Connected
    $c.Close()
    return $ok
  } catch { return $false }
}

function Wait-Http([string]$Url, [int]$Seconds = 90) {
  for ($i = 1; $i -le $Seconds; $i++) {
    try {
      $r = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 2
      if ($r.StatusCode -ge 200 -and $r.StatusCode -lt 500) { return $true }
    } catch {}
    Start-Sleep -Seconds 1
  }
  return $false
}

# --- همیشه آخرین کد از GitHub ---
Write-Host "[1/4] دریافت آخرین تغییرات GitHub..."
git -C $Root fetch origin --prune 2>&1 | Out-Host
git -C $Root stash push -u -m "auto-stash-before-home-launch" 2>$null | Out-Null
git -C $Root checkout -B $Branch "origin/$Branch" 2>&1 | Out-Host
if ($LASTEXITCODE -ne 0) {
  git -C $Root checkout $Branch 2>&1 | Out-Host
  git -C $Root pull --ff-only origin $Branch 2>&1 | Out-Host
} else {
  git -C $Root reset --hard "origin/$Branch" 2>&1 | Out-Host
}
$head = (git -C $Root rev-parse --short HEAD 2>$null)
Write-Host "HEAD=$head  BRANCH=$Branch"

# deps
if (-not (Test-Path (Join-Path $Root "frontend\node_modules"))) {
  Write-Host "[2/4] npm install..."
  Push-Location (Join-Path $Root "frontend")
  npm install --no-audit --no-fund
  Pop-Location
} else {
  Write-Host "[2/4] node_modules OK"
}

# restart servers for clean state
Write-Host "[3/4] راه‌اندازی سرورها..."
foreach ($port in 8000, 5173) {
  try {
    Get-NetTCPConnection -LocalPort $port -ErrorAction SilentlyContinue |
      ForEach-Object { Stop-Process -Id $_.OwningProcess -Force -ErrorAction SilentlyContinue }
  } catch {}
}
Start-Sleep -Seconds 1

Start-Process -FilePath "cmd.exe" -ArgumentList '/k','python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload' -WorkingDirectory $Root
Start-Process -FilePath "cmd.exe" -ArgumentList '/k','npm run dev -- --host 127.0.0.1 --port 5173' -WorkingDirectory (Join-Path $Root "frontend")

Write-Host "[4/4] انتظار برای هوم‌پیج..."
$ready = Wait-Http $HomeUrl 90
Write-Host ("READY=" + $ready)

# باز کردن مرورگر — اجباری
$browsers = @(
  "$env:ProgramFiles\Google\Chrome\Application\chrome.exe",
  "$env:LocalAppData\Google\Chrome\Application\chrome.exe",
  "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe",
  "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe"
)
$opened = $false
foreach ($b in $browsers) {
  if (Test-Path $b) {
    Start-Process $b $HomeUrl
    $opened = $true
    break
  }
}
if (-not $opened) { Start-Process $HomeUrl }

Write-Host "Opened: $HomeUrl"
Write-Host "برای گارنیر: محصولات (هویت) -> فهرست کالاها -> Garnier"
Start-Sleep -Seconds 2
