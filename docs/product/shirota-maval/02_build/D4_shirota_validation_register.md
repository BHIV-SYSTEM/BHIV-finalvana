# D4 — Shirota–Maval Validation, Evidence & Assumptions Register (`WP4`)

**Document ID:** `BHIV / JSA3.0 / MAVAL-SHIROTA / D4-VALIDATION / V1.0`  
**Owner:** Kaushalendra  
**Work Package:** WP4 — Shirota Validation  
**Phase:** 2 of 6 — **Build**  
**Date:** 25 December 2026  

> **Fact-Separation Rule:** **Reported / assumed items are strictly separated from verified facts.** Zero claims of Shirota eligibility, reservoir ownership, prior works, or NOC status are made without documentary evidence.

---

## 1. Evidence & Assumptions Register

| VAL-ID | Item / Unknown | Reported / Assumed? | Verified Fact? | Evidence Required to Close | Responsible Authority | Status | Next Closure Action |
| :--- | :--- | :--- | :---: | :--- | :--- | :---: | :--- |
| **VAL-01** | **JSA 3.0 Pilot Eligibility** of Shirota–Maval | Proposed pilot in task PDF | **NO** | Signed eligibility confirmation / GR listing from MahaMitra / MITRA | MahaMitra / MITRA (`SH-06`) | `OPEN` | Obtain official JSA 3.0 GR (`SRC-01`) and written pilot confirmation. |
| **VAL-02** | **Official Pilot Boundaries** (village, watershed, forest overlap) | Task references Shirota–Maval; VANA has `MV-Z01` (`18.718, 73.473`) | **NO** | Authoritative shapefile/GeoJSON (`EPSG:4326`) signed off by Survey / Forest / District authority | Survey / District / Forest Dept. (`SH-07/09`) | `OPEN` | Request official boundary polygon; verify whether `MV-Z01` overlaps Shirota–Maval. |
| **VAL-03** | **Reservoir Owner & Operator** | Referenced in task PDF | **NO** | Official asset record naming owner/operator department & jurisdiction | Irrigation / Water Resources Dept. (`SH-08`) | `OPEN` | Obtain asset-ownership record before enabling `WF-04` survey requests. |
| **VAL-04** | **Prior Works & Maintenance History** | Unknown | **NO** | Historical work register, completion certificates, inspection logs | Block / District / Asset-Owning Dept. | `OPEN` | Request prior-work ledger to prevent duplicate or conflicting interventions. |
| **VAL-05** | **NOCs & Field Survey Permissions** (forest, reservoir, sampling) | Unknown | **NO** | Signed NOCs / access letters for bathymetry, soil/sediment sampling, forest entry | Competent Dept. / Forest / Reservoir Owner | `OPEN` | Block `WF-04` execution (`BLOCKED_PENDING_PERMISSION`) until written NOC attached. |
| **VAL-06** | **Bathymetry & Sediment Baseline** | Unknown | **NO** | Approved `SURVEYED` bathymetry dataset + CRS/datum + calibration + `QA_APPROVED` sign-off | Reservoir Owner / Technical QA | `OPEN` | Keep `sediment_volume_m3 = NULL` until approved survey exists. |
| **VAL-07** | **Groundwater Baseline for Maval / Shirota** | `bhiv-AIAIC_farmers-Backend` has GSDA state reports (`GWDI-2023`, `GWDI-Oct2025`, `GWRE-2022-23`) | **PARTIAL** (State-level PDFs verified present; **no** Maval/Shirota taluka extract verified) | Maval-specific GSDA station list, historical SWL series, and extraction licence | GSDA (`SH-10`) | `OPEN` | Request Maval/Shirota station extract; do **not** substitute Baramati/Purandar data. |
| **VAL-08** | **Annapurna Capability Ownership** | `bhiv-AIAIC_farmers-Backend` overlaps crop/rainfall/water scope | **NO** | Written confirmation whether AIAIC/AQIAIC = Annapurna or separate | Ecosystem / Product Lead | `OPEN` | Confirm before finalizing Phase 3 cross-product API binding. |
| **VAL-09** | **Data Rights, Sensitivity & Reuse Licences** | Open/govt data portals assumed available | **NO** | Per-dataset licence, terms, sensitivity class (species/enforcement/personal data), permitted use | Respective Data Owners / MDU | `OPEN` | Record in dataset catalogue before statutory ingestion or external export. |
| **VAL-10** | **Backend / Data / Deployment Owner** | Unassigned (Pritesh Patra explicitly excluded) | **NO** | Named owner confirmed by VANA/FIN team | VANA/FIN Team Lead | `OPEN` | Confirm owner prior to Phase 6 handover (`D7`). |
| **VAL-11** | **Draft DPR & Quantum Feasibility Scope** | Referenced in task PDF | **NO** | Shirota–Maval Draft DPR PDF (`SRC-02`) | DPR Author / Programme Lead | `OPEN` | Attach `SRC-02`; do **not** build quantum algorithms under this assignment. |
| **VAL-12** | **BharatMala GIS Readiness for Watersheds/Reservoirs** | Repo inspected (`bhiv-marine-intelligence-Backend`) | **YES (Verified Gap)** | Authoritative watershed, reservoir (distinct from dam), wetland, floodplain & admin layers | BharatMala Owner (`SH-13`) | `GAP_VERIFIED` | Log as Phase 3 dependency on BharatMala roadmap. |

---

## 2. Currently Verified Facts (Grounded in Workspace Repos)
- Existing VANA Maval record `MV-Z01-EXT-OPENMETEO-OBS001` (`18.718, 73.473, alt 766m`) has `gnss_status: NOT_VERIFIED` and properly fails closed to `ABSTAIN` (`CONTEXT_NOT_VERIFIED`).
- VANA Day 1 trust fixes (`F01–F07`, `CD-01`) are fixed locally; production acceptance remains **HOLD** pending controlled-test deployment and independent retest by Pratik.
- `bhiv-marine-intelligence-Backend` currently has approximate `EPSG:4326` geometry for 10 rivers, 5 NWs, and 20 infra nodes, and **lacks** watersheds, reservoirs (distinct from dams), wetlands, floodplains, and admin boundaries.
- `bhiv-AIAIC_farmers-Backend` contains real Maharashtra GSDA PDFs (`GWDI-2023.pdf`, `GWDI-Oct2025.pdf`, `GWRE-State-Report-2022-23_compressed.pdf`), CWC reservoir CSVs, surface-water/sediment CSVs, and soil-moisture CSVs.
