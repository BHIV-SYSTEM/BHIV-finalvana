# VANA / FIN — Day 1 Defect Register & Baseline Evidence

**QA Owner:** Pratik  
**Date:** 17 December 2026  
**Basis:** Rayyan Shaikh's production manual testing report & VANA/FIN Revised 3-Day Delivery Task  
**Current Release Verdict:** **HOLD** (P0 defects reproduced in baseline; awaiting fixes & independent retest)

---

## 1. Existing `pytest` Baseline Run

* **Command:** `pytest -q --tb=short`
* **Result:** **120 passed, 1 failed** (79.67s)
* **Baseline Failure:**
  * `tests/test_cloud_db_hardening.py::test_source_database_inspection_has_19_tables` — `AssertionError: assert 18 >= 19` (local `vana_api.db` has 18 tables instead of 19).

---

## 2. Day 1 P0 Defect Reproduction Suite

* **Test File:** `tests/test_p0_defects.py`
* **Commands:**
  * `pytest tests/test_p0_defects.py -v --tb=short`
  * `pytest tests/test_p0_defects.py -k test_f03 -v --tb=short`
* **Summary:** **7 failed (reproduced), 1 passed**

| ID | Area | Priority | Fix Owner | Status | Reproduction Test | Observed "Before" Evidence | "After" Evidence |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **F01** | Station status (historical vs connected vs deployed) | P0 | Pritesh Patra / Rhugved Chavan | **OPEN — REPRODUCED** | `test_f01_station_status_distinguishes_historical_connected_deployed` | `GET /api/v1/dashboard/summary` lacks separated `station_status` counts (`historical_available`, `connected`, `deployed_commissioned`). | Pending fix |
| **F02** | Verification semantics (`CAPTURED`, `VALIDATED`, `VERIFIED`, `CALIBRATED`, provenance, integrity) | P0 | Pritesh Patra / Rhugved Chavan | **OPEN — REPRODUCED** | `test_f02_verification_semantics_distinct_states` | `GET /api/v1/dashboard/summary` returns hardcoded `data_integrity.display = "100% Sealed"` (`backend/group1-masterdb/api/main.py:542`) without distinct `verification_states` or `provenance_checked`. | Pending fix |
| **F03** | Official/test records (exclude test/probe/unverified from statutory views) | P0 | Pritesh Patra | **OPEN — REPRODUCED** | `test_f03_official_views_exclude_test_probe_and_unverified_records` | Inserting an `UNVERIFIED` / `TEST_PROBE` record (`FC-TEST-PROBE-266a1aa5`) into `official_forest_cover_record` caused it to be returned by `GET /api/v1/official/forest-cover`. | Pending fix |
| **F04** | Forest-cover arithmetic | P0 | Pritesh Patra | **OPEN — REPRODUCED** | `test_f04_forest_cover_arithmetic_invariant` | Record `FC-9e602eff084ffc653d5bab7e0cfc6c52` has `VDF(9538.99) + MDF(15827.39) + OF(10744.55) = 36110.93`, which does not match `forest_cover_area = 50858.53` (difference: `14747.60 km2`). | Pending fix |
| **F05** | Live vs synthetic/historical/stale labelling | P0 | Pritesh Patra / Rhugved Chavan | **OPEN — REPRODUCED** | `test_f05_synthetic_or_stale_never_labelled_live` | `GET /api/v1/dashboard/summary` returns `kpis.sensor_events.badge = "Controlled Synthetic Batch"` alongside `status = "CONFIRMED_LIVE"` (`backend/group1-masterdb/api/main.py:517-518`), and marks regions with synthetic data as `CONFIRMED_LIVE` (`line 498`). | Pending fix |
| **F06** | Field readiness (device evidence; no unsupported 100% claims) | P0 | Pritesh Patra / Rhugved Chavan | **PASSED (API/JS)** — Browser UI check pending | `test_f06_field_readiness_no_unsupported_100_percent_claims` | `/api/sensors/calibration` enforces 401/200 auth and `app.js` has no `"100% accuracy"` / `"100% calibrated"` strings. Browser verification of rendered calibration badges still needed. | N/A (API/JS passed) |
| **F07** | Review context & `NOOP` mutation | P0 | Pritesh Patra / Rhugved Chavan | **OPEN — REPRODUCED** | `test_f07_review_context_no_hardcoded_fallback_and_readonly_no_mutation` | Read-only GETs did not mutate `governance_execution_audit`, **but** `POST /vana/execute` without `observation_id` returned `200 OK` and silently bound to hardcoded `TC-Z03-EXT-OPENMETEO-OBS001` (`backend/unified_auth_runtime.py:929`), recording `decision_action: "noop"`. | Pending fix |
| **CD-01** | Community data provenance & unverified claims | P0 | Kaushal Yadav / Aman Pal / Pritesh Patra | **OPEN — REPRODUCED** | `test_community_data_provenance_and_unverified_labelling` | `GET /api/nagarpranali/citizen-view?location=Thane%20Creek` returned `200 OK` without `source`, `provenance`, `data_source`, or `status` metadata. | Pending fix |

---

## 3. Next Actions for Team & Retest

1. **Pritesh Patra (Backend):**
   * Fix **F01–F05** in `backend/group1-masterdb/api/main.py` and `official_forest_cover.py` (separate station counts, distinct verification states, filter `UNVERIFIED`/test/probe records from official views, reconcile forest-cover arithmetic/components, and never label synthetic/controlled batches as `CONFIRMED_LIVE`).
   * Fix **F07** in `backend/unified_auth_runtime.py` (require explicit `observation_id` on `/vana/execute` instead of falling back to `TC-Z03-EXT-OPENMETEO-OBS001`).
   * Add provenance/source/status fields to citizen/community responses (**CD-01**) and investigate the missing 19th table in `vana_api.db`.
2. **Rhugved Chavan (Frontend):**
   * Align UI badges/panels in `app.js` with the corrected F01, F02, F05, and F06 backend states.
3. **Pratik (QA Retest):**
   * Once fixes are deployed to controlled test, re-run `pytest tests/test_p0_defects.py -v` and `pytest -q`, attach "After" evidence here, and update the Release Verdict.
