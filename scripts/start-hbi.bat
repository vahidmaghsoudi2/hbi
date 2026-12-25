@echo off
chcp 65001 >nul
setlocal EnableExtensions EnableDelayedExpansion

REM ============================================================
REM HBI — Canonical Operator Homepage Launcher (PROTECTED)
REM Desktop icon -> this file ONLY -> origin/master -> Home
REM
REM Permanent rules:
REM - Local dirty files must NEVER block launch (auto-stash).
REM - Daily operator Home always runs from origin/master.
REM - Feature/preview work uses a SEPARATE script if needed.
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

REM ------------------------------------------------------------
REM 1) Auto-stash — NEVER abort because of dirty tree
REM ------------------------------------------------------------
echo [۱/۶] بررسی تغییرات محلی...
set "NEED_STASH=0"
git -C "%ROOT%" diff --quiet 2>nul
if errorlevel 1 set "NEED_STASH=1"
git -C "%ROOT%" diff --cached --quiet 2>nul
if errorlevel 1 set "NEED_STASH=1"
for /f "delims=" %%U in ('git -C "%ROOT%" ls-files --others --exclude-standard 2^>nul') do set "NEED_STASH=1"

if "!NEED_STASH!"=="1" (
  echo     تغییرات محلی پیدا شد — stash و ادامه...
  git -C "%ROOT%" stash push -u -m "%STASH_MSG%" >nul 2>&1
  if errorlevel 1 (
    echo [هشدار] stash کامل نشد؛ reset سخت روی master انجام می‌شود.
  ) else (
    echo     stash OK. بازیابی: git stash list   سپس  git stash pop
  )
) else (
  echo     درخت کاری تمیز است.
)

REM ------------------------------------------------------------
REM 2) Fetch
REM ------------------------------------------------------------
echo [۲/۶] دریافت origin/master از GitHub...
git -C "%ROOT%" fetch origin master --prune
if errorlevel 1 (
  echo [خطا] دریافت origin/master ناموفق بود.
  pause
  exit /b 1
)

REM ------------------------------------------------------------
REM 3) Pin to origin/master
REM ------------------------------------------------------------
echo [۳/۶] همگام‌سازی قطعی روی origin/master...
git -C "%ROOT%" checkout -B master origin/master >nul 2>&1
if errorlevel 1 (
  git -C "%ROOT%" checkout --detach origin/master >nul 2>&1
)
git -C "%ROOT%" reset --hard origin/master
if errorlevel 1 (
  echo [خطا] reset روی origin/master ناموفق بود.
  pause
  exit /b 1
)
git -C "%ROOT%" clean -fd >nul 2>&1

for /f "delims=" %%H in ('git -C "%ROOT%" rev-parse --short HEAD') do set "HBI_SHA=%%H"
echo     commit: !HBI_SHA!

REM ------------------------------------------------------------
REM 4) Frontend deps
REM ------------------------------------------------------------
if not exist "%ROOT%\frontend\node_modules\" (
  echo [۴/۶] نصب وابستگی‌های Frontend...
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
  echo [۴/۶] وابستگی Frontend آماده است.
)

REM ------------------------------------------------------------
REM 5) Free ports 8000 / 5173
REM ------------------------------------------------------------
echo [۵/۶] آزادسازی پورت‌های 8000 و 5173 در صورت اشغال...
for %%P in (8000 5173) do (
  for /f "tokens=5" %%A in ('netstat -ano ^| findstr ":%%P" ^| findstr "LISTENING"') do (
    echo     توقف PID %%A روی پورت %%P
    taskkill /F /PID %%A >nul 2>&1
  )
)

REM ------------------------------------------------------------
REM 6) Start services + browser
REM ------------------------------------------------------------
echo [۶/۶] اجرای Backend و Frontend...
start "HBI-Backend" /D "%ROOT%" cmd /k "python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload"
start "HBI-Frontend" /D "%ROOT%\frontend" cmd /k "npm run dev -- --host 127.0.0.1 --port 5173"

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
if not "!READY!"=="1" (
  echo [هشدار] در ۶۰ ثانیه کد ۲۰۰ گرفته نشد — پنجره‌های Backend/Frontend را ببینید.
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
echo   Homepage رسمی آماده است.
echo   منبع: origin/master  ^(!HBI_SHA!^)
echo   آدرس: %HOME_URL%
echo   Backend و Frontend را باز نگه دارید.
echo   اگر کار محلی stash شد: git stash list
echo  ========================================
echo.
exit /b 0
