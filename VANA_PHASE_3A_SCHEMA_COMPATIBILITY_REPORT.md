# VANA PHASE 3A – CANONICAL SCHEMA COMPATIBILITY REPORT (GAP-02)

**Owner:** Kaushlendra Yadav  
**Phase:** Phase 3A – Task 2 & Task 3 (Frontend ↔ Backend Canonical Observation Schema v2.2 Alignment)  
**Repository:** `c:\Users\Lenovo\Documents\BHIV\Vana\finalvana`

---

## 1. Files Inspected
- `frontend/group5-lineage-dashboard/vana-control-center/app.js`
- `frontend/group5-lineage-dashboard/vana-control-center/index.html`
- `frontend/group5-lineage-dashboard/vana-control-center/SOURCE_EVIDENCE_PACK_EMITTED_TC-Z03-EXT-OPENMETEO-OBS001.json`
- `backend/group1-masterdb/observation.schema.json`
- `backend/group1-masterdb/api/validation.py`
- `backend/group1-masterdb/validate_semantic_v22.py`
- `backend/group1-masterdb/api/persistence.py`

---

## 2. Files Modified
1. `frontend/group5-lineage-dashboard/vana-control-center/index.html`
2. `frontend/group5-lineage-dashboard/vana-control-center/app.js`

*(Backend canonical schema `observation.schema.json` and `validate_semantic_v22.py` were preserved untouched as the authoritative source of truth.)*

---

## 3. Exact Schema Corrections Applied

| # | Requirement | Before (Broken) | After (Canonical v2.2 Compliant) | File & Location |
|---|---|---|---|---|
| 1 | Remove unsupported `provenance.station_id` | `provenance.station_id = "${zone}-STN"` caused `additionalProperties: false` rejection | Removed `station_id` from `provenance` | `app.js` (`syncFormToJson`) |
| 2 | Supply required `provenance.captured_at` | Omitted from `syncFormToJson()` | `provenance.captured_at: ts` matching `observation_timestamp` | `app.js` (`syncFormToJson`) |
| 3 | Supply required `provenance.raw_artifact` | Omitted from `syncFormToJson()` | `provenance.raw_artifact: photo` matching top-level `raw_artifact` (plus `qa_record`) | `app.js` (`syncFormToJson`) |
| 4 | Valid registered default `device_id` | `FIELD-G3-DEV-001` rejected by `KNOWN_DEVICES` in `validate_semantic_v22.py:97` | Changed HTML default & JS fallback to `"G3-SENSOR-999"` (registered in `KNOWN_DEVICES`) | `index.html:2318`, `app.js` |
| 5 | Valid `SAMPLE_WEATHER_PAYLOAD` `device_id` | `EXT-OPENMETEO-API` rejected by `KNOWN_DEVICES` | Updated to `"G3-EXT-OPENMETEO-01"` (matches `G3-EXT-*` rule and source evidence pack) | `app.js` (`SAMPLE_WEATHER_PAYLOAD`) |
| 6 | Preserve numeric zero (`0`) values | `parseFloat(valEl.value) \|\| 8.4` and truthy `syncJsonToForm` overwrote `0` | Finite number parsing (`Number.isFinite`) + `!== undefined && !== null` checks in `syncJsonToForm` | `app.js` (`syncFormToJson`, `syncJsonToForm`) |
| 7 | Stop regenerating `observation_id` on sync | `Math.floor(100 + Math.random() * 900)` ran on every `syncFormToJson()` | Introduced `activeFormObsSeq` & `buildFormObservationIdentity()`; sequence is stable across tab switches & retries | `app.js` |
| 8 | Preserve `observation_id` & deterministic artifact across retries | `raw_artifact` used `log_${Date.now()}.txt` and `observation_id` changed on retry | `observation_id` preserved; default `raw_artifact` uses `${zone}/sensor/log_${obsSeq}.txt`; checksum set to honest `null` instead of placeholder hash | `app.js` |
| 9 | Preserve user-entered `Idempotency-Key` | `submitObservationPayload()` overwrote custom keys lacking `observation_id` | Preserves user-entered key in `#obsIdempotencyKey` and HTTP `Idempotency-Key` header; omits conflicting body key if custom header key used | `app.js` (`submitObservationPayload`, `generateNewIdempotencyKey`) |
| 10 | Preserve HTML form defaults on modal open | `openObservationSubmitModal('form')` loaded `SAMPLE_CANOPY_PAYLOAD` (`7.8`) into empty textarea then synced over `#formObsValue` (`8.4`) | Pre-fills `SAMPLE_CANOPY_PAYLOAD` only when opening `'json'` mode with empty textarea; resets accepted session cleanly on reopen | `app.js` (`openObservationSubmitModal`) |

---

## 4. Schema Mapping Verification (Frontend Form → Backend v2.2)

| Frontend Form Control | Emitted JSON Path | Validation (`observation.schema.json` + `validate_semantic_v22.py`) | MasterDB Table & Column |
|---|---|---|---|
| `#formObsZone` (`TC-Z03`) | `survey_id`, `zone_id`, `mission_id`, `observation_id` | `^Z[0-9]{1,2}$` & composite ID match | `observation.observation_id`, `dataset.dataset_id`, `field_observation_meta.mission_id` |
| `#formObsParam` | `observation_type` | Non-empty string | `observation.observation_type`, `measurement.metric_name` |
| `#formObsValue` | `measurement` | Finite number (including `0`) | `measurement.value` (`REAL`) |
| `#formObsUnit` | `unit` | Non-whitespace string when numeric | `measurement.unit` |
| `#formObsLat`, `#formObsLng` | `location.latitude`, `location.longitude` | `[-90, 90]`, `[-180, 180]` (including `0`) | `geo_location.lat`, `geo_location.lon` |
| `#formObsTimestamp` | `observation_timestamp`, `source_timestamp`, `provenance.captured_at` | ISO-8601 UTC + Gregorian date | `observation.observed_at`, `observation.source_timestamp` |
| `#formObsDeviceId` | `device_id`, `provenance.device_id` | `KNOWN_DEVICES` (`G3-SENSOR-999`) | `field_observation_meta.device_id` |
| `#formObsPhotoUrl` | `raw_artifact`, `provenance.raw_artifact`, `raw_artifact_integrity` | Non-empty string + `artifact_type` enum | `raw_artifact.storage_ref`, `raw_artifact.artifact_type` |
| `#obsIdempotencyKey` | Header `Idempotency-Key` (+ body `idempotency_key` when derived) | SHA-256 request fingerprint check | `idempotency_record.idempotency_key`, `request_fingerprint` |

---

## 5. Database Configuration & API Request/Response Verification
- **Database Configuration:** Unified local SQLite `sqlite:///c:/Users/Lenovo/Documents/BHIV/Vana/finalvana/vana_api.db`.
- **Live `POST http://localhost:8080/proxy/g1/observations` (Field Agent Bearer token + `Idempotency-Key: IK-TC-Z03-F02-SENSOR-OBS999`):**
  - **First Submit (`201`):** `{"trace_id": "VANA-a75b9cee59d2", "observation_id": "TC-Z03-F02-SENSOR-OBS999", "canonical_record_id": "CR-a17efe45-dcdd-46b2-80ad-543018da0abb", "status": "ACCEPTED", "message": "Observation persisted through canonical VANA persistence."}`
  - **Identical Retry (`200`):** `{"trace_id": "VANA-5080d8ceda9d", "observation_id": "TC-Z03-F02-SENSOR-OBS999", "canonical_record_id": "CR-a17efe45-dcdd-46b2-80ad-543018da0abb", "status": "IDEMPOTENT_REPLAY", "message": "Request already processed; returning the canonical result."}`
  - **Mutated Payload Same Key (`409`):** `{"trace_id": "VANA-7b59a07f09e5", "observation_id": "TC-Z03-F02-SENSOR-OBS999", "canonical_record_id": null, "status": "IDEMPOTENCY_CONFLICT", "message": "Idempotency-Key was already used with a different request payload.", "errors": []}`
  - **Read-Back (`GET http://localhost:8080/proxy/g1/observations/TC-Z03-F02-SENSOR-OBS999`):** **`200 RETRIEVED`**, `canonical_record_id: "CR-a17efe45-dcdd-46b2-80ad-543018da0abb"`, `device_id: "G3-SENSOR-999"`, `calibration_state: "NOT_VERIFIED"`.

---

## 6. Test Results & Persistence Evidence
- Node.js VM harness executing real `app.js` functions against `api.validation.validate_observation()` and `POST/GET /observations`: **7/7 passed** (`tests/test_phase3a_masterdb_schema.py`), including explicit numeric `0` preservation (`measurement=0`, `lat=0`, `lon=0`) and custom `Idempotency-Key` preservation (`CUSTOM-USER-KEY-2026-001`).
- Existing Group 1 MasterDB test suite: **43/43 passed**.
- Existing Phase 1 Product Workflows suite: **11/11 passed**.

---

## 7. Remaining Issues (Outside Phase 3A Scope)
- Missing client-side UI validation messages prior to HTTP POST (`GAP-03`).
- Real browser-side SHA-256 calculation for uploaded image bytes (`GAP-07`).
- Offline queue status lifecycle (`GAP-05`) and regional zone list harmonization (`GAP-06`).
- Auth dev-mode hardening (`GAP-04`).
