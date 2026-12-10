# VANA PROJECT – PHASE 2: DATA INTEGRATION GAP ANALYSIS

**Assigned Role:** Kaushlendra Yadav – Data Ingestion, Regional Data Integration & End-to-End Testing  
**Baseline Audit:** [`VANA_DATA_INGESTION_AUDIT.md`](./VANA_DATA_INGESTION_AUDIT.md)  
**Repository:** `c:\Users\Lenovo\Documents\BHIV\Vana\finalvana`  
**Phase Status:** Phase 2 Gap Analysis Complete (No application source code modified)

---

## 1. Executive Summary

VANA already possesses a complete dual-mode frontend intake UI (`Field Capture Form` + `Advanced JSON Payload v2.2` + `Offline Sync Queue`) and a production-grade Group 1 MasterDB FastAPI backend (`POST /observations`, `GET /observations/{observation_id}`, `Draft202012Validator` + semantic validator, SHA-256 idempotency ledger, and 10-table persistence). All **43** isolated Group 1 pytest cases pass (`test_api.py`, `test_official_forest_cover.py`).

However, **end-to-end data ingestion from the Field Operations UI into the authoritative MasterDB fails today** due to seven concrete integration gaps:
1. **GAP-01 (CRITICAL / BLOCKED locally):** `start_local.py` splits SQLite storage across two separate files (`finalvana/vana_api.db` for Unified Auth vs `backend/group1-masterdb/vana.db` at **0 bytes** for MasterDB) and never runs `init_db.py` / `initialize_database()`. Live `GET /observations/{id}` returns `HTTP 500`, and cross-service Bearer session validation fails.
2. **GAP-02 (HIGH):** Frontend `syncFormToJson()` emits schema-invalid `provenance.station_id` (`additionalProperties: false` rejection), defaults `device_id` to unregistered `"FIELD-G3-DEV-001"`, and quick-fill `SAMPLE_WEATHER_PAYLOAD` uses unregistered `"EXT-OPENMETEO-API"`.
3. **GAP-03 (HIGH):** Frontend performs zero pre-submit field validation (only `JSON.parse()` syntax), silently corrupts numeric `0` inputs via `parseFloat(...) || 8.4`, and overwrites user `Idempotency-Key` values that lack `observation_id`.
4. **GAP-04 (HIGH):** MasterDB `verify_write_auth` skips authentication when `Authorization` is omitted in dev mode and swallows DB errors (`main.py:70-81, 127-129`); unused `api/auth.py:35-36` misinterprets `get_session_user()`'s 4-tuple return; frontend does not gate intake triggers by role.
5. **GAP-05 (MEDIUM):** Offline queue (`vana_offline_queue`) lacks `SYNCHRONIZED` / `FAILED` state transitions, error capture for permanent `400`/`409` rejections, and reconnect sync handling.
6. **GAP-06 (MEDIUM):** Four incompatible regional zone lists exist across frontend/backend, Monitoring KPIs hardcode `1 Available / 5 Pending`, and Field Ops calibration cards are static HTML disconnected from `/api/sensors/calibration`.
7. **GAP-07 (MEDIUM):** Photo file input stores only a local URI string (`field-capture/<filename>`) with a hardcoded empty-file SHA-256 (`e3b0c442...`) and performs no real hash computation or artifact upload.

---

## 2. Seven-Gap Detailed Analysis (With Exact File Paths & Line Numbers)

### GAP-01: MasterDB Initialization & Authoritative Connection
* **Classification:** **PARTIALLY IMPLEMENTED** (Isolated tests pass; live local runtime **BLOCKED** until DB initialization/unification)
* **Current Behavior:**
  * `backend/group1-masterdb/api/db.py:7-10, 61-89` reads `VANA_DATABASE_URL` (default `sqlite:///vana_api.db` when unset).
  * `backend/group1-masterdb/Dockerfile:37` runs `python init_db.py && uvicorn api.main:app ...`, and `docker-compose.yml:51, 78` shares the same PostgreSQL/PostGIS `VANA_DATABASE_URL` (`postgresql://vana:...@vana-db:5432/vana_masterdb`) across `vana-masterdb` and `vana-auth`.
  * **Local failure root cause:** `start_local.py:76-85` sets `env_g1["VANA_DATABASE_URL"] = "sqlite:///vana.db"` (resolving to `backend/group1-masterdb/vana.db`) and starts `uvicorn api.main:app` **without** running `init_db.py`, `initialize_database()`, `seed.py`, or `seed_official_forest_cover.py`. Result: `backend/group1-masterdb/vana.db` is **0 bytes** (`0` tables). Live `GET http://127.0.0.1:8013/observations/OBS-THANECREEK-AGB-2023-01` returned `HTTP 500 Internal Server Error`.
  * **Split-DB defect:** `start_local.py:89-98` does **not** set `VANA_DATABASE_URL` for `unified_auth_runtime`, so `backend/auth_service.py:61-67` falls back to `finalvana/vana_api.db` (`40,960` bytes, containing `users`, `user_sessions`, `governance_execution_audit` only). Thus `user_sessions` written at login do not exist in Group 1's `vana.db`.
  * **Migration divergence:** `backend/group1-masterdb/init_db.py:57-60` applies only `0001_init_sqlite.sql` and `0008_official_forest_cover_sqlite.sql` (missing `0009_governance_decision_records_sqlite.sql`, `sensor_calibration_registry`, and `statutory_dispatch_ledger` which `api/db.py:109-151` creates).
* **Expected Behavior:** Single authoritative `VANA_DATABASE_URL` shared by Unified Auth, SANSKAR Runtime, and Group 1 MasterDB (`postgresql://...` in VM/Docker, single initialized SQLite DB in local dev) with idempotent schema initialization + statutory/seed bootstrap before traffic is served.
* **Safe Initialization Solution:** Unify `VANA_DATABASE_URL` across all services in `start_local.py` (pointing to one initialized SQLite file when Postgres is absent), run `initialize_database()` (or `init_db.py` + `seed.py` + `seed_official_forest_cover.py` + `init_users_table()` + `init_governance_audit_table()`) idempotently on startup without overwriting existing rows.

---

### GAP-02: Frontend and Backend Schema Mismatch
* **Classification:** **PARTIALLY IMPLEMENTED**
* **Current vs Expected Behavior:**
  * Backend `validate_observation()` (`backend/group1-masterdb/api/validation.py:189-214`) validates against `observation.schema.json` (`additionalProperties: false`, 24 required fields) followed by `semantic_errors()` (`backend/group1-masterdb/validate_semantic_v22.py:82-243`).
  * **Mismatch 1 (`provenance.station_id`):** `app.js:4976-4981` (`syncFormToJson()`) sets `provenance.station_id = "${zone}-STN"`. `observation.schema.json:425` sets `"additionalProperties": false` on `provenance` (allowed keys: `device_id`, `mission_id`, `captured_at`, `raw_artifact`, `operator`, `qa_record`). **Live validator error:** `"provenance: Additional properties are not allowed ('station_id' was unexpected)"`.
  * **Mismatch 2 (`provenance.captured_at` & `provenance.raw_artifact`):** `app.js:4976-4981` omits both required `provenance` fields (`observation.schema.json:419-424`). Backend `_normalize_v12_v22_payload()` (`validation.py:147-157`) backfills them during normalization, but raw JSON exported from the modal is non-compliant with strict V2.2 consumers.
  * **Mismatch 3 (`device_id` register):** `index.html:2318` & `app.js:4925` default `device_id` to `"FIELD-G3-DEV-001"`, and `SAMPLE_WEATHER_PAYLOAD` (`app.js:4561`) uses `"EXT-OPENMETEO-API"`. `validate_semantic_v22.py:65-66, 97-100` rejects any `device_id` not in `KNOWN_DEVICES` (`G3-SENSOR-999`, `G3-LIDAR-001`, `G3-CAM-001`, `G3-CAM-002`, `LIDAR-UNIT-02`, `CAM-UNIT-01`, package fixtures) or starting with `"G3-EXT-"`.
  * **Mismatch 4 (Numeric `0` coercion):** `app.js:4920-4923` uses `parseFloat(valEl.value) || 8.4`, `parseFloat(latEl.value) || 19.1288`, `parseFloat(lngEl.value) || 72.9421`, silently overwriting valid `0` measurements/equator/prime-meridian values.
  * **Mismatch 5 (Parameter / UI inconsistencies):** `index.html:2267` displays `Surface Temperature (surface_temp)` while submitting `value="surface_temperature"`; `app.js:4832, 4835` compares `valEl.value > 100` instead of checking parameter transitions; `app.js:4929` splits `zone.split("-")[1]` assuming 2-part zone string.
  * **Mismatch 6 (`idempotency_key` drift):** `syncFormToJson()` (`app.js:4930, 4948`) regenerates a random `OBS100..999` sequence every time `syncFormToJson()` runs (including inside `submitObservationPayload()` at `app.js:5069`), breaking retry idempotency if the user clicks Submit twice on the Form tab.

---

### GAP-03: Frontend Validation
* **Classification:** **PARTIALLY IMPLEMENTED**
* **Inspection Findings (`app.js:4904-5103`):**
  * **Required field validation:** **NOT IMPLEMENTED** in Form mode (`syncFormToJson` silently replaces empty values with defaults like `8.4`, `19.1288`, `FIELD-G3-DEV-001`, `new Date().toISOString()`). Only empty `obsPayloadTextarea` (`app.js:5080`) and `JSON.parse()` (`app.js:5089`) are checked.
  * **Numeric validation:** **NOT IMPLEMENTED** beyond HTML `<input type="number">` (`index.html:2277, 2297, 2301`). `NaN`, `Infinity`, empty strings, or JSON-mode non-numeric measurements when unit is numeric are not validated pre-submit.
  * **Latitude & Longitude validation:** **NOT IMPLEMENTED** client-side. Backend checks `-90 <= lat <= 90` and `-180 <= lon <= 180` (`observation.schema.json:234-244`), and null coords require `quality_state == "UNCERTAIN"` (`validate_semantic_v22.py:171-173`).
  * **UTC Timestamp validation:** **NOT IMPLEMENTED** client-side. `#formObsTimestamp` (`index.html:2314`) is a plain `<input type="text">`. Backend enforces `^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]00:00)$` (`observation.schema.json:141`) + real Gregorian date (`validate_semantic_v22.py:39-47`, rejecting e.g. `2026-02-30T10:00:00Z` and non-UTC offsets like `+05:30`).
  * **Measurement Unit validation:** **NOT IMPLEMENTED** client-side. Backend enforces non-empty non-whitespace `unit` whenever `measurement` is numeric (`observation.schema.json:616-638`).
  * **Idempotency-Key generation & preservation:** **PARTIALLY IMPLEMENTED.** `generateNewIdempotencyKey()` (`app.js:5046-5051`) creates `IK-VANA-<ts>-<rand>`, which fails semantic rule `validate_semantic_v22.py:225-228` (`observation_id in idempotency_key`), causing `submitObservationPayload()` (`app.js:5098-5102`) to overwrite it to `IK-${payload.observation_id}` — discarding user-provided custom keys.
  * **Duplicate submission handling:** **PARTIALLY IMPLEMENTED.** UI handles `200 IDEMPOTENT_REPLAY` (`app.js:5169-5183`) and `409` (`app.js:5184-5193`), but `syncFormToJson()` generating a random `OBS###` on every Submit click bypasses duplicate detection on Form retries.

---

### GAP-04: Authentication and Authorization
* **Classification:** **PARTIALLY IMPLEMENTED**
* **Inspection Findings:**
  * **Field Officer / Agent Authentication:** `backend/auth_service.py:170-283, 420-543` implements bcrypt-hashed DB accounts (`ADMIN`, `FIELD_AGENT`, `FOREST_OFFICER`, `FOREST_DWELLER`) with DB-persisted `user_sessions` tokens (`vana_sec_<hex>`).
  * **Backend Write Authorization (`backend/group1-masterdb/api/main.py:54-135, 471`):**
    * `POST /observations` calls `verify_write_auth(authorization, allowed_roles=("FIELD_AGENT", "ADMIN"))`.
    * **Weakness 1 (Dev Auth Bypass):** When `VANA_ENV != "production"` and `VANA_REQUIRE_AUTH != "1"`, missing `Authorization` header returns `None` and **permits unauthenticated writes** (`main.py:70-81`).
    * **Weakness 2 (Swallowed DB Errors):** If `user_sessions` query fails in non-prod (e.g. missing table or split DB), `main.py:127-129` catches `Exception` and returns `None` (allowing the request through instead of failing closed).
    * **Weakness 3 (Broken Unused Module):** `backend/group1-masterdb/api/auth.py:35-36` calls `user = auth_service.get_session_user(authorization)` and checks `if not user:`, but `auth_service.get_session_user()` (`auth_service.py:545-589`) returns a 4-tuple `(ok, msg, code, user)`, which is always truthy even on failure.
    * **Weakness 4 (Role Check):** `FOREST_OFFICER` and `FOREST_DWELLER` are rejected (`403`) on `POST /observations` if they send a Bearer token, whereas in the **frontend** (`index.html:718, 1048`, `app.js:5013`), `+ Submit Observation` / `+ Submit Field Observation` buttons remain visible and clickable for `FOREST_OFFICER` (and fail only at backend or silently pass in dev unauthenticated mode).

---

### GAP-05: Offline Synchronization
* **Classification:** **PARTIALLY IMPLEMENTED**
* **Inspection Findings (`app.js:4616-4759`):**
  * **Storage:** Uses `localStorage.getItem("vana_offline_queue")` (`app.js:4618`), despite `index.html:1082` labeling it `"IndexedDB / LocalStorage Safe"`.
  * **Capture:** Offline (`!navigator.onLine`, `app.js:5106`) or network fetch error (`app.js:5216`) saves `{ queue_id, timestamp, idempotency_key, payload, status: "PENDING_SYNC", retries: 0 }`. Note: `submitObservationPayload()` must **not** claim MasterDB persistence when queued (currently displays `"Saved to Local Offline Queue!"`, `app.js:5113`, which is honest).
  * **Manual vs Auto Sync:** Manual sync exists via `syncOfflineQueue()` (`index.html:716, 1044`). `window.addEventListener("online", ...)` (`app.js:4706`) only updates the banner and does **not** sync or prompt.
  * **Retry & Status Tracking Gaps:**
    1. `retries` is initialized to `0` (`app.js:4635`) and **never incremented** on failure.
    2. `status` is **never updated** to `"SYNCHRONIZED"` or `"FAILED"`; synced items are deleted via `removeOfflineQueueItem()` (`app.js:4742`) leaving no sync history, and failed items (including non-retryable `400`/`401`/`403`/`409`) remain `"PENDING_SYNC"` forever without storing `last_error` or `http_status`.
    3. **Duplicate risk:** `syncFormToJson()` generates random `OBS###` before queueing; however, once queued, `item.payload` and `item.idempotency_key` are preserved in `localStorage` so retries reuse the same `Idempotency-Key` (`app.js:4729`).
    4. **Queue visibility:** No UI list/drawer exists to inspect queued items, view failure reasons, or discard permanently rejected (`400`/`409`) items.

---

### GAP-06: Regional Data Integration & Dynamic Calibration
* **Classification:** **PARTIALLY IMPLEMENTED**
* **Divergent Regional Definitions Across Repository:**
  1. `app.js:4802-4809` & `index.html:2251-2258` (`ZONE_COORDINATES` / Intake dropdown): `TC-Z03` (Thane Creek), `SGNP-Z01` (Sanjay Gandhi NP), `TAD-Z04` (Tadoba-Andhari), `NAV-Z02` (Navegaon-Nagzira), `CHAN-Z05` (Chandoli), `KOY-Z06` (Koyna).
  2. `app.js:27-100` (`REGIONAL_ZONES`), `geospatial.js:21-113` (`VANA_REGIONAL_REFERENCES`), `admin.js:35-39`: `TC-Z03` (Thane Creek), `MU-Z01` (Mumbai), `NM-Z01` (Navi Mumbai), `VS-Z01` (Vasai), `THN-Z01` (Thane), `MV-Z01` (Maval).
  3. `backend/group1-masterdb/api/main.py:417-427` (`/api/v1/dashboard/summary` `regional_coverage`): `Thane Creek`, `Konkan`, `Western Ghats`, `Marathwada`, `Vidarbha`, `Desh` (hardcoded `percentage: 0` for the 5 non-Thane regions regardless of DB state!).
  4. `backend/nagarpranali_adapter.py:29-63` (`SURVEILLANCE_ENVELOPES`): `TC-Z03-F02` (Thane Creek), `MV-Z01-F01` (Maval), `SMR-Z01-F01` (Samachar).
* **Authoritative Regional / Statutory Source:** `backend/group1-masterdb/data/fsi/isfr_2023_maharashtra.json` (`DS-FSI-ISFR-2023-FOREST-COVER`, seeded via `seed_official_forest_cover.py` into `official_forest_cover_record`, served via `GET /datasets/{dataset_id}/forest-cover` and `/api/v1/dashboard/summary`).
* **Hardcoded Monitoring & Calibration UI:**
  * `app.js:1901-1908` hardcodes `availCount = isG1Live ? 1 : 0; pendingCount = 5;` instead of counting actual retrieved regional observations.
  * `index.html:1090, 1207-1231` hardcodes `100% Valid` and `LOCKED / CALIBRATED / VERIFIED` hardware cards without querying `GET /api/sensors/calibration` (`unified_auth_runtime.py:388-417`).
  * `backend/group1-masterdb/api/main.py:147-430` (`/dashboard/summary`) marks only `Thane Creek` as `CONFIRMED_LIVE` based on total observation count (`total_obs > 0`), ignoring observations ingested for `SGNP-Z01`, `TAD-Z04`, `NAV-Z02`, `CHAN-Z05`, `KOY-Z06`, `MV-Z01`, etc.

---

### GAP-07: Photo Evidence Integration
* **Classification:** **PARTIALLY IMPLEMENTED (URI reference only)**
* **Current Behavior:**
  * `index.html:2326-2327` provides `<input type="file" id="formObsPhotoFile">` and `<input type="text" id="formObsPhotoUrl">`.
  * `app.js:4887-4902` (`handleObsPhotoFile`) creates an in-memory `URL.createObjectURL(file)` preview and writes `"field-capture/" + file.name` to `#formObsPhotoUrl`. No file bytes are uploaded.
  * `app.js:4970-4974` (`syncFormToJson`) hardcodes `raw_artifact_integrity.checksum_sha256` to `"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"` (the SHA-256 of an empty 0-byte string!) and `artifact_type: "sensor_reading"`, even when an image file is attached.
  * Backend `observation.schema.json:352, 357-395` explicitly states `"The raw file itself is NOT transmitted to the canonical store — the record holds the reference"`, and `checksum_sha256` must be `null` if not computed (`"NEVER a placeholder value"`, line `368`). `persistence.py:433-482` persists `raw_artifact.storage_ref`, `artifact_type`, `content_hash`, and `hash_algorithm`.
  * `backend/bucket_client.py` exists (`POST /bucket/artifact`), wired only to `/api/nagarpranali/bucket/seal` (`unified_auth_runtime.py:327`), not to Field Observation photo uploads.

---

## 3. Verified End-to-End API Integration Flow

| Step | Stage | Actual Source File & Function / Endpoint | Current Status |
|---|---|---|---|
| 1 | **Field Officer** | `frontend/.../login.html`, `admin-auth.js:581` (`vanaAuth.login()`), `POST /proxy/auth/login` → `unified_auth_runtime.py:131` | **IMPLEMENTED** |
| 2 | **Environmental Observation Intake Form** | `index.html:2216-2393` (`#observationSubmitModal`), `app.js:5013` (`openObservationSubmitModal()`) | **IMPLEMENTED** |
| 3 | **Frontend Validation** | `app.js:5067-5103` (`submitObservationPayload()` — JSON syntax check only) | **PARTIALLY IMPLEMENTED** |
| 4 | **Canonical Observation Payload v2.2** | `app.js:4904-4985` (`syncFormToJson()`) / `#obsPayloadTextarea` | **PARTIALLY IMPLEMENTED** (Invalid `station_id`, unregistered default `device_id`) |
| 5 | **Backend API Gateway** | `config.js:53` (`/proxy/g1/observations`) → `server.py:88-185` (`_handle_proxy`) → `nginx.conf.template:106` → `api/main.py:460` (`POST /observations`) | **IMPLEMENTED** |
| 6 | **Authentication & Authorization** | `api/main.py:54-135, 471` (`verify_write_auth`) reading `user_sessions` | **PARTIALLY IMPLEMENTED** (Dev bypass + split DB) |
| 7 | **Schema & Semantic Validation** | `api/validation.py:189` (`validate_observation`) + `validate_semantic_v22.py:82` (`semantic_errors`) | **IMPLEMENTED** |
| 8 | **Idempotency Validation** | `api/persistence.py:236-285` (`request_fingerprint` + `idempotency_record` + `observation` check) | **IMPLEMENTED** |
| 9 | **Calibration & Governance Checks** | `unified_auth_runtime.py:736-937` (`POST /vana/execute` → checks `quality_status`, `field_observation_meta`, `sensor_calibration_registry`, forces `ABSTAIN`/`noop` on `NOT_VERIFIED`) | **IMPLEMENTED** |
| 10 | **Authoritative MasterDB** | `api/db.py:7-164` (`get_connection()`, `initialize_database()`) | **PARTIALLY IMPLEMENTED** (`vana.db` 0 bytes in local `start_local.py`) |
| 11 | **Database Persistence** | `api/persistence.py:287-599` (writes 10 relational tables atomically) | **IMPLEMENTED** (Blocked locally by uninitialized `vana.db`) |
| 12 | **Persistence Confirmation** | `api/main.py:501-548` (`ACCEPTED` 201 / `IDEMPOTENT_REPLAY` 200 / `IDEMPOTENCY_CONFLICT` 409) + `GET /observations/{id}` (`main.py:561-587`) | **IMPLEMENTED** |
| 13 | **Frontend Success / Failure Status** | `app.js:5150-5236` (`#obsIngestionResult` + `fetchLive(body.observation_id)`) | **PARTIALLY IMPLEMENTED** (Broken on local empty DB; offline queue status gaps) |

---

## 4. MasterDB Frontend ↔ Backend Field Mapping

*(All backend schema properties verified from `backend/group1-masterdb/observation.schema.json`, `validate_semantic_v22.py`, and `api/persistence.py`.)*

| Frontend Field (`index.html` / `app.js`) | Backend Schema Field (`observation.schema.json`) | Required | Backend Validation (`validation.py` / `validate_semantic_v22.py`) | MasterDB Persistence (`persistence.py` / `0001_init_sqlite.sql`) |
|---|---|---|---|---|
| **Surveillance Zone** (`#formObsZone`, e.g. `TC-Z03`) | `survey_id`, `zone_id` (and encoded in `observation_id`, `mission_id`) | **Yes** (`survey_id`, `zone_id`, `mission_id`, `observation_id`) | `zone_id` pattern `^Z[0-9]{1,2}$`; `survey_id` non-empty; must match `observation_id` segments | `dataset.dataset_id` (`DS-<source>-<mission_id>`), `field_observation_meta.mission_id`, `observation.observation_id` |
| **Observation Parameter** (`#formObsParam`) | `observation_type` (alias `parameter` normalized in `validation.py:48`) | **Yes** | Non-empty string (`minLength: 1`) | `observation.observation_type`, `measurement.metric_name`, `measurement.method` |
| **Measured Value** (`#formObsValue`) | `measurement` (number, string, or `{artifact, value, parameter}`) | **Yes** | JSON type `object \| number \| string`; string non-whitespace | `measurement.value` (`REAL` if numeric) or `measurement.value_text` (`TEXT`) |
| **Measurement Unit** (`#formObsUnit`) | `unit` | **Conditional** (Required if `measurement` is numeric) | Non-whitespace string `^\S(.*\S)?$` when `measurement` is numeric (`schema:616-638`) | `measurement.unit` |
| **Latitude** (`#formObsLat`) | `location.latitude` (nested `location` object) | **Yes** (`number` or `null`) | `-90 <= latitude <= 90`; if `null`, `quality_state` must be `"UNCERTAIN"` | `geo_location.lat` (SQLite) / `geo_location.geom` `ST_MakePoint(lon, lat)` (PostGIS) |
| **Longitude** (`#formObsLng`) | `location.longitude` (nested `location` object) | **Yes** (`number` or `null`) | `-180 <= longitude <= 180`; if `null`, `quality_state` must be `"UNCERTAIN"` | `geo_location.lon` (SQLite) / `geo_location.geom` (PostGIS) |
| **Timestamp UTC** (`#formObsTimestamp`) | `observation_timestamp` (and `source_timestamp`, `provenance.captured_at`) | **Yes** (`observation_timestamp`, `provenance.captured_at`) | ISO-8601 UTC `Z` or `+00:00`, valid Gregorian date, `source_timestamp <= observation_timestamp`, matches `provenance.captured_at` | `observation.observed_at`, `observation.source_timestamp`, `processing_run.started_at` |
| **Sensor Device ID** (`#formObsDeviceId`) | `device_id` (and `provenance.device_id`) | **Yes** | Non-empty, must exist in `KNOWN_DEVICES` or match `G3-EXT-*` (`validate_semantic_v22.py:97`), must equal `provenance.device_id` | `field_observation_meta.device_id` |
| **Evidence Photo / URI** (`#formObsPhotoFile`, `#formObsPhotoUrl`) | `raw_artifact` + `raw_artifact_integrity` + `provenance.raw_artifact` | **Yes** (`raw_artifact`, `raw_artifact_integrity.artifact_type`, `provenance.raw_artifact`) | Non-empty `raw_artifact`; `artifact_type` enum (`image`, `video`, `point_cloud`, `sensor_reading`, `flight_log`, `document`, `other`); `checksum_sha256` 64-hex or `null`; equals `provenance.raw_artifact` | `raw_artifact.storage_ref`, `artifact_type`, `content_hash`, `hash_algorithm`, `captured_at` + `provenance.raw_artifact_id` |
| **Idempotency-Key** (`#obsIdempotencyKey`) | HTTP Header `Idempotency-Key` & optional body `idempotency_key` | **Optional** in schema; **Convention** `IK-<observation_id>` | If in body, `observation_id in idempotency_key` (`validate_semantic_v22.py:225-228`); SHA-256 payload fingerprint check in DB | `idempotency_record` (`idempotency_key`, `observation_id`, `canonical_record_id`, `request_fingerprint`, `first_response_status`) |

**Additional Mandatory V2.2 Metadata Fields in Schema:** `contract_version` (`"2.2"`), `source_identity`, `flight_id` (`F###` or `EXT`), `sensor_id`, `observation_seq` (`OBS###`), `data_state` (`RAW|CAPTURED|INGESTED`), `synthetic_state` (`PHYSICAL|CONTROLLED|SYNTHETIC|SIMULATED|UNKNOWN`), `quality_state`, `calibration_state` (`CALIBRATED|UNCALIBRATED|NOT_VERIFIED`), `accuracy` (number or `"NOT_VERIFIED"`), `processing_status`, `provenance_reference`, `provenance` (`device_id`, `mission_id`, `captured_at`, `raw_artifact`; optional `operator`, `qa_record`).

---

## 5. MasterDB Architecture & Integration Plans

### 5.1 MasterDB Architecture
```
[Unified Auth :8000] ──┐
                       ├──► Single Authoritative VANA_DATABASE_URL
[Group 1 MasterDB :8013]┘     (VM: PostgreSQL 16 + PostGIS 3.4 | Local: initialized SQLite DB)
                                ├── Auth/Gov: users, user_sessions, governance_execution_audit
                                ├── MasterDB Core: source, dataset, geo_location, observation,
                                │                  field_observation_meta, measurement, raw_artifact,
                                │                  processing_run, idempotency_record, provenance
                                └── Statutory/Hardening: official_forest_cover_record,
                                                         sensor_calibration_registry,
                                                         statutory_dispatch_ledger
```

### 5.2 Offline Synchronization Design Plan
1. Keep `localStorage` key `vana_offline_queue` (preserving existing queue data) and never claim persistence while queued.
2. Preserve exact user-validated `observation_id`, `payload`, and `idempotency_key` when saving to queue (no re-randomization on retry).
3. Track explicit per-item states: `PENDING_SYNC`, `SYNCHRONIZED` (with `canonical_record_id` & `synced_at`), and `FAILED` (with `http_status`, `last_error`, `retries`), distinguishing retryable network/`5xx` errors from permanent `400`/`403`/`409` rejections.
4. Auto-trigger `syncOfflineQueue()` safely on `window.addEventListener("online")` (debounced, only when authenticated) plus retain manual sync buttons and add a compact queue status list inside the modal/Field Ops panel.

### 5.3 Regional Data Integration Plan
1. Establish one authoritative regional zone catalog across frontend and backend covering Maharashtra surveillance zones (`TC-Z03`, `SGNP-Z01`, `TAD-Z04`, `NAV-Z02`, `CHAN-Z05`, `KOY-Z06`, `MV-Z01`, `SMR-Z01`) mapped to `survey_id` + `zone_id` (`Z##`), keeping `observation.schema.json` composite IDs valid.
2. Keep client-submitted/regional observations distinguishable via `source_identity`, `synthetic_state` (`CONTROLLED` / `SYNTHETIC` vs `PHYSICAL`), and `capture_method` (`sensor` vs `external_api`).
3. Keep statutory FSI ISFR 2023 baselines in `official_forest_cover_record` (`POST /official/forest-cover`, `GET /datasets/{id}/forest-cover`).
4. Update `/api/v1/dashboard/summary` and frontend `renderMonitoring()` / `Field Equipment Calibration` so regional counts and calibration statuses reflect live MasterDB + `/api/sensors/calibration` queries rather than hardcoded placeholders (`1 Available / 5 Pending`, `100% Valid`).

### 5.4 Photo Evidence Integration Plan
1. Preserve the existing `#formObsPhotoFile` + `#formObsPhotoUrl` UX and the V2.2 contract rule that `raw_artifact` stores the artifact URI/reference (not raw binary inside JSON).
2. Validate file constraints client-side (allowed image MIME/extensions, max size e.g. 10 MB) and compute the real **SHA-256 digest** of the selected file in-browser using `crypto.subtle.digest("SHA-256", buffer)` instead of hardcoding `e3b0c442...`, setting `artifact_type: "image"` when an image is selected and `checksum_sha256: null` when only a URI/no file is provided.
3. Document external BIQOS Bucket binary upload (`POST /bucket/artifact` in `bucket_client.py`) as an explicit external-service boundary unless a local upload endpoint is configured.

---

## 6. Prioritized Implementation Roadmap & Dependencies

| Priority | Task | Depends On | Target Files |
|---|---|---|---|
| **P1 – Critical** | **1. MasterDB Initialization & Shared DB Config:** Unify `VANA_DATABASE_URL` across `start_local.py`, `api/db.py`, `auth_service.py`; run `initialize_database()` + idempotent seeds (`seed.py`, `seed_official_forest_cover.py`) on local startup. | None (Root blocker) | `start_local.py`, `backend/group1-masterdb/init_db.py`, `backend/group1-masterdb/api/db.py`, `backend/auth_service.py` |
| **P1 – Critical** | **2. Frontend ↔ Backend V2.2 Schema Alignment:** Remove `provenance.station_id`, populate `provenance.captured_at` & `provenance.raw_artifact`, fix `0` numeric coercion, stabilize `observation_id` per form session, align registered `device_id`s (`G3-SENSOR-999` / registered IDs / `G3-EXT-*`). | Task 1 (to verify live `POST /observations`) | `frontend/.../app.js`, `frontend/.../index.html`, `backend/group1-masterdb/validate_semantic_v22.py` |
| **P2 – High** | **3. Frontend Validation:** Validate required fields, finite numeric values, `lat ∈ [-90,90]`, `lon ∈ [-180,180]`, ISO-8601 UTC + Gregorian date, numeric→unit requirement, supported parameters/zones, file constraints, and `Idempotency-Key` preservation. | Task 2 | `frontend/.../app.js`, `frontend/.../index.html` |
| **P2 – High** | **4. Auth & RBAC Hardening:** Fix `api/auth.py` tuple bug, fail closed on invalid/corrupt sessions in `verify_write_auth`, require Bearer auth properly (with clean test fixture support), and align UI intake visibility/errors with `FIELD_AGENT` / `ADMIN` vs `FOREST_OFFICER` / `FOREST_DWELLER`. | Task 1 (shared `user_sessions` table) | `backend/group1-masterdb/api/main.py`, `backend/group1-masterdb/api/auth.py`, `frontend/.../app.js` |
| **P2 – High** | **5. Idempotency & Duplicate Prevention:** Preserve user-supplied `Idempotency-Key` (or auto-prefix `IK-<obs_id>` cleanly without overwriting custom keys inconsistently), prevent form re-randomization during retry, verify `201` / `200` / `409` UI states + `GET /observations/{id}` verification link. | Tasks 1, 2, 3 | `frontend/.../app.js`, `backend/group1-masterdb/api/persistence.py` |
| **P3 – Medium** | **6. Offline Queue State Machine:** Track `PENDING_SYNC` / `SYNCHRONIZED` / `FAILED`, record error details, auto-sync on `online` when authenticated, avoid infinite retry of `400`/`409`. | Tasks 2, 3, 5 | `frontend/.../app.js`, `frontend/.../index.html` |
| **P3 – Medium** | **7. Photo Evidence Checksum & Constraints:** Real browser SHA-256 via WebCrypto, image `artifact_type: "image"`, null checksum when no file bytes hashed, file size/type validation. | Tasks 2, 3 | `frontend/.../app.js` |
| **P3 – Medium** | **8. Regional Data & Live Calibration Integration:** Unify regional zone metadata, query MasterDB observation counts in `/api/v1/dashboard/summary` & `renderMonitoring()`, wire Field Ops calibration panel to `/api/sensors/calibration` (default `NOT_VERIFIED` when empty). | Tasks 1, 2 | `backend/group1-masterdb/api/main.py`, `frontend/.../app.js`, `frontend/.../geospatial.js`, `frontend/.../index.html` |

---

## 7. Test & Acceptance Criteria (For Phase 5 Verification)

Phase 3–5 implementation will be accepted only when all 14 E2E cases pass with real MasterDB persistence evidence:
1. Valid field observation returns `201 ACCEPTED`, `canonical_record_id` (`CR-*`), and is retrievable via `GET /observations/{observation_id}`.
2. Missing required fields are blocked pre-submit on frontend and return `400 REJECTED` on backend.
3. Invalid `latitude`/`longitude` (`|lat| > 90`, `|lon| > 180`, or `NaN`) are rejected cleanly.
4. Invalid/non-UTC timestamps (e.g., `2026-02-30T10:00:00Z`, `+05:30`) are rejected cleanly.
5. Unsupported/missing units or invalid parameters are rejected cleanly.
6. Identical replay with same `Idempotency-Key` returns `200 IDEMPOTENT_REPLAY` (zero duplicate rows); mutated payload with same key returns `409 IDEMPOTENCY_CONFLICT`.
7. Observation with photo evidence computes real SHA-256 (when file provided) and persists `raw_artifact` + `raw_artifact_integrity`.
8. Observation with `calibration_state: "NOT_VERIFIED"` persists as `NOT_VERIFIED` and `/vana/execute` enforces `ABSTAIN` (`noop`).
9. Unauthorized roles (`FOREST_OFFICER`, `FOREST_DWELLER`, missing/invalid token) are rejected with `401`/`403` on protected write routes.
10. MasterDB unreachable returns honest error / offline queue state with zero false success messages.
11. Offline queue stores payload + `Idempotency-Key`, syncs on reconnect, marks `SYNCHRONIZED` / `FAILED`, and prevents duplicate rows.
12. Direct SQLite/PostgreSQL inspection confirms persisted rows across `observation`, `geo_location`, `measurement`, `field_observation_meta`, `raw_artifact`, `provenance`, `idempotency_record`.
13. Regional observations (`SGNP-Z01`, `TAD-Z04`, `MV-Z01`, etc.) ingest and display accurately under the canonical V2.2 contract without fabricated telemetry.
14. Existing `backend/group1-masterdb/tests/` (`43/43`) and `tests/` regression suites continue to pass.

---

## 8. Remaining Blockers & External Dependencies

1. **Local MasterDB Empty DB (`GAP-01`):** Currently blocking all live `:8013` observation reads/writes; resolved in Priority 1 via local DB unification & initialization.
2. **External BIQOS Bucket Binary Upload (`GAP-07`):** External `BIQOS_BUCKET_URL` service is not configured in local `.env`; photo evidence persists canonical URI + SHA-256 metadata in MasterDB, while external Bucket binary storage remains `BLOCKED` until external Bucket endpoint/credentials are supplied.
3. **Production VM PostgreSQL + PostGIS:** Not running on this local Windows workstation (`docker` unavailable); PostgreSQL SQL migrations (`0001_init.sql`–`0010_phase1_3_hardening.sql`) remain verified by inspection/DDL parity while local runtime verification executes against unified SQLite.
4. **Physical Field Sensor Hardware:** Per `observation.schema.json:190, 966`, zero physical sensors hold live calibration certificates (`NOT_VERIFIED` / `CONTROLLED` states must remain enforced).
