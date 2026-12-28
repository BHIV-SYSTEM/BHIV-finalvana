# H72 Sprint — 10–15 Minute Demo Script, Clean-Start Checklist & Sign-Off

**Document ID:** `BHIV / SHIROTA-MAVAL / H72-DEMO-RUNBOOK / V1.0`  
**Owner:** Kaushalendra  
**Sprint:** `BHIV | SHIROTA–MAVAL — 72-Hour Sprint` (PDF Sec. 7 & Sec. 12)  

> **Demo Discipline (PDF Sec. 7):** Use authorised operational data only; otherwise use fixtures clearly labelled **`TEST/DEMO`**. Never call synthetic, historical, or test data `LIVE`. Never stage fake successful external integrations. Start from a clean browser/session; **no manual database edits** to stage success.

---

## 1. Clean-Start Preconditions
1. Start local stack (or verified staging URL) from clean checkout with recorded commit hash (`git rev-parse --short HEAD`).
2. Confirm `/api/ecosystem/health` returns `200` and note which dependencies are `LOCAL`/`STANDIN_ACTIVE` vs `BLOCKED`.
3. Open a fresh incognito/clean browser session with DevTools Network tab open (to prove zero silent errors and show real status codes/trace IDs).
4. Keep `H72_ecosystem_integration_matrix.md` and `FINAL_QUALITY_AUDIT_REPORT.md` open in a second tab for step 8.

---

## 2. Minute-by-Minute Demo Script (10–15 Minutes)

| Time | Action | Role | Expected Visible Proof | Fallback If Still Blocked |
| :--- | :--- | :--- | :--- | :--- |
| **0–1 min** | Open BIQOS / Pilot Entry (`/login` → Dashboard) | `ADMIN` / `FOREST_OFFICER` | Pilot identity (`Shirota–Maval — CANDIDATE PILOT`), role, capability status, freshness labels | Show local `GET /api/biqos/manifest` JSON and state external `:30308` is `BLOCKED`. |
| **1–3 min** | Open Map / Monitoring view; inspect layers & assets | `FOREST_OFFICER` | Map tiles, legend, `CRS: EPSG:4326`, FSI ISFR 2023 MH/GJ baselines, awaiting-validation states | Explicitly state Shirota official boundary polygon is `PENDING DATA / PERMISSION`. |
| **3–5 min** | Open/submit Field Observation & evidence | `FIELD_AGENT` | Stable ID, actor, timestamp, lat/lon validation, SHA-256 photo hash, `ABSTAIN` on unverified GNSS | Show `MAVAL_FINAL_PAYLOAD.json` fail-closed `ABSTAIN` proof + note binary blob upload pending. |
| **5–7 min** | Execute role-based workflow (Create → Assign → Review → Close) | `FIELD_AGENT` → `FOREST_OFFICER` → `ADMIN` | Role transition, owner, audit trail, Two-Man Rule quorum (`AUTHORIZE`), `403` on unauthorized role | If UI controls (`BUG-009`) are still pending, demonstrate API Two-Man Rule + `BUG-012` `401`/`403` proof and mark UI `BLOCKED`. |
| **7–9 min** | Open Intelligence / TTG Scenario view | `FOREST_OFFICER` | `OBSERVED` vs `PREDICTED` vs `SIMULATED` badges; `run_id`, inputs, assumptions, uncertainty | Run `POST /api/intelligence/simulate` directly if prod JS (`BUG-006`) not yet redeployed. |
| **9–10.5 min** | Generate / show Official Baseline & Report | `FOREST_OFFICER` | Version, source links, test/probe exclusions (`include_test=False`), `D6` indicators | Note `RPT-01` export UI & `SRC-01` GR template are `PARTIAL`. |
| **10.5–12.5 min** | Switch to Niyantran Kendra & Pravah | `Raj` / `Rayyan` / `Alay` | Permitted operational view + correlated events/errors via correlation ID | Show local `STANDIN_ACTIVE` and transparently report prod `BUG-005` (`502`) as `BLOCKED`. |
| **12.5–15 min** | Show Integration Matrix & Test Verdict | `Pratik` / `Kaushalendra` | `H72_ecosystem_integration_matrix.md`, `pytest` (`182 passed, 7 failed`), `ACCEPT`/`HOLD` verdict & known gaps | Recommend **`HOLD`** honestly until critical defects & external confirmations close. |

---

## 3. H72 Sign-Off Table (PDF Sec. 12)

| Sign-Off Area | Owner | Required Record | Current Status |
| :--- | :--- | :--- | :---: |
| **Product** | Kaushalendra | Workflow/requirements acceptance & gaps (`D1–D7`, `H72` pack) | `SUBMITTED (V1.1)` |
| **Frontend / GIS** | Rhugved Chavan | UI/GIS build & test evidence | `PENDING` |
| **Integration** | Aman Pal | Contracts & runtime integration evidence | `PENDING` |
| **Niyantran Kendra** | Raj | Linkage & control-boundary confirmation | `PENDING` |
| **Pravah** | Rayyan / Alay | Telemetry/trace linkage confirmation (`BUG-005` prod `502` open) | `BLOCKED` |
| **Independent QA** | Pratik | Test report & `ACCEPT`/`HOLD` verdict | `HOLD` *(baseline audited)* |
| **Backend / Data / Deploy** | **`TBD — Name at H0`** *(NOT Pritesh Patra)* | Deployment, runtime, data & rollback evidence | `OWNER_TBD` |
