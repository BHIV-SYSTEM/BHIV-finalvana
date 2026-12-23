# VANA / FIN — QA Defect Register, Retest Evidence & Release Verdict

**QA Owner:** Pratik  
**Baseline Date:** 17 December 2026  
**Latest Retest Date:** 22 December 2026 (at `HEAD` `5934a1f`)  
**Basis:** Rayyan Shaikh's production manual testing report & VANA/FIN Revised 3-Day Delivery Task  
**Current Release Verdict:** **PARTIALLY COMPLETE / HOLD** (All Day 1 P0 API checks, all `RBAC-01`–`RBAC-05` fixes, and all local BIQOS/TTG checks pass; 2 remaining test/UI items, controlled browser UI check, and upstream BIQOS counterpart confirmation remain)

---

## 1. `pytest` Regression Summary

* **Baseline (17 Dec 2026):** `pytest -q --tb=short` → **120 passed, 1 failed** (`test_source_database_inspection_has_19_tables`).
* **Post-Fix Full Suite (`5934a1f`, 22 Dec 2026):** `pytest -q --tb=short` → **192 passed, 3 failed**.
  * All 4 stale `"CONFIRMED_LIVE"` tests, `test_official_forest_cover_benchmark_persisted_and_retrieved`, and `test_60_frontend_phase3_wiring_markers` now **PASS**.
  * `tests/test_biqos_and_ttg_integration.py` (updated with `Authorization` headers required by `RBAC-04`) now **PASSES (`4/4`)**.
  * **2 remaining failures in full suite:**
    1. `tests/test_gujarat_phase4_integration.py::test_50_frontend_phase4_wiring_markers` — `'Voice input (STT) — NOT IMPLEMENTED'` marker missing from `index.html`.
    2. `tests/test_multilingual_api.py::test_agent_interact_multilingual_and_backward_compatibility` — direct Python call to `interact_with_agent(...)` without `authorization` now hits `Header(None)` after `RBAC-01` fix.

---

## 2. Day 1 P0 Defect Verification (`tests/test_p0_defects.py`)

* **Retest Command:** `pytest tests/test_p0_defects.py -v --tb=short` → **8 passed, 0 failed**

| ID | Area | Priority | Fix Owner | Status | Verification Test | Observed "Before" Evidence (17 Dec) | Observed "After" Evidence (22 Dec) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **F01** | Station status (historical vs connected vs deployed) | P0 | Pritesh Patra / Rhugved Chavan | **VERIFIED (API)** | `test_f01_station_status_distinguishes_historical_connected_deployed` | Lacked separated `station_status` counts. | **PASSED** — `station_status` exposes `historical_available`, `connected`, `deployed_commissioned` (`7a37178`). |
| **F02** | Verification semantics | P0 | Pritesh Patra / Rhugved Chavan | **VERIFIED (API)** | `test_f02_verification_semantics_distinct_states` | Hardcoded `"100% Sealed"` without verification states. | **PASSED** — `verification_states` and provenance/integrity fields exposed (`7a37178`). |
| **F03** | Official/test records | P0 | Pritesh Patra | **VERIFIED (API)** | `test_f03_official_views_exclude_test_probe_and_unverified_records` | `UNVERIFIED` / `TEST_PROBE` returned in official views. | **PASSED** — Excluded from `/api/v1/official/forest-cover` (`7a37178`). |
| **F04** | Forest-cover arithmetic | P0 | Pritesh Patra | **VERIFIED (API)** | `test_f04_forest_cover_arithmetic_invariant` | `36110.93` vs `50858.53` without reconciliation. | **PASSED** — `component_sum_km2`, `reconciliation_delta_km2`, `reconciliation_status` (`PARTIAL_COMPONENTS_OUTSIDE_RFA`) reconcile (`7a37178`). |
| **F05** | Live vs synthetic/stale labelling | P0 | Pritesh Patra / Rhugved Chavan | **VERIFIED (API)** | `test_f05_synthetic_or_stale_never_labelled_live` | Synthetic batch labelled `"CONFIRMED_LIVE"`. | **PASSED** — Labelled `"CONTROLLED_SYNTHETIC"` (`7a37178`). |
| **F06** | Field readiness | P0 | Pritesh Patra / Rhugved Chavan | **PASSED (API/JS)** | `test_f06_field_readiness_no_unsupported_100_percent_claims` | Auth enforced; no `"100% accuracy"`/`"100% calibrated"` in `app.js`. | **PASSED** — Continues to pass (`3be0c56`). Browser UI check pending. |
| **F07** | Review context & `NOOP` | P0 | Pritesh Patra / Rhugved Chavan | **VERIFIED (API)** | `test_f07_review_context_no_hardcoded_fallback_and_readonly_no_mutation` | Silent hardcoded `observation_id` fallback on `/vana/execute`. | **PASSED** — Missing `observation_id` rejected (`400`/`422`); GETs do not mutate audit (`7a37178`). |
| **CD-01** | Community data provenance | P0 | Kaushal Yadav / Aman Pal / Pritesh Patra | **VERIFIED (API)** | `test_community_data_provenance_and_unverified_labelling` | `/api/nagarpranali/citizen-view` lacked provenance/status. | **PASSED** — Includes source/provenance/status metadata (`7a37178`). |

---

## 3. Server-Side RBAC & Official Report Audit (`tests/test_rbac_and_official_reports.py`)

* **Retest Command (`5934a1f`):** `pytest tests/test_rbac_and_official_reports.py -v --tb=short` → **7 passed, 0 failed**

| ID | Area | Priority | Fix Owner | Status | Verification Test | Observed "After" Evidence (`5934a1f`, 22 Dec) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **RBAC-01** | `/api/agents/interact` auth | P1 | Pritesh Patra | **VERIFIED FIXED** | `test_rbac_agent_interact_rejects_unauthenticated_and_invalid_tokens` | **PASSED** — Unauthenticated & invalid tokens rejected with `401`. |
| **RBAC-02** | `/api/agents/toggle` role check | P1 | Pritesh Patra / Kaushal Yadav | **VERIFIED FIXED** | `test_rbac_agent_toggle_restricted_to_privileged_roles` | **PASSED** — `FOREST_DWELLER` rejected with `403`. |
| **RBAC-03** | `/api/dispatch/ledger` role check | P1 | Pritesh Patra / Kaushal Yadav | **VERIFIED FIXED** | `test_rbac_dispatch_ledger_restricted_from_forest_dweller` | **PASSED** — `FOREST_DWELLER` rejected with `403`. |
| **RBAC-04** | Nagarpranali & BIQOS `POST` auth | P1 | Pritesh Patra | **VERIFIED FIXED** | `test_rbac_nagarpranali_and_biqos_mutations_require_auth` | **PASSED** — All 5 `POST` endpoints reject unauthenticated calls with `401`. |
| **RBAC-05** | MasterDB auth ordering (`401` before `422`) | P1 | Pritesh Patra | **VERIFIED FIXED** | `test_rbac_masterdb_write_endpoints_strict_401_and_403` | **PASSED** — `401` enforced before Pydantic validation. |

---

## 4. BIQOS / TANTRA Convergence & TTG Simulation (`tests/test_biqos_and_ttg_integration.py`)

* **Commands:**
  * `pytest tests/test_biqos_verification.py -v --tb=short` → **4 passed, 0 failed**
  * `pytest tests/test_biqos_and_ttg_integration.py -v --tb=short` → **4 passed, 0 failed**
* **Rollback/Recovery Runbook:** Added by team at `docs/product/ROLLBACK_AND_RECOVERY_RUNBOOK.md`.
* **Upstream Live Boundary:** `GET /api/biqos/manifest` honestly reports `masterdb_external`, `tantra_core_attach`, `bharatmala_nicai_live`, and `mantra_yantra_vajra` as pending upstream counterpart confirmation/wiring.

---

## 5. 9-Area Acceptance Matrix & Final Handover Verdict

| Area | Status | Evidence / Notes |
| :--- | :--- | :--- |
| **Data/status** | **PASS (API)** / Browser pending | `tests/test_p0_defects.py` (`8/8` passed). |
| **Official reports** | **PASS (API)** | F03, F04, and `test_official_forest_cover_benchmark_persisted_and_retrieved` all pass. |
| **Freshness** | **PASS (API)** | F05 verified (`CONTROLLED_SYNTHETIC` never labelled `CONFIRMED_LIVE`). |
| **Field readiness** | **PASS (API/JS)** / Browser pending | F06 verified on `/api/sensors/calibration` and `app.js`. |
| **Decision workflow** | **PASS (API)** | F07 verified (`observation_id` required; read-only GETs cause no mutation). |
| **RBAC/UI** | **PASS (API)** / 1 UI marker pending | `tests/test_rbac_and_official_reports.py` (`7/7` passed); `test_50_frontend_phase4_wiring_markers` missing STT marker in `index.html`. |
| **Community safety** | **PASS (API)** | `CD-01` verified on `/api/nagarpranali/citizen-view`. |
| **E2E/integration** | **PARTIAL** | Local BIQOS/MDU/failure-path/idempotency tests pass (`8/8`); live upstream BIQOS/TANTRA counterpart wiring pending. |
| **TTG/prediction** | **PASS (API)** | `POST /api/intelligence/ttg/simulate` verified with `SIMULATED` & `uncertainty`/`assumptions` labels. |

**Final Handover Verdict:** **PARTIALLY COMPLETE / HOLD**  
Production acceptance remains on **HOLD** until:
1. `test_50_frontend_phase4_wiring_markers` (`index.html` STT marker) and `test_agent_interact_multilingual_and_backward_compatibility` (passing `authorization` after `RBAC-01` fix) are resolved.
2. Controlled browser UI verification (F01–F06 visual checks) is completed.
3. Live upstream BIQOS / TANTRA / BharatMala-NICAI counterpart confirmation is received.
