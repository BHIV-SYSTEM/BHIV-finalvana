# VANA Gujarat Live Activation — Phase 5 (`H4–H5 TEST`) E2E Test Register & Evidence Report

**Owner:** Kaushal Yadav (Product & Department Workflow) — Prepared for Pratik (Independent Integration & Acceptance)  
**Target Repository:** `BHIV-finalvana`  
**Phase:** `H4–H5 TEST` (*End-to-End Verification: Real Data, GIS, Voice, Prediction, Simulation, Persistence, RBAC, Failures, Provenance & Restart Recovery*)  
**Date Executed:** 2026-12-19  

---

## 1. Test Execution Summary

| Suite | Scope | Execution Command | Result |
| :--- | :--- | :--- | :---: |
| **Root Regression Suite (`tests/`)** | Full 150-test automated suite (auth, RBAC, MasterDB schema, Phase 1–4 Gujarat, Phase 3A–5 ingestion/offline/regional/E2E, voice, multilingual, Nagarpranali, cloud DB hardening) | `pytest BHIV-finalvana/tests -q` | **150 passed, 0 failed** (1 warning, 9m31s) |
| **Live Multi-Process `T01`–`T10` E2E + Restart Recovery** | Real `uvicorn` MasterDB + Unified Auth/SANSKAR + `server.py` proxy gateway over an isolated SQLite DB, stopped and restarted cleanly | `pytest BHIV-finalvana/tests/test_gujarat_phase5_e2e_t01_t10.py -v` | **1 passed, 0 failed** (50.32s) |
| **MasterDB Backend Suite** | `backend/group1-masterdb/tests` (contract v2.2, idempotency, official forest cover) | `pytest BHIV-finalvana/backend/group1-masterdb/tests -v` | **43 passed, 0 failed** *(prior run before new Phase 5 test file)* |
| **Node.js Frontend Suites** | `test_auth_integration.js`, `test_i18n.js`, `test_voice_player.js` | `node ...` | **32/32, 6/6, 3/3 passed (0 failed)** *(prior run; no frontend edits since)* |

> **Honesty Note:** Manual interactive browser clicking against a public/deployed VM URL was **not** performed in this automated sandbox run. All `T01`–`T10` runtime claims below are backed by live local HTTP multi-process execution through `server.py` and automated `pytest` suites.

---

## 2. Mandatory Acceptance Register (`T01`–`T10`)

| ID | Demonstration | Live Endpoint(s) Exercised | Observed Result & Evidence | Automated Status | Remaining Dependency / Blocker |
| :---: | :--- | :--- | :--- | :---: | :--- |
| **`T01`** | **Login & RBAC** | `POST /proxy/auth/register`, `GET /proxy/auth/me`, `POST /proxy/auth/login` | Registration returns `403`. Unauthenticated `/me` returns `401`. All 4 roles (`ADMIN`, `FIELD_AGENT`, `FOREST_OFFICER`, `FOREST_DWELLER`) authenticate with `is_active: true`, `account_status: "ACTIVE"`. | **PASS** | None |
| **`T02`** | **Gujarat Data + GIS** | `GET /proxy/g1/datasets/DS-FSI-ISFR-2023-FOREST-COVER/forest-cover`, `GET /proxy/g4/api/gujarat/gis/layers` | Official Gujarat FSI ISFR 2023 state record returned (`15,016.64 km²` forest cover, `1,164.06 km²` mangrove). All 4 study areas (`GJ-GIR`, `GJ-PBR`, `GJ-KUT`, `GJ-VAD`) present; `boundary_geometry_emitted: false`; `study_area_boundary` marked `UNAVAILABLE` (`GJ-BLK-01`). | **PARTIALLY VERIFIED** | **`GJ-BLK-01` / `GJ-BLK-02`:** Authoritative study-area polygons & external weather/hydrology layers pending |
| **`T03`** | **Field Observation** | `POST /proxy/g1/observations`, `POST /proxy/g4/vana/execute` | `FOREST_OFFICER` and `FOREST_DWELLER` denied (`403`). `FIELD_AGENT` ingested observations across all 4 Gujarat study areas (`201 ACCEPTED`, `CR-...`); replay with same `Idempotency-Key` returned `200` with identical `CR-...`. Uncalibrated observation enforced SANSKAR `ruling: "ABSTAIN"`, `status: "governed_abstention"`, `evidence.decision_action: "noop"`. | **PASS** | Manual browser UI walkthrough recommended on target VM |
| **`T04`** | **Predictive Workflow** | `POST /proxy/g4/api/intelligence/predict` | With `indicator: "state_mangrove_cover"`, `geography: "GJ-STATE"`, `target_year: 2025`, returned `200`, `evidence_class: "PREDICTED"`, `value_km2: 1127.67`, `model_manifest.model_id: "GJ-MANGROVE-TREND-LINEAR-V1"`. Missing official data fails closed (`503 UNAVAILABLE`). | **PASS (State-Level)** | Study-area-level prediction inputs unavailable (`GJ-BLK-01`/`GJ-BLK-02`) |
| **`T05`** | **Conversational STT/TTS** | `POST /proxy/g4/api/ask-vana`, `GET /proxy/g4/api/voice/language-status`, `POST /v1/stt/transcribe` | Ask VANA returned `trace_id: "GJ-P4-ASK-..."`, `evidence_class: "OBSERVED"`. Requesting Gujarati (`lang: "gu"`, `speak: true`) returned `speak.status: "NOT IMPLEMENTED"` (`GJ-BLK-04`) without silent English fallback. STT sentinel returns `501`. | **PARTIALLY VERIFIED** | **`GJ-BLK-04`:** Gujarati TTS & STT engine not implemented |
| **`T06`** | **TTG Simulation** | `POST /proxy/g4/api/intelligence/ttg/simulate` | `mangrove_restoration_area_addition` (`10 km²`, `0.8` survival, `2` cycles) returned `200`, `evidence_class: "SIMULATED"`, `baseline_value: 1164.06`, `delta_value: 6.4`, `simulated_value: 1170.46`. | **PASS (State-Level)** | Ecological/spatial simulation models remain pending |
| **`T07`** | **TTV** | `GET /proxy/g4/api/intelligence/ttv/status` | Returned `200`, `status: "BLOCKED"`, `blocker: "GJ-BLK-07"`, `is_field_evidence: false`. No TTV modules exist in `backend/`. | **BLOCKED (Disclosed)** | **`GJ-BLK-07`:** No TTV generation runtime or API key |
| **`T08`** | **Carbon / Mangrove** | `GET /proxy/g4/api/intelligence/carbon-mangrove/readiness` | Returned `200`, `status: "PARTIALLY VERIFIED"`, state mangrove benchmark `1164.06 km²`, `mangrove_assumed_present: false`, `carbon_stock_ne_sequestration: true`. Study-area MRV/biomass stages remain `UNAVAILABLE`. | **PARTIALLY VERIFIED** | **`GJ-BLK-01` / `GJ-BLK-02`:** Biomass/MRV time-series pending |
| **`T09`** | **Persistence / Reporting** | `GET /proxy/g1/dashboard/summary`, `GET /proxy/g4/api/gujarat/manifest`, `GET /proxy/g1/observations/{id}` (post-restart) | After terminating all 3 server processes and spawning fresh processes on the same SQLite DB, all 4 Gujarat observations persisted (`sensor_events.count == 4`, `total_gujarat_field_observations == 4`, all 4 regions `CONFIRMED_LIVE`). | **PASS** | Live VM PostgreSQL restart verification belongs to deployment owner (`Pritesh`) |
| **`T10`** | **Health / Recovery** | `/proxy/g1/health`, `/proxy/g4/health`, `/proxy/g4/api/ecosystem/health`, `/proxy/g4/api/voice/health` | All 4 health endpoints returned `200`. Unseeded DB failure paths degrade to `503 UNAVAILABLE` without mock data (`test_gujarat_phase3_build.py`, `test_gujarat_phase4_integration.py`). | **PASS (Local Runtime)** | Deployed VM health & URL confirmation pending (`GJ-BLK-08`) |

---

## 3. Defects Discovered & Fixed During Phase 5 Verification

| ID | Issue Found | Fix Applied | Retest Status |
| :--- | :--- | :--- | :---: |
| **`DEF-P5-01`** | Initial `test_gujarat_phase5_e2e_t01_t10.py` sent `artifact_type: "field_photo"` and `hash_algorithm: "sha256"`, which strict Group 3 v2.2 validator rejected (`400`). | Updated test payload to contract-compliant `artifact_type: "image"` and `hash_algorithm: "SHA-256"`. | **PASS** |
| **`DEF-P5-02`** | Initial E2E assertion checked non-canonical keys (`boundary_layer_status`, `effective_ruling`, `action_taken`, `zero_fabrication_policy` on readiness). | Aligned assertions with exact live API schemas (`layers[].status`, `ruling` / `status` / `evidence.decision_action`, `invariants`). | **PASS** |
| **`DEF-P5-03`** | Initial E2E prediction call omitted required `indicator: "state_mangrove_cover"` and `geography: "GJ-STATE"`. | Added required contract fields; verified `400` fail-closed validation works as designed. | **PASS** |

---

## 4. Release Readiness Verdict Entering Phase 6 (`H5–H6 DOCUMENT & HANDOVER`)

- **Pilot Core (Auth/RBAC, MasterDB Ingestion/Idempotency, SANSKAR Fail-Closed, Multi-Region Gujarat FSI 2023, State-Level Predict/TTG, Ask VANA Q&A, Honest Disclaimers, Restart Persistence):** **VERIFIED (Local Runtime & Automated Suites)**
- **Pilot External Gaps (Disclosed, Not Mocked):**
  - `GJ-BLK-01` / `GJ-BLK-02`: Authoritative Gujarat study-area boundaries, district/sub-area datasets, Bhuvan/India-WRIS/IMD feeds.
  - `GJ-BLK-03` / `GJ-BLK-04`: Gujarati (`gu-IN`) i18n/TTS and Speech-to-Text (`501`).
  - `GJ-BLK-07`: TTV visual/video generation runtime.
  - `GJ-BLK-08`: Live deployed VM manual browser sign-off (`Pratik` / `Pritesh`).
