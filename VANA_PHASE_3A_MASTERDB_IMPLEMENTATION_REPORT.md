# VANA PHASE 3A – MASTERDB IMPLEMENTATION REPORT (GAP-01)

**Owner:** Kaushlendra Yadav  
**Phase:** Phase 3A – Task 1 (Safe MasterDB Initialization & Shared DB Connection)  
**Repository:** `c:\Users\Lenovo\Documents\BHIV\Vana\finalvana`

---

## 1. Files Inspected
- `start_local.py`
- `backend/group1-masterdb/api/db.py`
- `backend/group1-masterdb/api/main.py`
- `backend/group1-masterdb/api/persistence.py`
- `backend/group1-masterdb/init_db.py`
- `backend/group1-masterdb/vana_db.py`
- `backend/group1-masterdb/seed.py`
- `backend/group1-masterdb/seed_official_forest_cover.py`
- `backend/auth_service.py`
- `docker-compose.yml`
- `backend/group1-masterdb/Dockerfile`
- `backend/group1-masterdb/migrations/0001_init.sql`, `0001_init_sqlite.sql`, `0008_official_forest_cover_sqlite.sql`, `0009_governance_decision_records_sqlite.sql`

---

## 2. Files Modified
1. `backend/group1-masterdb/api/db.py`
2. `backend/group1-masterdb/api/main.py`
3. `start_local.py`

*(Plus isolated test suite `tests/test_phase3a_masterdb_schema.py` created for Task 4 verification.)*

---

## 3. Root Cause Found & Exact Changes Made

### Root Cause
- In Docker (`docker-compose.yml:51, 78` and `backend/group1-masterdb/Dockerfile:37`), `vana-masterdb` and `vana-auth` share one `VANA_DATABASE_URL` and run `python init_db.py` before starting Uvicorn.
- In local dev (`start_local.py`), Group 1 MasterDB was started with `VANA_DATABASE_URL="sqlite:///vana.db"` (resolving to `backend/group1-masterdb/vana.db`, **0 bytes / 0 tables**, because `init_db.py` / `initialize_database()` was never invoked), while `unified_auth_runtime` (`auth_service.py:67`) defaulted to `finalvana/vana_api.db` (containing `users`, `user_sessions`, `governance_execution_audit`).
- As a result, `GET /observations/{observation_id}` returned `HTTP 500 Internal Server Error`, and `verify_write_auth` could not see `user_sessions` from Unified Auth.

### Safety Backup Taken First
- Pre-change backup created at `C:\Users\Lenovo\.gemini\antigravity\brain\b69d5836-5cbe-486d-826f-b289f1d6acb9\scratch\vana_api.db.bak.20261207T090411Z` (`40,960` bytes; `users=4`, `user_sessions=1`, `governance_execution_audit=0`) and `vana.db.bak.20261207T090411Z` (`0` bytes). Zero rows were deleted or overwritten.

### Exact Code Changes
1. **`backend/group1-masterdb/api/db.py`:**
   - Added `REPO_ROOT = ROOT.parents[1]` (`finalvana/`).
   - Updated default `DB_URL` (when `VANA_DATABASE_URL` is unset) to resolve to `REPO_ROOT / "vana_api.db"` when `ROOT / "vana_api.db"` does not exist, aligning standalone MasterDB with `auth_service.py:67`.
   - Extended relative SQLite fallback in `get_connection()` to check `REPO_ROOT / path` and `REPO_ROOT / "vana_api.db"` without altering absolute test/production paths (`test_api.py`, `test_official_forest_cover.py`).
2. **`backend/group1-masterdb/api/main.py`:**
   - Imported `initialize_database` from `api.db` and added FastAPI `lifespan` handler (`_lifespan`) calling `initialize_database()` idempotently on server startup.
3. **`start_local.py`:**
   - Computed a single authoritative `shared_db_url` (`os.environ.get("VANA_DATABASE_URL")` or `sqlite:///<repo>/vana_api.db`) and assigned it to **both** `env_g1["VANA_DATABASE_URL"]` and `env_auth["VANA_DATABASE_URL"]`.
   - Added idempotent step `[0/4]` before starting services: calls `api.db.initialize_database()`, `auth_service.init_users_table()`, `unified_auth_runtime.init_governance_audit_table()`, and `seed` (which idempotently seeds `OBS-THANECREEK-AGB-2023-01` and FSI ISFR 2023 Maharashtra statutory baseline).

---

## 4. Database Configuration Used
- **Authoritative Local URL:** `sqlite:///c:/Users/Lenovo/Documents/BHIV/Vana/finalvana/vana_api.db`
- **Production / Docker URL (preserved):** `VANA_DATABASE_URL=postgresql://vana:...@vana-db:5432/vana_masterdb` (`docker-compose.yml:30`)
- **Preserved Existing Records:** All `4` predefined RBAC accounts in `users` (`vana@gmail.com`, `feild@gmail.com`, `forest@gmail.com`, `dweller@gmail.com`) and existing `user_sessions` were preserved intact.

---

## 5. Schema Mapping & Tables Verified
Live SQLite inspection of `vana_api.db` (`204,800` bytes) confirmed all 18 tables initialized in one shared database:
- **MasterDB Core:** `schema_version` (2), `source`, `dataset`, `geo_location` (2), `observation` (2), `field_observation_meta` (1), `measurement` (3), `raw_artifact` (1), `processing_run`, `idempotency_record` (1), `provenance` (3)
- **Statutory & Hardening:** `official_forest_cover_record` (1), `governance_decision_record`, `sensor_calibration_registry`, `statutory_dispatch_ledger`
- **Auth & SANSKAR Audit:** `users` (4), `user_sessions` (4), `governance_execution_audit` (0)

---

## 6. API Request / Response & Persistence Evidence
- **Seed Record Read-Back (`GET http://localhost:8080/proxy/g1/observations/OBS-THANECREEK-AGB-2023-01`):**
  - Previously: `HTTP 500 Internal Server Error`
  - Now: **`HTTP 200 RETRIEVED`**, `canonical_record_id: "CR-9a1a6812-ebda-4209-9ffd-7d06fd99d9c1"`
- **Dashboard Summary (`GET http://localhost:8080/proxy/g1/api/v1/dashboard/summary`):**
  - **`HTTP 200`**, `kpis.sensor_events.count: 1`, `forest_cover` populated (`FC-9e602eff084ffc653d5bab7e0cfc6c52`).
- **Cross-Service RBAC Enforcement (`POST http://localhost:8080/proxy/g1/observations`):**
  - Authenticated `FOREST_OFFICER` Bearer token (`forest@gmail.com`) → **`HTTP 403 Forbidden`**: `{"detail":"Forbidden: Role 'FOREST_OFFICER' is not authorized for this operation. Required: ['FIELD_AGENT', 'ADMIN']."}`
  - Authenticated `FIELD_AGENT` Bearer token (`feild@gmail.com`) → **`HTTP 201 ACCEPTED`** (`CR-a17efe45-dcdd-46b2-80ad-543018da0abb`), replay → **`HTTP 200 IDEMPOTENT_REPLAY`**, mutated key → **`HTTP 409 IDEMPOTENCY_CONFLICT`**, read-back `GET` → **`HTTP 200 RETRIEVED`**.

---

## 7. Test Results Summary
- `tests/test_phase3a_masterdb_schema.py`: **7/7 PASSED**
- `backend/group1-masterdb/tests/`: **43/43 PASSED**
- `tests/test_phase1_product_workflows.py` (isolated DB): **11/11 PASSED**

*(Full per-case breakdown in `VANA_PHASE_3A_TEST_RESULTS.md`.)*

---

## 8. Remaining Issues (Deferred to Phase 3B/C per Scope)
- **GAP-03:** Comprehensive pre-submit frontend form validation UI (lat/lon range, UTC ISO-8601 format, parameter/unit checks).
- **GAP-04:** Hardening `verify_write_auth` dev-mode omission bypass (`api/main.py:70-81, 127-129`), fixing unused `api/auth.py`, and role-gating UI submission buttons.
- **GAP-05:** Offline queue `PENDING_SYNC` / `SYNCHRONIZED` / `FAILED` state machine & auto-sync.
- **GAP-06:** Regional zone list reconciliation and dynamic `/api/sensors/calibration` UI binding.
- **GAP-07:** Client-side WebCrypto SHA-256 hashing of attached image files & external Bucket boundary.
