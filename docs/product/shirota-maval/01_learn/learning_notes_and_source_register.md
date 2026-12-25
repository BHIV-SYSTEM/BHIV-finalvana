# Phase 1: Learn — Learning Notes, Source Register & Open Questions

**Task:** Shirota–Maval Departmental Workflow & Product Requirements Definition  
**Document ID:** `BHIV / JSA3.0 / MAVAL-SHIROTA / TASK-KAUSHALENDRA / V1.0`  
**Owner:** Kaushalendra (Product & Departmental Workflow Owner)  
**Programme:** Jalyukt Shivar Abhiyan 3.0 (proposed pilot)  
**Phase:** 1 of 6 — **Learn**  
**Date:** 25 December 2026  

> **Status & Authority Notice:** This is a product-definition Phase 1 record for a proposed pilot. Shirota–Maval eligibility, official boundaries, reservoir ownership, jurisdiction, data access, and permissions remain **subject to confirmation by MahaMitra / MITRA and competent departments**. No missing GR clauses or DPR facts have been fabricated.

---

## 1. Workspace Repositories Inspected (5 Repos)

| # | Repository | Location | Role in Phase 1 Study | Status |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `BHIV-finalvana` | `c:\Users\Lenovo\Documents\BHIV\Vana\BHIV-finalvana` | VANA / FIN forest, ecology, field evidence, MasterDB, RBAC, BIQOS adapter, intelligence services | **PRESENT & INSPECTED** |
| 2 | `bhiv-AIAIC_farmers-Backend` | `c:\Users\Lenovo\Documents\BHIV\Vana\bhiv-AIAIC_farmers-Backend` | AIAIC / AQIAIC agriculture, crop/weather, Maharashtra GSDA groundwater PDFs, CWC reservoir/surface-water/sediment CSVs, soil moisture, BharatMala federation contract, MDU requirements, Mitra signing | **PRESENT & INSPECTED** *(confirmation needed whether this satisfies "Annapurna" scope)* |
| 3 | `bhiv-marine-intelligence-Backend` | `c:\Users\Lenovo\Documents\BHIV\Vana\bhiv-marine-intelligence-Backend` | BharatMala / Marine Intelligence national GIS layer (10 rivers, 5 NWs, 20 infra nodes, flood risk, provenance guide, coverage gap analysis) | **PRESENT & INSPECTED** |
| 4 | `BHIV-BIQOS-main` | `c:\Users\Lenovo\Documents\BHIV\Vana\BHIV-BIQOS-main` | BIQOS Slice 1 capability inventory, system boundaries, MASTERDB/MDU/TANTRA authority matrix, MDU schema proposal examples | **PRESENT & INSPECTED** |
| 5 | `bhiv-main-TANTRA-Gated-Bridge-Infrastructure` | `c:\Users\Lenovo\Documents\BHIV\Vana\bhiv-main-TANTRA-Gated-Bridge-Infrastructure` | TANTRA gated execution bridge, replay persistence, Bucket, InsightFlow, Sarathi | **PRESENT & INSPECTED** |

---

## 2. Source Register (Required Study vs. Ground Truth)

| Source ID | Required Study Item (PDF Sec. 7) | Availability | Exact Evidence / File Path | Key Learning Notes |
| :--- | :--- | :---: | :--- | :--- |
| **SRC-01** | **JSA 3.0 Government Resolution (GR)** (objectives, GIS selection, MITRA role, DPR, permitted works, convergence, approvals, monitoring) | `PENDING SOURCE` | *Not present in any of the 5 workspace repos* | Zero files matched `jalyukt`, `jsa 3`, or `jsa3`. Cannot map statutory clause numbers until official GR PDF/text is supplied. |
| **SRC-02** | **Shirota–Maval Draft DPR** (candidate scope, baseline data catalogue, work packages, safeguards, quantum feasibility, support requested) | `PENDING SOURCE` | *Not present in any of the 5 workspace repos* | Zero files matched `shirota`. Note: existing Maval zone data (`MAVAL_FINAL_PAYLOAD.json`, `MV-Z01`) exists in VANA but is **not** a DPR and is **not** confirmed as Shirota–Maval boundary. |
| **SRC-03** | **VANA / FIN** (forest, ecosystem, restoration, nursery/plantation, field evidence & monitoring) | `AVAILABLE` | [VANA_MASTERDB_IMPLEMENTATION_REPORT.md](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/VANA_MASTERDB_IMPLEMENTATION_REPORT.md), [VANA_P0_DEFECT_REGISTER.md](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/VANA_P0_DEFECT_REGISTER.md), [VANA_3DAY_ACCEPTANCE_AND_VISIBILITY_MATRIX.md](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/docs/product/VANA_3DAY_ACCEPTANCE_AND_VISIBILITY_MATRIX.md), [AMAN_INTELLIGENCE_INTEGRATION_HANDOVER.md](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/docs/AMAN_INTELLIGENCE_INTEGRATION_HANDOVER.md) | 4 RBAC roles (`ADMIN`, `FIELD_AGENT`, `FOREST_OFFICER`, `FOREST_DWELLER`). Day 1 `F01–F07` + `CD-01` fixed **locally**; production acceptance remains **HOLD** pending controlled-test deployment & Pratik retest. Local MasterDB SQLite has 18 tables verified (19th table discrepancy noted in baseline test). `MAVAL_FINAL_PAYLOAD.json` shows fail-closed `ABSTAIN` when context is unverified (`gnss_status: NOT_VERIFIED`). |
| **SRC-04** | **Annapurna** (agriculture, land/crop, weather/rainfall context) | `PENDING CONFIRMATION` | *No file named `annapurna`*; related repo present: `bhiv-AIAIC_farmers-Backend` | `bhiv-AIAIC_farmers-Backend` contains extensive agriculture, rainfall, soil moisture (`soil-moisture-prep/`), groundwater (`groundwater-data/gsda.maharashtra.gov.in-reports/` — including `GWDI-2023.pdf`, `GWDI-Oct2025.pdf`, `GWRE-State-Report-2022-23_compressed.pdf`, and Pune taluka reports), CWC reservoir (`reservoir-prep/`), and surface-water/suspended-sediment CSVs (`surface-water-prep/`). **Do not silently treat AIAIC as Annapurna** until product/programme owner confirms. |
| **SRC-05** | **BharatMala** (geospatial, watershed, waterbody, reservoir & infrastructure inventory) | `AVAILABLE (PROTOTYPE-GRADE)` | [COVERAGE_MATRIX_AND_GAP_ANALYSIS.md](file:///c:/Users/Lenovo/Documents/BHIV/Vana/bhiv-marine-intelligence-Backend/docs/COVERAGE_MATRIX_AND_GAP_ANALYSIS.md), [SPATIAL_DATA_REGISTRY_AND_PROVENANCE_GUIDE.md](file:///c:/Users/Lenovo/Documents/BHIV/Vana/bhiv-marine-intelligence-Backend/docs/SPATIAL_DATA_REGISTRY_AND_PROVENANCE_GUIDE.md), [BHARATMALA_FEDERATION_CONTRACT.md](file:///c:/Users/Lenovo/Documents/BHIV/Vana/bhiv-AIAIC_farmers-Backend/docs/integrations/BHARATMALA_FEDERATION_CONTRACT.md) | Baseline has 10 rivers (approximate coordinates, `EPSG:4326`), 5/111 National Waterways, 20 infra nodes (7 dams, 6 barrages, 3 ports, 1 jetty, 3 bridges, 1 terminal). **Explicit gaps:** reservoirs (distinct from dams), wetlands, floodplains, watersheds, and administrative boundaries are **NOT present**. Federation contract defines RS256 Bearer token exchange (`aud: bharatmala`, `X-Tenant-Id`, `jurisdiction`) — **for approval / not live**. |
| **SRC-06** | **BHIV Governance & Ecosystem** (TMS, GC, MDU, BIQOS, TANTRA, TTG, Bucket, MASTERDB, SETU PMC) | `AVAILABLE` | [SYSTEM_BOUNDARIES.md](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-BIQOS-main/BHIV-BIQOS-main/docs/architecture/SYSTEM_BOUNDARIES.md), [BIQOS_INTEGRATION_IMPLEMENTATION_REPORT.md](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/docs/BIQOS_INTEGRATION_IMPLEMENTATION_REPORT.md), [AQIAIC_MDU_REQUIREMENTS.md](file:///c:/Users/Lenovo/Documents/BHIV/Vana/bhiv-AIAIC_farmers-Backend/engine/docs/ecosystem/AQIAIC_MDU_REQUIREMENTS.md) | **Anti-parallel mandate:** reuse existing systems, single constitutional owner per responsibility. External BIQOS/MASTERDB (`:30308`) live for discovery, but VANA external retrieval is `REGISTERED_NOT_RETRIEVABLE` (pending MDU/BCAES certification). MDU permanent endpoint reported as `parakosha.blackholeinfiverse.com`, with live read timeout / model mismatch pending joint validation. Bucket in VANA currently runs `OFFLINE_FALLBACK`. TANTRA `vana_agent` onboarding is `PENDING`. |
| **SRC-07** | **Maval Zone Payload Evidence** | `AVAILABLE (UNVERIFIED CONTEXT)` | [MAVAL_FINAL_PAYLOAD.json](file:///c:/Users/Lenovo/Documents/BHIV/Vana/BHIV-finalvana/backend/group4-workflow-runtime/MAVAL_FINAL_PAYLOAD.json) | `observation_id: MV-Z01-EXT-OPENMETEO-OBS001`, coords `(18.718, 73.473, alt 766m)`, `gnss_status: NOT_VERIFIED`, ruling: `ABSTAIN` (`CONTEXT_NOT_VERIFIED`). Demonstrates VANA's fail-closed abstention rule. |

---

## 3. Open Questions & Escalations (Do Not Guess)

| Q-ID | Question | Owner Needed | Why It Blocks Phase 2 |
| :--- | :--- | :--- | :--- |
| **OQ-01** | Where is the official **JSA 3.0 Government Resolution (GR)** PDF/text? | Programme Lead / MahaMitra / MITRA | Required for exact clause-level traceability in `D1` (GR-to-product matrix). |
| **OQ-02** | Where is the **Shirota–Maval Draft DPR** PDF/text (boundaries, baseline catalogue, work packages, safeguards, quantum feasibility)? | Programme Lead / DPR Author | Required to validate Shirota–Maval scope, assets, and eligibility in `D4`. |
| **OQ-03** | Is **`bhiv-AIAIC_farmers-Backend` (AIAIC / AQIAIC)** the official repo/source for **Annapurna**, or is Annapurna a separate system? | Product / Ecosystem Lead | Needed before binding agriculture/crop/rainfall/groundwater/reservoir requirements to a capability owner. |
| **OQ-04** | Does existing Maval zone `MV-Z01` (`18.718, 73.473`) overlap with the official **Shirota–Maval** pilot boundary? | MahaMitra / MITRA / Survey Authority | Prevents assuming unconfirmed boundary alignment. |
| **OQ-05** | Who is the confirmed **Backend / Data / Deployment owner** for the VANA/FIN team on this assignment? *(Per PDF Sec. 8: Pritesh Patra is NOT part of this team assignment.)* | VANA/FIN Team Lead | Required for `D3` (RACI) and `D7` (handover sign-off). |
| **OQ-06** | Who owns/operates the **Shirota reservoir / waterbody**, and what prior works, NOCs, and bathymetry survey records exist? | Irrigation / Water Resources Dept & District Officer | Required before enabling any reservoir/sediment workflow claims (`D4`). |
| **OQ-07** | What is **MDU's** confirmed canonical schema format, registry process, and resolution of the `knowledge_object_id` vs. `event_id + dataset_id` provenance mismatch? | MDU Team (Nupur / Harsha) | Needed to finalize Phase 3 MDU semantic proposals. |
| **OQ-08** | Does **Shirota–Maval** have any authorized Pune/Maval-specific GSDA monitoring station data in `bhiv-AIAIC_farmers-Backend/groundwater-data/` (current named taluka PDFs visible are Baramati, Purandar, Tasgaon)? | Data Owner / GSDA | Avoids assuming Baramati/Purandar data applies to Maval. |

---

## 4. Phase 1 Exit Gate Checklist

- [x] Workspace repos (all 5) inspected and catalogued
- [x] Source register created with honest `AVAILABLE` / `PENDING SOURCE` / `PENDING CONFIRMATION` status
- [x] Open questions logged without inventing answers
- [x] Mandatory Learning Kit exercises drafted (`learning_kit_exercises.md`)
- [x] Capability reuse / gap list compiled (`capability_reuse_gap_list.md`)
- [x] Glossary & proposed MDU terms documented (`glossary_and_mdu_terms.md`)
- [ ] **External blocker pending:** User/Programme Lead to supply `SRC-01` (JSA 3.0 GR), `SRC-02` (Shirota–Maval draft DPR), and confirm `SRC-04` (Annapurna vs. AIAIC) before finalizing `D1`/`D4`.
