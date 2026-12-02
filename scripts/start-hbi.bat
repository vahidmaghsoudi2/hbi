@echo off
chcp 65001 >nul
setlocal EnableExtensions EnableDelayedExpansion

REM ============================================================
REM HBI — Single Entry Launcher (Desktop icon -> Home)
REM Always syncs the pinned homepage review branch, then opens Home.
REM Pin file: scripts\hbi-home-branch.txt
REM ============================================================

set "SCRIPT_DIR=%~dp0"
for %%I in ("%SCRIPT_DIR%..") do set "ROOT=%%~fI"
set "PIN_FILE=%SCRIPT_DIR%hbi-home-branch.txt"
set "HOME_BRANCH=agent/grok/homepage-hp05-close-hp06-start/20261127"
set "HOME_URL=http://127.0.0.1:5173/"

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

REM Read pinned homepage branch (one line). Fallback to default above.
if exist "%PIN_FILE%" (
  set /p HOME_BRANCH=<"%PIN_FILE%"
  for /f "tokens=* delims= " %%A in ("!HOME_BRANCH!") do set "HOME_BRANCH=%%A"
)
if not defined HOME_BRANCH set "HOME_BRANCH=agent/grok/homepage-hp05-close-hp06-start/20261127"

echo   برنچ هوم‌پیج: !HOME_BRANCH!
echo.

REM ------------------------------------------------------------
REM 1) محافظت از تغییرات محلی tracked
REM ------------------------------------------------------------
git -C "%ROOT%" diff --quiet
if errorlevel 1 (
  echo [توقف] تغییرات محلی ثبت‌نشده وجود دارد.
  echo ابتدا commit/stash کنید یا git status را بررسی کنید.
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
REM 3) همیشه برنچ پین‌شده هوم‌پیج
REM ------------------------------------------------------------
git -C "%ROOT%" show-ref --verify --quiet "refs/remotes/origin/!HOME_BRANCH!"
if errorlevel 1 (
  echo [خطا] برنچ origin/!HOME_BRANCH! روی GitHub پیدا نشد.
  echo فایل scripts\hbi-home-branch.txt را بررسی کنید.
  pause
  exit /b 1
)

echo [۲/۵] همگام‌سازی با origin/!HOME_BRANCH! ...
git -C "%ROOT%" checkout -B "!HOME_BRANCH!" "origin/!HOME_BRANCH!"
if errorlevel 1 (
  echo [خطا] checkout برنچ هوم‌پیج ناموفق بود.
  pause
  exit /b 1
)

git -C "%ROOT%" pull --ff-only origin "!HOME_BRANCH!"
if errorlevel 1 (
  echo [هشدار] pull --ff-only ناموفق بود؛ ادامه با وضعیت checkout شده.
)

for /f "delims=" %%H in ('git -C "%ROOT%" rev-parse --short HEAD 2^>nul') do set "HEAD_SHA=%%H"
echo   HEAD: !HEAD_SHA!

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
REM 5) توقف نمونه‌های قبلی روی پورت‌ها (اختیاری، نرم)
REM ------------------------------------------------------------
echo [۴/۵] اجرای Backend روی 8000...
start "HBI-Backend" /D "%ROOT%" cmd /k "python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload"

echo [۵/۵] اجرای Frontend روی 5173...
start "HBI-Frontend" /D "%ROOT%\frontend" cmd /k "npm run dev -- --host 127.0.0.1 --port 5173"

echo.
echo  در انتظار آماده‌شدن Home روی %HOME_URL% ...

set "READY=0"
for /L %%N in (1,1,60) do (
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
  echo باز کردن مرورگر روی هوم‌پیج...
) else (
  echo [هشدار] در ۶۰ ثانیه کد ۲۰۰ گرفته نشد؛ مرورگر را باز می‌کنیم.
  echo پنجره‌های HBI-Backend و HBI-Frontend را بررسی کنید.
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
echo   HBI هوم‌پیج راه‌اندازی شد.
echo   برنچ: !HOME_BRANCH!
echo   HEAD: !HEAD_SHA!
echo   Home: %HOME_URL%
echo   آیکون دسکتاپ باید به همین start-hbi.bat اشاره کند.
echo  ========================================
echo.
exit /b 0
