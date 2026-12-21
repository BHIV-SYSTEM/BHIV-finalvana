# VANA Gujarat Live Activation — Phase 1 (`H0–H1 LEARN`) Product & Workflow Baseline

**Owner:** Kaushal Yadav — Product & Department Workflow  
**Sprint Specification:** VANA Gujarat Live Activation (6-Hour Execution Sprint, 14 December 2026)  
**Target Repository:** `BHIV-finalvana`  
**Phase Status:** `H0–H1 LEARN` Baseline Frozen (Pending Phase 2–4 External Dataset & Intelligence Dependencies)  
**Date Locked:** 2026-12-17  

---

## 1. Executive Summary & Pilot Mode Decision

This document establishes Kaushal Yadav's five required `H0–H1 LEARN` deliverables using verified repository ground truth (`BHIV-finalvana`) rather than UI assumptions or mockups:

1. **Frozen Pilot Scope (`MULTI_REGION_PILOT` Mode):** Retains the existing verified **Maharashtra** operational baseline (`Thane Creek`, `Konkan`, `Western Ghats`, `Marathwada`, `Vidarbha`, `Desh`) while adding the **4 Gujarat pilot study areas** (`Gir–Junagadh`, `Porbandar–coastal belt`, `Kutch`, `Vadodara / central Gujarat`) in selectable multi-region mode once authoritative datasets are supplied.
2. **Role / Workflow Matrix:** Retains all **4 verified backend RBAC roles** (`ADMIN`, `FIELD_AGENT`, `FOREST_OFFICER`, `FOREST_DWELLER`) with strict fail-closed backend enforcement (`auth_service.py`) and clear UX boundaries preventing internal system jargon from leaking to Forest Department officers.
3. **Gujarat Geography & User Journeys:** Defines scope, data boundaries, ecological integrity constraints (carbon stock vs. sequestration; conditional mangrove extent), and step-by-step role journeys for the 4 Gujarat study areas.
4. **Decision & Blocker Register (`GJ-BLK-01` to `GJ-BLK-08`, `GJ-DEC-01` to `GJ-DEC-03`):** Explicitly classifies every unimplemented or blocked component (`PARTIALLY VERIFIED`, `NOT IMPLEMENTED`, `BLOCKED`) alongside owner, impact, honest fallback, and required resolution before claiming live readiness.
5. **User Acceptance Scenarios (`T01`–`T10`):** Maps every mandatory live acceptance demonstration to exact routes, preconditions, test inputs, pass rules, and `H0–H1` baseline status.

> **Constitutional Zero-Fabrication & Honesty Rule:**  
> `Observed ≠ predicted ≠ simulated ≠ AI-generated.`  
> `Carbon stock ≠ sequestration.`  
> No Gujarat dataset numbers, boundaries, predictions, simulations, or AI-generated videos may be fabricated where backend data or services remain unavailable.

---

## 2. Repository Baseline & Capability Status Inventory

Inspected directly in `BHIV-finalvana` at `H0–H1`:

| Capability / Layer | Current Status (`H0–H1`) | Verified Code / File Evidence | Gap Toward Gujarat Pilot |
| :--- | :---: | :--- | :--- |
| **Auth & 4-Role RBAC (`ADMIN`, `FIELD_AGENT`, `FOREST_OFFICER`, `FOREST_DWELLER`)** | **VERIFIED** | `backend/auth_service.py` (`L170-246`, `L506-552`); `backend/unified_auth_runtime.py` (`L251-305`); `frontend/.../admin-auth.js` (`L370-390`) | Extend operational journeys/filters to Gujarat zones without altering RBAC permissions. |
| **MasterDB Persistence & Canonical Ingestion (`G1`)** | **VERIFIED** | `backend/group1-masterdb/api/main.py` (`L172-230`, `L583-996`): `POST/GET /observations`, `POST /observations/batch`, `POST/GET /official/forest-cover`, `/datasets` | `AUTHORITATIVE_REGION_ORDER` and `SURVEY_PREFIX_TO_REGION` (`L172-200`) currently list only Maharashtra regions/prefixes. |
| **SANSKAR Fail-Closed Governance (`G4`)** | **VERIFIED** | `backend/unified_auth_runtime.py` (`L908+`) `POST /vana/execute`; `NOT_VERIFIED` calibration evaluates strictly to `ABSTAIN` (`noop`) | Preserve across all Gujarat wildlife/fire/plantation/carbon workflows. |
| **Field Capture Form & Offline Sync Queue** | **VERIFIED** | `frontend/.../app.js` (`validateRawObservationForm`, `localStorage` `vana_offline_queue`); `docs/FIELD_OFFICER_MASTERDB_INGESTION_REPORT.md` | Needs Gujarat study area zone options & registered Gujarat sensor IDs once verified. |
| **Environmental Context (`G2 Pravah` & `Nagarpranali`)** | **PARTIALLY VERIFIED** | `backend/pravah_service.py` (`L25-100`: HTTP 8012 live probe + honest fallback/UNAVAILABLE); `backend/nagarpranali_adapter.py` (`L29-89`) | `SURVEILLANCE_ENVELOPES` covers only 3 Maharashtra envelopes (`TC-Z03-F02`, `MV-Z01-F01`, `SMR-Z01-F01`). |
| **Geospatial GIS Map & Layers** | **PARTIALLY VERIFIED** | `frontend/.../geospatial.js` (`L21-113`: `VANA_REGIONAL_REFERENCES` / `MMR_ZONES`) | Contains Maharashtra zones only; **0 Gujarat boundaries or GeoJSON datasets** exist. |
| **Gujarat Authoritative Datasets & Boundaries** | **BLOCKED** | `backend/group1-masterdb/data/` contains only `fsi/isfr_2023_maharashtra.json` (`test_official_forest_cover.py:L131` is a synthetic conflict test string only) | Blocked (`GJ-BLK-01`, `GJ-BLK-02`) awaiting GFD, FSI Gujarat, ISRO/Bhuvan, India-WRIS, IMD sources. |
| **UI Localization (`i18n`) & Agent Messaging** | **PARTIALLY VERIFIED** | `frontend/.../i18n/languages.js` (`L18-43`) & `backend/agent_orchestrator.py` (`L122-133`) support `en`, `hi`, `mr` | **Gujarati (`gu` / `gu-IN`)** is **NOT IMPLEMENTED** across frontend i18n or backend orchestrator. |
| **Voice TTS (`Vanni-TTS Sentinel`)** | **PARTIALLY VERIFIED** | `backend/vanni_tts/sentinel/main.py` (`L104-185`), `backend/vanni_tts/tts/engine.py` (`L270-292`), `unified_auth_runtime.py` (`L1122-1221`) | Supports `en`, `hi`, `mr` (+ `ar/es/fr/ja` where engines exist); **Gujarati TTS** is **NOT IMPLEMENTED**. |
| **Voice STT (`/v1/stt/transcribe`)** | **NOT IMPLEMENTED** | `backend/vanni_tts/sentinel/main.py` (`L188-193`) explicitly returns `HTTP 501 Not Implemented` | Requires real ASR/STT model integration in `H3–H4` or remains explicitly **NOT IMPLEMENTED**. |
| **Predictive Intelligence Layer** | **NOT IMPLEMENTED** | Workspace scan across `backend/` & `frontend/` (`0` predictive endpoints or model manifests) | Requires model manifest, real training/input data window, horizon, uncertainty metrics (`H2–H3`). |
| **TTG Scenario Simulation** | **NOT IMPLEMENTED** | Workspace scan shows `0` TTG simulation endpoints or parameterised intervention models | Requires parameterised baseline-vs-simulated engine or explicit `NOT IMPLEMENTED` label. |
| **TTV Visual / Video Generation** | **BLOCKED** | Workspace scan shows `0` TTV services, weights, or endpoints | Explicitly marked `BLOCKED` pending real generation runtime (`H3–H4`). |
| **Governed Guidance Agent Registry** | **VERIFIED** | `backend/agent_registry.json` (`32` total agents: `12 OPERATIONAL`, `6 INTEGRATING`, `14 PLANNED`); `backend/agent_orchestrator.py` | Agents remain strictly read-only & dismissible; cannot execute dispatches or query unverified predictive state. |

Machine-readable manifest baseline created at: [gujarat_pilot_manifest.json](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/backend/group1-masterdb/data/gujarat_pilot_manifest.json).

---

## 3. Deliverable 1 — Frozen Pilot Scope (`H0–H1 LEARN`)

### 3.1 Scope Principles
- **Pilot Geography Strategy:** **Multi-Region Pilot Mode** — existing Maharashtra telemetry, FSI ISFR 2023 statutory records, and zones remain live and testable; the **4 Gujarat study areas** are registered in the canonical pilot manifest (`GJ-GIR`, `GJ-PBR`, `GJ-KUT`, `GJ-VAD`) with explicit `UNAVAILABLE` data labels until authoritative Gujarat datasets are ingested in `H1–H2`.
- **Department UX Simplicity Rule (Anti-Leakage Mandate):**
  - Primary Forest Department views (`Overview`, `GIS Spatial Map`, `Field Intake`, `Officer Review`, `Community Safety`, `Reports`) must display **domain language** (Study Area, Division/Zone, Verified Observation, Forecast Indicator, Scenario Simulation, AI-Generated Visual Summary, Data Pending Verification).
  - Do **not** expose internal architecture jargon (`Group 1/2/3/4/5`, raw schema clause numbers, Python/SQLite errors, internal microservice port numbers, or raw JSON blocks) on primary officer/dweller screens; technical metadata belongs only inside collapsed inspection drawers or admin diagnostics.
- **No Unapproved Scope Creep:** Statewide 33-district Gujarat production rollout is explicitly **OUT OF SCOPE** for the 6-hour sprint.

### 3.2 Module Scope Freeze (Priority Classification)

| Priority | Functional Module | In-Scope Behaviour for 6h Gujarat Pilot | Target Window | Current Gate Status |
| :---: | :--- | :--- | :---: | :--- |
| **P0** | Multi-Region Auth & RBAC | Verified 4-role login, session validation (`/auth/me`), closed `/auth/register` (403), route/control gating | `H0–H1` | **VERIFIED** |
| **P0** | Gujarat Study Area Registry & Manifest | Canonical 4-area manifest (`Gir–Junagadh`, `Porbandar–coastal belt`, `Kutch`, `Vadodara / central Gujarat`) + honest `UNAVAILABLE` flags | `H0–H1` | **VERIFIED** *(Manifest locked; datasets pending)* |
| **P0** | GIS Spatial Layers (Gujarat + Maharashtra) | Render Maharashtra active baseline + Gujarat 4 study area markers/boundaries with CRS, date, source provenance once data arrives | `H1–H3` | **PARTIALLY VERIFIED** (`H1–H3` build) |
| **P0** | Field Observation Intake & Evidence | GPS, UTC timestamp, Group 3 v2.2 contract, evidence URI/metadata, `NOT_VERIFIED` calibration fail-closed + offline queue | `H1–H2` | **PARTIALLY VERIFIED** *(Form live; Gujarat zone prefixes pending)* |
| **P0** | MasterDB Canonical Persistence & Reporting | Real SQLite/PG write & read-back (`CR-...`), idempotency (`201`/`200`/`409`), officer review ledger & exportable reports | `H1–H2` | **VERIFIED** *(Engine active; Gujarat rows = 0)* |
| **P0** | Honest Capability Disclosure & Governance | Explicit badges separating `Observed` / `Predicted` / `Simulated` / `AI-Generated` / `Unavailable`; SANSKAR `ABSTAIN` default | `H0–H5` | **VERIFIED** |
| **P1** | Gujarat Statutory & Resource Datasets | Ingest GFD, FSI Gujarat, ISRO/Bhuvan LULC/mangrove, India-WRIS water, IMD weather where authoritative files/APIs exist | `H1–H3` | **BLOCKED** (`GJ-BLK-01`, `GJ-BLK-02`) |
| **P1** | Carbon & Mangrove Readiness Views | Stepwise readiness tracker (geographic baseline → extent/species → restoration → biomass → stock vs sequestration separation) | `H2–H3` | **PARTIALLY VERIFIED** *(MH mangrove area seeded; Gujarat unavailable)* |
| **P1** | Conversational Ask VANA + Gujarati STT/TTS | Authenticated read-only data Q&A in `en`, `hi`, `mr` + Gujarati (`gu-IN`) & real STT transcription | `H3–H4` | **BLOCKED / NOT IMPLEMENTED** (`GJ-BLK-03`, `GJ-BLK-04`) |
| **P1** | Predictive Intelligence (Forecast / Risk Indicators) | Data-backed forecast with horizon, model version, inputs, uncertainty & limitations only where data supports it | `H2–H3` | **NOT IMPLEMENTED** (`GJ-BLK-05`) |
| **P2** | TTG Scenario Simulation | Parameterised watershed / plantation / fire / mangrove simulation showing baseline vs simulated delta & assumptions | `H2–H3` | **NOT IMPLEMENTED** (`GJ-BLK-06`) |
| **P2** | TTV Explanatory Visual / Video | Real visual generation service if runtime available; clearly labeled AI-Generated, never field evidence | `H3–H4` | **BLOCKED** (`GJ-BLK-07`) |

---

## 4. Deliverable 2 — Role / Workflow Matrix (4 Verified RBAC Roles)

Per Kaushal's approved Phase 1 scope, VANA retains the exact 4 backend roles defined in `backend/auth_service.py` (`L170-229`) and `frontend/.../admin-auth.js`:

| Canonical Role | Department / Community Persona | Verified Account (Local Dev / Env Override) | Permitted Primary Workflows in Gujarat Pilot | Explicitly Denied / Fail-Closed Actions | Backend Permissions (`auth_service.py`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`ADMIN`** | State HQ / System & Governance Admin | `vana@gmail.com` (`VANA_ADMIN_EMAIL`) | View all dashboards & GIS overlays; ingest statutory datasets (`POST /official/forest-cover`); submit/audit observations; run predictive/TTG tools once active; manage sensors, alerts & platform health; attempt governed dispatch (`POST /vana/execute` — still obeys SANSKAR `ABSTAIN` unless `ALLOW`) | Cannot bypass SANSKAR fail-closed `ABSTAIN` on `NOT_VERIFIED` sensors; cannot fabricate Gujarat benchmarks | `VIEW_DASHBOARD`, `VIEW_MAP`, `VIEW_ALERTS`, `VIEW_LINEAGE`, `VIEW_EVIDENCE`, `RUN_REPLAY`, `ACKNOWLEDGE_ALERT`, `DISPATCH_EXECUTION`, `RUN_HEALTH_CHECK`, `VIEW_SERVICES`, `EDIT_GEO_CONFIG`, `VIEW_AUDIT_LOG`, `VIEW_POLICIES`, `MANAGE_*`, `EXECUTE_WORKFLOW` |
| **`FIELD_AGENT`** | Beat Guard / Range Field Ranger / Edge Staff | `feild@gmail.com` (`VANA_FIELD_EMAIL`) | Capture field & coastal/dryland observations via Field Form / voice-assisted entry once STT ready; attach GPS/UTC/photo URI; queue offline when disconnected; sync without duplicates; inspect calibration state | Cannot review/certify statutory compliance; cannot execute `/vana/execute` (`403`); cannot alter statutory datasets or admin settings (`admin.html` `403`) | `VIEW_DASHBOARD`, `VIEW_MAP`, `VIEW_ALERTS`, `VIEW_LINEAGE`, `SUBMIT_OBSERVATION`, `INTAKE_SENSOR_DATA`, `REGISTER_SENSOR`, `VIEW_TELEMETRY` |
| **`FOREST_OFFICER`** | DFO / ACF / RFO (Division & Sanctuary Review) | `forest@gmail.com` (`VANA_FOREST_EMAIL`) | Inspect all 4 Gujarat study areas on GIS map; review submitted field observations (`#decisions`); inspect SANSKAR `ABSTAIN` rationales, evidence hashes & lineage replay; compare statutory cover, fire/wildlife/water indicators & predictive/TTG confidence outputs; export audit reports | **Review & audit only:** Cannot submit raw sensor observations via `POST /observations` (`403`); cannot execute `POST /vana/execute` (`403`); cannot access `admin.html` | `VIEW_DASHBOARD`, `VIEW_MAP`, `VIEW_ALERTS`, `VIEW_LINEAGE`, `VIEW_EVIDENCE`, `RUN_REPLAY`, `VIEW_FOREST_COVER`, `VIEW_STATUTORY_BENCHMARKS`, `VIEW_GOVERNANCE_DECISIONS`, `VIEW_AUDIT_LOG` |
| **`FOREST_DWELLER`** | Local Forest / Coastal Community Member | `dweller@gmail.com` (`VANA_DWELLER_EMAIL`) | View simplified community view: wildlife safety notifications, forest advisories, agro-forestry / restoration updates; submit local community incident reports (e.g., wildlife sighting, conflict alert) | Strictly blocked from raw telemetry intake (`POST /observations` `403`), governance dispatch (`403`), statutory edits (`403`), and internal admin/diagnostics screens | `VIEW_DASHBOARD`, `VIEW_MAP`, `VIEW_ALERTS`, `VIEW_WILDLIFE_ALERTS`, `VIEW_FOREST_FARMING`, `SUBMIT_INCIDENT_REPORT` |

### Voice & AI Role Guardrails (Section 5 Compliance)
- Every conversational (`Ask VANA`) and voice (`STT/TTS`) interaction **must** pass authenticated session context (`Authorization: Bearer ...`), enforce backend `ROLE_PERMISSIONS` filtering on retrieved records, log safe redacted audit traces, and **require explicit human confirmation before any write action** (`SUBMIT_OBSERVATION`, `REGISTER_SENSOR`, or `SUBMIT_INCIDENT_REPORT`).

---

## 5. Deliverable 3 — Gujarat Geography & User Journeys

### 5.1 Pilot Study Areas & Domain Constraints

| Study Area ID | Pilot Study Area | Initial Intelligence Focus (PDF Spec) | Coastal / Mangrove & Carbon Integrity Rule | Authoritative Candidate Sources | `H0–H1` Data Readiness |
| :--- | :--- | :--- | :--- | :--- | :---: |
| **`GJ-GIR`** | **Gir–Junagadh** | Forest cover, habitat/biodiversity context, wildlife observations, plantation/restoration, protection & fire-risk indicators where data supports them | Terrestrial/dry deciduous ecosystem; mark fire-risk/wildlife insights clearly as `Observed` vs `Predicted` with explicit uncertainty | Gujarat Forest Dept (GFD), FSI ISFR 2023, ISRO/Bhuvan LULC, IMD | **UNAVAILABLE** *(Pending source files)* |
| **`GJ-PBR`** | **Porbandar–coastal belt** | Coastal ecosystem mapping, mangrove extent where present, restoration records, degradation indicators, blue-carbon baseline readiness | **Zero-Assumption Mangrove Rule:** Map mangrove extent *only where authoritative coastal data exists*; track `biomass method -> carbon stock -> time-series MRV` separately; never claim verified carbon sequestration without repeated defensible measurements | GFD Coastal Cell, FSI Mangrove Chapter, ISRO/Bhuvan Coastal/Wetland, Authorised State Coastal Sources | **UNAVAILABLE** *(Pending source files)* |
| **`GJ-KUT`** | **Kutch** | Dryland ecosystems, vegetation condition, degraded land, water stress, restoration planning | Arid/grassland-dominant inland zones vs coastal tidal creeks handled separately; never infer coastal mangrove density onto inland Kutch tracts | GFD Kutch Circle, ISRO/Bhuvan Desertification/LULC, India-WRIS, IMD | **UNAVAILABLE** *(Pending source files)* |
| **`GJ-VAD`** | **Vadodara / central Gujarat** | Agriculture overlays, watershed boundaries, water-resource indicators, plantation tracking, land-use overlays | Focus on watershed/agro-forestry overlays (`India-WRIS`, agriculture/land-use); no coastal mangrove modules shown for inland central Gujarat | GFD Social Forestry/Central Circle, India-WRIS, ISRO/Bhuvan, IMD | **UNAVAILABLE** *(Pending source files)* |

### 5.2 User Journeys by Role (Gujarat Pilot P0/P1 Flows)

1. **Journey A — Beat Guard / Field Ranger (`FIELD_AGENT`) in Gir–Junagadh or Porbandar Coastal:**
   - Signs in via `login.html` (`en` / `hi` / `mr`; `gu` targeted once localization & voice ship).
   - Opens **Field Observation Intake** → selects Gujarat study area (`Gir–Junagadh`, `Porbandar–coastal belt`, `Kutch`, or `Vadodara`), enters parameter (e.g., wildlife sighting, plantation survival count, coastal restoration plot, water-stress point), measured value, unit, GNSS coordinates, UTC timestamp, registered sensor/device ID, and evidence photo URI.
   - If network drops in remote Gir/Kutch beats, saves cleanly to offline sync queue (`PENDING_SYNC`) preserving `observation_id` and `idempotency_key`; syncs safely when connectivity returns without duplicating MasterDB rows.
   - Sees `NOT_VERIFIED` status honestly displayed — system never claims auto-dispatch or calibrated certification.
2. **Journey B — Range / Divisional Forest Officer (`FOREST_OFFICER`) Oversight:**
   - Signs in and inspects multi-region **Overview + GIS Map** filtered to Gujarat pilot zones (`GJ-GIR`, `GJ-PBR`, `GJ-KUT`, `GJ-VAD`).
   - Views distinct layer badges: **Authoritative Boundary / Statutory Source**, **Field Observations (MasterDB)**, **Environmental Context**, and **Data Unavailable** (no fake heatmaps or static numbers).
   - Audits field submissions in `#decisions`, verifies SHA-256 checksum & SANSKAR `ABSTAIN` basis for uncalibrated sensors, inspects Carbon/Mangrove methodology readiness steps, and exports historical reports.
3. **Journey C — State HQ / Platform Admin (`ADMIN`) Governance & Service Health:**
   - Monitors `/health`, `/api/ecosystem/health`, `/api/voice/health`, and MasterDB/dataset registry (`/datasets`).
   - Registers authoritative Gujarat datasets (`POST /official/forest-cover`) with full manifest metadata (CRS, licence, provenance URL, `REAL` label) and manages sensor calibration attestations (`/api/sensors/calibration`).
   - Runs governed dispatch reviews (`POST /vana/execute`) knowing backend fail-closed SANSKAR rules automatically enforce `ABSTAIN` (`noop`) whenever calibration/context proofs are incomplete.
4. **Journey D — Local Community / Forest Dweller (`FOREST_DWELLER`) in Gir or Kutch Periphery:**
   - Logs into simplified **Community Safety & Farming Advisory** view (`dwellerView`).
   - Reads nearby wildlife/fire advisories or restoration updates in plain language without technical contract clutter.
   - Submits community incident report (e.g., livestock-lion conflict proximity, injured wildlife, illegal felling tip) routed for officer verification without bypassing MasterDB/RBAC gates.

---

## 6. Deliverable 4 — Decision & Blocker Register (`H0–H1 LEARN`)

Per Section 9 Escalation Rules, every missing dataset, model, language, or infrastructure dependency is explicitly registered below:

### 6.1 Active Blockers (`GJ-BLK-01` .. `GJ-BLK-08`)

| ID | Gap / Blocker | Classification | Owner | Impact on Gujarat Pilot | Legitimate Workaround / Honest Behaviour | Decision Required |
| :--- | :--- | :---: | :--- | :--- | :--- | :--- |
| **`GJ-BLK-01`** | **Zero Gujarat Forest/Departmental Datasets in Repo:** `backend/group1-masterdb/data/` contains only `fsi/isfr_2023_maharashtra.json`. | **BLOCKED** | **Pritesh Patra** + External Dept Provider | Gujarat dashboards, FSI Gujarat cover tables, Gir wildlife/fire baselines & Porbandar mangrove extent cannot show real state numbers yet. | Record all Gujarat dataset entries as `UNAVAILABLE` in `gujarat_pilot_manifest.json`; render empty/pending UI states instead of synthetic figures. | Provide authoritative FSI ISFR Gujarat / GFD shapefile, GeoJSON, CSV/PDF extracts & licence confirmation before `H1–H2`. |
| **`GJ-BLK-02`** | **Missing Authoritative Boundaries & External GIS/Hydrology Feeds:** No GeoJSON/WFS layers or API credentials for Gujarat study areas (`ISRO/Bhuvan`, `India-WRIS`, `IMD`). | **BLOCKED** | **Pritesh Patra** + **Kaushal Yadav** | `T02` (Gujarat data + GIS) cannot render verified polygons with CRS/date provenance. | Point reference markers can only appear once verified geographic study-area definitions/extents are supplied in `H1–H2`. | Approve authoritative coordinate envelopes / GeoJSON boundaries & public weather/hydrology feed policy (`Open-Meteo` live vs strict GFD-only). |
| **`GJ-BLK-03`** | **Gujarati (`gu` / `gu-IN`) Not Implemented in UI or TTS:** `i18n/languages.js`, `agent_orchestrator.py` and `vanni_tts/tts/engine.py` support `en`, `hi`, `mr` only. | **NOT IMPLEMENTED** | **Rhugved Chavan** (UI) + **Aman Pal** (Voice) | `T05` Gujarati conversational pilot readiness cannot run end-to-end in Gujarati script/audio. | Support `en` and `hi` in pilot runtime while labeling Gujarati (`gu-IN`) `NOT IMPLEMENTED` until translation strings + Gujarati TTS voice/MMS-TTS model are added. | Confirm whether Gujarati `i18n` + MMS-TTS Gujarati weights will be bundled in `H3–H4` or deferred post-sprint. |
| **`GJ-BLK-04`** | **Speech-to-Text (`STT`) Stubbed at HTTP 501:** `backend/vanni_tts/sentinel/main.py` (`L188-193`) returns `HTTP 501 Not Implemented` for `POST /v1/stt/transcribe`. | **NOT IMPLEMENTED** | **Aman Pal** | Spoken voice queries cannot be transcribed server-side into authorised Ask VANA queries (`T05`). | Expose UI voice status honestly as unavailable/text-query fallback rather than faking transcription. | Confirm STT backend engine (e.g., Faster-Whisper / cloud STT with credentials) or browser Web Speech API policy before `H3–H4`. |
| **`GJ-BLK-05`** | **Predictive Intelligence Layer Absent:** Zero forecast endpoints, fire/water/wildlife models, validation metrics, or model manifests exist in repo. | **NOT IMPLEMENTED** | **Aman Pal** + **Pritesh Patra** | `T04` Predictive workflow cannot run real forecasts or display validated uncertainty metrics. | Must remain labeled `NOT IMPLEMENTED` until a real data-backed statistical/ML model + manifest is built in `H2–H3`. | Select max 1–2 realistic P1 forecast indicators grounded in real ingested data (no synthetic heuristics). |
| **`GJ-BLK-06`** | **TTG Scenario Simulation Absent:** No parameterised baseline-vs-simulated intervention engine exists in backend or frontend. | **NOT IMPLEMENTED** | **Aman Pal** + **Rhugved Chavan** | `T06` TTG simulation demonstration has no executable backend model. | Explicitly label TTG `NOT IMPLEMENTED`; never display static mocked scenario charts. | Decide whether a constrained parameterised simulation model exists for watershed/plantation in `H2–H3`. |
| **`GJ-BLK-07`** | **TTV Visual / Video Generation Service Unavailable:** Zero generation APIs, credentials, or GPU endpoints exist in codebase. | **BLOCKED** | **Aman Pal** | `T07` TTV explanatory video generation cannot run inside sandbox/current repo. | Per Page 3 acceptance contract, formally report `T07` as `BLOCKED / NOT IMPLEMENTED` with exact reason unless external API credentials are supplied. | Supply authorized TTV API key/runtime or keep formally `BLOCKED`. |
| **`GJ-BLK-08`** | **Standalone Group 2 Pravah (:8012) & Deployed Runtime URL Alignment:** `pravah_service.py` defaults to `LOCAL_STANDIN` (`is_synthetic: True`) when port 8012 is offline; live cloud URL ownership sits with Backend Lead. | **PARTIALLY VERIFIED** | **Pritesh Patra** | Live deployed URL (`T10`) and non-synthetic environmental context depend on deployed VM startup & live Open-Meteo/Pravah reachability. | `PRAVAH_MODE=LIVE` / strict stand-in labeling prevents synthetic context masquerading as real telemetry. | Confirm target deployed VM URL & database engine (SQLite vs PostgreSQL `VANA_DATABASE_URL`) in `H1–H2`. |

### 6.2 Frozen Phase 1 Product Decisions (`GJ-DEC-01` .. `GJ-DEC-03`)

| Decision ID | Topic | Approved Phase 1 Choice (Kaushal Yadav) | Target Consumer |
| :--- | :--- | :--- | :--- |
| **`GJ-DEC-01`** | Coexistence of Maharashtra & Gujarat Geographies | **Multi-Region Pilot Mode:** Keep Maharashtra operational regions/records active; add 4 Gujarat study areas cleanly so regression suites and legacy baselines do not break. | Pritesh, Rhugved, Pratik |
| **`GJ-DEC-02`** | Handling Missing Datasets & Unbuilt AI Modules | **Strict Honest Disclosure (`H0–H1`):** Freeze verifiable baseline and formally record missing Gujarat datasets, Predictive, TTG, TTV, STT, and Gujarati TTS as `BLOCKED` / `NOT IMPLEMENTED` until Phase 2–3 inputs arrive. | All Team Owners |
| **`GJ-DEC-03`** | RBAC Role Model | **Retain Canonical 4 Roles:** Keep `ADMIN`, `FIELD_AGENT`, `FOREST_OFFICER`, `FOREST_DWELLER` in backend & UI without introducing unverified extra roles in Phase 1. | Pritesh, Rhugved, Pratik |

---

## 7. Deliverable 5 — Mandatory User Acceptance Scenarios (`T01`–`T10`)

Aligned verbatim with Section 6 (`Mandatory live acceptance demonstrations`, PDF Page 3) and ready for Pratik's independent test register:

| ID | Demonstration | Target Entrypoint / Route / UI Surface | Preconditions & Test Input | Mandatory Pass Condition (Acceptance Contract) | `H0–H1` Baseline Status |
| :---: | :--- | :--- | :--- | :--- | :---: |
| **`T01`** | **Login & RBAC** | `POST /auth/login`, `GET /auth/me`, `POST /observations`, `POST /vana/execute`, `login.html` | Test all 4 roles (`ADMIN`, `FIELD_AGENT`, `FOREST_OFFICER`, `FOREST_DWELLER`) + unauthenticated caller | Authorised role accesses permitted modules; unauthorised writes (`FOREST_OFFICER` / `FOREST_DWELLER` `POST /observations`, non-Admin `/vana/execute`) return `401`/`403` and log audit events. | **PASS (MH Baseline)** *(Gujarat role journeys scoped)* |
| **`T02`** | **Gujarat Data + GIS** | `GET /datasets`, `GET /official/forest-cover`, `index.html#spatial` (`geospatial.js`) | Registered real Gujarat dataset for Gir–Junagadh / Porbandar / Kutch / Vadodara | Real, traceable Gujarat dataset retrieved from MasterDB and rendered on correct Gujarat geography; source, observation date, CRS & `REAL` badge visible; zero fake numbers. | **BLOCKED (`GJ-BLK-01`, `GJ-BLK-02`)** |
| **`T03`** | **Field Observation** | Field Intake Modal (`app.js`), `POST /observations`, `GET /observations/{id}`, `GET /observations` | Valid Group 3 v2.2 payload (Gujarat study-area zone code, GPS, UTC time, evidence URI, `Idempotency-Key`, `NOT_VERIFIED` calibration) + offline queue check | Submits to MasterDB (`201 Created`, `CR-...`); replay with same key returns `200`; persists across refresh; Forest Officer retrieves in Review Queue; uncalibrated state enforces SANSKAR `ABSTAIN`. | **PARTIALLY VERIFIED** *(Works end-to-end on MH zones; Gujarat survey prefixes to be added in `H1–H2`)* |
| **`T04`** | **Predictive Workflow** | Planned predictive API + UI Forecast card | Identifiable real historical/environmental inputs for a Gujarat study area | Forecast computes from declared inputs and displays horizon, model/method version, timestamp, uncertainty, limitations & validation metrics (labeled `PREDICTED`, never `OBSERVED`). | **NOT IMPLEMENTED (`GJ-BLK-05`)** |
| **`T05`** | **Conversational STT/TTS** | `POST /v1/stt/transcribe`, `/api/agents/interact`, `/api/voice/synthesize`, `Ask VANA` UI | Authenticated officer speaks query (English / Hindi / Gujarati pilot test) | Audio transcribed -> authenticated role-filtered live VANA data retrieved -> spoken audio returned -> language, request/response trace & errors logged cleanly. | **PARTIALLY VERIFIED / BLOCKED (`GJ-BLK-03`, `GJ-BLK-04`)** |
| **`T06`** | **TTG Simulation** | Planned simulation API + Simulation view | Explicit user-changed scenario parameters (watershed / plantation / fire / mangrove intervention) | Executes real model and renders baseline vs simulated comparison alongside explicit assumptions & uncertainty (labeled `SIMULATED`). | **NOT IMPLEMENTED (`GJ-BLK-06`)** |
| **`T07`** | **TTV** | Planned visual-generation API/service | Proposed intervention or simulated scenario summary | If real service available, generates short output explicitly labeled `AI-GENERATED` (never presented as field evidence); otherwise cleanly surfaces `BLOCKED / NOT IMPLEMENTED` with reason. | **BLOCKED (`GJ-BLK-07`)** |
| **`T08`** | **Carbon / Mangrove** | `#subtabForestCover`, Porbandar & Kutch ecosystem panels | Seeded coastal mangrove extent / ecosystem inventory + carbon methodology metadata | Shows spatial baseline & stepwise methodology status (`baseline -> inventory -> restoration -> biomass -> stock -> MRV`), explicitly separating measured, estimated, simulated & `UNAVAILABLE`; never assumes mangroves exist at all sites. | **PARTIALLY VERIFIED (`GJ-BLK-01`)** *(MH mangrove benchmark live; Gujarat coastal baseline pending)* |
| **`T09`** | **Persistence / Reporting** | `GET /dashboard/summary`, `GET /observations`, `GET /datasets`, `#masterdb` & Analytics export | Persisted observations + statutory dataset records across page reload / service restart | Dashboard KPIs & charts aggregate persisted database rows dynamically (`CR-...`), report export downloads real persisted records, and historical replay works accurately. | **VERIFIED (MH Baseline)** |
| **`T10`** | **Health / Recovery** | `GET /health`, `GET /api/ecosystem/health`, `GET /api/voice/health`, local/deployed restart runbook | Probe all services + test degraded upstream (e.g., offline Pravah / MasterDB unavailable) | Health endpoints return accurate per-service status; outages fail closed with actionable error banners without fake green status; restart preserves persisted MasterDB state. | **VERIFIED (Local Runtime)** *(Deployed VM probe pending `GJ-BLK-08`)* |

---

## 8. Handover & Gate Checklist for Moving to Phase 2 (`H1–H2 BUILD`)

- [x] Repository & service baseline audited directly in source (`backend/`, `frontend/`, `tests/`).
- [x] Multi-region pilot mode (`Maharashtra baseline + 4 Gujarat study areas`) frozen (`GJ-DEC-01`).
- [x] 4-role RBAC matrix and Gujarat user journeys verified (`GJ-DEC-03`).
- [x] Zero-fabrication dataset manifest created: [gujarat_pilot_manifest.json](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/backend/group1-masterdb/data/gujarat_pilot_manifest.json).
- [x] Blockers and unimplemented modules honestly recorded without mockups (`GJ-BLK-01` .. `GJ-BLK-08`).
- [x] Acceptance test contract (`T01`–`T10`) mapped and automated Phase 1 baseline suite added (`tests/test_gujarat_phase1_scope_and_baseline.py`).

**Next Phase (`H1–H2 BUILD`) Entry Conditions:**  
Receive authoritative Gujarat boundaries/datasets (`GJ-BLK-01`, `GJ-BLK-02`) or formally ratify external public weather baseline scope, add Gujarat survey prefixes & regional zones into MasterDB & `geospatial.js`, ingest the first verified Gujarat dataset with `REAL` provenance, and run backend/frontend integration smoke tests before `H2–H3`.
