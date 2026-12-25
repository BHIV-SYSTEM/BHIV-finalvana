# D1 — GR-to-Product Traceability Matrix (`WP1`)

**Document ID:** `BHIV / JSA3.0 / MAVAL-SHIROTA / D1-GR-TRACE / V1.0`  
**Owner:** Kaushalendra (Product & Departmental Workflow Owner)  
**Work Package:** WP1 — GR Traceability  
**Phase:** 2 of 6 — **Build**  
**Date:** 25 December 2026  

> **Source Honesty Notice:** The official **JSA 3.0 Government Resolution (GR)** (`SRC-01`) and **Shirota–Maval Draft DPR** (`SRC-02`) are currently **`PENDING SOURCE`** (not present in any of the 5 workspace repos). All GR clause references below use explicit placeholders (`GR-TBD-xx`) and **must be reconciled** to exact clause numbers and wording once `SRC-01` is supplied. Zero statutory clauses have been fabricated.

---

## 1. Classification Legend
- **`MANDATORY_GR`**: Programme requirement expected from the JSA 3.0 GR (must be confirmed against `SRC-01`).
- **`BHIV_ENHANCEMENT`**: Governance, provenance, data-integrity, or digital-intelligence capability added by BHIV (reusing VANA/FIN, BIQOS, MDU, TANTRA, BharatMala, AIAIC/Annapurna).
- **Uncertainty Flags:** `HIGH` (GR clause text pending), `MEDIUM` (depends on owner/authority confirmation), `LOW` (backed by existing verified repo contract).

---

## 2. GR-to-Product Traceability Matrix

| Req ID | GR Clause Ref | Type | Requirement Description | Dept. Owner | Evidence Source | Testable Acceptance Criterion | Uncertainty / Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :---: |
| **REQ-GR-001** | `GR-TBD-01` | `MANDATORY_GR` | **GIS-led pilot selection & boundary:** Pilot area and interventions must be linked to an authoritative geographic boundary before sanction. | District / Watershed Approving Officer | Official boundary layer (`SRC-02` / MahaMitra / Survey Authority) | System blocks transition to `SANCTIONED` if `boundary_ref`, `crs`, or `authority_status` is missing. | `HIGH` (`PENDING SOURCE`) |
| **REQ-GR-002** | `GR-TBD-02` | `MANDATORY_GR` | **Village water budgeting:** Capture source inventory, demand, seasonal rainfall context, data gaps, and officer review. | Block / Village Officer | Source inventory + IMD/AIAIC rainfall + officer sign-off | Incomplete water budget stays `DRAFT_INCOMPLETE`; statutory report includes only `APPROVED` records. | `HIGH` (`PENDING SOURCE`) |
| **REQ-GR-003** | `GR-TBD-03` | `MANDATORY_GR` | **Watershed & treatment planning:** Map catchment terrain/drainage, field-validated sites, candidate treatments, and constraints. | Watershed Technical Officer | BharatMala/GIS layers + field validation record | Each candidate treatment cites boundary, terrain source, field validation date, and constraint check. | `HIGH` (`PENDING SOURCE`) |
| **REQ-GR-004** | `GR-TBD-04` | `MANDATORY_GR` | **Water-asset inventory:** Maintain existing structure ID, ownership, condition, prior works, and inspection/maintenance history. | Asset-Owning Dept. / Irrigation | Asset register + ownership proof + prior-work records | Duplicate asset IDs rejected; unverified ownership flagged `OWNERSHIP_PENDING`. | `HIGH` (`PENDING SOURCE`) |
| **REQ-GR-005** | `GR-TBD-05` | `MANDATORY_GR` | **Reservoir / sediment assessment gate:** Survey request, bathymetry, sampling, and QA review required before any sediment-volume claim. | Reservoir Owner / Irrigation QA | Approved bathymetry (`SURVEYED`) + QA sign-off | **Hard Gate:** `sediment_volume_m3` remains `NULL` / blocked unless `qa_status = QA_APPROVED` and bathymetry hash exists. | `MEDIUM` (Rule set in Assignment PDF) |
| **REQ-GR-006** | `GR-TBD-06` | `MANDATORY_GR` | **Groundwater monitoring:** Record station, date, season, value, unit (`m bgl`), source, quality flag, and trends. | GSDA / Groundwater Officer | GSDA reports (`GWDI-2023`, `GWDI-Oct2025`) / station feed | Every record validates `unit`, `season`, `measurement_date`, and `source`; quality flags visible in UI. | `MEDIUM` (No Maval-specific GSDA PDF yet) |
| **REQ-GR-007** | `GR-TBD-07` | `MANDATORY_GR` | **Soil / sediment & restoration suitability:** Track `sample_id`, chain of custody, lab result, ecological constraints, and approval status. | Soil / Forest / Restoration Officer | Accredited lab report + chain-of-custody log | Broken chain of custody or `QA_REJECTED` lab result blocks restoration/reuse suitability approval. | `MEDIUM` (Rule set in Assignment PDF) |
| **REQ-GR-008** | `GR-TBD-08` | `MANDATORY_GR` | **Field execution & geotagged evidence:** Assignment, GPS/time/photo evidence, officer review, action, closure, and maintenance. | Field Officer / Reviewing Officer | VANA `POST /observations` v2.2 + SHA-256 photo hash | Unauthenticated/unauthorized submission returns `401/403`; closure requires officer review record. | `LOW` (VANA contract verified locally) |
| **REQ-GR-009** | `GR-TBD-09` | `MANDATORY_GR` | **Programme & convergence reporting:** Approved work register, scheme mapping, progress, quality checks, outcomes, and evidence completeness. | Programme / Reporting Officer | Approved works + scheme map + verified evidence links | Official report excludes `DRAFT`, `TEST`, `PROBE`, and `UNVERIFIED` records (`F03`). | `HIGH` (`PENDING SOURCE`) |
| **REQ-GR-010** | `GR-TBD-10` | `MANDATORY_GR` | **MITRA / MahaMitra governance & approvals:** Record eligibility, NOCs, and statutory approval gates per GR hierarchy. | MahaMitra / MITRA / Competent Dept. | Signed documentary approval / NOC PDF | No software auto-approval; status advances to `OFFICIALLY_CERTIFIED` only on human actor sign-off with ref doc. | `HIGH` (`PENDING SOURCE`) |
| **REQ-BH-001** | *N/A (BHIV)* | `BHIV_ENHANCEMENT` | **Data-class & freshness labelling (`F05`):** Distinguish `OBSERVED`, `SURVEYED`, `LABORATORY_TESTED`, `MODELLED`, `SIMULATED`, `OFFICIALLY_CERTIFIED`, `DEMO_SAMPLE_UNVERIFIED`, and `UNAVAILABLE`. | Product / MDU / Engineering | `biqos_adapter.py` + `app.js` | Synthetic, benchmark, or stale data is **never** labelled `LIVE`; timestamps always shown. | `LOW` (Fixed locally in VANA) |
| **REQ-BH-002** | *N/A (BHIV)* | `BHIV_ENHANCEMENT` | **Verification state separation (`F02`):** Keep `CAPTURED`, `VALIDATED`, `PROVENANCE_CHECKED`, `INTEGRITY_CHECKED`, `CALIBRATED`, `QA_APPROVED`, and `VERIFIED` distinct. | Product / Backend / QA | VANA `F02` state contract | UI badge matches authoritative backend state; calibration claims require device evidence (`F06`). | `LOW` (Fixed locally in VANA) |
| **REQ-BH-003** | *N/A (BHIV)* | `BHIV_ENHANCEMENT` | **Fail-closed abstention (`ABSTAIN`):** When authoritative context is unverified, fail closed rather than assert certainty. | Intelligence / Product | `MAVAL_FINAL_PAYLOAD.json` | Missing/unverified context returns `ruling: ABSTAIN`, `action_eligibility: false`. | `LOW` (Verified in Maval payload) |
| **REQ-BH-004** | *N/A (BHIV)* | `BHIV_ENHANCEMENT` | **Sensitive-data protection & RBAC:** Server-side role enforcement and coordinate masking for sensitive species/enforcement/personal data. | Security / Backend / Dept. Lead | VANA 4-role RBAC matrix | `FOREST_DWELLER` / `FIELD_AGENT` receive masked sensitive coords; unauthorized writes return `403`. | `LOW` (Verified locally in VANA) |
| **REQ-BH-005** | *N/A (BHIV)* | `BHIV_ENHANCEMENT` | **Immutable audit trail & replay history:** Preserve actor, timestamp, rationale, and source hash. *(Note: replay proves history, not approval.)* | TANTRA / Bucket / Backend | Audit log / Bucket hash | Every approval, rejection, and denied access logs an immutable event with trace ID. | `MEDIUM` (Bucket live sealing offline) |
| **REQ-BH-006** | *N/A (BHIV)* | `BHIV_ENHANCEMENT` | **Conversational AI (Mitra / Ask VANA) boundary:** Read-only decision support with citations and write-confirmation gates. | Aman Pal / Product | `POST /api/ask-vana` | AI cannot execute approvals or claim statutory truth; returns citations and abstains when data missing. | `LOW` (STT/Gu-TTS pending) |
| **REQ-BH-007** | *N/A (BHIV)* | `BHIV_ENHANCEMENT` | **TTG scenario comparison:** Baseline-vs-intervention scenario modelling labelled `SIMULATED` with explicit assumptions and uncertainty. | Aman Pal / Technical Owners | `POST /api/intelligence/simulate` | Output carries `run_id`, `data_class: SIMULATED`, `assumptions`, `uncertainty`, and `delta`. | `LOW` (Verified locally in VANA) |
| **REQ-BH-008** | *N/A (BHIV)* | `BHIV_ENHANCEMENT` | **No duplicate registries / MDU canonicalization:** Submit new domain entities to MDU rather than creating local canonical schemas. | Kaushalendra / MDU | `glossary_and_mdu_terms.md` | Zero shadow canonical schemas created; MDU proposal submitted and tracked. | `MEDIUM` (MDU live timeout) |

---

## 3. Unresolved GR / Eligibility Questions (Escalation Queue)
1. **Exact JSA 3.0 GR citation numbers & effective date** (`SRC-01`).
2. **Shirota–Maval village/watershed eligibility status** under JSA 3.0 guidelines.
3. **Permitted vs. prohibited works** (especially forest-area interventions, desilting, and sediment reuse).
4. **Statutory approving authority hierarchy** (Gram Sabha / Taluka / District / State / MahaMitra / MITRA).
5. **Mandatory GR reporting templates & cadence** (monthly, seasonal, pre-/post-monsoon, annual audit).
