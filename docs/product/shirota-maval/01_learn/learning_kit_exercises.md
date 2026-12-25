# Phase 1: Learn — Mandatory Learning Kit Exercises

**Document ID:** `BHIV / JSA3.0 / MAVAL-SHIROTA / LEARN-KIT / V1.0`  
**Owner:** Kaushalendra  
**Reference:** Section 7 (*Mandatory Learning Kit*) of the Task Assignment PDF  

> **Note:** Because the official JSA 3.0 GR (`SRC-01`) and Shirota–Maval Draft DPR (`SRC-02`) are marked `PENDING SOURCE`, exercises referencing GR clauses use an explicit placeholder clause ID (`GR-TBD-01`) and **must be reconciled** against the official GR text once supplied.

---

## Exercise 1: Map One GR Clause → Requirement → Testable Acceptance Criterion

| Field | Value |
| :--- | :--- |
| **GR Clause Reference** | `GR-TBD-01` *(Placeholder — replace with exact JSA 3.0 GR section/clause number once `SRC-01` is provided)* |
| **Clause Type** | Mandatory Programme Requirement *(distinct from BHIV enhancement)* |
| **Requirement Summary** | Water-budget and watershed intervention proposals must be backed by traceable geographic baseline data, recorded source provenance, and formal departmental approval prior to execution sanction. |
| **Product Requirement ID** | `REQ-WBS-001` |
| **Department Owner** | Watershed / Agriculture / District Approving Officer *(specific designation TBD from GR)* |
| **Evidence Source** | Official boundary layer + verified source inventory + signed departmental approval record |
| **Testable Acceptance Criterion** | 1. Given a proposed village water-budget record missing either an authoritative boundary, source timestamp, or `APPROVED` officer sign-off, the system **blocks** transition to `SANCTIONED` status and displays the exact missing evidence field(s).<br>2. When all mandatory evidence fields are present and an authorized approving role records sign-off with timestamp and actor ID, the status transitions to `SANCTIONED` and logs an immutable audit event.<br>3. Unapproved draft/test/probe records never appear in statutory/official summary reports. |
| **Current Uncertainty** | Exact GR clause wording, mandatory sign-off hierarchy, and whether MahaMitra/MITRA co-sign-off is required. |

---

## Exercise 2: End-to-End Village Water-Budget Workflow

```mermaid
flowchart TD
    A["Trigger: New Village Water-Security Cycle / Officer Request"] --> B["1. Source & Demand Intake<br/>(Sources, wells, ponds, crop/livestock/domestic demand, seasonal rainfall)"]
    B --> C{"Data Completeness &<br/>Freshness Check"}
    C -- "Missing / Stale / Unverified" --> D["Flag Data Gaps<br/>(Status: DRAFT_INCOMPLETE;<br/>block statutory approval)"]
    D --> E["Assign Field Officer for Verification<br/>(Geotagged evidence + photo + timestamp)"]
    E --> B
    C -- "Complete & Provenance Tagged" --> F["2. Water-Budget Calculation<br/>(Label inputs: OBSERVED / SURVEYED / MODELLED / ESTIMATED)"]
    F --> G["3. Responsible Officer Review<br/>(Verify assumptions, units, seasonal context, conflicts)"]
    G --> H{"Human Authority Decision Gate"}
    H -- "Reject / Return" --> I["Record Rejection Reason<br/>(Audit log; return to draft)"]
    I --> B
    H -- "Approve" --> J["4. Publish GR-Aligned Village Water-Budget Report<br/>(Source lineage, data class labels, officer sign-off, date)"]
```

| Stage | Responsible Role | Primary Sources / Inputs | Output / State |
| :--- | :--- | :--- | :--- |
| 1. Intake | Field Officer / Village Data Coordinator | Water-source inventory, seasonal rainfall, crop/demand context (`AIAIC`/IMD/local records), prior works | `DRAFT` record with `source`, `timestamp`, `data_class` |
| 2. Gap Check | System Validation + Officer | Required fields, CRS, units, freshness threshold | `DRAFT_INCOMPLETE` (blocked) or `READY_FOR_REVIEW` |
| 3. Review | Technical / Block Officer | Verified inputs, conflict flags, uncertainty notes | `UNDER_REVIEW` |
| 4. Approval Gate | Competent Departmental Authority *(human gate)* | Review summary + evidence links | `APPROVED` or `RETURNED_FOR_CORRECTION` |
| 5. Reporting | Reporting / Programme Officer | Approved records only (no test/probe/unverified rows) | GR-aligned Village Water-Budget Report |

---

## Exercise 3: Reservoir Survey Evidence Workflow (Blocks Sediment-Volume Claims Without Approved Bathymetry & QA)

```mermaid
flowchart TD
    A["1. Survey Request Raised<br/>(Reservoir ID, Owner/Operator, Authority Confirmation)"] --> B{"Ownership & Permission<br/>Confirmed?"}
    B -- "No" --> C["Status: BLOCKED_PENDING_PERMISSION<br/>(No survey execution or volume claim)"]
    B -- "Yes" --> D["2. Bathymetry & Sampling Evidence Intake<br/>(Raw files, survey date, CRS, instrument/calibration, sample IDs, SHA-256 hash)"]
    D --> E["3. Technical QA Review<br/>(Completeness, datum/CRS alignment, calibration evidence, lab chain-of-custody)"]
    E --> F{"QA Approved by<br/>Authorised Reviewer?"}
    F -- "No / Missing Bathymetry" --> G["HARD GATE: BLOCK SEDIMENT-VOLUME CLAIM<br/>(Status: QA_PENDING or QA_REJECTED;<br/>UI shows 'VOLUME UNAVAILABLE — SURVEY NOT APPROVED')"]
    F -- "Yes" --> H["4. Approved Survey Report<br/>(Status: SURVEY_VERIFIED;<br/>sediment-volume estimate allowed WITH uncertainty & method version)"]
```

**Hard Rule Enforced:**
- **Zero** sediment-volume figures may be displayed, exported, or claimed as verified unless **both**:
  1. An approved bathymetry survey dataset is attached (`data_class = SURVEYED`), AND
  2. Technical QA review status is `QA_APPROVED` with reviewer identity, timestamp, datum/CRS, and hash/provenance reference.
- Any preliminary/modelled estimate without approved bathymetry must be either **blocked** from statutory reports or explicitly quarantined as `UNVERIFIED_ESTIMATE — NOT FOR STATUTORY USE`.

---

## Exercise 4: One Cross-Product User Journey (`VANA + Annapurna/AIAIC + BharatMala`)

**Journey:** *District Officer evaluates watershed restoration & seasonal water-stress intervention options for a candidate Shirota–Maval sub-catchment.*

| Step | Capability Used | Reused (Exists Today) | Gap / Missing Today |
| :--- | :--- | :--- | :--- |
| 1. Select official catchment & waterbody boundary | **BharatMala** (`bhiv-marine-intelligence-Backend`) | Baseline `EPSG:4326` GeoJSON export format, 10 rivers, 20 infra nodes, provenance metadata structure | **GAP:** Watersheds, distinct reservoirs (separate from dams), wetlands, floodplains, and administrative boundaries are **missing**. Shirota–Maval authoritative polygon not ingested. |
| 2. Load forest cover, habitat, ecological constraints & field observations | **VANA / FIN** (`BHIV-finalvana`) | MasterDB `GET /observations`, `GET /official/forest-cover` (test/probe exclusion + F04 arithmetic check), 4-role RBAC, Maval fail-closed `ABSTAIN` logic, sensitive-species coordinate masking | **GAP:** Production acceptance is **HOLD**; Shirota-specific baseline & live sensor feeds not ingested; official ownership/NOC status unconfirmed. |
| 3. Load rainfall, crop/land-use, groundwater & soil-moisture context | **Annapurna** *(candidate: `bhiv-AIAIC_farmers-Backend`)* | CWC reservoir CSVs, surface-water/sediment CSVs, soil-moisture CSVs, Maharashtra GSDA groundwater reports (`GWDI-2023`, `GWDI-Oct2025`, `GWRE-2022-23`) | **GAP:** Confirmation required whether AIAIC = Annapurna; no Shirota/Maval-specific taluka hydrogeological report verified yet (visible taluka PDFs are Baramati, Purandar, Tasgaon); live cross-product API contract not wired. |
| 4. Compare scenario options & officer review | **TTG Simulation + Mitra / Ask VANA** | VANA TTG 4 baseline-vs-intervention scenarios (`SIMULATED` label, `run_id`, delta, assumptions) and grounded text chat (`en/hi/mr/gu`) | **GAP:** STT returns HTTP 501; Gujarati TTS weights missing; BIQOS/TANTRA/BharatMala live upstream invocation is blocked pending counterpart URLs & credentials. |

---

## Exercise 5: Five Mandatory Test Cases (For Engineering & Pratik)

| Test ID | Scenario | Input / Precondition | Expected System Behaviour | Pass / Fail Evidence |
| :--- | :--- | :--- | :--- | :--- |
| **TC-L01** | **Missing Data** | Submit a village water-budget or reservoir survey record with missing `bathymetry_file`, `CRS`, or `source_timestamp`. | System rejects promotion to `READY_FOR_REVIEW` / `APPROVED` (HTTP `400` or validation block), lists exact missing fields, and prevents any sediment-volume output. | API status code + UI error message + DB state unchanged (`DRAFT_INCOMPLETE`). |
| **TC-L02** | **Conflicting Records** | Ingest two official forest-cover or groundwater records for the same geography/period with conflicting totals or `VDF + MDF + OF != forest_cover_area` (per VANA `F04`). | System flags conflict / rejects invalid arithmetic (HTTP `400`), preserves source lineage of both records without silently overwriting either, and routes conflict to human officer review. | Rejection payload + intact prior record + conflict entry in review queue. |
| **TC-L03** | **Unauthorised Access** | `FOREST_DWELLER` or unauthenticated user attempts to (a) approve a departmental record, (b) submit official forest cover, or (c) view unmasked sensitive species coordinates. | Server-side RBAC returns HTTP `401` (unauthenticated) or `403` (wrong role) for write/approval actions; sensitive species coordinates are masked (`MASKED`) on read; audit log records the denied attempt. | HTTP `401`/`403` responses + masked JSON payload + denied audit event. |
| **TC-L04** | **Rejected Evidence** | Reviewer marks uploaded bathymetry or soil-sample lab evidence as `QA_REJECTED` (e.g., failed calibration or broken chain of custody). | Linked downstream claim (sediment volume or restoration suitability) stays **blocked**; UI shows `QA_REJECTED` with reviewer ID, timestamp, and reason; statutory report excludes the rejected record. | Status transition log + blocked volume field + exported report exclusion proof. |
| **TC-L05** | **Modelled vs. Observed Labelling** | Query a mixed dashboard showing field observation (`OBSERVED`), lab result (`LABORATORY_TESTED`), bathymetry (`SURVEYED`), forecast (`PREDICTED`/`MODELLED`), and synthetic/sample record (`DEMO_SAMPLE_UNVERIFIED`). | Every value displays its distinct `data_class` badge, source, timestamp, and uncertainty (where predicted/simulated). Synthetic/benchmark/stale records are **never** labelled `LIVE`; `carbon_stock` is **never** labelled verified sequestration. | API JSON showing distinct `data_class` + screenshot showing accurate UI badges. |
