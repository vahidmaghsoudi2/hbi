@echo off
chcp 65001 >nul
setlocal EnableExtensions EnableDelayedExpansion

REM ============================================================
REM HBI — Canonical Operator Homepage Launcher (PROTECTED)
REM Desktop icon -> this file ONLY -> origin/master -> Home
REM - Auto-stash dirty tree (never block launch)
REM - Strip removed UI (hair specialist) after sync
REM ============================================================

set "SCRIPT_DIR=%~dp0"
for %%I in ("%SCRIPT_DIR%..") do set "ROOT=%%~fI"
set "HOME_REF=origin/master"
set "HOME_URL=http://127.0.0.1:5173/"
set "STASH_MSG=hbi-launcher-autostash"

echo.
echo  ========================================
echo   HBI — Homepage رسمی اپراتور
echo  ========================================
echo   مسیر: %ROOT%
echo   منبع اجرا: %HOME_REF%
echo.

if not exist "%ROOT%\.git" (
  echo [خطا] مخزن Git در مسیر پروژه پیدا نشد.
  pause
  exit /b 1
)

where git >nul 2>&1
if errorlevel 1 (
  echo [خطا] Git در PATH پیدا نشد.
  pause
  exit /b 1
)

where python >nul 2>&1
if errorlevel 1 (
  echo [خطا] Python در PATH پیدا نشد.
  pause
  exit /b 1
)

where npm >nul 2>&1
if errorlevel 1 (
  echo [خطا] npm پیدا نشد.
  pause
  exit /b 1
)

REM 1) Auto-stash
echo [۱/۷] بررسی تغییرات محلی...
set "NEED_STASH=0"
git -C "%ROOT%" diff --quiet 2>nul
if errorlevel 1 set "NEED_STASH=1"
git -C "%ROOT%" diff --cached --quiet 2>nul
if errorlevel 1 set "NEED_STASH=1"
for /f "delims=" %%U in ('git -C "%ROOT%" ls-files --others --exclude-standard 2^>nul') do set "NEED_STASH=1"
if "!NEED_STASH!"=="1" (
  echo     stash تغییرات محلی و ادامه...
  git -C "%ROOT%" stash push -u -m "%STASH_MSG%" >nul 2>&1
) else (
  echo     تمیز.
)

REM 2) Fetch
echo [۲/۷] دریافت origin/master...
git -C "%ROOT%" fetch origin master --prune
if errorlevel 1 (
  echo [خطا] fetch ناموفق.
  pause
  exit /b 1
)

REM 3) Pin master
echo [۳/۷] همگام‌سازی روی origin/master...
git -C "%ROOT%" checkout -B master origin/master >nul 2>&1
if errorlevel 1 git -C "%ROOT%" checkout --detach origin/master >nul 2>&1
git -C "%ROOT%" reset --hard origin/master
if errorlevel 1 (
  echo [خطا] reset ناموفق.
  pause
  exit /b 1
)
git -C "%ROOT%" clean -fd >nul 2>&1
for /f "delims=" %%H in ('git -C "%ROOT%" rev-parse --short HEAD') do set "HBI_SHA=%%H"
echo     commit: !HBI_SHA!

REM 4) Strip removed UI (hair specialist) — always, until source is clean on master
echo [۴/۷] حذف دکمه منسوخ «نمای متخصص رنگ مو»...
if exist "%ROOT%\scripts\strip-hair-specialist-button.ps1" (
  powershell -NoProfile -ExecutionPolicy Bypass -File "%ROOT%\scripts\strip-hair-specialist-button.ps1"
) else (
  powershell -NoProfile -Command "$p=Join-Path '%ROOT%' 'frontend\src\pages\NewHomePage.tsx'; if(Test-Path $p){ $t=[IO.File]::ReadAllText($p); $t=$t.Replace('<Link className=\"pro-btn-secondary\" to=\"/hair/specialist-preview\">نمای متخصص رنگ مو</Link>',''); [IO.File]::WriteAllText($p,$t) }"
)

REM 5) npm
if not exist "%ROOT%\frontend\node_modules\" (
  echo [۵/۷] npm install...
  pushd "%ROOT%\frontend"
  call npm install --no-audit --no-fund
  if errorlevel 1 ( popd & echo [خطا] npm & pause & exit /b 1 )
  popd
) else (
  echo [۵/۷] node_modules آماده.
)

REM 6) free ports
echo [۶/۷] آزادسازی 8000/5173...
for %%P in (8000 5173) do (
  for /f "tokens=5" %%A in ('netstat -ano ^| findstr ":%%P" ^| findstr "LISTENING"') do taskkill /F /PID %%A >nul 2>&1
)

REM 7) start
echo [۷/۷] Backend + Frontend...
start "HBI-Backend" /D "%ROOT%" cmd /k "python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload"
start "HBI-Frontend" /D "%ROOT%\frontend" cmd /k "npm run dev -- --host 127.0.0.1 --port 5173"

set "READY=0"
for /L %%N in (1,1,60) do (
  curl.exe --noproxy "*" --silent --connect-timeout 1 --max-time 2 --output NUL --write-out "%%{http_code}" http://127.0.0.1:5173/ > "%TEMP%\hbi_home_code.txt" 2>NUL
  set /p CODE=<"%TEMP%\hbi_home_code.txt"
  if "!CODE!"=="200" ( set "READY=1" & echo Home آماده. & goto :open_browser )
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
echo.
echo  Homepage آماده — origin/master ^(!HBI_SHA!^)
echo  %HOME_URL%
echo.
exit /b 0
