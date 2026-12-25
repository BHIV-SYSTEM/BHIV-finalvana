# D2 — Departmental Workflow Pack (`WP2`)

**Document ID:** `BHIV / JSA3.0 / MAVAL-SHIROTA / D2-WORKFLOWS / V1.0`  
**Owner:** Kaushalendra  
**Work Package:** WP2 — Department Workflows (All 8 Required Workflows)  
**Phase:** 2 of 6 — **Build**  
**Date:** 25 December 2026  

> **Global Rules Across All 8 Workflows:**
> 1. Every departmental approval, NOC, or sanction is a **human authority gate** — never automatic software approval.
> 2. Test, probe, synthetic, and unverified records are **excluded** from statutory/official reports.
> 3. Missing/unverified context triggers **fail-closed hold/abstention** (`DRAFT_INCOMPLETE`, `BLOCKED_PENDING_PERMISSION`, or `ABSTAIN`).

---

## WF-01: Village Water Security & Water Budgeting
- **Trigger:** Start of seasonal water-security planning cycle or officer request.
- **Actors:** Village Data Coordinator / Field Officer (Maker), Technical/Block Officer (Reviewer), Competent Approving Authority (Approver).
- **Inputs:** Source inventory (wells, ponds, tanks, streams), domestic/livestock/crop demand, seasonal rainfall (`Annapurna/AIAIC` or IMD), official boundary ref.
- **Outputs:** Approved Village Water-Budget Report + Gap Register.
- **Exceptions:** Missing rainfall/demand data → `DRAFT_INCOMPLETE` (blocks approval); conflicting source figures → flagged for officer reconciliation (no silent overwrite).
- **Hand-off:** Approved budget feeds `WF-02` (Watershed planning) and `WF-08` (Programme reporting).

```mermaid
flowchart LR
    A["Intake:<br/>Sources, Demand & Rainfall"] --> B{"Complete &<br/>Provenance Tagged?"}
    B -- "No" --> C["DRAFT_INCOMPLETE<br/>(Flag Gaps → Assign Field Check)"]
    C --> A
    B -- "Yes" --> D["Calculate Balance<br/>(Label Data Classes)"]
    D --> E["Officer Review<br/>(Units, Conflicts, Season)"]
    E --> F{"Human Approval Gate"}
    F -- "Return" --> A
    F -- "Approve" --> G["Approved Report<br/>(Feeds WF-02 & WF-08)"]
```

---

## WF-02: Watershed / Catchment Planning
- **Trigger:** Approved village water budget or catchment assessment mandate.
- **Actors:** GIS/Watershed Technical Officer, Field Validator, Departmental Approving Officer.
- **Inputs:** Official watershed boundary (`BharatMala`/Survey Authority), terrain/DEM & drainage layers, field validation observations, ecological/forest constraints (`VANA/FIN`).
- **Outputs:** Field-validated catchment map, candidate treatment locations, constraint register.
- **Exceptions:** Unconfirmed boundary (`AUTHORITY_PENDING`) → planning marked `PRELIMINARY_UNCONFIRMED`; protected/forest overlap → routed for Forest Dept. clearance check.
- **Hand-off:** Approved candidate sites feed `WF-03` (asset check), `WF-07` (field execution), and `WF-08`.

```mermaid
flowchart LR
    A["Load Official Boundary,<br/>Terrain & Drainage"] --> B{"Boundary<br/>Authoritative?"}
    B -- "No" --> C["PRELIMINARY_UNCONFIRMED<br/>(Log to D4 Register)"]
    B -- "Yes" --> D["Field Validation &<br/>Constraint Overlay"]
    D --> E["Propose Candidate<br/>Treatments"]
    E --> F{"Human Review &<br/>Forest/Eco Clearance Gate"}
    F -- "Return" --> D
    F -- "Approve" --> G["Validated Catchment Plan"]
```

---

## WF-03: Water Assets Inventory & Lifecycle
- **Trigger:** Onboarding existing structures, inspection cycle, or prior-work reconciliation.
- **Actors:** Field Officer (Inspector), Asset-Owning Dept. (Owner), Maintenance Reviewer.
- **Inputs:** Structure identity (`asset_id`), type (check dam/weir/pond/bund/tank/well), GPS, ownership proof, physical condition, prior-work records, inspection/maintenance log.
- **Outputs:** Verified Water-Asset Register with maintenance history.
- **Exceptions:** Duplicate `asset_id` → rejected; missing ownership proof → `OWNERSHIP_PENDING` (blocks sanction of works on that asset).
- **Hand-off:** Links to `WF-04` (if reservoir) and `WF-07` (maintenance tasks).

```mermaid
flowchart LR
    A["Register / Inspect<br/>Water Structure"] --> B{"Unique ID &<br/>Ownership Proof?"}
    B -- "No" --> C["OWNERSHIP_PENDING /<br/>Duplicate Rejected"]
    B -- "Yes" --> D["Record Condition &<br/>Prior Works"]
    D --> E["Officer Verification"]
    E --> F{"Maintenance<br/>Required?"}
    F -- "Yes" --> G["Trigger WF-07<br/>Maintenance Task"]
    F -- "No" --> H["Updated Asset Register"]
```

---

## WF-04: Reservoir & Sediment Assessment *(Hard Bathymetry Gate)*
- **Trigger:** Formal survey request for a confirmed reservoir.
- **Actors:** Requesting Officer, Reservoir Owner/Operator (Permission Gate), Survey Team, Technical QA Reviewer, Statutory Authority.
- **Inputs:** Reservoir ID, owner permission/NOC ref, raw bathymetry file + CRS/datum + survey date + calibration evidence + SHA-256 hash, sediment sampling IDs.
- **Outputs:** `QA_APPROVED` Bathymetry & Sediment Assessment Report *(or explicit blocked status)*.
- **Exceptions:** Missing permission → `BLOCKED_PENDING_PERMISSION`. Missing/rejected bathymetry or QA → **HARD GATE: `sediment_volume_m3 = NULL` (no volume claim allowed)**.
- **Hand-off:** Approved survey report unlocks sediment-volume reporting in `WF-08` and lab analysis in `WF-06`.

```mermaid
flowchart LR
    A["Survey Request<br/>(Reservoir ID)"] --> B{"Owner Permission /<br/>NOC Confirmed?"}
    B -- "No" --> C["BLOCKED_PENDING_PERMISSION"]
    B -- "Yes" --> D["Bathymetry & Sampling<br/>Evidence Intake"]
    D --> E["Technical QA Review<br/>(CRS, Calibration, Hash)"]
    E --> F{"QA_APPROVED?"}
    F -- "No" --> G["HARD GATE:<br/>Block Sediment-Volume Claim"]
    F -- "Yes" --> H["Approved Survey Report<br/>(Volume + Uncertainty Allowed)"]
```

---

## WF-05: Groundwater Monitoring
- **Trigger:** Scheduled pre-/post-monsoon monitoring or external GSDA dataset ingestion.
- **Actors:** Groundwater Officer / Field Officer, Data Steward, Reviewing Officer.
- **Inputs:** `station_id`, `measurement_date`, `season`, `value`, `unit` (`m bgl`), `source` (e.g., GSDA), `quality_flag`.
- **Outputs:** Validated time-series groundwater dataset & seasonal trend view.
- **Exceptions:** Missing unit/season/date → rejected (`HTTP 400`); outlier/suspect reading → quarantined with `QUALITY_FLAG_REVIEW` (never deleted silently).
- **Hand-off:** Feeds `WF-01` (water budget), `WF-08` (outcomes), and `TTG` trend analysis (`MODELLED` label).

```mermaid
flowchart LR
    A["Station Reading /<br/>GSDA Ingestion"] --> B{"Date, Season, Unit<br/>& Source Valid?"}
    B -- "No" --> C["Rejected (400)<br/>Log Error"]
    B -- "Yes" --> D{"Quality Flag /<br/>Anomaly Check"}
    D -- "Suspect" --> E["Quarantine for<br/>Officer Review"]
    D -- "Valid" --> F["Store OBSERVED<br/>Time-Series"]
    F --> G["Seasonal Trend View<br/>(Feeds WF-01 & WF-08)"]
```

---

## WF-06: Soil, Sediment & Restoration Suitability
- **Trigger:** Field sample collection for soil quality, sediment characterization, or restoration planning.
- **Actors:** Field Collector, Accredited Lab (Test Result), Ecological/Restoration Reviewer, Approving Authority.
- **Inputs:** `sample_id`, collection GPS/time, chain-of-custody transfers, lab report (`LABORATORY_TESTED`), ecological constraints (`VANA/FIN`).
- **Outputs:** Suitability Review Status (`SUITABLE_FOR_REVIEW`, `RESTRICTED`, `REJECTED`).
- **Exceptions:** Broken chain of custody → `QA_REJECTED` (blocks suitability); sensitive ecological zone → `RESTRICTED` (requires Forest/competent clearance). **Never auto-recommends excavation, desilting, or sediment reuse.**
- **Hand-off:** Approved restoration plan feeds `WF-07` (field execution).

```mermaid
flowchart LR
    A["Collect Sample<br/>(ID + GPS + Time)"] --> B["Chain-of-Custody<br/>Tracking"]
    B --> C{"Intact Chain &<br/>Valid Lab Report?"}
    C -- "No" --> D["QA_REJECTED<br/>(Block Suitability Claim)"]
    C -- "Yes" --> E["Ecological Constraint<br/>& Suitability Review"]
    E --> F{"Human Authority<br/>Approval Gate"}
    F -- "Restrict / Reject" --> G["RESTRICTED / REJECTED"]
    F -- "Approve" --> H["Approved for WF-07<br/>Restoration Execution"]
```

---

## WF-07: Field Execution & Evidence Closure
- **Trigger:** Approved work item, maintenance alert, or verification assignment.
- **Actors:** Assigning Officer, Field Agent (`FIELD_AGENT`), Reviewing Officer (`FOREST_OFFICER` / Dept. Officer).
- **Inputs:** `task_id`, assignee, target GPS, geotagged observation, photo evidence (with SHA-256 hash), timestamp, remarks.
- **Outputs:** Verified field execution record, closure status, and maintenance schedule entry.
- **Exceptions:** Offline submission → queued (`PENDING_SYNC` → `SYNCHRONIZED`/`FAILED`); unverified GPS (`gnss_status: NOT_VERIFIED`) → flagged, never upgraded to `VERIFIED`; unauthorized role → `403`.
- **Hand-off:** Closed tasks update `WF-03` (asset history) and `WF-08` (programme progress).

```mermaid
flowchart LR
    A["Assign Field Task<br/>(Approved Work)"] --> B["Field Submission<br/>(GPS + Time + Photo Hash)"]
    B --> C{"Auth & Schema<br/>Valid?"}
    C -- "No" --> D["401/403 or<br/>400 Validation Error"]
    C -- "Yes" --> E["Officer Review<br/>(Evidence & GPS Check)"]
    E --> F{"Accepted?"}
    F -- "Rework" --> B
    F -- "Accept" --> G["CLOSED + Maintenance<br/>& Audit Logged"]
```

---

## WF-08: Programme & GR-Aligned Reporting
- **Trigger:** Monthly/seasonal/annual reporting cadence, audit request, or SETU PMC checkpoint.
- **Actors:** Reporting Officer, Programme Lead, Independent Auditor / Pratik.
- **Inputs:** Approved work register (`WF-01` to `WF-07`), scheme mapping, progress metrics, QA status, outcome indicators (`D6`).
- **Outputs:** Statutory/GR-aligned report package with **evidence-completeness score** and full provenance lineage.
- **Exceptions:** Missing evidence links → flagged `INCOMPLETE_EVIDENCE` (never silently filled); test/probe/sample/unverified records **strictly excluded** (`F03`).
- **Hand-off:** Published to competent departments, MahaMitra/MITRA, and SETU PMC.

```mermaid
flowchart LR
    A["Pull Approved Records<br/>(Exclude Test/Probe/Draft)"] --> B["Map Works to<br/>Schemes & Indicators"]
    B --> C["Evidence-Completeness<br/>& Data-Class Check"]
    C --> D{"Complete &<br/>Consistent?"}
    D -- "Gaps Found" --> E["Flag INCOMPLETE_EVIDENCE<br/>(List Missing Refs)"]
    D -- "Yes" --> F["Officer Sign-Off"]
    F --> G["Publish GR-Aligned<br/>Report + Audit Trail"]
```
