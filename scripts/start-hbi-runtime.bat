@echo off
chcp 65001 >nul
setlocal EnableExtensions

REM HBI runtime launcher. The desktop bootstrap fetches this file fresh on every click.
set "HBI_RUNTIME_VERSION=1"
REM The original source folder is never checked out, reset, or modified.
if defined HBI_SOURCE_ROOT (
  set "SOURCE_ROOT=%HBI_SOURCE_ROOT%"
) else (
  set "SOURCE_ROOT=%~dp0.."
  for %%I in ("%SOURCE_ROOT%") do set "SOURCE_ROOT=%%~fI"
)
set "BRANCH=feat/operator-customer-profile-20261213"
set "PREVIEW_ROOT=%LOCALAPPDATA%\HBI-Homepage-Preview"
set "HOME_URL=http://127.0.0.1:5173/"
set "API_URL=http://127.0.0.1:8000/health"

echo.
echo ==========================================
echo   HBI Homepage - Customer Profile Preview
echo ==========================================
echo   Source: %SOURCE_ROOT%
echo   Preview: %PREVIEW_ROOT%
echo.

if not exist "%SOURCE_ROOT%\.git" goto :NO_REPO
where git >nul 2>&1
if errorlevel 1 goto :NO_GIT
where python >nul 2>&1
if errorlevel 1 goto :NO_PYTHON
where npm >nul 2>&1
if errorlevel 1 goto :NO_NPM
set "NPM_CMD="
for /f "delims=" %%N in ('where npm') do if not defined NPM_CMD set "NPM_CMD=%%N"
for %%I in ("%NPM_CMD%") do set "NODE_EXE=%%~dpInode.exe"
for %%I in ("%NPM_CMD%") do set "NPM_CLI=%%~dpInode_modules\npm\bin\npm-cli.js"
if not exist "%NODE_EXE%" goto :NO_NODE_EXE
if not exist "%NPM_CLI%" goto :NO_NPM_CLI
where curl.exe >nul 2>&1
if errorlevel 1 goto :NO_CURL
if not exist "%SOURCE_ROOT%\frontend\node_modules" goto :NO_EXISTING_FRONTEND_DEPS

echo [1/5] Latest GitHub version was fetched by the desktop bootstrap.

if not exist "%PREVIEW_ROOT%\.git" (
  if exist "%PREVIEW_ROOT%" goto :PREVIEW_PATH_CONFLICT
  echo [2/5] Creating isolated preview from the reviewed branch...
  git -C "%SOURCE_ROOT%" worktree add --detach "%PREVIEW_ROOT%" "origin/%BRANCH%"
  if errorlevel 1 goto :WORKTREE_FAILED
) else (
  echo [2/5] Updating the isolated preview...
  for /f "delims=" %%S in ('git -C "%PREVIEW_ROOT%" status --porcelain --untracked-files=no') do goto :PREVIEW_DIRTY
  git -C "%PREVIEW_ROOT%" checkout --detach "origin/%BRANCH%"
  if errorlevel 1 goto :CHECKOUT_FAILED
)

for /f "delims=" %%H in ('git -C "%PREVIEW_ROOT%" rev-parse --short HEAD') do set "HBI_SHA=%%H"

echo [3/5] Reusing the existing Python installation and frontend packages...
python -c "import fastapi, uvicorn" >nul 2>&1
if errorlevel 1 goto :PYTHON_DEPS_MISSING

if not exist "%PREVIEW_ROOT%\frontend\node_modules" (
  mklink /J "%PREVIEW_ROOT%\frontend\node_modules" "%SOURCE_ROOT%\frontend\node_modules" >nul
  if errorlevel 1 goto :FRONTEND_LINK_FAILED
)

if not exist "%SOURCE_ROOT%\data" mkdir "%SOURCE_ROOT%\data"
REM Keep preview database isolated. Never junction preview data to the live project.
powershell -NoProfile -Command "$p='%PREVIEW_ROOT%\data'; $i=Get-Item -LiteralPath $p -Force -ErrorAction SilentlyContinue; if ($i -and $i.LinkType -eq 'Junction') { Remove-Item -LiteralPath $p -Force -ErrorAction Stop }; if (-not (Test-Path -LiteralPath $p)) { robocopy '%SOURCE_ROOT%\data' $p /E /COPY:DAT /DCOPY:DAT /R:1 /W:1 /NFL /NDL /NJH /NJS /NP | Out-Null; if ($LASTEXITCODE -ge 8) { exit 3 } }; exit 0"
if errorlevel 1 goto :DATA_ISOLATION_FAILED
:DATA_LINK_READY

powershell -NoProfile -Command "$x=Get-NetTCPConnection -State Listen -LocalPort 8000,5173 -ErrorAction SilentlyContinue; if ($x) { exit 1 } else { exit 0 }"
if errorlevel 1 goto :PORT_BUSY

echo [4/5] Starting backend and homepage...
start "HBI-Backend" /D "%PREVIEW_ROOT%" cmd /k "python -m uvicorn app.main:app --host 127.0.0.1 --port 8000"
start "HBI-Frontend" /D "%PREVIEW_ROOT%\frontend" "%NODE_EXE%" "%NPM_CLI%" run dev -- --host 127.0.0.1 --port 5173

echo [5/5] Waiting for homepage readiness...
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
echo HBI Homepage opened successfully.
echo Reviewed Customer Profile commit: %HBI_SHA%
echo No package installation was performed.
echo Original project files and local changes were not modified.
echo Keep the Backend and Frontend windows open.
exit /b 0

:NO_REPO
echo ERROR: HBI source repository was not found.
goto :STOP
:NO_GIT
echo ERROR: Git is not available.
goto :STOP
:NO_PYTHON
echo ERROR: Existing Python installation was not found.
goto :STOP
:NO_NPM
echo ERROR: npm is not available.
goto :STOP
:NO_NODE_EXE
echo ERROR: node.exe was not found beside the resolved npm command.
goto :STOP
:NO_NPM_CLI
echo ERROR: npm-cli.js was not found beside the resolved npm command.
goto :STOP
:NO_CURL
echo ERROR: curl.exe is not available.
goto :STOP
:NO_EXISTING_FRONTEND_DEPS
echo ERROR: Existing frontend node_modules were not found in the original project.
goto :STOP
:FETCH_FAILED
echo ERROR: Could not fetch the reviewed Customer Profile branch.
goto :STOP
:PREVIEW_PATH_CONFLICT
echo ERROR: Preview path exists but is not a Git worktree. It was left untouched.
goto :STOP
:WORKTREE_FAILED
echo ERROR: Could not create the isolated preview worktree.
goto :STOP
:PREVIEW_DIRTY
echo ERROR: Preview worktree has tracked local changes. It was left untouched.
goto :STOP
:CHECKOUT_FAILED
echo ERROR: Could not update the isolated preview worktree.
goto :STOP
:PYTHON_DEPS_MISSING
echo ERROR: Existing Python does not have FastAPI and Uvicorn available. No installation was attempted.
goto :STOP
:FRONTEND_LINK_FAILED
echo ERROR: Could not connect the preview to the existing frontend packages.
goto :STOP
:DATA_ISOLATION_FAILED
echo ERROR: Could not create an isolated preview data copy. The source data was left untouched.
goto :STOP
:PORT_BUSY
echo ERROR: Port 8000 or 5173 is already in use. Close the previous HBI service windows.
goto :STOP
:START_TIMEOUT
echo ERROR: Homepage did not become ready within 90 seconds.
echo Check the Backend and Frontend windows for the reported error.
goto :STOP
:STOP
echo.
echo Launcher stopped safely. No installation or source-folder reset was performed.
pause
exit /b 1
