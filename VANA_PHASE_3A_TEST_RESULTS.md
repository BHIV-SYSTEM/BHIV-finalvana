# VANA PHASE 3A – TEST RESULTS REPORT

**Owner:** Kaushlendra Yadav  
**Phase:** Phase 3A – Task 4 Verification & Persistence Proof  
**Repository:** `c:\Users\Lenovo\Documents\BHIV\Vana\finalvana`

---

## 1. Files Inspected & Modified
- **Inspected:** `start_local.py`, `backend/group1-masterdb/api/db.py`, `backend/group1-masterdb/api/main.py`, `backend/group1-masterdb/api/validation.py`, `backend/group1-masterdb/validate_semantic_v22.py`, `backend/group1-masterdb/api/persistence.py`, `backend/auth_service.py`, `frontend/group5-lineage-dashboard/vana-control-center/app.js`, `frontend/group5-lineage-dashboard/vana-control-center/index.html`.
- **Modified:** `backend/group1-masterdb/api/db.py`, `backend/group1-masterdb/api/main.py`, `start_local.py`, `frontend/group5-lineage-dashboard/vana-control-center/index.html`, `frontend/group5-lineage-dashboard/vana-control-center/app.js`.
- **Test File Added:** `tests/test_phase3a_masterdb_schema.py`.

---

## 2. Database Configuration & Schema Mapping
- **Automated Test Suites:** Fresh isolated temporary SQLite databases (`pytest` `tmp_path`, `test_vana_api.db`, `test_vana_official_api.db`, temp `iso_phase1.db`) — zero production or persistent DB mutation during unit runs.
- **Live Local Stack:** Unified `VANA_DATABASE_URL=sqlite:///c:/Users/Lenovo/Documents/BHIV/Vana/finalvana/vana_api.db` shared by Group 1 MasterDB (`:8013`) and Unified Auth (`:8000`), proxied through `:8080`.
- **Schema Mapping:** Frontend `Field Capture Form` (`app.js` `syncFormToJson()`) emits Group 3 V2.2 JSON without `provenance.station_id`, with `provenance.captured_at`, `provenance.raw_artifact`, `device_id="G3-SENSOR-999"`, finite `0` preservation, stable `observation_id`, and preserved HTTP `Idempotency-Key`.

---

## 3. Automated Test Results

### Suite A: Phase 3A MasterDB & Canonical Schema Suite (`tests/test_phase3a_masterdb_schema.py`)
**Command:** `python -m pytest tests/test_phase3a_masterdb_schema.py -v`  
**Result:** **7 passed, 0 failed** (`18.94s`)

| Test Case | Coverage | Result |
|---|---|---|
| `test_01_database_initialization_and_tables` | DB initialization across all 18 MasterDB + Auth + Audit tables | **PASS** |
| `test_02_shared_database_connection_auth_and_masterdb` | Shared `user_sessions` connection; `FOREST_OFFICER` rejected (`403`), `FIELD_AGENT` authorized | **PASS** |
| `test_03_frontend_form_payload_validates_and_persists` | Real `app.js` `syncFormToJson()` output passes `validate_observation()`, `POST /observations` (`201`), and `GET /observations/{id}` (`200`) | **PASS** |
| `test_04_sample_weather_and_canopy_payloads_pass_validator` | `SAMPLE_CANOPY_PAYLOAD` (`G3-SENSOR-999`) & `SAMPLE_WEATHER_PAYLOAD` (`G3-EXT-OPENMETEO-01`) pass v2.2 validation | **PASS** |
| `test_05_provenance_and_unregistered_device_validation` | Backend still rejects `provenance.station_id` and unregistered `FIELD-G3-DEV-001` (rules not weakened) | **PASS** |
| `test_06_numeric_zero_preservation_end_to_end` | `measurement=0`, `latitude=0`, `longitude=0` preserved in JS sync, DB persistence, and `GET` read-back | **PASS** |
| `test_07_observation_id_stability_and_custom_idempotency_key_preservation` | `observation_id` & `raw_artifact` stay constant across syncs/retries; custom `Idempotency-Key` (`CUSTOM-USER-KEY-2026-001`) preserved across `201` → `200 REPLAY` → `409 CONFLICT` | **PASS** |

### Suite B: Existing Group 1 MasterDB Regression Suite (`backend/group1-masterdb/tests/`)
**Command:** `python -m pytest tests/ -q` (inside `backend/group1-masterdb`)  
**Result:** **43 passed, 0 failed** (`28.12s`)

### Suite C: Existing Phase 1 Product Workflows Suite (`tests/test_phase1_product_workflows.py`)
**Command:** `python -m pytest tests/test_phase1_product_workflows.py -v` (isolated temp `VANA_DATABASE_URL`)  
**Result:** **11 passed, 0 failed** (`11.82s`)

**Total Automated Tests Executed:** **61 passed, 0 failed**

---

## 4. Live Local Stack API Request/Response Verification

Executed against live running stack (`:8080` → `:8013` / `:8000`) backed by unified `vana_api.db`:

1. **`GET http://localhost:8080/proxy/g1/observations/OBS-THANECREEK-AGB-2023-01`**
   - **Status:** `200 OK` (`RETRIEVED`)
   - **Canonical ID:** `CR-9a1a6812-ebda-4209-9ffd-7d06fd99d9c1`
2. **`GET http://localhost:8080/proxy/g1/api/v1/dashboard/summary`**
   - **Status:** `200 OK` (`sensor_events.count: 1`, `forest_cover` statutory FSI ISFR 2023 present)
3. **`POST http://localhost:8080/proxy/g1/observations` (with `FOREST_OFFICER` Bearer token)**
   - **Status:** `403 Forbidden` — `{"detail":"Forbidden: Role 'FOREST_OFFICER' is not authorized for this operation. Required: ['FIELD_AGENT', 'ADMIN']."}`
4. **`POST http://localhost:8080/proxy/g1/observations` (with `FIELD_AGENT` Bearer token, `Idempotency-Key: IK-TC-Z03-F02-SENSOR-OBS999`, `CONTROLLED` fixture `TC-Z03-F02-SENSOR-OBS999`)**
   - **Submit #1:** `201 Created` (`status: "ACCEPTED"`, `canonical_record_id: "CR-a17efe45-dcdd-46b2-80ad-543018da0abb"`, `trace_id: "VANA-a75b9cee59d2"`)
   - **Submit #2 (Identical Replay):** `200 OK` (`status: "IDEMPOTENT_REPLAY"`, `canonical_record_id: "CR-a17efe45-dcdd-46b2-80ad-543018da0abb"`)
   - **Submit #3 (Mutated `measurement=12.3`, Same Key):** `409 Conflict` (`status: "IDEMPOTENCY_CONFLICT"`, `canonical_record_id: null`)
5. **`GET http://localhost:8080/proxy/g1/observations/TC-Z03-F02-SENSOR-OBS999`**
   - **Status:** `200 OK` (`RETRIEVED`, `canonical_record_id: "CR-a17efe45-dcdd-46b2-80ad-543018da0abb"`, `device_id: "G3-SENSOR-999"`, `calibration_state: "NOT_VERIFIED"`)

---

## 5. Persistence Evidence (`vana_api.db`)
Direct SQLite inspection after live verification:
- `users`: `4` rows (existing RBAC accounts preserved)
- `user_sessions`: `4` rows (existing session preserved + live verification logins)
- `observation`: `2` rows (`OBS-THANECREEK-AGB-2023-01` + `TC-Z03-F02-SENSOR-OBS999`)
- `geo_location`: `2` rows
- `measurement`: `3` rows
- `field_observation_meta`: `1` row
- `raw_artifact`: `1` row
- `provenance`: `3` rows
- `idempotency_record`: `1` row
- `official_forest_cover_record`: `1` row
- `schema_version`: `2` rows

---

## 6. Remaining Issues (Deferred to Phase 3B/C)
- GAP-03: Frontend pre-submit field validation & user-friendly error messages.
- GAP-04: Backend dev-mode write auth hardening & frontend role-gating of intake triggers.
- GAP-05: Offline queue `SYNCHRONIZED`/`FAILED` state tracking & reconnect auto-sync.
- GAP-06: Regional zone catalog consistency & dynamic `/api/sensors/calibration` UI binding.
- GAP-07: Client-side WebCrypto SHA-256 hashing of attached image files.
