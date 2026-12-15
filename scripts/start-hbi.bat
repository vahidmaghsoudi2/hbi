@echo off
chcp 65001 >nul
setlocal EnableExtensions
set "HBI_SOURCE_ROOT=%~dp0.."
for %%I in ("%HBI_SOURCE_ROOT%") do set "HBI_SOURCE_ROOT=%%~fI"
set "HBI_BRANCH=feat/operator-customer-profile-20261213"
set "HBI_RUNTIME=%TEMP%\HBI-start-hbi-runtime-latest.bat"

echo.
echo ==========================================
echo   HBI Homepage - GitHub Auto Update
echo ==========================================
echo [1/3] Connecting to GitHub and checking latest version...

if not exist "%HBI_SOURCE_ROOT%\.git" (
  echo ERROR: HBI Git repository not found: %HBI_SOURCE_ROOT%
  goto :FAIL
)
where git >nul 2>&1
if errorlevel 1 (
  echo ERROR: Git is not installed or not in PATH.
  goto :FAIL
)

git -C "%HBI_SOURCE_ROOT%" fetch --quiet origin "%HBI_BRANCH%"
if errorlevel 1 (
  echo ERROR: GitHub fetch failed. Homepage was not started with stale code.
  goto :FAIL
)

echo [2/3] Loading the newest launcher directly from GitHub...
git -C "%HBI_SOURCE_ROOT%" show "origin/%HBI_BRANCH%:scripts/start-hbi-runtime.bat" > "%HBI_RUNTIME%"
if errorlevel 1 (
  del "%HBI_RUNTIME%" >nul 2>&1
  echo ERROR: Latest runtime launcher could not be downloaded from the branch.
  goto :FAIL
)
findstr /c:"HBI_RUNTIME_VERSION=1" "%HBI_RUNTIME%" >nul
if errorlevel 1 (
  del "%HBI_RUNTIME%" >nul 2>&1
  echo ERROR: Downloaded launcher failed its version check.
  goto :FAIL
)

echo [3/3] Starting the latest GitHub version...
set "HBI_BOOTSTRAPPED=1"
call "%HBI_RUNTIME%"
set "HBI_RESULT=%ERRORLEVEL%"
exit /b %HBI_RESULT%

:FAIL
echo.
echo HBI did not start. No old version was opened as a fallback.
pause
exit /b 1
