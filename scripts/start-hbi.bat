@echo off
chcp 65001 >nul
setlocal EnableExtensions EnableDelayedExpansion

REM ============================================================
REM HBI — Single Entry Launcher
REM Desktop shortcut -> this file -> GitHub sync -> Home
REM ============================================================

set "SCRIPT_DIR=%~dp0"
for %%I in ("%SCRIPT_DIR%..") do set "ROOT=%%~fI"

echo.
echo  ========================================
echo   HBI — به‌روزرسانی و اجرای Home
echo  ========================================
echo   مسیر: %ROOT%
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
  echo [خطا] curl برای بررسی آماده‌بودن Home پیدا نشد.
  pause
  exit /b 1
)

REM ------------------------------------------------------------
REM 1) محافظت از تغییرات محلی
REM ------------------------------------------------------------
git -C "%ROOT%" diff --quiet
if errorlevel 1 (
  echo [توقف] تغییرات محلی ثبت‌نشده وجود دارد.
  echo ابتدا وضعیت Git را بررسی کنید.
  pause
  exit /b 1
)

git -C "%ROOT%" diff --cached --quiet
if errorlevel 1 (
  echo [توقف] تغییرات staged ثبت‌نشده وجود دارد.
  echo ابتدا وضعیت Git را بررسی کنید.
  pause
  exit /b 1
)

REM ------------------------------------------------------------
REM 2) دریافت آخرین وضعیت GitHub
REM ------------------------------------------------------------
echo [۱/۵] دریافت آخرین نسخه از GitHub...
git -C "%ROOT%" fetch origin --prune
if errorlevel 1 (
  echo [خطا] دریافت از GitHub ناموفق بود.
  pause
  exit /b 1
)

REM ------------------------------------------------------------
REM 3) انتخاب نسخه اجرا — اول برنچ جاری، بعد master
REM ------------------------------------------------------------
set "TARGET_REF="
set "CURRENT_BRANCH="

for /f "delims=" %%B in ('git -C "%ROOT%" symbolic-ref --short -q HEAD 2^>nul') do set "CURRENT_BRANCH=%%B"
if defined CURRENT_BRANCH (
  git -C "%ROOT%" show-ref --verify --quiet "refs/remotes/origin/!CURRENT_BRANCH!"
  if not errorlevel 1 (
    set "TARGET_REF=origin/!CURRENT_BRANCH!"
    goto :sync
  )
)

git -C "%ROOT%" show-ref --verify --quiet "refs/remotes/origin/master"
if not errorlevel 1 (
  set "TARGET_REF=origin/master"
  goto :sync
)

for /f "delims=" %%B in ('git -C "%ROOT%" branch -r --contains HEAD 2^>nul') do (
  if not defined TARGET_REF (
    set "CAND=%%B"
    set "CAND=!CAND: =!"
    if /I not "!CAND!"=="origin/HEAD" set "TARGET_REF=!CAND!"
  )
)

if not defined TARGET_REF (
  echo [خطا] نسخه قابل‌تشخیص برای همگام‌سازی پیدا نشد.
  echo برنچ جاری را مشخص کنید یا origin/master را fetch کنید.
  pause
  exit /b 1
)

:sync
echo [۲/۵] همگام‌سازی با %TARGET_REF%...
if defined CURRENT_BRANCH (
  if /I "%TARGET_REF%"=="origin/!CURRENT_BRANCH!" (
    git -C "%ROOT%" pull --ff-only origin "!CURRENT_BRANCH!"
    if errorlevel 1 (
      echo [هشدار] pull ناموفق بود؛ ادامه با وضعیت محلی برنچ.
    )
    goto :after_sync
  )
)

git -C "%ROOT%" checkout --detach "%TARGET_REF%"
if errorlevel 1 (
  echo [خطا] همگام‌سازی فایل‌های پروژه ناموفق بود.
  pause
  exit /b 1
)

:after_sync

REM ------------------------------------------------------------
REM 4) وابستگی Frontend
REM ------------------------------------------------------------
if not exist "%ROOT%\frontend\node_modules\" (
  echo [۳/۵] نصب وابستگی‌های Frontend...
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
  echo [۳/۵] وابستگی‌های Frontend آماده است.
)

REM ------------------------------------------------------------
REM 5) Backend + Frontend + readiness + browser
REM ------------------------------------------------------------
set "HOME_URL=http://127.0.0.1:5173/"

echo [۴/۵] اجرای Backend روی 8000...
start "HBI-Backend" /D "%ROOT%" cmd /k "python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload"

echo [۵/۵] اجرای Frontend روی 5173...
start "HBI-Frontend" /D "%ROOT%\frontend" cmd /k "npm run dev -- --host 127.0.0.1 --port 5173"

echo.
echo  در انتظار آماده‌شدن Home روی %HOME_URL% ...

set "READY=0"
for /L %%N in (1,1,45) do (
  curl.exe --noproxy "*" --silent --show-error --connect-timeout 1 --max-time 2 --output NUL --write-out "%%{http_code}" http://127.0.0.1:5173/ > "%TEMP%\hbi_home_code.txt" 2>NUL
  set "CODE="
  set /p CODE=<"%TEMP%\hbi_home_code.txt"
  if "!CODE!"=="200" (
    set "READY=1"
    echo Home آماده است ^(تلاش %%N^).
    goto :open_browser
  )
  timeout /t 1 /nobreak >nul
)

:open_browser
if "!READY!"=="1" (
  echo باز کردن مرورگر...
) else (
  echo [هشدار] curl در ۴۵ ثانیه کد ۲۰۰ نگرفت؛ Backend/Vite را در پنجره‌های جدا ببینید.
  echo مرورگر را به‌هرحال باز می‌کنیم تا مسیر دستی هم در دسترس باشد.
)

if exist "%ProgramFiles%\Google\Chrome\Application\chrome.exe" (
  start "" "%ProgramFiles%\Google\Chrome\Application\chrome.exe" "%HOME_URL%"
  goto :done
)
if exist "%LocalAppData%\Google\Chrome\Application\chrome.exe" (
 
  start "" "%LocalAppData%\Google\Chrome\Application\chrome.exe" "%HOME_URL%"
  goto :done
)
if exist "%ProgramFiles%\Mozilla Firefox\firefox.exe" (
  start "" "%ProgramFiles%\Mozilla Firefox\firefox.exe" "%HOME_URL%"
  goto :done
)
start "" "%HOME_URL%"

:done
echo.
echo  ========================================
echo   HBI راه‌اندازی شد.
echo   نسخه اجرا: %TARGET_REF%
echo   Home: %HOME_URL%
echo   دو پنجره Backend و Frontend را باز نگه دارید.
echo  ========================================
echo.
exit /b 0
