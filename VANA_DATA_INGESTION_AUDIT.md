# VANA DATA INGESTION AUDIT (PHASE 1)

**Role:** Kaushlendra Yadav – Data Ingestion, Regional Data Integration & End-to-End Testing  
**Repository:** `c:\Users\Lenovo\Documents\BHIV\Vana\finalvana`  
**Audit Scope:** Existing Field Operations UI, Environmental Observation Intake, Group 3 Ingestion Contract v2.2, MasterDB Persistence, Regional Data Handling, Offline Sync Queue, and Role-Based Authorization.  
**Audit Method:** Direct inspection of source code, SQLite database files, schema/semantic validators, and read-only runtime probes (`GET /api/v1/dashboard/summary`, `GET /observations/{id}`, and `pytest` on `backend/group1-masterdb/tests/`). No application code was modified during Phase 1.

---

## 1. Executive Summary & Classification Matrix

| Area | Classification | Key Evidence & Summary |
|---|---|---|
| **Field Operations & Intake UI** | **IMPLEMENTED** | Modal, dual Form/JSON v2.2 tabs, zone/parameter/GNSS/timestamp/device/evidence/idempotency inputs, and Offline Queue UI all exist in `index.html` and `app.js`. |
| **Frontend Validation** | **PARTIALLY IMPLEMENTED** | Only checks `JSON.parse()` syntax (`app.js:5088-5094`). Missing required-field, coordinate bounds, numeric, unit, UTC timestamp, parameter, and file checks; `syncFormToJson()` corrupts `0` values (`parseFloat(...) \|\| 8.4`) and emits schema-invalid defaults. |
| **Backend `POST /observations` API** | **IMPLEMENTED** | FastAPI endpoint implemented in `backend/group1-masterdb/api/main.py:460-558` with JSON Schema v2.2 + semantic validation (`api/validation.py`, `validate_semantic_v22.py`) and SHA-256 idempotency. |
| **MasterDB Connection & Local DB State** | **PARTIALLY IMPLEMENTED** | Dual SQLite/PostgreSQL DAO exists (`api/db.py`), and `43/43` unit/API tests pass against an isolated `test_vana_api.db`. **CRITICAL LOCAL BLOCKER:** Live `start_local.py` launches Group 1 against `backend/group1-masterdb/vana.db` which is **0 bytes (0 tables)** while auth runs against root `vana_api.db` (3 auth/audit tables only). Live `GET /observations/...` returns `HTTP 500`. |
| **Contract Alignment (Frontend ↔ Backend v2.2)** | **PARTIALLY IMPLEMENTED** | Backend enforces strict `observation.schema.json` (`additionalProperties: false`) + `KNOWN_DEVICES`. Frontend default form payload fails backend validation (`provenance.station_id` unexpected; `FIELD-G3-DEV-001` not in `KNOWN_DEVICES`). Quick-fill weather fixture (`EXT-OPENMETEO-API`) also fails `KNOWN_DEVICES`. |
| **Idempotency Enforcement** | **PARTIALLY IMPLEMENTED** | Backend `idempotency_record` table (`persistence.py:236-265`) enforces `201` / `200 IDEMPOTENT_REPLAY` / `409 IDEMPOTENCY_CONFLICT` / `409 DUPLICATE`. Frontend `submitObservationPayload()` (`app.js:5098-5102`) silently rewrites user-supplied `Idempotency-Key` values that do not embed `observation_id`. |
| **Evidence / Photo Handling** | **PARTIALLY IMPLEMENTED** | Browser stores local URI string (`field-capture/<filename>`) only (`app.js:4900`); photo bytes are not uploaded, and `syncFormToJson()` hardcodes an empty-file SHA-256 (`app.js:4971`). |
| **Calibration & SANSKAR Fail-Closed Governance** | **PARTIALLY IMPLEMENTED** | Backend `/vana/execute` (`unified_auth_runtime.py:736-937`) enforces `NOT_VERIFIED` → `ABSTAIN` (`noop`) and logs to `governance_execution_audit`. However, Field Operations UI (`index.html:1090, 1207-1231`) renders static hardcoded `"100% Valid"` / `"CALIBRATED"` / `"VERIFIED"` hardware cards unrelated to `sensor_calibration_registry`. |
| **Offline Sync Queue** | **PARTIALLY IMPLEMENTED** | `localStorage` queue (`vana_offline_queue`) and manual `syncOfflineQueue()` exist (`app.js:4616-4759`), but no auto-sync on `online` event, no per-item `SYNCHRONIZED`/`FAILED` state tracking, and permanent 400/409 failures remain stuck in queue. |
| **Regional Data Integration** | **PARTIALLY IMPLEMENTED** | Three incompatible region lists exist across `ZONE_COORDINATES` (6 zones), `REGIONAL_ZONES` (6 Maharashtra points), `/dashboard/summary` (6 divisions), and `SURVEILLANCE_ENVELOPES` (3 envelopes). `renderMonitoring()` hardcodes `1 Available / 5 Pending`. |
| **Role-Based Authorization (RBAC)** | **PARTIALLY IMPLEMENTED** | Backend `verify_write_auth` (`api/main.py:54-135, 471`) allows `("FIELD_AGENT", "ADMIN")`, but skips auth in dev mode when `Authorization` is absent (`main.py:70-81`) and reads `user_sessions` from Group 1's DB (which fails if auth uses a separate SQLite file). Unused `api/auth.py:35-36` has a tuple-truthiness bug. Frontend does not gate the intake modal by role. |

---

## 2. Existing Frontend Implementation

### 2.1 Field Operations & Environmental Observation Intake UI
- **Source:** `frontend/group5-lineage-dashboard/vana-control-center/index.html`
  - **Field Operations View (`#viewFieldOps`)**: Lines `1031-1253`
    - Top actions: `Sync Offline Queue` (`onclick="syncOfflineQueue()"`, line `1044`) and `+ Submit Field Observation` (`onclick="openObservationSubmitModal()"`, line `1048`).
    - KPI strip (`1056-1096`): `#foActiveMissionsVal` (`"4 Units"` hardcoded), `#foHardwareNodesVal` (`"6 Nodes"` hardcoded), `#foOfflineQueueVal` (dynamically updated by `updateOfflineUI()`), `#foCalibrationVal` (`"100% Valid"` hardcoded).
    - Static mission table (`1112-1197`) and static `Field Equipment Calibration` panel (`1205-1233`) showing `Trimble RTK GNSS Receiver` (`LOCKED`), `Micasense Altum Multispectral` (`CALIBRATED`), and `Soil Moisture Hydro-Probes` (`VERIFIED`).
  - **Monitoring View Ingestion Triggers (`#viewMonitoring`)**: Lines `714-725`
    - `#monOfflineStatusBar` + `#btnSyncOfflineMonitoring` (`onclick="syncOfflineQueue()"`, lines `714-717`).
    - `#btnOpenSubmitObsModal` (`+ Submit Observation`, line `718`).
    - Banner `"Group 3 v2.2 Schema Intake Active"` (line `724`).
  - **Environmental Observation Intake Modal (`#observationSubmitModal`)**: Lines `2216-2393`
    - Subtitle: `Group 3 Ingestion Contract v2.2 · MasterDB Canonical Ledger Persistence` (line `2225`).
    - Mode tabs: `Field Capture Form` (`#tabModeForm`, line `2230`) and `Advanced JSON Payload (v2.2)` (`#tabModeJson`, line `2233`).
    - Network/offline banner: `#modalNetworkStatus`, `#modalNetworkStatusText`, `#modalOfflineCountText` (lines `2242-2245`).
    - Form inputs:
      - `#formObsZone` (`TC-Z03`, `SGNP-Z01`, `TAD-Z04`, `NAV-Z02`, `CHAN-Z05`, `KOY-Z06`, lines `2251-2258`)
      - `#formObsParam` (`canopy_height`, `precipitation`, `surface_temperature`, `vegetation_index`, lines `2264-2269`)
      - `#formObsValue` (number, default `8.4`, line `2277`) and `#formObsUnit` (text, default `m`, line `2281`)
      - Spatial Location & GNSS: `Use Device GPS` (`captureDeviceGps()`, line `2289`), `#formObsLat` (`19.1288`, line `2297`), `#formObsLng` (`72.9421`, line `2301`), `#gpsStatusMessage` (line `2304`)
      - `#formObsTimestamp` (text, default `"2026-08-25T10:00:00Z"`, line `2314`) with `Set Now` (`setObsTimeToNow()`, line `2312`)
      - `#formObsDeviceId` (text, default `"FIELD-G3-DEV-001"`, line `2318`)
      - Evidence attachment: `#formObsPhotoFile` (`handleObsPhotoFile(event)`, line `2326`), `#formObsPhotoUrl` (text URI input, line `2327`), `#formObsPhotoPreview` (lines `2329-2332`)
      - Fail-Closed Doctrine notice mentioning `NOT_VERIFIED`, `SANSKAR`, and `ABSTAIN` (line `2337`)
    - JSON Mode (`#obsJsonContainer`, lines `2342-2367`): quick-fill buttons (`Canopy Survey (Valid v2.2)`, `Precipitation (Valid v2.2)`, `Missing Location (Test Rejection)`) and `#obsPayloadTextarea` (line `2365`).
    - Universal controls: `#obsIdempotencyKey` + `Generate New Key` (lines `2370-2376`), `#obsIngestionResult` (line `2379`), `#btnSubmitObsPayload` (`Submit to MasterDB`, line `2383`), and footer `Authoritative MasterDB Ingestion Gateway (POST /observations)` (line `2390`).

### 2.2 Frontend Logic & Config
- **Endpoint Configuration:** `frontend/group5-lineage-dashboard/vana-control-center/config.js:52-55`
  - `G1_BASE: "/proxy/g1"`, `G1_OBSERVATIONS: "/proxy/g1/observations"`
- **Local Dev Proxy:** `frontend/group5-lineage-dashboard/vana-control-center/server.py:64-69, 88-185`
  - Proxies `/proxy/g1/*` to `VANA_G1_URL` (`http://127.0.0.1:8013` by default), forwarding `Authorization` and `Idempotency-Key` headers (line `151`).
- **Intake & Offline Logic:** `frontend/group5-lineage-dashboard/vana-control-center/app.js:4492-5237`
  - Fixtures: `SAMPLE_CANOPY_PAYLOAD` (`4496-4541`), `SAMPLE_WEATHER_PAYLOAD` (`4544-4589`), `SAMPLE_INVALID_PAYLOAD` (`4592-4598`).
  - Offline Queue: `getOfflineQueue()`, `saveToOfflineQueue()`, `removeOfflineQueueItem()`, `updateOfflineUI()`, `syncOfflineQueue()` (`4616-4759`).
  - Form ↔ JSON sync: `syncFormToJson()` (`4904-4985`), `syncJsonToForm()` (`4987-5011`).
  - Submission: `submitObservationPayload()` (`5067-5237`) sends `POST /proxy/g1/observations` with `Idempotency-Key` and `Authorization: Bearer <token>`, handling `201`, `200 IDEMPOTENT_REPLAY`, `409`, `403`, other non-OK statuses, and network `catch` fallback into `localStorage`.

---

## 3. Existing Backend & MasterDB Implementation

### 3.1 API Endpoints
- **Group 1 MasterDB API (`backend/group1-masterdb/api/main.py`):**
  - `GET /health` (`138-144`)
  - `GET /api/v1/dashboard/summary` & `GET /dashboard/summary` (`147-430`)
  - `POST /official/forest-cover` (`432-444`, ADMIN only)
  - `GET /official/forest-cover/{record_id}` (`447-452`)
  - `GET /datasets/{dataset_id}/forest-cover` (`455-457`)
  - `POST /observations` (`460-558`, `verify_write_auth(..., allowed_roles=("FIELD_AGENT", "ADMIN"))`)
  - `GET /observations/{observation_id}` (`561-587`)
- **Unified Auth & Governance Runtime (`backend/unified_auth_runtime.py`):**
  - `POST /auth/login` (`131-149`), `GET /auth/me` (`153-160`), `POST /auth/logout` (`163-170`), `POST /auth/register` (`173-182`, strictly `403`)
  - `GET /api/ecosystem/health` (`189-245`)
  - `GET /api/context/resolve` (`248-289`)
  - `GET /api/sensors/calibration` (`388-417`), `POST /api/sensors/calibration` (`420-462`, ADMIN only)
  - `POST /vana/execute` (`736-937`, ADMIN / `EXECUTE_WORKFLOW` only; enforces `ABSTAIN` → `noop` when observation/calibration/context unverified and writes to `governance_execution_audit`)

### 3.2 Validation & Persistence Pipeline
- **Pydantic Request Model:** `backend/group1-masterdb/api/models.py:6-63` (`ObservationRequest`, `extra="allow"`, though `main.py:467` accepts raw `observation: dict`).
- **Contract Validation:** `backend/group1-masterdb/api/validation.py:189-214`
  1. `_strip_fixture_metadata()` removes `_`-prefixed keys.
  2. `_normalize_v12_v22_payload()` (`30-186`) normalizes V1.2/V2.1 aliases into V2.2 shape.
  3. Validates against `backend/group1-masterdb/observation.schema.json` using `Draft202012Validator`.
  4. Runs `semantic_errors()` from `backend/group1-masterdb/validate_semantic_v22.py:82-243` (Gregorian date check, `KNOWN_DEVICES` register check, provenance consistency, composite ID consistency, `source_timestamp <= observation_timestamp`, `synthetic_state` vs `is_synthetic` / `hardware_verified`, `calibration_state`, `accuracy`, `idempotency_key`, `external_api`/`EXT` rules).
- **Persistence:** `backend/group1-masterdb/api/persistence.py:229-599`
  - Computes SHA-256 `request_fingerprint(payload)` (`14-21`).
  - Checks `idempotency_record` (`239-265`): identical fingerprint → `200 IDEMPOTENT_REPLAY`; altered payload → `409 IDEMPOTENCY_CONFLICT`.
  - Checks `observation` primary key (`269-285`): duplicate `observation_id` → `409 DUPLICATE`.
  - Inserts into `source`, `dataset`, `geo_location`, `observation`, `field_observation_meta`, `measurement`, `raw_artifact`, `processing_run`, `provenance`, `idempotency_record`.

### 3.3 Database Configuration & Schema
- **Connector:** `backend/group1-masterdb/api/db.py:7-164` supports SQLite (`VANA_DATABASE_URL=sqlite:///...`) and PostgreSQL + PostGIS (`postgresql://...`).
- **Migrations:** `backend/group1-masterdb/migrations/`:
  - `0001_init.sql` / `0001_init_sqlite.sql`: Core tables (`schema_version`, `source`, `dataset`, `geo_location`, `observation`, `field_observation_meta`, `measurement`, `raw_artifact`, `processing_run`, `idempotency_record`, `provenance`).
  - `0008_official_forest_cover*.sql`: `official_forest_cover_record`.
  - `0009_governance_decision_records*.sql`: Governance decision records.
  - `0010_phase1_3_hardening.sql`: `sensor_calibration_registry`, `statutory_dispatch_ledger`, PostGIS GIST index.
- **Auth Service DB (`backend/auth_service.py:61-67, 322-384`):** Creates `users` and `user_sessions` tables (plus `governance_execution_audit` in `unified_auth_runtime.py:40-68`).

---

## 4. Answers to All 14 Audit Questions (Evidence-Based)

1. **Does the Submit to MasterDB button call a real backend API?**  
   **PARTIALLY IMPLEMENTED.** `#btnSubmitObsPayload` (`index.html:2383`) calls `submitObservationPayload()` (`app.js:5067`), which sends a real `POST` to `/proxy/g1/observations` (`app.js:5144` → `http://127.0.0.1:8013/observations` via `server.py:66`). However, default form submissions fail validation (`400`), and the live local MasterDB SQLite file (`vana.db`) is uninitialized (`0` bytes).
2. **Is `POST /observations` actually implemented?**  
   **IMPLEMENTED.** `backend/group1-masterdb/api/main.py:460-558`.
3. **Is the MasterDB connection configured?**  
   **PARTIALLY IMPLEMENTED.** `api/db.py` reads `VANA_DATABASE_URL`, and `docker-compose.yml` wires PostgreSQL/PostGIS (`vana-db`). However, in local dev (`start_local.py:78, 89-97`), Group 1 uses `backend/group1-masterdb/vana.db` (`0` bytes, uninitialized — `init_db.py` is never run), while Unified Auth uses `finalvana/vana_api.db` (`40,960` bytes containing `users`, `user_sessions`, `governance_execution_audit`). Live `GET http://127.0.0.1:8013/observations/OBS-THANECREEK-AGB-2023-01` returned `HTTP 500 Internal Server Error`.
4. **Does the backend persist submitted observations?**  
   **PARTIALLY IMPLEMENTED.** `persist_observation()` (`api/persistence.py:229-599`) persists across 10 relational tables, verified by `43 passed` in `backend/group1-masterdb/tests/`. In the live local server (`:8013`), persistence fails until `vana.db` is initialized and unified with auth.
5. **What is the actual observation schema?**  
   **IMPLEMENTED.** `backend/group1-masterdb/observation.schema.json` (Draft 2020-12, `additionalProperties: false`, 24 required properties) + `validate_semantic_v22.py` + `0001_init_sqlite.sql` / `0001_init.sql`.
6. **Are the required v2.2 fields implemented?**  
   **PARTIALLY IMPLEMENTED.** Backend supports all V2.2 fields. Frontend `syncFormToJson()` (`app.js:4937-4982`) violates V2.2 by adding `provenance.station_id` (`additionalProperties: false` error) and defaulting `device_id` to `"FIELD-G3-DEV-001"` (not in `KNOWN_DEVICES`). `SAMPLE_WEATHER_PAYLOAD` (`app.js:4561`) uses `"EXT-OPENMETEO-API"`, also rejected by `KNOWN_DEVICES`.
7. **Is the idempotency key validated and enforced?**  
   **PARTIALLY IMPLEMENTED.** Backend enforces SHA-256 payload fingerprinting on `idempotency_record` (`persistence.py:239-265`). Frontend `submitObservationPayload()` (`app.js:5098-5102`) overwrites user-entered keys lacking `observation_id` with `IK-${observation_id}`, and `syncFormToJson()` (`app.js:4930`) randomizes `OBS100..999` each sync, risking key/ID drift.
8. **Are latitude, longitude and UTC timestamps validated?**  
   **PARTIALLY IMPLEMENTED.** Backend validates lat (`-90..90`), lon (`-180..180`), ISO-8601 UTC `(Z|[+-]00:00)`, Gregorian calendar dates, and `source_timestamp <= observation_timestamp`. Frontend performs **no** coordinate, numeric, unit, or UTC timestamp validation before submission and silently coerces `0` to defaults (`parseFloat(valEl.value) || 8.4`, `app.js:4920-4923`).
9. **Is photo evidence uploaded or only a URI stored?**  
   **PARTIALLY IMPLEMENTED (URI only).** `handleObsPhotoFile()` (`app.js:4887-4902`) creates a local blob preview URL and writes `field-capture/<filename>` into `#formObsPhotoUrl`. No file upload occurs, and `syncFormToJson()` hardcodes `checksum_sha256` to the empty-string hash (`app.js:4971`).
10. **Is calibration state persisted?**  
    **PARTIALLY IMPLEMENTED.** Backend persists `field_observation_meta.calibration_status` (`persistence.py:386-425`) and `sensor_calibration_registry` (`unified_auth_runtime.py:420-462`). Frontend Field Operations view (`index.html:1090, 1207-1231`) displays hardcoded `"100% Valid"` / `"CALIBRATED"` / `"VERIFIED"` hardware cards disconnected from backend registry data.
11. **Does `NOT_VERIFIED` prevent unauthorized automated dispatch?**  
    **IMPLEMENTED (Backend).** `/vana/execute` (`unified_auth_runtime.py:736-937`) overrides caller rulings to `effective_ruling = "ABSTAIN"` and `action_taken = "noop"` whenever observation validation, calibration, or context verification fails, logging to `governance_execution_audit`.
12. **Does offline synchronization actually work?**  
    **PARTIALLY IMPLEMENTED.** `localStorage` queueing (`saveToOfflineQueue`) and manual `syncOfflineQueue()` exist (`app.js:4616-4759`), but: no auto-sync on `online` (`app.js:4706`), no `SYNCHRONIZED`/`FAILED` status tracking or error display, and permanent 400/409 failures stay queued indefinitely.
13. **Does regional data use the same canonical observation contract?**  
    **PARTIALLY IMPLEMENTED.** Field/regional observations use Group 3 V2.2 (`survey_id` + `zone_id`), while FSI statutory datasets use `POST /official/forest-cover` (`api/official_forest_cover.py`). However, regional definitions diverge across 4 files (`ZONE_COORDINATES` vs `REGIONAL_ZONES` vs `/dashboard/summary` vs `SURVEILLANCE_ENVELOPES`), and `renderMonitoring()` hardcodes `availCount = isG1Live ? 1 : 0; pendingCount = 5` (`app.js:1901-1908`).
14. **Are different Field Officer roles properly authorized?**  
    **PARTIALLY IMPLEMENTED.** Backend `POST /observations` sets `allowed_roles=("FIELD_AGENT", "ADMIN")` (`api/main.py:471`), rejecting `FOREST_OFFICER` / `FOREST_DWELLER` with `403` when a valid token is sent, **but**: (a) `verify_write_auth` allows unauthenticated `POST /observations` in `VANA_ENV=development` (`api/main.py:70-81`) and swallows DB errors (`127-129`); (b) split SQLite DBs in `start_local.py` break Bearer verification between Unified Auth and MasterDB; (c) `api/auth.py:35-36` contains an unused tuple-truthiness bug; (d) frontend does not restrict `#btnOpenSubmitObsModal` / intake modal by role.

---

## 5. Direct Validation Probe Evidence (Observed in Phase 1)

Running `api.validation.validate_observation()` directly against payloads emitted by `frontend/.../app.js`:
- **Default `Field Capture Form` (`syncFormToJson()`):** **FAILED** → `["provenance: Additional properties are not allowed ('station_id' was unexpected)"]` (followed by `device_id 'FIELD-G3-DEV-001' not in the device register` if `station_id` is removed).
- **`SAMPLE_WEATHER_PAYLOAD` ("Precipitation (Valid v2.2)"):** **FAILED** → `["device_id 'EXT-OPENMETEO-API' not in the device register (stand-in: fixture device set)"]`.
- **`SAMPLE_CANOPY_PAYLOAD` ("Canopy Survey (Valid v2.2)"):** **PASSED** → `[]`.
- **Existing MasterDB Pytest Suite (`backend/group1-masterdb/tests/`):** **43 passed, 0 failed** in `13.72s` (using isolated `test_vana_api.db`).
- **Live Local MasterDB Endpoints (`http://127.0.0.1:8013`):**
  - `GET /api/v1/dashboard/summary` → `HTTP 200` (`count: 0`, `status: "UNAVAILABLE"` because `observation` table does not exist in `vana.db`).
  - `GET /observations/OBS-THANECREEK-AGB-2023-01` → `HTTP 500 Internal Server Error` (`vana.db` is 0 bytes).

---

## 6. Integration Blockers & Gap Summary

| ID | Severity | Location | Exact Gap / Blocker |
|---|---|---|---|
| **GAP-01** | **CRITICAL (Blocker)** | `start_local.py:75-97`, `backend/auth_service.py:61-67`, `backend/group1-masterdb/api/db.py:7-10` | Local runtime splits SQLite across two files (`finalvana/vana_api.db` for Auth/SANSKAR vs `backend/group1-masterdb/vana.db` 0 bytes for MasterDB) and never runs `init_db.py` / migrations on startup. Causes `HTTP 500` on MasterDB routes and breaks cross-service `user_sessions` Bearer token verification. |
| **GAP-02** | **HIGH** | `frontend/.../app.js:4925, 4949-4982`, `index.html:2318`, `validate_semantic_v22.py:65-66, 97-100` | Default `Field Capture Form` emits `provenance.station_id` (schema error) and `device_id: "FIELD-G3-DEV-001"` (semantic register error); `SAMPLE_WEATHER_PAYLOAD` emits `"EXT-OPENMETEO-API"` (semantic register error); `syncFormToJson()` omits `provenance.captured_at` and `provenance.raw_artifact`, and hardcodes empty SHA-256. |
| **GAP-03** | **HIGH** | `frontend/.../app.js:4920-4923, 5067-5103`, `index.html:2267` | Missing frontend validation for required fields, numeric values (plus `\|\|` falsy bug on `0`), latitude/longitude ranges, UTC timestamps, supported parameters/units, surveillance zones, evidence constraints, and key preservation. |
| **GAP-04** | **HIGH** | `backend/group1-masterdb/api/main.py:70-81, 127-129`, `api/auth.py:35-36` | `verify_write_auth` silently bypasses auth when `Authorization` is missing or DB errors occur in dev mode; `api/auth.py` has tuple-unpacking bug. |
| **GAP-05** | **MEDIUM** | `frontend/.../app.js:4616-4759` | Offline queue lacks `SYNCHRONIZED` / `FAILED` status history, error reporting for permanent 400/409 rejections, and optional auto-sync/controls on reconnect. |
| **GAP-06** | **MEDIUM** | `frontend/.../app.js:27-100, 1901-1908, 4802-4809`, `index.html:1090, 1207-1231` | Regional zones diverge across 4 definitions; Monitoring KPIs hardcode `1 Available / 5 Pending`; Field Ops calibration cards are hardcoded static HTML instead of reading `/api/sensors/calibration` or MasterDB. |
| **GAP-07** | **MEDIUM** | `frontend/.../app.js:4887-4902`, `backend/group1-masterdb/api/persistence.py` | Photo file selection only writes `field-capture/<filename>` URI string; real SHA-256 of selected file is not computed client-side and file bytes are not uploaded/stored. |

---

## 7. Recommended Phase 2–5 Implementation Plan

1. **Unify & Initialize Local MasterDB Runtime:** Align `start_local.py` and `api/db.py` / `auth_service.py` so Unified Auth and Group 1 MasterDB share the same configured `VANA_DATABASE_URL` (`vana_api.db`), run idempotent schema initialization + statutory/seed bootstrap on startup, and ensure `user_sessions` + `observation` + `sensor_calibration_registry` live in the same database.
2. **Fix Frontend V2.2 Payload Alignment & Validation:** Remove invalid `provenance.station_id` from `syncFormToJson()`, populate `provenance.captured_at` & `provenance.raw_artifact`, align supported `device_id`s (`G3-SENSOR-999` / registered devices / `G3-EXT-*`), compute real SHA-256 via `crypto.subtle.digest` for uploaded evidence files (or set `null` when absent), fix `||` falsy coercion on numeric `0`, and add clear pre-submit validation in `submitObservationPayload()`.
3. **Harden Auth & RBAC on Ingestion:** Enforce Bearer auth verification on `POST /observations` cleanly (preserving test fixtures via explicit fixture/dependency override rather than swallowing DB errors), fix `api/auth.py`, and reflect role capabilities cleanly in UI without breaking existing flows.
4. **Upgrade Offline Sync Queue State Management:** Track `PENDING_SYNC`, `SYNCHRONIZED`, and `FAILED` (with server error reason) in `vana_offline_queue`, preserve original payload + `Idempotency-Key`, and trigger/report sync cleanly without false persistence claims.
5. **Reconcile Regional Zones & Live Lookup:** Align regional zone mappings (`TC-Z03`, `SGNP-Z01`, `TAD-Z04`, `NAV-Z02`, `CHAN-Z05`, `KOY-Z06`, `MV-Z01`, `SMR-Z01`) with `observation.schema.json` and MasterDB records, keep client-ingested/regional data distinct from physical sensors (`synthetic_state`), and wire live read verification (`GET /observations/{id}` & `/api/v1/dashboard/summary`).
6. **Execute Full Phase 5 End-to-End Test Suite** covering all 14 required test cases against the running backend + MasterDB.
