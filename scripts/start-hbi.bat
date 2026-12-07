@echo off
chcp 65001 >nul
setlocal EnableExtensions EnableDelayedExpansion

set "SCRIPT_DIR=%~dp0"
for %%I in ("%SCRIPT_DIR%..") do set "ROOT=%%~fI"
set "HOME_BRANCH=agent/grok/homepage-hp05-close-hp06-start/20261127"
set "HOME_URL=http://127.0.0.1:5173/"
set "PIN_FILE=%SCRIPT_DIR%hbi-home-branch.txt"

if exist "%PIN_FILE%" (
  set /p HOME_BRANCH=<"%PIN_FILE%"
  for /f "tokens=* delims= " %%A in ("!HOME_BRANCH!") do set "HOME_BRANCH=%%A"
)
if not defined HOME_BRANCH set "HOME_BRANCH=agent/grok/homepage-hp05-close-hp06-start/20261127"

echo.
echo  ========================================
echo   HBI ? ????? ???????
echo  ========================================
echo   ????: %ROOT%
echo   ????: !HOME_BRANCH!
echo.

if not exist "%ROOT%\.git" (
  echo [???] ???? Git ???? ???: %ROOT%
  pause
  exit /b 1
)

where git >nul 2>&1 || (echo [???] Git ?? PATH ????. & pause & exit /b 1)
where python >nul 2>&1 || (echo [???] Python ?? PATH ????. & pause & exit /b 1)
where npm >nul 2>&1 || (echo [???] npm ?? PATH ????. & pause & exit /b 1)

REM --- Git: ???? ???? ??????????? ?? ???? ??? ????? ??? ---
echo [1/4] ?????????? Git (???????)...
git -C "%ROOT%" fetch origin --prune >nul 2>&1
git -C "%ROOT%" show-ref --verify --quiet "refs/remotes/origin/!HOME_BRANCH!"
if not errorlevel 1 (
  git -C "%ROOT%" checkout -B "!HOME_BRANCH!" "origin/!HOME_BRANCH!" >nul 2>&1
  git -C "%ROOT%" pull --ff-only origin "!HOME_BRANCH!" >nul 2>&1
) else (
  git -C "%ROOT%" checkout "!HOME_BRANCH!" >nul 2>&1
  if errorlevel 1 (
    echo [?????] checkout ???? ??????? ????? ?? ???? ????.
  )
)
for /f "delims=" %%H in ('git -C "%ROOT%" rev-parse --short HEAD 2^>nul') do set "HEAD_SHA=%%H"
echo   HEAD: !HEAD_SHA!

REM --- Frontend deps ---
echo [2/4] ????? Frontend...
if not exist "%ROOT%\frontend\node_modules\" (
  pushd "%ROOT%\frontend"
  call npm install --no-audit --no-fund
  if errorlevel 1 (
    popd
    echo [???] npm install ??????.
    pause
    exit /b 1
  )
  popd
)

REM --- Kill old listeners soft (ignore errors) ---
echo [3/4] ???? ????? ???? ??? 8000/5173 (??? ????)...
for %%P in (8000 5173) do (
  for /f "tokens=5" %%A in ('netstat -ano ^| findstr /R /C:":%%P .*LISTENING"') do (
    taskkill /F /PID %%A >nul 2>&1
  )
)

REM --- Start servers ---
echo [4/4] ????? Backend ? Frontend...
start "HBI-Backend" /D "%ROOT%" cmd /k "python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload"
start "HBI-Frontend" /D "%ROOT%\frontend" cmd /k "npm run dev -- --host 127.0.0.1 --port 5173"

echo ????? ????????? http://127.0.0.1:5173 ...
set "READY=0"
for /L %%N in (1,1,90) do (
  curl.exe --noproxy "*" -s -o NUL -w "%%{http_code}" --connect-timeout 1 --max-time 2 http://127.0.0.1:5173/ > "%TEMP%\hbi_home_code.txt" 2>NUL
  set /p CODE=<"%TEMP%\hbi_home_code.txt"
  if "!CODE!"=="200" (
    set "READY=1"
    echo ????? ?? (???? %%N).
    goto :open_browser
  )
  timeout /t 1 /nobreak >nul
)

:open_browser
if not "!READY!"=="1" (
  echo [?????] Frontend ???? 200 ????. ????? HBI-Frontend ?? ??????.
  echo ??? ?? ?????? ?? ??? ???????.
)

if exist "%ProgramFiles%\Google\Chrome\Application\chrome.exe" (
  start "" "%ProgramFiles%\Google\Chrome\Application\chrome.exe" "%HOME_URL%"
) else if exist "%LocalAppData%\Google\Chrome\Application\chrome.exe" (
  start "" "%LocalAppData%\Google\Chrome\Application\chrome.exe" "%HOME_URL%"
) else (
  start "" "%HOME_URL%"
)

echo.
echo  ???????: %HOME_URL%
echo  ??? ???? ???? ???: F5 ????? ?? ?? ????? ??? ????.
echo  ???: ??????? (????) -^> ????? ?????? -^> Garnier
echo.
pause
exit /b 0
