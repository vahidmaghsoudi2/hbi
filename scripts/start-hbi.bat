@echo off
chcp 65001 >nul
setlocal EnableExtensions EnableDelayedExpansion

set "ROOT=E:\HBI_GitHub_Current"
set "HOME_URL=http://127.0.0.1:5173/"

echo.
echo HBI Homepage Launcher
echo ROOT=%ROOT%
echo.

if not exist "%ROOT%\.git" (
  echo ERROR: git repo not found
  pause
  exit /b 1
)

where git >nul 2>&1
if errorlevel 1 (
  echo ERROR: git not in PATH
  pause
  exit /b 1
)
where python >nul 2>&1
if errorlevel 1 (
  echo ERROR: python not in PATH
  pause
  exit /b 1
)
where npm >nul 2>&1
if errorlevel 1 (
  echo ERROR: npm not in PATH
  pause
  exit /b 1
)

echo [1/6] stash local changes if any...
set "NEED_STASH=0"
git -C "%ROOT%" diff --quiet 2>nul
if errorlevel 1 set "NEED_STASH=1"
git -C "%ROOT%" diff --cached --quiet 2>nul
if errorlevel 1 set "NEED_STASH=1"
if "!NEED_STASH!"=="1" (
  git -C "%ROOT%" stash push -u -m "hbi-launcher-autostash" >nul 2>&1
  echo stashed
) else (
  echo clean
)

echo [2/6] fetch origin/master...
git -C "%ROOT%" fetch origin master --prune
if errorlevel 1 (
  echo ERROR: fetch failed
  pause
  exit /b 1
)

echo [3/6] reset hard to origin/master...
git -C "%ROOT%" checkout -B master origin/master >nul 2>&1
if errorlevel 1 (
  git -C "%ROOT%" checkout --detach origin/master >nul 2>&1
)
git -C "%ROOT%" reset --hard origin/master
if errorlevel 1 (
  echo ERROR: reset failed
  pause
  exit /b 1
)

echo [4/6] strip global hair header button only...
powershell -NoProfile -ExecutionPolicy Bypass -File "%ROOT%\scripts\strip-hair-header-only.ps1"
if errorlevel 1 (
  echo ERROR: strip failed
  pause
  exit /b 1
)

echo [5/6] free ports 8000 and 5173...
for %%P in (8000 5173) do (
  for /f "tokens=5" %%A in ('netstat -ano ^| findstr ":%%P" ^| findstr "LISTENING"') do (
    taskkill /F /PID %%A >nul 2>&1
  )
)

echo [6/6] start backend and frontend...
start "HBI-Backend" /D "%ROOT%" cmd /k "python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload"
start "HBI-Frontend" /D "%ROOT%\frontend" cmd /k "npm run dev -- --host 127.0.0.1 --port 5173"

echo waiting for http://127.0.0.1:5173 ...
set "READY=0"
for /L %%N in (1,1,60) do (
  curl.exe --noproxy "*" --silent --connect-timeout 1 --max-time 2 --output NUL --write-out "%%{http_code}" http://127.0.0.1:5173/ > "%TEMP%\hbi_code.txt" 2>NUL
  set "CODE="
  set /p CODE=<"%TEMP%\hbi_code.txt"
  if "!CODE!"=="200" (
    set "READY=1"
    echo ready
    goto OPEN_BROWSER
  )
  timeout /t 1 /nobreak >nul
)

:OPEN_BROWSER
start "" "%HOME_URL%"
echo opened %HOME_URL%
echo If old UI shows, press Ctrl+F5 in browser.
exit /b 0
