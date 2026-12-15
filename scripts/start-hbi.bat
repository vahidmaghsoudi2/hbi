@echo off
chcp 65001 >nul
setlocal EnableExtensions EnableDelayedExpansion

REM ============================================================
REM HBI — Canonical Operator Homepage Launcher (PROTECTED)
REM Desktop icon -> this file ONLY -> GitHub origin/master -> Home
REM
REM DO NOT repoint this file to feature/preview branches.
REM Customer Profile preview (if needed) must use a SEPARATE script:
REM   scripts/start-hbi-customer-preview.bat
REM ============================================================

set "SCRIPT_DIR=%~dp0"
for %%I in ("%SCRIPT_DIR%..") do set "ROOT=%%~fI"

REM Official daily Homepage source of truth
set "HOME_REF=origin/master"
set "HOME_URL=http://127.0.0.1:5173/"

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

where curl >nul 2>&1
if errorlevel 1 (
  echo [خطا] curl پیدا نشد.
  pause
  exit /b 1
)

REM ------------------------------------------------------------
REM 1) دریافت آخرین master از GitHub
REM ------------------------------------------------------------
echo [۱/۴] دریافت آخرین نسخه Homepage از GitHub (origin/master)...
git -C "%ROOT%" fetch origin master --prune
if errorlevel 1 (
  echo [خطا] دریافت origin/master ناموفق بود.
  pause
  exit /b 1
)

REM ------------------------------------------------------------
REM 2) اجرای قطعی روی origin/master (بدون شاخه feature/preview)
REM ------------------------------------------------------------
echo [۲/۴] همگام‌سازی فایل‌ها با %HOME_REF%...
git -C "%ROOT%" checkout --detach "%HOME_REF%"
if errorlevel 1 (
  echo [خطا] checkout روی %HOME_REF% ناموفق بود.
  pause
  exit /b 1
)

for /f "delims=" %%H in ('git -C "%ROOT%" rev-parse --short HEAD') do set "HBI_SHA=%%H"
echo   commit: %HBI_SHA%

REM ------------------------------------------------------------
REM 3) وابستگی Frontend
REM ------------------------------------------------------------
if not exist "%ROOT%\frontend\node_modules\" (
  echo [۳/۴] نصب وابستگی‌های Frontend...
  pushd "%ROOT%\frontend"
  call npm install --no-audit --no-fund
  if errorlevel 1 (
    popd
    echo [خطا] npm install ناموفق بود.
    pause
    exit /b 1
  )
  popd
) else (
  echo [۳/۴] وابستگی Frontend آماده است.
)

REM ------------------------------------------------------------
REM 4) Backend + Frontend + مرورگر
REM ------------------------------------------------------------
echo [۴/۴] اجرای Backend (8000) و Frontend (5173)...
start "HBI-Backend" /D "%ROOT%" cmd /k "python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload"
start "HBI-Frontend" /D "%ROOT%\frontend" cmd /k "npm run dev -- --host 127.0.0.1 --port 5173"

echo  در انتظار آماده‌شدن Home...
set "READY=0"
for /L %%N in (1,1,45) do (
  curl.exe --noproxy "*" --silent --show-error --connect-timeout 1 --max-time 2 --output NUL --write-out "%%{http_code}" http://127.0.0.1:5173/ > "%TEMP%\hbi_home_code.txt" 2>NUL
  set "CODE="
  set /p CODE=<"%TEMP%\hbi_home_code.txt"
  if "!CODE!"=="200" (
    set "READY=1"
    echo Home آماده است.
    goto :open_browser
  )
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
echo  ========================================
echo   Homepage رسمی آماده است.
echo   منبع: %HOME_REF%  (%HBI_SHA%)
echo   آدرس: %HOME_URL%
echo   Backend و Frontend را باز نگه دارید.
echo  ========================================
echo.
exit /b 0
