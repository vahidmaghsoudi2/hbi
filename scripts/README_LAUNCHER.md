# HBI Desktop Launchers

**سیاست لازم‌الاجرا:** [HOMEPAGE_ENTRY_POLICY.md](./HOMEPAGE_ENTRY_POLICY.md)

## Canonical (Operator Homepage)

**File:** `scripts/start-hbi.bat`  
**تنها روش مجاز ورود روزانه:** آیکون دسکتاپ → همین فایل.

Behavior:
- `git fetch origin master`
- run detached `origin/master`
- Backend `8000` + Frontend `5173`
- Open full official Homepage

**Do not** repoint this file to feature branches, Customer Profile preview, or temporary experiments.

## Optional preview scripts

Feature previews must use a **separate** script name only. Never overwrite `start-hbi.bat`.

## Owner

Homepage launcher policy is owned by the Homepage lead / primary operator. Unauthorized changes are invalid.
