# Homepage operator entry & auth notes (2026-12-15)

**Branch:** `agent/grok/homepage-v1.1-alignment-no-guess-smart-complete/20261212`  
**Status:** NOT merged to master (operator holds merge)  
**Official daily launcher:** `scripts/start-hbi.bat` → `origin/master` only

## Auth (single-operator local)

### Intent
Allow Maghsoudi (sole operator) to open Homepage without username/password in local/dev.

### Code on this branch
- `frontend/src/App.tsx` — `AdminGate` auto-calls `POST /auth/pilot-operator-token` and stores session tokens
- `frontend/src/pages/AdminLoginPage.tsx` — local direct entry + optional password fallback
- Backend already disables pilot tokens when `HBI_ENV=production`

### Observed runtime (operator report)
- One successful password-less entry in Firefox
- Subsequent attempts failed / Chrome still showed legacy admin login form with prefilled credentials
- Likely causes: browser cache, mixed master vs branch frontend, or port/process still serving old bundle

### Decision (operator)
**Park auth for now.** Do not block product-entry work on perfect password-less login.

### Follow-up (later)
1. Reproduce on clean browser profile after branch is merged to master
2. Confirm only one Vite process on 5173
3. Keep password login as optional fallback

## Product entry fixes on this branch (pending master merge)

| Item | Status on branch |
|------|------------------|
| No-guess identity defaults | Present in prior commits |
| Smart Completion suggestion labeling | Present |
| Skin template unlock (not only seven products) | Present (`canEditSkinBoxes` / gate open) |
| FA identity cleanup (`داریم` etc.) | Present |
| Canonical launcher + entry policy | Present |
| Password-less local auth | Partial / unstable in operator browser |

## Operator path until merge

- Daily icon still loads **master** (by policy)
- Branch work is integration candidate; merge when intake + auth are acceptable together
- No SERUM_TREATMENT added
