# Overwrite local scripts/start-hbi.bat so Desktop icon always starts Homepage.
# - auto-stash dirty files
# - pin origin/master
# - strip ONLY global header hair button (keeps /hair/specialist-preview route)
# - start backend+frontend+browser
$ErrorActionPreference = "Stop"
$root = "E:\HBI_GitHub_Current"
$bat = Join-Path $root "scripts\start-hbi.bat"
$strip = Join-Path $root "scripts\strip-hair-specialist-button.ps1"

$batContent = @'
@echo off
chcp 65001 >nul
setlocal EnableExtensions EnableDelayedExpansion

set "SCRIPT_DIR=%~dp0"
for %%I in ("%SCRIPT_DIR%..") do set "ROOT=%%~fI"
set "HOME_URL=http://127.0.0.1:5173/"
set "STASH_MSG=hbi-launcher-autostash"

echo.
echo  ========================================
echo   HBI — Homepage رسمی اپراتور
echo  ========================================
echo   مسیر: %ROOT%
echo.

if not exist "%ROOT%\.git" (
  echo [خطا] مخزن Git پیدا نشد.
  pause
  exit /b 1
)
where git >nul 2>&1 || (echo [خطا] Git نیست & pause & exit /b 1)
where python >nul 2>&1 || (echo [خطا] Python نیست & pause & exit /b 1)
where npm >nul 2>&1 || (echo [خطا] npm نیست & pause & exit /b 1)

echo [1/6] stash تغییرات محلی در صورت نیاز...
set "NEED_STASH=0"
git -C "%ROOT%" diff --quiet 2>nul || set "NEED_STASH=1"
git -C "%ROOT%" diff --cached --quiet 2>nul || set "NEED_STASH=1"
for /f "delims=" %%U in ('git -C "%ROOT%" ls-files --others --exclude-standard 2^>nul') do set "NEED_STASH=1"
if "!NEED_STASH!"=="1" (
  git -C "%ROOT%" stash push -u -m "%STASH_MSG%" >nul 2>&1
  echo     stash شد.
) else (
  echo     تمیز.
)

echo [2/6] fetch origin/master...
git -C "%ROOT%" fetch origin master --prune
if errorlevel 1 (
  echo [خطا] fetch ناموفق.
  pause
  exit /b 1
)

echo [3/6] checkout origin/master...
git -C "%ROOT%" checkout -B master origin/master >nul 2>&1
if errorlevel 1 git -C "%ROOT%" checkout --detach origin/master >nul 2>&1
git -C "%ROOT%" reset --hard origin/master
if errorlevel 1 (
  echo [خطا] reset ناموفق.
  pause
  exit /b 1
)

echo [4/6] حذف فقط دکمه هدر سراسری رنگ مو...
if exist "%ROOT%\scripts\strip-hair-specialist-button.ps1" (
  powershell -NoProfile -ExecutionPolicy Bypass -File "%ROOT%\scripts\strip-hair-specialist-button.ps1"
) else (
  powershell -NoProfile -Command "$p=Join-Path '%ROOT%' 'frontend\src\pages\NewHomePage.tsx'; if(Test-Path $p){ $t=[IO.File]::ReadAllText($p); $t=$t.Replace('<Link className=\"pro-btn-secondary\" to=\"/hair/specialist-preview\">نمای متخصص رنگ مو</Link>',''); [IO.File]::WriteAllText($p,$t) }"
)

if not exist "%ROOT%\frontend\node_modules\" (
  echo [5/6] npm install...
  pushd "%ROOT%\frontend"
  call npm install --no-audit --no-fund
  if errorlevel 1 (popd & echo [خطا] npm & pause & exit /b 1)
  popd
) else (
  echo [5/6] node_modules آماده.
)

echo [6/6] آزادسازی پورت و اجرا...
for %%P in (8000 5173) do (
  for /f "tokens=5" %%A in ('netstat -ano ^| findstr ":%%P" ^| findstr "LISTENING"') do taskkill /F /PID %%A >nul 2>&1
)

start "HBI-Backend" /D "%ROOT%" cmd /k "python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload"
start "HBI-Frontend" /D "%ROOT%\frontend" cmd /k "npm run dev -- --host 127.0.0.1 --port 5173"

set "READY=0"
for /L %%N in (1,1,60) do (
  curl.exe --noproxy "*" --silent --connect-timeout 1 --max-time 2 --output NUL --write-out "%%{http_code}" http://127.0.0.1:5173/ > "%TEMP%\hbi_home_code.txt" 2>NUL
  set /p CODE=<"%TEMP%\hbi_home_code.txt"
  if "!CODE!"=="200" (set "READY=1" & echo Home آماده. & goto :open_browser)
  timeout /t 1 /nobreak >nul
)

:open_browser
if exist "%ProgramFiles%\Google\Chrome\Application\chrome.exe" (
  start "" "%ProgramFiles%\Google\Chrome\Application\chrome.exe" "%HOME_URL%"
  goto :done
)
if exist "%LocalAppData%\Google\Chrome\Application\chrome.exe" (
  start "" "%LocalAppData%\Google\Chrome\Application\chrome.exe" "%HOME_URL%"
  goto :done
)
start "" "%HOME_URL%"

:done
echo Homepage: %HOME_URL%
exit /b 0
'@

$stripContent = @'
$ErrorActionPreference = "Stop"
$nhp = Join-Path $PSScriptRoot "..\frontend\src\pages\NewHomePage.tsx"
if (-not (Test-Path $nhp)) { throw "NewHomePage missing" }
$t = [System.IO.File]::ReadAllText((Resolve-Path $nhp))
$t = $t.Replace('<Link className="pro-btn-secondary" to="/hair/specialist-preview">نمای متخصص رنگ مو</Link>', '')
$t = [regex]::Replace($t, '<Link[^>]*>\s*نمای متخصص رنگ مو\s*</Link>', '')
[System.IO.File]::WriteAllText((Resolve-Path $nhp), $t, [System.Text.UTF8Encoding]::new($false))
$gone = -not [bool](Select-String -Path $nhp -Pattern "نمای متخصص رنگ مو" -SimpleMatch -Quiet)
Write-Host ("HAIR_HEADER_GONE=" + $gone)
'@

New-Item -ItemType Directory -Force -Path (Join-Path $root "scripts") | Out-Null
[System.IO.File]::WriteAllText($bat, $batContent, [System.Text.UTF8Encoding]::new($false))
[System.IO.File]::WriteAllText($strip, $stripContent, [System.Text.UTF8Encoding]::new($false))
Write-Host "Installed: $bat"
Write-Host "Installed: $strip"
Write-Host "Now click the Desktop icon (or run start-hbi.bat)."
