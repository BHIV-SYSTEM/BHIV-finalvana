# VANA Phase 5 — End-to-End Test Report

**Repository:** `c:\Users\Lenovo\Documents\BHIV\Vana\finalvana`  
**Owner:** Kaushlendra Yadav — Data Ingestion, Regional Data Integration & End-to-End Testing  
**Date:** 2026-12-09  

---

## 1. Execution Environment

- **E2E Harness:** [tests/test_phase5_e2e_complete_workflow.py](file:///c:/Users/Lenovo/Documents/BHIV/Vana/finalvana/tests/test_phase5_e2e_complete_workflow.py) executing real `frontend/.../app.js` in Node.js VM (`v22.14.0`, with Node `crypto.webcrypto`) making real `fetch()` HTTP loopback requests (`127.0.0.1:<port>`) to live Starlette/FastAPI ASGI apps (`api.main` Group 1 MasterDB + `unified_auth_runtime` Auth/SANSKAR) backed by isolated temporary SQLite databases (`tmp_path`).
- **Live Local Stack Health:** `G1 :8013`, `AUTH :8000`, `VAANI :8016`, `FE :8080`, and `/proxy/g1/api/v1/dashboard/summary` verified returning HTTP `200`.

---

## 2. All 14 Required E2E Test Cases — Execution Matrix (`task-785`)

| # | Test Case | Test Function (`test_phase5_e2e_complete_workflow.py`) | Evidence Observed | Status |
| --- | --- | --- | --- | --- |
| **1** | Submit a valid field observation | `test_e2e_01_and_12_valid_submission_and_masterdb_sql_persistence` | Real `app.js` form (`SGNP-Z01`, `14.2 m`) posted over HTTP → `201 ACCEPTED`, UI rendered canonical ID & `Observation Accepted & Persisted!` | **PASS** |
| **2** | Submit with missing required fields | `test_e2e_02_to_05_and_14_invalid_inputs_rejected_without_false_success` | Blank zone/value blocked pre-submit (`Client Validation Failed`, `calls=0`); backend direct POST rejected `400` | **PASS** |
| **3** | Submit invalid latitude and longitude | `test_e2e_02_to_05_and_14_invalid_inputs_rejected_without_false_success` | `lat=95.0, lng=185.0` blocked pre-submit (`Client Validation Failed`, `calls=0`) | **PASS** |
| **4** | Submit an invalid timestamp | `test_e2e_02_to_05_and_14_invalid_inputs_rejected_without_false_success` | Impossible Gregorian `2026-02-30T10:00:00Z` & non-UTC `+05:30` blocked pre-submit (`Client Validation Failed`, `calls=0`) | **PASS** |
| **5** | Submit unsupported observation parameter | `test_e2e_02_to_05_and_14_invalid_inputs_rejected_without_false_success` | `unsupported_metric_xyz` in form mode blocked client-side; empty `observation_type` rejected `400` on backend | **PASS** |
| **6** | Submit duplicate idempotency keys | `test_e2e_06_duplicate_idempotency_replay_and_conflict` | Replay returned HTTP `200` (`Idempotent Replay Verified`) with single DB row (`cnt=1`); mutated measurement with same key returned `409` (`Conflict Rejection (HTTP 409)`) | **PASS** |
| **7** | Submit observation with photo evidence | `test_e2e_07_and_08_evidence_sha256_and_not_verified_sanskar_abstain` | `app.js` WebCrypto computed exact SHA-256 hex digest of PNG bytes; persisted in `raw_artifact` & read back cleanly via `GET /observations/{id}` | **PASS** |
| **8** | Observation with `NOT_VERIFIED` calibration | `test_e2e_07_and_08_evidence_sha256_and_not_verified_sanskar_abstain` | Stored `calibration_state="NOT_VERIFIED"`; `POST /vana/execute` enforced `ruling="ABSTAIN"`, `status="governed_abstention"`, `decision_action="noop"`, logged `('ABSTAIN', 'noop')` in `governance_execution_audit` | **PASS** |
| **9** | Unauthorized access (`401` / `403` + UI gating) | `test_e2e_09_unauthorized_roles_and_unauthenticated_rejected` | Missing token → `401`; `FOREST_OFFICER` & `FOREST_DWELLER` → UI buttons disabled + `Authorization Rejected` pre-submit + backend HTTP `403` | **PASS** |
| **10** | MasterDB unavailable scenarios | `test_e2e_10_11_14_masterdb_unavailable_and_offline_sync_lifecycle` | Connection refused (`ECONNREFUSED`) stored `PENDING_SYNC` locally and displayed honest offline warning without `"Observation Accepted"` | **PASS** |
| **11** | Offline queue synchronization | `test_e2e_10_11_14_masterdb_unavailable_and_offline_sync_lifecycle` | Firing `window` `online` auto-synced `PENDING_SYNC` → `SYNCHRONIZED` against live loopback backend with `CR-*` canonical ID & MasterDB `GET` `200` | **PASS** |
| **12** | Verify submitted records exist in MasterDB | `test_e2e_01_and_12_valid_submission_and_masterdb_sql_persistence` | Verified `GET /observations/{id}` HTTP `200` plus direct `sqlite3` counts (`=1`) across `observation`, `measurement`, `field_observation_meta`, `raw_artifact`, `idempotency_record`, `provenance`, `geo_location` | **PASS** |
| **13** | Verify regional observation integration | `test_e2e_13_regional_csv_batch_integration_end_to_end` | Multi-region CSV (`MV-Z01`, `TAD-Z04`, `SGNP-Z01`) uploaded via `submitClientBatchDataset()` → `POST /observations/batch` HTTP `201`; `GET /api/v1/dashboard/summary` reflected `Western Ghats=1`, `Vidarbha=1`, `Konkan=1`, `Marathwada=0 (UNAVAILABLE / STANDBY)` | **PASS** |
| **14** | Failed submission shows zero false success | `test_e2e_02_to_05_and_14_invalid_inputs_rejected_without_false_success`, `test_e2e_06`, `test_e2e_10_11_14` | Verified `"Observation Accepted"` is absent from `#obsIngestionResult` across client validation errors, `409` conflicts, `403` rejections, and network outages | **PASS** |

---

## 3. Complete Regression Test Results (`task-785` — Latest Run)

| Suite | Result | Duration |
| --- | --- | --- |
| `tests/test_phase5_e2e_complete_workflow.py` | **7 passed, 0 failed** (covers all 14 E2E scenarios) | 36.20s |
| `tests/test_phase4_regional_calibration_evidence_batch.py` | **5 passed, 0 failed** | 20.00s |
| `tests/test_phase4_nagarpranali_ux.py` | **5 passed, 0 failed** | 1.06s |
| `tests/test_phase3b_ingestion_validation_rbac_offline.py` | **12 passed, 0 failed** | 28.80s |
| `tests/test_phase3a_masterdb_schema.py` | **7 passed, 0 failed** | 17.04s |
| `backend/group1-masterdb/tests/` (`test_api.py` + `test_official_forest_cover.py`) | **43 passed, 0 failed** | 10.72s |
| `tests/test_phase2_multi_zone.py` | **11 passed, 0 failed** | 8.84s |
| `tests/test_phase1_product_workflows.py` | **11 passed, 0 failed** | 8.27s |
| `frontend/.../test_auth_integration.js` | **32 passed, 0 failed** | 0.11s |
| **Total Verified Automated Tests** | **133 passed, 0 failed** | — |

*(Note: Pre-existing `tests/test_phase4_cloud_db_hardening.py` was not re-run in `task-785`; in earlier `task-709` it reported 10 passed, 1 failed on `test_source_database_inspection_has_19_tables` due to `missing_tables: ['test_lock']` in `db_migration_tool.py` on local SQLite.)*

---

## 4. Unexecuted / External Verification Scope

- Manual visual UI click-through in a live Chrome window (`http://localhost:8080`) was not performed directly in this session.
- External BIQOS Bucket binary object storage (`BIQOS_BUCKET_URL`) and remote cloud PostgreSQL/PostGIS deployment checks remain outside the local workspace environment.
