# HBI Desktop Launchers

## Canonical (Operator Homepage)

**File:** `scripts/start-hbi.bat`  
**Desktop icon must point only to this file.**

Behavior:
- `git fetch origin master`
- run detached `origin/master`
- Backend `8000` + Frontend `5173`
- Open Homepage

**Do not** repoint this file to feature branches, Customer Profile preview, or temporary experiments.

## Optional preview scripts

Any member who needs a feature preview must use a **separate** script name, for example:

- `scripts/start-hbi-customer-preview.bat`

Never overwrite `start-hbi.bat` for previews.

## Owner

Homepage / launcher policy: operator Homepage path owned by Homepage lead. Changes to `start-hbi.bat` require explicit Homepage owner approval.
