# VANA Gujarat Live Activation — Phase 6 (`H5–H6 DOCUMENT & HANDOVER`) Final Handover Packet

**Sprint:** VANA Gujarat Live Activation (6-Hour Execution Sprint, 14 December 2026)  
**Target Repository:** `BHIV-finalvana` (`branch: main`)  
**Base Commit Identifier:** `8ae61f3` (*"Fix account status schema across authentication flow"* + uncommitted Gujarat Pilot Phases 1–6 working tree listed in Section 1)  
**Packet Prepared By:** Kaushal Yadav (Product & Department Workflow Owner)  
**Date Completed:** 2026-12-19  
**Scope Notice:** This sprint authorizes a **pilot activation target only**; production readiness and statewide rollout require separate approval.

---

## 1. Environment, Release Identifier & Service Health Evidence

- **Branch / HEAD:** `main` @ `8ae61f3` (changes retained locally, not committed/pushed pending team approval).
- **Runtime Tested:** Local multi-process stack via [start_local.py](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/start_local.py) and isolated live HTTP E2E harness [test_gujarat_phase5_e2e_t01_t10.py](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/tests/test_gujarat_phase5_e2e_t01_t10.py):
  - Group 1 MasterDB API (`:8013` default) — `GET /health` → **`200`**
  - Unified Auth & SANSKAR Runtime (`:8000` default) — `GET /health`, `GET /api/ecosystem/health`, `GET /api/voice/health` → **`200`**
  - Control Center Reverse Proxy (`:8080` default, [server.py](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/frontend/group5-lineage-dashboard/vana-control-center/server.py)) — `/login.html`, `/proxy/auth/*`, `/proxy/g1/*`, `/proxy/g4/*` → **`200`**
  - Vanni-TTS Sentinel (`:8016` default, `backend/vanni_tts/sentinel/main.py`) — TTS verified for `en`/`hi`/`mr`; STT `/v1/stt/transcribe` returns **`501`**
- **Deployed Public VM URL:** **BLOCKED / PENDING (`GJ-BLK-08`)** — public VM URL verification, TLS/Nginx cutover, and live PostgreSQL confirmation remain with `Pritesh Patra` and `Pratik`.

### Working Tree Summary (Local Gujarat Pilot Changes)
- **Modified:** `backend/db_migration_tool.py`, `backend/group1-masterdb/api/main.py`, `backend/group1-masterdb/seed_official_forest_cover.py`, `backend/unified_auth_runtime.py`, `frontend/.../app.js`, `frontend/.../config.js`, `frontend/.../geospatial.js`, `frontend/.../index.html`, `tests/test_api_and_frontend_masterdb_fixes.py`, `tests/test_phase4_cloud_db_hardening.py`, `tests/test_phase4_regional_calibration_evidence_batch.py`
- **Added:** `backend/group1-masterdb/data/fsi/isfr_2023_gujarat.json`, `backend/group1-masterdb/data/fsi/isfr_gujarat_mangrove_series.json`, `backend/group1-masterdb/data/gujarat_pilot_manifest.json`, `backend/intelligence_contracts.py`, `backend/intelligence_services.py`, `tests/test_gujarat_phase1_scope_and_baseline.py` through `tests/test_gujarat_phase5_e2e_t01_t10.py`, and Phase 1–6 docs under `docs/product/`

---

## 2. Final Module Status Matrix

| Module / Capability | Final Status | Evidence / Rationale |
| :--- | :---: | :--- |
| **Auth & 4-Role RBAC (`ADMIN`, `FIELD_AGENT`, `FOREST_OFFICER`, `FOREST_DWELLER`)** | **VERIFIED** | Closed `/auth/register` (`403`), `/auth/me` fail-closed (`401`), `account_status: "ACTIVE"`, strict RBAC on observations, predictions, TTG, and `/vana/execute`. |
| **Group 1 MasterDB Ingestion, Idempotency & Multi-Region Persistence** | **VERIFIED** | `POST/GET /observations` (`201`/`200` replay/`409` conflict), 4 Gujarat pilot prefixes (`GIR`, `PBR`, `KUT`, `VAD`) + 6 Maharashtra regions, survives full server restart. |
| **Group 4 SANSKAR Fail-Closed Governance Gate** | **VERIFIED** | Uncalibrated observations (`NOT_VERIFIED`) strictly enforce `ruling: "ABSTAIN"`, `status: "governed_abstention"`, `evidence.decision_action: "noop"`. |
| **Official FSI ISFR 2023 State Datasets (Maharashtra & Gujarat)** | **VERIFIED** | Seeded idempotently into `DS-FSI-ISFR-2023-FOREST-COVER` (Gujarat: `15,016.64 km²` forest, `1,164.06 km²` mangrove, `quality_status: "EXTRACTED"`). |
| **Predictive Intelligence (`GJ-MANGROVE-TREND-LINEAR-V1`, `T04`)** | **VERIFIED (State-Level)** | `POST /api/intelligence/predict` returns `PREDICTED` (`1127.67 km²` for `2025`), full model manifest, interval & limitations. Study-area prediction inputs remain `UNAVAILABLE`. |
| **TTG Scenario Simulation (`GJ-TTG-MANGROVE-RESTORE-ARITHMETIC-V1`, `T06`)** | **VERIFIED (State-Level)** | `POST /api/intelligence/ttg/simulate` anchored to MasterDB baseline (`1164.06 km²`), returns `SIMULATED` delta & assumptions. |
| **Ask VANA Authenticated Conversation (`POST /api/ask-vana`)** | **VERIFIED** | Role-filtered MasterDB snapshots, deterministic routing to predict/TTG/readiness/GIS/voice/TTV, `GJ-P4-ASK-...` trace IDs & `service_executions`. |
| **Gujarat GIS Layers (`T02`)** | **PARTIALLY VERIFIED** | Reference centroids + live MasterDB counts active; authoritative boundary polygons & Bhuvan/IMD/India-WRIS feeds remain `UNAVAILABLE` (`GJ-BLK-01`, `GJ-BLK-02`). |
| **Carbon / Mangrove Readiness (`T08`)** | **PARTIALLY VERIFIED** | Official state cover separated from `UNAVAILABLE` study-area biomass/MRV stages; `mangrove_assumed_present: false`, `carbon_stock_ne_sequestration: true`. |
| **Text-to-Speech (`Vanni-TTS Sentinel`)** | **PARTIALLY VERIFIED** | `en`, `hi`, `mr` verified; Gujarati (`gu-IN`) explicitly returns `NOT IMPLEMENTED` (`GJ-BLK-04`). |
| **Gujarati UI Localization (`i18n`)** | **NOT IMPLEMENTED** | `en`, `hi`, `mr` only (`GJ-BLK-03`); `gu` option disabled in UI. |
| **Speech-to-Text (`POST /v1/stt/transcribe`)** | **NOT IMPLEMENTED** | Explicitly returns `HTTP 501` (`GJ-BLK-04`); STT button disabled in UI. |
| **TTV Visual / Video Generation (`T07`)** | **BLOCKED** | `GET /api/intelligence/ttv/status` returns `BLOCKED` (`GJ-BLK-07`), `is_field_evidence: false`; zero TTV modules in `backend/`. |
| **Group 2 Pravah External Live Service & Deployed VM URL (`T10`)** | **PARTIALLY VERIFIED** | Local runtime health checks verified; standalone port `:8012` and public VM deployment pending (`GJ-BLK-08`). |

---

## 3. Gujarat Dataset Manifest & Sample Source Evidence

- **Machine-Readable Manifest:** [gujarat_pilot_manifest.json](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/backend/group1-masterdb/data/gujarat_pilot_manifest.json) (live counts served by `GET /api/gujarat/manifest`).
- **Seeded Authoritative Sources (`REAL`):**
  1. [isfr_2023_maharashtra.json](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/backend/group1-masterdb/data/fsi/isfr_2023_maharashtra.json) — `50,858.53 km²` forest cover (`16.53%`), `315.09 km²` mangrove cover.
  2. [isfr_2023_gujarat.json](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/backend/group1-masterdb/data/fsi/isfr_2023_gujarat.json) — `15,016.64 km²` forest cover (`7.65%`), VDF `419.71 km²`, MDF `4,902.20 km²`, OF `9,694.73 km²`, mangrove `1,164.06 km²`.
  3. [isfr_gujarat_mangrove_series.json](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/backend/group1-masterdb/data/fsi/isfr_gujarat_mangrove_series.json) — ISFR 2023 Table 3.3 comparative series (`2021 revised: 1200.45 km²`, `2023: 1164.06 km²`).
- **Pending / Unavailable (`UNAVAILABLE`):**
  - `GJ-GFD-FSI-STUDY-AREA-BOUNDARIES` (`GJ-BLK-01`): Shapefiles/GeoJSON boundaries and study-area records for `Gir–Junagadh`, `Porbandar–coastal belt`, `Kutch`, `Vadodara / central Gujarat`.
  - `GJ-ISRO-BHUVAN-WRIS-IMD-LAYERS` (`GJ-BLK-02`): Live weather, hydrology, and LULC API feeds/credentials.

---

## 4. API Contracts & Model / Service Inventory

- **Contracts Catalog:** `GET /api/intelligence/contracts` ([intelligence_contracts.py](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/backend/intelligence_contracts.py))
- **Active Gujarat & Intelligence Endpoints (`unified_auth_runtime.py`):**
  - `GET /api/gujarat/manifest` — Live manifest + MasterDB study-area counts
  - `GET /api/gujarat/gis/layers` — Per-study-area GIS layer readiness catalog (`boundary_geometry_emitted: false`)
  - `GET /api/intelligence/carbon-mangrove/readiness` — State vs study-area readiness (`T08`)
  - `POST /api/intelligence/predict` — Linear-trend projection (`GJ-MANGROVE-TREND-LINEAR-V1`, `T04`)
  - `POST /api/intelligence/ttg/simulate` — Arithmetic mangrove restoration model (`GJ-TTG-MANGROVE-RESTORE-ARITHMETIC-V1`, `T06`)
  - `POST /api/ask-vana` — Authenticated role-filtered Q&A + trace (`T05`)
  - `GET /api/voice/language-status` — Honest TTS/STT/TTV capability disclosure
  - `GET /api/intelligence/ttv/status` — Explicit `BLOCKED` (`GJ-BLK-07`) status

### Model Methodology, Assumptions & Limitations
- **`GJ-MANGROVE-TREND-LINEAR-V1` (`PREDICTED`):** Linear extrapolation over the 2-point ISFR 2023 Table 3.3 state series (`1200.45 → 1164.06 km²`, `-18.195 km²/yr`); returns `1127.67 km²` for `2025`. *Limitations:* Two assessment points only; state aggregate only; advisory-only and requires officer approval.
- **`GJ-TTG-MANGROVE-RESTORE-ARITHMETIC-V1` (`SIMULATED`):** `simulated = baseline + restoration_area_km2 * (survival_rate ** assessment_cycles)`. *Limitations:* Arithmetic scenario only; assumes zero background change and no spatial/ecological feedback.

---

## 5. Verification Evidence & Phase-by-Phase Documentation Index

| Phase | Deliverable Report | Key Automated Test Evidence |
| :--- | :--- | :--- |
| **Phase 1 (`H0–H1 LEARN`)** | [GUJARAT_PHASE1_PILOT_SCOPE_AND_ACCEPTANCE.md](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/docs/product/GUJARAT_PHASE1_PILOT_SCOPE_AND_ACCEPTANCE.md) | `test_gujarat_phase1_scope_and_baseline.py` (4 passed) |
| **Phase 2 (`H1–H2 BUILD`)** | [GUJARAT_PHASE2_BUILD_AND_INTELLIGENCE_REPORT.md](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/docs/product/GUJARAT_PHASE2_BUILD_AND_INTELLIGENCE_REPORT.md) | `test_gujarat_phase2_build.py` (4 passed) |
| **Phase 3 (`H2–H3 BUILD`)** | Covered in Phase 4 Integration Report + `backend/intelligence_services.py` | `test_gujarat_phase3_build.py` (9 passed) |
| **Phase 4 (`H3–H4 INTEGRATE`)** | [GUJARAT_PHASE4_INTEGRATION_REPORT.md](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/docs/product/GUJARAT_PHASE4_INTEGRATION_REPORT.md) | `test_gujarat_phase4_integration.py` (12 passed) |
| **Phase 5 (`H4–H5 TEST`)** | [GUJARAT_PHASE5_E2E_TEST_REGISTER.md](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/docs/product/GUJARAT_PHASE5_E2E_TEST_REGISTER.md) | Full `tests/` (**150 passed, 0 failed**) + live multi-process `test_gujarat_phase5_e2e_t01_t10.py` (**1 passed, 0 failed**) |

---

## 6. Defect Register Summary

| Defect ID | Severity | Owner | Summary & Disposition | Retest Evidence |
| :--- | :---: | :--- | :--- | :---: |
| **`DEF-P5-01`** | Low | Kaushal / QA | Phase 5 E2E test payload used non-enum `artifact_type: "field_photo"` and `hash_algorithm: "sha256"`; updated to `"image"` and `"SHA-256"`. | **PASS** (`test_gujarat_phase5_e2e_t01_t10.py`) |
| **`DEF-P5-02`** | Low | Kaushal / QA | Phase 5 E2E assertions aligned with canonical keys (`layers[].status`, `ruling`, `evidence.decision_action`, `invariants`). | **PASS** (`test_gujarat_phase5_e2e_t01_t10.py`) |
| **`DEF-P5-03`** | Low | Kaushal / QA | Phase 5 predict call supplied required `indicator` and `geography` fields (`400` fail-closed confirmed working). | **PASS** (`test_gujarat_phase5_e2e_t01_t10.py`) |
| **`GJ-BLK-01..08`** | Open | Pritesh / Aman / Rhugved / External | External Gujarat boundaries, Bhuvan/WRIS/IMD feeds, Gujarati `i18n`/TTS, STT (`501`), TTV runtime, and live VM sign-off. | **OPEN (Disclosed)** |

---

## 7. Operational Runbook (Local Development & Restart Recovery)

1. **Start Complete Local Stack:**
   ```powershell
   cd c:\Users\Lenovo\Documents\BHIV\Vana\BHIV-finalvana
   python start_local.py
   ```
   - Bootstraps SQLite/PostgreSQL schema (`VANA_DATABASE_URL`), seeds predefined RBAC accounts and official FSI 2023 records idempotently, and launches MasterDB (`:8013`), Vanni-TTS (`:8016`), Unified Auth/SANSKAR (`:8000`), and Control Center Proxy (`:8080`).
2. **Health Probes:**
   - `GET http://localhost:8080/proxy/g1/health`
   - `GET http://localhost:8080/proxy/g4/health`
   - `GET http://localhost:8080/proxy/g4/api/ecosystem/health`
   - `GET http://localhost:8080/proxy/g4/api/voice/health`
3. **Restart & Persistence Recovery:**
   - Stop processes cleanly (`Ctrl+C`) and re-run `python start_local.py` with the same `VANA_DATABASE_URL`; all canonical observations, audit logs, and official benchmarks persist without duplication.
4. **Automated Verification:**
   ```powershell
   pytest tests/test_gujarat_phase1_scope_and_baseline.py tests/test_gujarat_phase2_build.py tests/test_gujarat_phase3_build.py tests/test_gujarat_phase4_integration.py tests/test_gujarat_phase5_e2e_t01_t10.py -v
   ```

---

## 8. Next Three Actions & Final Ownership Handover

### Next Three Priority Actions
1. **Ingest Authoritative Gujarat Study-Area Boundaries & Feeds (`GJ-BLK-01`, `GJ-BLK-02`):** Supply GFD/FSI/Bhuvan/India-WRIS/IMD datasets with CRS and licence metadata.
2. **Complete Deployed VM Verification (`GJ-BLK-08`):** `Pritesh Patra` and `Pratik` confirm deployed URL, PostgreSQL persistence, live Vanni-TTS reachability, and manual browser click-through across all 4 roles.
3. **Decide Voice & Media Scope (`GJ-BLK-03`, `GJ-BLK-04`, `GJ-BLK-07`):** Either provision Gujarati TTS, ASR/STT engine, and TTV API credentials, or formally carry them into the post-pilot backlog.

### Final Ownership Handover Table (PDF Section 10)

| Owner | Required Handover Acknowledgement | Status |
| :--- | :--- | :---: |
| **Aman Pal** | Intelligence workstream, service contracts, prediction/conversation/simulation integration status and handover. | **Ready for Sign-Off** |
| **Kaushal Yadav** | Product scope, roles, workflows, geography and acceptance criteria. | **Delivered (`Phases 1–6`)** |
| **Pritesh Patra** | Deployment, backend, data, persistence, GIS and operational runbook. | **Pending Deployed VM Confirmation** |
| **Rhugved Chavan** | Frontend, responsive UX, connected controls and intelligence workspace. | **Ready for Sign-Off** |
| **Pratik** | Independent test evidence, defect register and release verdict. | **Pending Independent VM Sign-Off** |
