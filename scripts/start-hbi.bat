@echo off
chcp 65001 >nul
setlocal EnableExtensions EnableDelayedExpansion

REM HBI Desktop Launcher - Customer Profile review branch
set "ROOT=%~dp0.."
for %%I in ("%ROOT%") do set "ROOT=%%~fI"
set "BRANCH=feat/operator-customer-profile-20261213"
set "HOME_URL=http://127.0.0.1:5173/"
set "API_URL=http://127.0.0.1:8000/health"

echo.
echo  ==========================================
echo   HBI - دریافت و اجرای آخرین Home
echo  ==========================================
echo   شاخه: %BRANCH%
echo   مسیر: %ROOT%
echo.

if not exist "%ROOT%\.git" (
  echo [خطا] پوشه Git در مسیر پروژه پیدا نشد.
  pause
  exit /b 1
)

where git >nul 2>&1 || (echo [خطا] Git در PATH نیست.& pause & exit /b 1)
where py >nul 2>&1 || (echo [خطا] Python Launcher یا Python 3.12 نصب نیست.& pause & exit /b 1)
where npm >nul 2>&1 || (echo [خطا] Node.js/npm در PATH نیست.& pause & exit /b 1)
where curl.exe >nul 2>&1 || (echo [خطا] curl در PATH نیست.& pause & exit /b 1)

REM Never overwrite local tracked or untracked work.
for /f "delims=" %%S in ('git -C "%ROOT%" status --porcelain --untracked-files=no') do (
  echo [توقف] تغییر محلی در مخزن وجود دارد:
  echo %%S
  echo ابتدا تغییرات را commit یا جداگانه پشتیبان‌گیری کنید.
  pause
  exit /b 1
)

echo [1/6] دریافت آخرین نسخه شاخه از GitHub...
git -C "%ROOT%" fetch origin "%BRANCH%"
if errorlevel 1 (
  echo [خطا] دریافت شاخه از GitHub ناموفق بود.
  pause
  exit /b 1
)

echo [2/6] انتخاب دقیق آخرین نسخه Customer Profile...
git -C "%ROOT%" checkout --detach "origin/%BRANCH%"
if errorlevel 1 (
  echo [خطا] تغییر نسخه محلی ناموفق بود. هیچ تغییر محلی حذف نشده است.
  pause
  exit /b 1
)
for /f "delims=" %%H in ('git -C "%ROOT%" rev-parse --short HEAD') do set "HBI_SHA=%%H"

REM Require the project-supported Python version.
py -3.12 --version >nul 2>&1
if errorlevel 1 (
  echo [خطا] Python 3.12 لازم است. نسخه‌های دیگر به‌صورت خودکار جایگزین نمی‌شوند.
  pause
  exit /b 1
)

if not exist "%ROOT%\.venv\Scripts\python.exe" (
  echo [3/6] ساخت محیط Python مستقل پروژه...
  py -3.12 -m venv "%ROOT%\.venv"
  if errorlevel 1 (
    echo [خطا] ساخت محیط Python ناموفق بود.
    pause
    exit /b 1
  )
) else (
  echo [3/6] محیط Python پروژه موجود است.
)

echo [4/6] بررسی وابستگی‌های Backend...
"%ROOT%\.venv\Scripts\python.exe" -m pip install -q -r "%ROOT%\requirements.txt"
if errorlevel 1 (
  echo [خطا] نصب وابستگی‌های Backend ناموفق بود.
  pause
  exit /b 1
)

if not exist "%ROOT%\frontend\node_modules" (
  echo [5/6] نصب وابستگی‌های Frontend...
  pushd "%ROOT%\frontend"
  call npm install --no-audit --no-fund
  if errorlevel 1 (
    popd
    echo [خطا] نصب وابستگی‌های Frontend ناموفق بود.
    pause
    exit /b 1
  )
  popd
) else (
  echo [5/6] وابستگی‌های Frontend موجود است.
)

REM Do not take over ports belonging to another process or stale HBI session.
powershell -NoProfile -Command "if (Get-NetTCPConnection -State Listen -LocalPort 8000,5173 -ErrorAction SilentlyContinue) { exit 1 } else { exit 0 }"
if errorlevel 1 (
  echo [توقف] پورت 8000 يا 5173 اشغال است.
  echo پنجره‌های قبلی HBI را ببندید و دوباره روی آیکون کلیک کنید.
  pause
  exit /b 1
)

if not exist "%ROOT%\data" mkdir "%ROOT%\data"

echo [6/6] اجرای Backend و Frontend...
start "HBI-Backend" /D "%ROOT%" cmd /k ""%ROOT%\.venv\Scripts\python.exe" -m uvicorn app.main:app --host 127.0.0.1 --port 8000"
start "HBI-Frontend" /D "%ROOT%\frontend" cmd /k "npm run dev -- --host 127.0.0.1 --port 5173"

echo در انتظار آماده‌شدن Home...
set "READY=0"
for /L %%N in (1,1,60) do (
  curl.exe --noproxy "*" --silent --fail --max-time 2 "%API_URL%" -o NUL >nul 2>&1
  if not errorlevel 1 (
    curl.exe --noproxy "*" --silent --fail --max-time 2 "%HOME_URL%" -o NUL >nul 2>&1
    if not errorlevel 1 (
      set "READY=1"
      goto :OPEN_HOME
    )
  )
  timeout /t 1 /nobreak >nul
)

:OPEN_HOME
if not "!READY!"=="1" (
  echo [خطا] Home در مهلت مقرر آماده نشد.
  echo پنجره‌های Backend و Frontend را برای مشاهده خطا بررسی کنید.
  pause
  exit /b 1
)

start "" "%HOME_URL%"
echo.
echo  ==========================================
echo   Home آماده و در مرورگر باز شد.
echo   Commit: %HBI_SHA%
echo   URL: %HOME_URL%
echo   برای ادامه کار دو پنجره HBI را باز نگه دارید.
echo  ==========================================
echo.
exit /b 0
