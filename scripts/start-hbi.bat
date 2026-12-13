@echo off
chcp 65001 >nul
setlocal EnableExtensions

REM HBI launcher: run the reviewed PR in an isolated worktree.
set "SOURCE_ROOT=%~dp0.."
for %%I in ("%SOURCE_ROOT%") do set "SOURCE_ROOT=%%~fI"
set "BRANCH=feat/operator-customer-profile-20261213"
set "PREVIEW_ROOT=%LOCALAPPDATA%\HBI-Homepage-Preview"
set "HOME_URL=http://127.0.0.1:5173/"
set "API_URL=http://127.0.0.1:8000/health"

echo.
echo ==========================================
echo   HBI Homepage Preview
echo ==========================================
echo   Source: %SOURCE_ROOT%
echo   Preview: %PREVIEW_ROOT%
echo.

if not exist "%SOURCE_ROOT%\.git" goto :NO_REPO
where git >nul 2>&1
if errorlevel 1 goto :NO_GIT
where py >nul 2>&1
if errorlevel 1 goto :NO_PY
where npm >nul 2>&1
if errorlevel 1 goto :NO_NPM
where curl.exe >nul 2>&1
if errorlevel 1 goto :NO_CURL

echo [1/6] Fetching latest reviewed branch...
git -C "%SOURCE_ROOT%" fetch origin "%BRANCH%"
if errorlevel 1 goto :FETCH_FAILED

if not exist "%PREVIEW_ROOT%\.git" (
  if exist "%PREVIEW_ROOT%" goto :PREVIEW_PATH_CONFLICT
  echo [2/6] Creating isolated preview worktree...
  git -C "%SOURCE_ROOT%" worktree add --detach "%PREVIEW_ROOT%" "origin/%BRANCH%"
  if errorlevel 1 goto :WORKTREE_FAILED
) else (
  echo [2/6] Checking isolated preview worktree...
  for /f "delims=" %%S in ('git -C "%PREVIEW_ROOT%" status --porcelain --untracked-files=no') do goto :PREVIEW_DIRTY
  git -C "%PREVIEW_ROOT%" checkout --detach "origin/%BRANCH%"
  if errorlevel 1 goto :CHECKOUT_FAILED
)

for /f "delims=" %%H in ('git -C "%PREVIEW_ROOT%" rev-parse --short HEAD') do set "HBI_SHA=%%H"

py -3.12 --version >nul 2>&1
if errorlevel 1 goto :NO_PY312

if not exist "%PREVIEW_ROOT%\.venv\Scripts\python.exe" (
  echo [3/6] Creating Python 3.12 environment...
  py -3.12 -m venv "%PREVIEW_ROOT%\.venv"
  if errorlevel 1 goto :VENV_FAILED
)

echo [4/6] Installing backend requirements...
"%PREVIEW_ROOT%\.venv\Scripts\python.exe" -m pip install -q -r "%PREVIEW_ROOT%\requirements.txt"
if errorlevel 1 goto :PIP_FAILED

if not exist "%PREVIEW_ROOT%\frontend\node_modules" (
  echo [5/6] Installing frontend requirements...
  pushd "%PREVIEW_ROOT%\frontend"
  if exist package-lock.json (
    call npm ci --no-audit --no-fund
  ) else (
    call npm install --no-audit --no-fund
  )
  if errorlevel 1 (
    popd
    goto :NPM_INSTALL_FAILED
  )
  popd
)

if not exist "%PREVIEW_ROOT%\data" mkdir "%PREVIEW_ROOT%\data"

powershell -NoProfile -Command "$x=Get-NetTCPConnection -State Listen -LocalPort 8000,5173 -ErrorAction SilentlyContinue; if ($x) { exit 1 } else { exit 0 }"
if errorlevel 1 goto :PORT_BUSY

echo [6/6] Starting API and homepage...
start "HBI-Backend" /D "%PREVIEW_ROOT%" cmd /k ""%PREVIEW_ROOT%\.venv\Scripts\python.exe" -m uvicorn app.main:app --host 127.0.0.1 --port 8000"
start "HBI-Frontend" /D "%PREVIEW_ROOT%\frontend" cmd /k "npm run dev -- --host 127.0.0.1 --port 5173"

echo Waiting for homepage...
for /L %%N in (1,1,90) do (
  curl.exe --noproxy "*" --silent --fail --max-time 2 "%API_URL%" -o NUL >nul 2>&1
  if not errorlevel 1 (
    curl.exe --noproxy "*" --silent --fail --max-time 2 "%HOME_URL%" -o NUL >nul 2>&1
    if not errorlevel 1 goto :OPEN_HOME
  )
  timeout /t 1 /nobreak >nul
)
goto :START_TIMEOUT

:OPEN_HOME
start "" "%HOME_URL%"
echo.
echo HBI Homepage opened. Commit: %HBI_SHA%
echo The original project folder and its local changes were not changed.
echo Keep the backend and frontend windows open.
exit /b 0

:NO_REPO
echo ERROR: Source project .git folder was not found.
goto :STOP
:NO_GIT
echo ERROR: Git is not available in PATH.
goto :STOP
:NO_PY
echo ERROR: Python Launcher is not available.
goto :STOP
:NO_NPM
echo ERROR: npm is not available in PATH.
goto :STOP
:NO_CURL
echo ERROR: curl.exe is not available.
goto :STOP
:FETCH_FAILED
echo ERROR: Could not fetch the reviewed GitHub branch.
goto :STOP
:PREVIEW_PATH_CONFLICT
echo ERROR: Preview path exists but is not a Git worktree. It was not overwritten.
goto :STOP
:WORKTREE_FAILED
echo ERROR: Could not create isolated Git worktree.
goto :STOP
:PREVIEW_DIRTY
echo ERROR: Isolated preview worktree has local tracked changes. Nothing was overwritten.
goto :STOP
:CHECKOUT_FAILED
echo ERROR: Could not update isolated preview worktree.
goto :STOP
:NO_PY312
echo ERROR: Python 3.12 is required.
goto :STOP
:VENV_FAILED
echo ERROR: Python environment creation failed.
goto :STOP
:PIP_FAILED
echo ERROR: Backend dependency installation failed.
goto :STOP
:NPM_INSTALL_FAILED
echo ERROR: Frontend dependency installation failed.
goto :STOP
:PORT_BUSY
echo ERROR: Port 8000 or 5173 is already in use. Close the previous HBI service windows.
goto :STOP
:START_TIMEOUT
echo ERROR: API and homepage did not become ready within 90 seconds.
echo Inspect the Backend and Frontend windows for the actual error.
goto :STOP
:STOP
echo.
echo Launcher stopped. This window will remain open.
pause
exit /b 1
