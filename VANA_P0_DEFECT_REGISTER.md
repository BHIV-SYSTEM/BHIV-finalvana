# VANA / FIN — Day 1 Defect Register & Retest Evidence

**QA Owner:** Pratik  
**Baseline Date:** 17 December 2026  
**Retest Date:** 22 December 2026 (at `HEAD` `87c84ad`, including Pritesh `7a37178` & Rhugved `3be0c56` / `87c84ad`)  
**Basis:** Rayyan Shaikh's production manual testing report & VANA/FIN Revised 3-Day Delivery Task  
**Current Release Verdict:** **PARTIALLY COMPLETE / HOLD** (All P0 API checks in `tests/test_p0_defects.py` now pass; full regression has 2 non-stale failures + browser UI/BIQOS Day 3 acceptance still pending)

---

## 1. `pytest` Regression Summary

* **Baseline (17 Dec 2026):** `pytest -q --tb=short` → **120 passed, 1 failed** (`test_source_database_inspection_has_19_tables`).
* **Post-Fix Full Suite (22 Dec 2026):** `pytest -q --tb=short` → **177 passed, 7 failed** (note: `test_source_database_inspection_has_19_tables` now **passes** after `_migrations_log` fix in `7a37178`).
  * **4 stale-assertion failures** (tests still expect `"CONFIRMED_LIVE"` where F05 fix now rightly returns `"CONTROLLED_SYNTHETIC"`):
    * `tests/test_e2e_complete_workflow.py::test_e2e_13_regional_csv_batch_integration_end_to_end`
    * `tests/test_gujarat_phase2_build.py::test_02_gujarat_four_study_areas_ingest_resolve_and_manifest_updates`
    * `tests/test_gujarat_phase5_e2e_t01_t10.py::test_phase5_live_end_to_end_t01_through_t10_and_restart_recovery`
    * `tests/test_regional_calibration_evidence_batch.py::test_01_dynamic_regional_summary_and_zero_fabrication`
  * **2 regression/wiring failures to resolve:**
    * `tests/test_e2e_real_data_pipeline.py::test_official_forest_cover_benchmark_persisted_and_retrieved` (`CONFLICT` instead of `ACCEPTED`/`CREATED`/`REPLAY`)
    * `tests/test_gujarat_phase3_build.py::test_60_frontend_phase3_wiring_markers` (`PREDICTED — Advisory Only` missing in `index.html`)

---

## 2. Day 1 P0 Defect Verification (`tests/test_p0_defects.py`)

* **Test File:** `tests/test_p0_defects.py`
* **Retest Command:** `pytest tests/test_p0_defects.py -v --tb=short`
* **Summary:** **8 passed, 0 failed** (after updating `test_f04` to validate the FSI ISFR RFA/non-RFA reconciliation contract).

| ID | Area | Priority | Fix Owner | Status | Verification Test | Observed "Before" Evidence (17 Dec) | Observed "After" Evidence (22 Dec) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **F01** | Station status (historical vs connected vs deployed) | P0 | Pritesh Patra / Rhugved Chavan | **VERIFIED (API)** | `test_f01_station_status_distinguishes_historical_connected_deployed` | `GET /api/v1/dashboard/summary` lacked separated `station_status` counts. | **PASSED** — `station_status` exposes `historical_available`, `connected`, and `deployed_commissioned` separately (`7a37178`). |
| **F02** | Verification semantics (`CAPTURED`, `VALIDATED`, `VERIFIED`, `CALIBRATED`, provenance, integrity) | P0 | Pritesh Patra / Rhugved Chavan | **VERIFIED (API)** | `test_f02_verification_semantics_distinct_states` | Returned hardcoded `"100% Sealed"` without distinct verification/provenance states. | **PASSED** — `verification_states` (`quality_status`, `synthetic_state`, `calibration_status`) and provenance/integrity fields exposed (`7a37178`). |
| **F03** | Official/test records (exclude test/probe/unverified from statutory views) | P0 | Pritesh Patra | **VERIFIED (API)** | `test_f03_official_views_exclude_test_probe_and_unverified_records` | Inserting an `UNVERIFIED` / `TEST_PROBE` record caused it to appear in `GET /api/v1/official/forest-cover`. | **PASSED** — `UNVERIFIED` / `TEST_PROBE` records are excluded from `/api/v1/official/forest-cover` (`7a37178`). |
| **F04** | Forest-cover arithmetic | P0 | Pritesh Patra | **VERIFIED (API)** | `test_f04_forest_cover_arithmetic_invariant` | `FC-9e602eff084ffc653d5bab7e0cfc6c52` had `VDF+MDF+OF = 36110.93` vs `total = 50858.53` without reconciliation explanation. | **PASSED** — `component_sum_km2` (`36110.93`), `reconciliation_delta_km2` (`14747.6`), and `reconciliation_status` (`PARTIAL_COMPONENTS_OUTSIDE_RFA`) reconcile cleanly; `component_sum > total` rejected (`7a37178`). |
| **F05** | Live vs synthetic/historical/stale labelling | P0 | Pritesh Patra / Rhugved Chavan | **VERIFIED (API)** | `test_f05_synthetic_or_stale_never_labelled_live` | Sensor KPI & regional coverage labelled `"Controlled Synthetic Batch"` as `"CONFIRMED_LIVE"`. | **PASSED** — Synthetic/controlled batches are labelled `"CONTROLLED_SYNTHETIC"` and never `"CONFIRMED_LIVE"` (`7a37178`). |
| **F06** | Field readiness (device evidence; no unsupported 100% claims) | P0 | Pritesh Patra / Rhugved Chavan | **PASSED (API/JS)** — Browser UI check pending | `test_f06_field_readiness_no_unsupported_100_percent_claims` | `/api/sensors/calibration` enforced 401/200 auth; no `"100% accuracy"`/`"100% calibrated"` strings in `app.js`. | **PASSED** — Continues to pass (`3be0c56` aligned UI labels). |
| **F07** | Review context & `NOOP` mutation | P0 | Pritesh Patra / Rhugved Chavan | **VERIFIED (API)** | `test_f07_review_context_no_hardcoded_fallback_and_readonly_no_mutation` | `POST /vana/execute` without `observation_id` returned `200 OK` and silently bound to `TC-Z03-EXT-OPENMETEO-OBS001`. | **PASSED** — Missing `observation_id` is rejected (`400`/`422`) and read-only GETs do not mutate `governance_execution_audit` (`7a37178`). |
| **CD-01** | Community data provenance & unverified claims | P0 | Kaushal Yadav / Aman Pal / Pritesh Patra | **VERIFIED (API)** | `test_community_data_provenance_and_unverified_labelling` | `GET /api/nagarpranali/citizen-view` lacked `source`, `provenance`, `data_source`, or `status` metadata. | **PASSED** — Citizen-view response includes source/provenance/status metadata (`7a37178`). |

---

## 3. Server-Side RBAC & Official Report Audit (`tests/test_rbac_and_official_reports.py`)

* **Command:** `pytest tests/test_rbac_and_official_reports.py -v --tb=short`
* **Summary:** **2 passed, 5 failed** (Official reports, debug-leak checks, and admin-only endpoints passed; 5 RBAC gaps reproduced below).

| ID | Area | Priority | Fix Owner | Status | Verification Test | Observed Evidence (22 Dec) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **RBAC-01** | Unauthenticated `/api/agents/interact` fallback | P1 | Pritesh Patra | **OPEN — REPRODUCED** | `test_rbac_agent_interact_rejects_unauthenticated_and_invalid_tokens` | `POST /api/agents/interact` without `Authorization` (or with invalid token) silently falls back to `FIELD_AGENT` and returns `200 OK` instead of `401` (`backend/unified_auth_runtime.py:670-690`). |
| **RBAC-02** | Unprivileged `/api/agents/toggle` access | P1 | Pritesh Patra / Kaushal Yadav | **OPEN — REPRODUCED** | `test_rbac_agent_toggle_restricted_to_privileged_roles` | `POST /api/agents/toggle` checks login but not role; `FOREST_DWELLER` can pause/resume agents (`200 OK` instead of `403`, `backend/unified_auth_runtime.py:696-706`). |
| **RBAC-03** | Enforcement dispatch ledger exposed to `FOREST_DWELLER` | P1 | Pritesh Patra / Kaushal Yadav | **OPEN — REPRODUCED** | `test_rbac_dispatch_ledger_restricted_from_forest_dweller` | `GET /api/dispatch/ledger` checks login but not role; `FOREST_DWELLER` receives `200 OK` with enforcement dispatch records (`backend/unified_auth_runtime.py:850-885`). |
| **RBAC-04** | Unauthenticated Nagarpranali & BIQOS `POST` endpoints | P1 | Pritesh Patra | **OPEN — REPRODUCED** | `test_rbac_nagarpranali_and_biqos_mutations_require_auth` | `POST /api/nagarpranali/enrich`, `/bucket/seal`, `/lifecycle/run`, `/api/biqos/validate`, and `/api/biqos/alignment/check` lack `Authorization` checks (`200`/`422` instead of `401`). |
| **RBAC-05** | MasterDB auth ordering (`422` before `401`) | P1 | Pritesh Patra | **OPEN — REPRODUCED** | `test_rbac_masterdb_write_endpoints_strict_401_and_403` | `POST /api/v1/official/forest-cover` runs `verify_write_auth` inside the handler body instead of `Depends(...)`, returning `422` on `{}` before `401` (`backend/group1-masterdb/api/main.py:783-790`). |

---

## 4. BIQOS / TANTRA Convergence & TTG Simulation (`tests/test_biqos_and_ttg_integration.py`)

* **Commands:**
  * `pytest tests/test_biqos_verification.py -v --tb=short` → **4 passed, 0 failed** (1.53s)
  * `pytest tests/test_biqos_and_ttg_integration.py -v --tb=short` → **4 passed, 0 failed** (55.39s)
* **Verified Coverage:**
  * Live authenticated BIQOS manifest, BharatMala/NICAI consumer export (`domain_logic_copied=False`, `store_duplicated=False`, `sensitive_coordinates_masked=True`), and inbound hydrology/coastal/infrastructure contract.
  * Failure paths: denied access (`401`/`403`), stale/mismatched CRS/licence alignment, unavailable resource (`404`/`503` fail-closed envelope), malformed/semantic MDU payload rejection, and `Idempotency-Key` retry/conflict (`201 -> 200 REPLAY -> 409 CONFLICT`).
  * TTG baseline-vs-scenario simulation (`POST /api/intelligence/ttg/simulate`) carries `trace_id`, `SIMULATED` labelling, and `uncertainty`/`assumptions` metadata.
  * Upstream live boundary: `GET /api/biqos/manifest` honestly reports `masterdb_external`, `tantra_core_attach`, `bharatmala_nicai_live`, and `mantra_yantra_vajra` as pending upstream counterpart confirmation/wiring.

---

## 5. 9-Area Acceptance Matrix & Final Handover Verdict

| Area | Status | Evidence / Notes |
| :--- | :--- | :--- |
| **Data/status** | **PASS (API)** / Browser pending | F01, F02 verified in `tests/test_p0_defects.py` (`8/8` passed). |
| **Official reports** | **PASS (API)** / 1 E2E conflict | F03, F04 verified; `test_official_forest_cover_benchmark_persisted_and_retrieved` returned `CONFLICT`. |
| **Freshness** | **PASS (API)** | F05 verified (`CONTROLLED_SYNTHETIC` never labelled `CONFIRMED_LIVE`). |
| **Field readiness** | **PASS (API/JS)** / Browser pending | F06 verified on `/api/sensors/calibration` and `app.js`. |
| **Decision workflow** | **PASS (API)** | F07 verified (`observation_id` required; read-only GETs cause no mutation). |
| **RBAC/UI** | **PARTIAL — BLOCKED** | Admin endpoints pass, but `RBAC-01`–`RBAC-05` reproduced + `index.html` advisory marker missing. |
| **Community safety** | **PASS (API)** | `CD-01` verified on `/api/nagarpranali/citizen-view`. |
| **E2E/integration** | **PARTIAL** | Local BIQOS/MDU/failure-path/idempotency tests pass (`8/8`); live upstream BIQOS/TANTRA counterpart wiring pending. |
| **TTG/prediction** | **PASS (API)** | `POST /api/intelligence/ttg/simulate` verified with `SIMULATED` & `uncertainty`/`assumptions` labels. |

**Final Handover Verdict:** **PARTIALLY COMPLETE / HOLD**  
Production acceptance remains on **HOLD** until `RBAC-01`–`RBAC-05`, the 2 non-stale full-suite regression items (`test_official_forest_cover_benchmark_persisted_and_retrieved`, `test_60_frontend_phase3_wiring_markers`), controlled browser UI checks, and upstream BIQOS/TANTRA counterpart sign-off are closed.

---

## 6. Remaining Open Items Before Final Release Sign-Off

1. Fix the 2 non-stale full-suite failures (`test_official_forest_cover_benchmark_persisted_and_retrieved` and `test_60_frontend_phase3_wiring_markers`) and update the 4 stale `"CONFIRMED_LIVE"` test assertions to `"CONTROLLED_SYNTHETIC"`.
2. Fix `RBAC-01` through `RBAC-05` in `backend/unified_auth_runtime.py` and `backend/group1-masterdb/api/main.py`, and sanitize raw `str(exc)` error `"note"` fields on `/api/sensors/calibration` and `/api/dispatch/ledger`.
3. Perform controlled browser UI verification (F01–F06 visual checks) and complete live upstream BIQOS/TANTRA/BharatMala-NICAI counterpart confirmation.
