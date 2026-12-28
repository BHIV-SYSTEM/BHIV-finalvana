# H72 Sprint — Requirements-to-Demo Traceability & Acceptance Checklist

**Document ID:** `BHIV / SHIROTA-MAVAL / H72-TRACEABILITY / V1.0`  
**Owner:** Kaushalendra (Product & Departmental Workflow Owner)  
**Sprint:** `BHIV | SHIROTA–MAVAL — 72-Hour Full-Spectrum Development, Completion & Integration Sprint` (v1.0, 26 Dec 2026)  
**Baseline Repo:** `BHIV-finalvana` (commit `2c87a3c` + local fixes for `BUG-012`, `BUG-001` `server.py`, `BUG-015` Gujarati `501`)  
**Current Release Verdict:** **`HOLD`** *(Pending `BUG-001..005`, 7 pytest failures, external source confirmations & Pratik independent retest)*

> **Evidence Label Standard (PDF Sec. 10):** `IMPLEMENTED` · `INTEGRATED` · `TESTED` · `SIMULATED` · `MOCKED / FIXTURE` · `PENDING DATA / PERMISSION` · `BLOCKED / UNAVAILABLE` · `ACCEPTED`.  
> **Honesty Rule:** Shirota–Maval is a **candidate pilot**, not an approved site. Zero fabricated data, approvals, or fake live integrations are permitted.

---

## 1. Eight Mandatory Journey Steps → Requirements → Demo Proof

| # | Journey Step (Demo Window) | Linked Reqs / WFs | Existing VANA Implementation | Evidence Label | Required Acceptance Evidence | Current Blocker / Gap |
| :-: | :--- | :--- | :--- | :---: | :--- | :--- |
| **1** | **Pilot entry** (`0–1 min`) | `REQ-GR-001`, `REQ-BH-001`, `SCR-01` | Role login (`AUTH-001..005`), `dashboard/summary`, `BIQOS` local manifest (`GET /api/biqos/manifest`) | `IMPLEMENTED` / `BLOCKED / UNAVAILABLE` *(external BIQOS)* | Pilot profile, role, eligibility/boundary status (`CANDIDATE PILOT`), source/freshness labels | `BUG-001` (`admin.html` redirect + hidden nav), `BUG-002`/`004` (UI RBAC), `BUG-003` (UI logout); external BIQOS `:30308` blocked |
| **2** | **Map & baseline** (`1–3 min`) | `REQ-GR-001`, `REQ-GR-003`, `REQ-GR-004`, `WF-02`, `WF-03`, `SCR-02` | `geospatial.js` (OSM tiles + `MV-Z01`), `GET /official/forest-cover` (FSI ISFR 2023 MH/GJ baselines, probe excluded) | `IMPLEMENTED` / `PENDING DATA / PERMISSION` | Source, CRS (`EPSG:4326`), resolution, vintage, licence/status; awaiting-validation states | No official Shirota–Maval boundary polygon; BharatMala lacks watershed/reservoir/wetland layers; `BUG-008` (`14.25 m` canopy mislabelled Rainfall) |
| **3** | **Field evidence** (`3–5 min`) | `REQ-GR-008`, `WF-07`, `FRM-06` | `POST /observations` (v2.2, `201`), WebCrypto SHA-256 photo hash (`FA-003`), `MAVAL_FINAL_PAYLOAD.json` (`ABSTAIN` on unverified GNSS) | `TESTED` *(local API/UI)* | Stable ID, actor, timestamp, location accuracy, evidence hash, validation & provenance | `FA-003` stores hash only (no binary blob upload); `FA-006` sensor calibration UI missing; `BUG-018` default `404` on `TC-Z03-EXT-OPENMETEO-OBS001` |
| **4** | **Department workflow** (`5–7 min`) | `REQ-GR-005`, `REQ-GR-007`, `WF-01`–`08`, `SCR-03`, `FRM-01`–`05` | API Two-Man Rule dispatch (`FO-03` passes via API), `POST /official/forest-cover` (`BUG-012` fixed: `401`/`403` before `422`), `WF-04` hard bathymetry gate (spec'd in `D2`/`D5`) | `IMPLEMENTED` *(API)* / `BLOCKED / UNAVAILABLE` *(UI)* | Create → assign → review → field-update → close; role transitions, owner, audit events & TANTRA trace | `BUG-009` zero UI controls for Officer Approve/Reject/Dispatch/Replay; `WF-04` reservoir survey form (`FRM-03`) not yet built in code; `TANTRA vana_agent` pending |
| **5** | **Intelligence & scenario** (`7–9 min`) | `REQ-BH-003`, `REQ-BH-006`, `REQ-BH-007`, `SCR-04` | `POST /api/intelligence/predict`, `POST /api/intelligence/simulate` (`SIMULATED`, `run_id`, assumptions, delta), `POST /api/ask-vana` (`en/hi/mr/gu`) | `SIMULATED` / `TESTED` *(local)* | Observed / inferred / simulated clearly separated; method/version, inputs, uncertainty & limitations | `BUG-006` (prod stale JS); STT returns `501`; Gujarati TTS returns `501` (`BUG-015` fixed); `BUG-017` `F04` arithmetic mismatch (`36110.93 != 50858.53`) |
| **6** | **Reporting** (`9–10.5 min`) | `REQ-GR-009`, `WF-08`, `RPT-01`, `D6` | `GET /official/forest-cover` (`include_test=False`), `D6` outcome indicators (`IND-01..09`) | `PARTIAL` *(implemented via baseline read; `RPT-01` builder pending)* | Report ID/version, source links, exclusions (`DRAFT`/`TEST`/`PROBE`/`UNVERIFIED`), evidence status | Dedicated `RPT-01` statutory report export with inclusion/exclusion audit counts not yet built; `SRC-01` (GR) templates pending |
| **7** | **Niyantran Kendra & Pravah** (`10.5–12.5 min`) | `P3`, `REQ-BH-005` | Local Pravah stand-in (`STANDIN_ACTIVE`), `/api/ecosystem/health` (`200`), `BIQOS` adapter | `BLOCKED / UNAVAILABLE` *(prod `502` / unlinked)* | Raj shows permitted operator view; Rayyan/Alay show correlated events/errors via correlation ID | **BUG-005:** prod `POST /proxy/g2/api/group2/context/resolve` returns HTTP `502`; Niyantran Kendra (`Raj`) & Pravah (`Rayyan/Alay`) live interface contracts pending |
| **8** | **Integration & test evidence** (`12.5–15 min`) | `D7`, `P4`, `SM-TC-01..14` | `H72_ecosystem_integration_matrix.md`, `pytest` run (`182 passed, 7 failed`), QA Audit Report (26 Dec 2026) | `TESTED` *(HOLD)* | BIQOS trace, integration matrix, test verdict (`ACCEPT`/`HOLD`) & known gaps | 7 pytest failures (`BUG-017`); 18 QA report defects (3 local backend fixed); Pratik independent retest pending |

---

## 2. Prior Task Carry-Forward Check (PDF Sec. 5)

| Carry-Forward Artifact (Kaushalendra) | Existing File | Status |
| :--- | :--- | :---: |
| GR traceability matrix (`D1`) | [D1_gr_traceability_matrix.md](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/docs/product/shirota-maval/02_build/D1_gr_traceability_matrix.md) | `PENDING DATA / PERMISSION` *(GR `SRC-01` missing)* |
| Departmental workflows (`D2`) | [D2_departmental_workflow_pack.md](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/docs/product/shirota-maval/02_build/D2_departmental_workflow_pack.md) | `IMPLEMENTED` *(doc complete)* |
| Stakeholder / RACI matrix (`D3`) | [D3_stakeholder_raci_matrix.md](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/docs/product/shirota-maval/02_build/D3_stakeholder_raci_matrix.md) | `PARTIAL` *(`SH-05` Backend owner TBD)* |
| Shirota validation register (`D4`) | [D4_shirota_validation_register.md](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/docs/product/shirota-maval/02_build/D4_shirota_validation_register.md) | `PENDING DATA / PERMISSION` *(11 open validations)* |
| Product Requirements Spec (`D5`) | [D5_product_requirements_spec.md](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/docs/product/shirota-maval/02_build/D5_product_requirements_spec.md) | `IMPLEMENTED` *(doc complete)* |
| Outcome framework (`D6`) | [D6_outcome_reporting_framework.md](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/docs/product/shirota-maval/02_build/D6_outcome_reporting_framework.md) | `PARTIAL` *(GR templates pending)* |
| Engineering handover (`D7`) | [D7_engineering_handover_pack.md](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/docs/product/shirota-maval/06_handover/D7_engineering_handover_pack.md) | `PARTIAL` *(acks & `SH-05` pending)* |
