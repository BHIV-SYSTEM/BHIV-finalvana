# VANA / FIN — Revised 3-Day Acceptance, Visibility & Product Semantics Matrix

**Scope:** Product Semantics, Roles, Geography, Official/Community Workflows, Visibility Matrix & Acceptance  
**Basis:** `VANA_FIN_Revised_3_Day_Production_to_Global_Integration_Task.pdf` (Rayyan Shaikh manual test report, 17 December 2026)  
**Repository:** `BHIV-finalvana` (post-merge baseline `87c84ad` / `5b5b442` / `7a37178` / `bd1435b` / `980bcbb`)  
**Date:** 2026-12-22  

---

## 1. Executive Status & Release Verdict

| Metric | Current Verdict | Basis |
| :--- | :---: | :--- |
| **Local Implementation & Contract Readiness** | **PARTIALLY COMPLETE** | Day 1 `F01`–`F06` + `CD-01`, Gujarat pilot Phases 1–4, BIQOS local contracts, and merge conflicts are implemented and verified locally. |
| **Final Production Acceptance** | **HOLD** | Requires controlled-test/VM deployment (`Pritesh`), independent retest (`Pratik`), `F07` read-only execution decoupling decision, and live upstream BIQOS/TANTRA/BharatMala-NICAI verification. |

> **Governance note:** No external sibling repositories (`BIQOS`, `TANTRA`, `MDU`, `MASTERDB`, `BharatMala`, `NICAI`) were modified, and no duplicate registries, shadow stores, or unverified live claims were introduced.

---

## 2. Day 1 Production Correction Status (`F01`–`F07` + Community Data)

Verified directly against current merged codebase (not only prior reports):

| ID | Finding | Current Code Evidence | Status |
| :--- | :--- | :--- | :---: |
| **`F01`** | Station status vs historical records | `dashboard/summary` exposes `station_state`, `data_class`, `has_historical_records`, `connected_station_count: 0`, `deployed_station_count: 0` in [main.py](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/backend/group1-masterdb/api/main.py). UI labels distinguish historical records from live sensors. | **FIXED (Local)** |
| **`F02`** | Verification semantics | `VALIDATED`, `Integrity Checked`, `Checksum Recorded`, and `Official Data (Extracted — Unverified)` are separated from `VERIFIED` in [app.js](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/frontend/group5-lineage-dashboard/vana-control-center/app.js) and [index.html](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/frontend/group5-lineage-dashboard/vana-control-center/index.html). | **FIXED (Local)** |
| **`F03`** | Official vs test/probe records | `list_official_forest_cover(include_test=False)` excludes `test-`/`probe-`/`mock-` records via `_is_test_or_probe_record()` in [official_forest_cover.py](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/backend/group1-masterdb/api/official_forest_cover.py). | **FIXED (Local)** |
| **`F04`** | Forest-cover arithmetic | `compute_forest_cover_arithmetic()` validates `VDF + MDF + OF` vs reported `forest_cover_area` and rejects impossible sums (`HTTP 400`) in [official_forest_cover.py](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/backend/group1-masterdb/api/official_forest_cover.py). | **FIXED (Local)** |
| **`F05`** | Live / synthetic / historical honesty | Synthetic batches are never relabeled `"Live Regional Data"`; static `"100% Live"` and `"0.1 mm (Live)"` removed from [index.html](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/frontend/group5-lineage-dashboard/vana-control-center/index.html). | **FIXED (Local)** |
| **`F06`** | Field readiness claims | `#foCalibrationVal` defaults to `"Not Verified"` with `#foCalibrationBadge` `"Pending Check"` until attested device evidence exists. | **FIXED (Local)** |
| **`F07`** | Review context & `NOOP` execution | Decoupled in [app.js](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/frontend/group5-lineage-dashboard/vana-control-center/app.js#L827-L1160): `fetchLive(targetObservationId, options)` now defaults to read-only (`executeGate === false`), returning `NOT_EXECUTED_READ_ONLY` without invoking `POST /proxy/g4/vana/execute` on page load or selection. Only deliberate replay (`runDeterministicReplay`) passes `{ executeGate: true }`. | **FIXED (Local)** |
| **`CD-01`** | Community data provenance | Static `COMMUNITY_INCIDENTS` rows are explicitly marked `status: "UNVERIFIED_SAMPLE"` and `data_class: "DEMO_SAMPLE_UNVERIFIED"` in [app.js](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/frontend/group5-lineage-dashboard/vana-control-center/app.js). | **FIXED (Local)** |

---

## 3. Authoritative Role Visibility & Server-Side RBAC Matrix

Extracted directly from `backend/group1-masterdb/api/main.py`, `backend/intelligence_services.py`, `backend/intelligence_service.py`, and `backend/biqos_adapter.py`:

| Capability / Endpoint | `ADMIN` | `FIELD_AGENT` | `FOREST_OFFICER` | `FOREST_DWELLER` | Enforcement Source |
| :--- | :---: | :---: | :---: | :---: | :--- |
| Submit observation (`POST /observations`, `/api/v1/observations`) | **ALLOW** | **ALLOW** | DENY (`403`) | DENY (`403`) | `verify_write_auth(allowed_roles=("FIELD_AGENT", "ADMIN"))` ([main.py](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/backend/group1-masterdb/api/main.py#L979)) |
| Submit batch (`POST /observations/batch`, `/api/v1/observations/batch`) | **ALLOW** | **ALLOW** | DENY (`403`) | DENY (`403`) | `verify_write_auth(allowed_roles=("FIELD_AGENT", "ADMIN"))` ([main.py](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/backend/group1-masterdb/api/main.py#L1229)) |
| Ingest official forest cover (`POST /official/forest-cover`) | **ALLOW** | DENY (`403`) | DENY (`403`) | DENY (`403`) | `verify_write_auth(allowed_roles=("ADMIN",))` ([main.py](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/backend/group1-masterdb/api/main.py#L790)) |
| Read observations / official baselines (`GET /observations`, `/official/forest-cover`) | **ALLOW** | **ALLOW** | **ALLOW** | **ALLOW** *(read-only)* | Default `include_test=False` on official list |
| Gujarat prediction (`POST /api/intelligence/predict`, Phase 3 path) | **ALLOW** | **ALLOW** | **ALLOW** | DENY (`403`) | `PREDICT_ALLOWED_ROLES` ([intelligence_services.py](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/backend/intelligence_services.py#L59)) |
| TTG scenario simulation (`POST /api/intelligence/ttg/simulate`) | **ALLOW** | **ALLOW** | **ALLOW** | DENY (`403`) | `TTG_ALLOWED_ROLES` ([intelligence_services.py](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/backend/intelligence_services.py#L60)) |
| Conversational AI (`POST /api/ask-vana`) | **ALLOW** | **ALLOW** | **ALLOW** | **ALLOW** *(no predict/TTG intents)* | `ASKVANA_ALLOWED_ROLES` ([intelligence_services.py](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/backend/intelligence_services.py#L761)) |
| Sensitive species coordinates (`GET /api/biqos/consumer-output/{area_id}`) | **UNMASKED** | MASKED | **UNMASKED** | MASKED | `PRIVILEGED_SENSITIVE_ROLES` ([intelligence_service.py](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/backend/intelligence_service.py#L50), [biqos_adapter.py](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/backend/biqos_adapter.py#L235)) |
| Internal orchestration / Bucket / Core debug signals in departmental UI | **HIDDEN** | **HIDDEN** | **HIDDEN** | **HIDDEN** | Section 8 ecosystem authority rule |

> **Authentication invariant:** All protected write and intelligence routes fail closed with `HTTP 401` when unauthenticated and `HTTP 403` when the authenticated role is not permitted.

---

## 4. Geography, Official vs Community Workflows & Semantic Safety Rules

### 4.1 Geographic Scope (Active in Merged Codebase)
- **Maharashtra (8 surveillance zones):** Legacy/primary operational zones including Thane Creek (`TC-Z03`).
- **Gujarat Pilot (4 study areas):** `GIR-Z01`, `PBR-Z01`, `KUT-Z01`, `VAD-Z01` with ISFR 2023 **state-level** baseline (`official_state_forest_cover_baseline`, `official_state_mangrove_baseline`), and honest `UNAVAILABLE` status for unseeded boundaries, weather, and hydrology layers.

### 4.2 Official vs Community Workflow Separation
| Workflow | Data Source | Trust / Verification Label | Allowed Submission Roles |
| :--- | :--- | :--- | :--- |
| **Official / Statutory Reports** | FSI ISFR 2023 (`isfr_2023_maharashtra.json`, `isfr_2023_gujarat.json`) | `Official Data (Extracted — Unverified)` until formally approved; test/probe records excluded | `ADMIN` only |
| **Field Observations** | MasterDB `POST /observations` v2.2 contract | `CAPTURED` / `VALIDATED` / `NOT_VERIFIED` calibration | `ADMIN`, `FIELD_AGENT` |
| **Community Alerts / Incidents** | Static demo rows in `app.js` | `UNVERIFIED_SAMPLE` (`DEMO_SAMPLE_UNVERIFIED`) | Read-only sample until verified intake workflow approved |

### 4.3 Domain Safety & Scientific Invariants (Day 2 / Section 7)
Enforced via `POST /api/biqos/validate` (`biqos_adapter.validate_mdu_envelope`):
1. **No synthetic-as-live:** Synthetic or benchmark records cannot be labeled `LIVE`.
2. **Carbon stock ≠ sequestration:** `carbon_stock` outputs cannot claim `verified_sequestration_claimed=true`.
3. **Fire detection ≠ verified incident:** Remote detections remain unverified until field confirmation.
4. **Prediction ≠ confirmed event:** `PREDICTED` payloads cannot set `is_confirmed_event=true`.
5. **Sensitive data protection:** `HIGH` / `HIGH_PROTECTED_SPECIES` / `ENFORCEMENT` data cannot be exported with `public_unmasked=true`.
6. **Wildlife occurrence ≠ population abundance:** Preserved in contract semantics and UI wording.

---

## 5. Revised 3-Day Acceptance Matrix (PDF Section 5)

| Area | Acceptance Condition | Local Evidence / Tests | Status | Remaining Blocker |
| :--- | :--- | :--- | :---: | :--- |
| **Data / status** | Counts reconcile; station measures distinct; labels match ledger | `test_day1_f01_f07_trust_fixes.py` (`F01`, `F02`) | **PASS (Local)** | Controlled-test retest by `Pratik` |
| **Official reports** | Approved sourced records only; arithmetic, units, version valid | `test_day1_f01_f07_trust_fixes.py` (`F03`, `F04`) | **PASS (Local)** | Formal statutory sign-off |
| **Freshness** | Historical, synthetic, benchmark, stale & live distinctly labelled | `test_day1_f01_f07_trust_fixes.py` (`F05`) | **PASS (Local)** | Live sensor feed connectivity |
| **Field readiness** | Hardware/GPS/calibration claims require verified evidence | `test_day1_f01_f07_trust_fixes.py` (`F06`) | **PASS (Local)** | Attested hardware calibration evidence |
| **Decision workflow** | Selected record controls assessment; read-only causes no mutation | `F07` read-only `fetchLive()` guard (`test_3day_acceptance_matrix.py`) | **PASS (Local)** | Controlled-test retest of replay & lineage rail |
| **RBAC / UI** | Approved role matrix; server-side auth tested; debug hidden | `test_auth_integration.js` (32/32), `test_3day_acceptance_matrix.py`, `test_gujarat_phase3_build.py` | **PASS (Local)** | Independent prod-URL RBAC retest |
| **Community safety** | Alerts/patrol/scheme have authoritative source or honest label | `CD-01` (`UNVERIFIED_SAMPLE`), Phase 3 honest `PENDING_BACKEND_DISPATCH`, removed `"100% Patrol Coverage"` & false scheme notification toast (`test_3day_acceptance_matrix.py`) | **PASS (Local, Sample-Labeled)** | Authoritative live alert/patrol/scheme backend integration |
| **E2E / integration** | Field submission, offline sync, dispatch, BIQOS & failure paths | `test_biqos_verification.py`, `test_intelligence_platform.py`, `test_gujarat_phase4_integration.py` | **BLOCKED (Upstream)** | External BIQOS (`:30308`), TANTRA `vana_agent`, BharatMala/NICAI endpoints |
| **TTG / prediction** | Model applicability, validation, assumptions, uncertainty & simulated labels | `test_gujarat_phase3_build.py` (19/19 with intelligence suite) | **PASS (Local)** | Independent review of simulation assumptions |

---

## 6. Next Handoffs & Actionable Blockers

1. **Controlled-test deployment & retest (`Pritesh` → `Pratik`):** Deploy this branch baseline (`87c84ad` + Phase 3–5 changes) to controlled test VM and independently re-verify `F01`–`F07`, community safety honesty labels, and 4-role RBAC.
2. **Authoritative live community/patrol/scheme feeds:** Connect live backend endpoints for Range Forest Office incident dispatch, patrol coverage, and Van Dhan / Tribal Dept scheme applications (currently honestly labeled `PENDING_BACKEND_DISPATCH` / `Sample`).
3. **External ecosystem onboarding (`MDU` / `BIQOS` / `TANTRA` / `BharatMala-NICAI`):** Confirm live upstream URLs, credentials, MDU certification, and `vana_agent` registration to lift the Day 3 upstream blocker.

---

## 7. Phase 5 Verification Evidence & Changed Files

### Changed Files in Scope
- `frontend/group5-lineage-dashboard/vana-control-center/app.js` (Phase 3 honest `PENDING_BACKEND_DISPATCH` & scheme preview toast; Phase 4 `F07` read-only `fetchLive()` guard with only `runDeterministicReplay()` opting into `{ executeGate: true }`)
- `frontend/group5-lineage-dashboard/vana-control-center/index.html` (Phase 3 removed `"100% Patrol Coverage"`, replaced unverified static counts/dispatch/verified labels with honest pending/sample states)
- `tests/test_3day_acceptance_matrix.py` (5 automated checks covering RBAC role sets, sensitive coordinate masking, MDU safety invariants, honest community/patrol/scheme claims, and `F07` read-only guard)
- `docs/product/VANA_3DAY_ACCEPTANCE_AND_VISIBILITY_MATRIX.md` (this deliverable)

### Final Automated Test Results (2026-12-22)

| Suite | Result |
| :--- | :---: |
| `node --check app.js` & `geospatial.js` | **PASS** (exit 0) |
| `node test_auth_integration.js` | **32 passed, 0 failed** |
| `node test_i18n.js` | **6 passed, 0 failed** |
| `node test_voice_player.js` | **3 passed, 0 failed** |
| `pytest -q tests/test_3day_acceptance_matrix.py tests/test_day1_f01_f07_trust_fixes.py tests/test_biqos_verification.py` | **12 passed, 0 failed** (1 `dateutil` deprecation warning) |
| **Total Automated Checks** | **53 passed, 0 failed** |

### Final Handover Verdict
- **Local Scope (Phases 1–5):** **COMPLETE & VERIFIED (Local)** — zero failing local checks, zero external sibling repos modified, zero unverified claims left in audited views.
- **Production Acceptance:** **HOLD** — remains contingent on controlled-test VM deployment, independent retest, and live upstream BIQOS/TANTRA/BharatMala-NICAI integration.
