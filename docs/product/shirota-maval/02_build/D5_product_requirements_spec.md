# D5 — Product Requirements Specification (PRS) (`WP5`)

**Document ID:** `BHIV / JSA3.0 / MAVAL-SHIROTA / D5-PRS / V1.0`  
**Owner:** Kaushalendra  
**Work Package:** WP5 — Product Requirements  
**Phase:** 2 of 6 — **Build**  
**Date:** 25 December 2026  

---

## 1. User Roles & Access Rules (Aligned with VANA 4-Role RBAC + Departmental Gates)

| Role | View Dashboards / Reports | Submit Field Evidence | Review / QA Records | Approve Statutory / Official Actions | View Sensitive Species Coords |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`ADMIN`** (System Admin) | Yes | Yes | Technical checks only *(not statutory policy)* | Only if designated competent authority | Yes (`UNMASKED`) |
| **`FIELD_AGENT`** (Field Officer) | Scoped to assigned tasks | **Yes** (`POST /observations`) | No | No (`403`) | No (`MASKED`) |
| **`FOREST_OFFICER` / Dept. Officer** | Yes (official + review queues) | No (`403` on raw write) | **Yes** (QA/review states) | **Yes** *(human gate only, scoped to dept.)* | Yes (`UNMASKED`) |
| **`FOREST_DWELLER` / Community** | Public/community read-only view | No (`403`) | No | No (`403`) | No (`MASKED`) |
| **`AUDITOR` / Pratik (Independent QA)** | Read-only + audit/lineage evidence | Test env only | Read-only verification | No | Scoped by clearance |

> **UI Hygiene Rule:** Internal orchestration, service mesh, Bucket/Core signals, and raw debug payloads are **hidden** from all departmental UI views.

---

## 2. Screen, Form & Report Inventory

| ID | Screen / Form / Report | Type | Linked Workflow | Primary Inputs / Fields | Mandatory Validation Rules |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **SCR-01** | **Pilot Overview & Readiness Dashboard** | Screen | `WF-01`–`08` | Study area selector, data-class badges, station status (`historical` / `connected` / `deployed`), validation register summary | Never show synthetic/stale data as `LIVE` (`F05`); keep counts reconciled (`F01`). |
| **FRM-01** | **Village Water-Budget Form** | Form | `WF-01` | `village_code`, `season`, `year`, `boundary_ref`, `sources[]`, `demand_inputs[]`, `rainfall_ref`, `data_gaps[]` | Reject empty `boundary_ref` or `source_refs`; allow saving as `DRAFT_INCOMPLETE`, block promotion to `READY_FOR_REVIEW`. |
| **SCR-02** | **Watershed & GIS Layer Workspace** | Screen | `WF-02` | Official boundary, terrain/drainage, forest constraints, candidate treatments, legend with `CRS`, `source`, `vintage` | Display `PRELIMINARY_UNCONFIRMED` banner if boundary not authoritative; do **not** show unverified polygons as legal boundaries. |
| **FRM-02** | **Water-Asset Inventory & Inspection Form** | Form | `WF-03` | `asset_id`, `asset_type`, `owner_authority`, `gps_lat/lon`, `condition_state`, `prior_works[]`, `ownership_doc_ref` | Reject duplicate `asset_id`; validate lat/lon range; flag `OWNERSHIP_PENDING` if `ownership_doc_ref` missing. |
| **FRM-03** | **Reservoir Bathymetry & Survey Intake Form** | Form | `WF-04` | `survey_id`, `reservoir_id`, `permission_doc_ref`, `survey_date`, `datum_crs`, `raw_bathymetry_file`, `sha256_hash`, `calibration_ref` | **Hard Gate:** `sediment_volume_m3` field stays disabled/`NULL` unless `qa_status = QA_APPROVED`. Missing permission forces `BLOCKED_PENDING_PERMISSION`. |
| **FRM-04** | **Groundwater Observation Form / Importer** | Form | `WF-05` | `station_id`, `measurement_date`, `season`, `value`, `unit` (`m bgl`), `source`, `quality_flag` | Reject missing `unit`, `season`, or invalid date (`HTTP 400`); quarantine outliers rather than deleting. |
| **FRM-05** | **Soil / Sediment Sample & Chain-of-Custody Form** | Form | `WF-06` | `sample_id`, `collection_gps`, `collected_at`, `custody_transfers[]`, `lab_id`, `lab_result_ref`, `ecological_constraints` | Broken chain of custody forces `QA_REJECTED` and blocks suitability approval. |
| **FRM-06** | **Field Execution & Geotagged Evidence Form** | Form | `WF-07` | `task_id`, `gps_lat/lon`, `gnss_status`, `captured_at`, `photo_files[]`, `photo_sha256[]`, `remarks`, `offline_sync_state` | Pre-submit client validation + server-side auth (`401/403`); preserve `NOT_VERIFIED` GNSS honestly. |
| **SCR-03** | **Officer Review & Approval Queue** | Screen | `WF-01`–`08` | Selected record ID, evidence preview, lineage, conflicts, approve/return/reject buttons, mandatory comment | **Selected-record binding (`F07`):** read-only navigation causes **zero** mutation or execution. Approval requires explicit human action + rationale. |
| **RPT-01** | **GR-Aligned Statutory Programme Report** | Report | `WF-08` | Approved works, scheme mapping, evidence completeness, outcome indicators, data-class breakdown, approval refs | Exclude `DRAFT`, `TEST`, `PROBE`, `DEMO_SAMPLE_UNVERIFIED`, and `QA_REJECTED` rows (`F03`). |
| **SCR-04** | **Ask VANA / Mitra Workspace** | Screen | All | Natural-language query (`en/hi/mr/gu`), citations, data-class tags, write confirmation modal | Read-only decision support only; never auto-approve; abstain when authoritative data missing. |

---

## 3. Authoritative Status Transitions

```mermaid
stateDiagram-v2
    [*] --> DRAFT_INCOMPLETE
    DRAFT_INCOMPLETE --> CAPTURED: Mandatory fields entered
    CAPTURED --> VALIDATED: Schema, CRS, unit & arithmetic checks pass
    VALIDATED --> UNDER_REVIEW: Officer opens review queue
    UNDER_REVIEW --> QA_REJECTED: Evidence/calibration/custody failed
    UNDER_REVIEW --> RETURNED_FOR_CORRECTION: Minor fixes needed
    RETURNED_FOR_CORRECTION --> CAPTURED: Resubmitted
    UNDER_REVIEW --> QA_APPROVED: Technical QA sign-off (human gate)
    QA_APPROVED --> OFFICIALLY_CERTIFIED: Statutory authority approval + ref doc
    CAPTURED --> BLOCKED_PENDING_PERMISSION: Missing NOC / owner permission
    QA_APPROVED --> ABSTAIN: Unverified context / insufficient evidence
```

---

## 4. Mandatory Audit Events
Every state change and security event must log: `event_id`, `timestamp_utc`, `actor_id`, `actor_role`, `entity_type`, `entity_id`, `previous_state`, `new_state`, `source_ref` / `artifact_hash`, `reason`, and `trace_id`:
- `RECORD_CREATED`, `RECORD_VALIDATED`, `VALIDATION_FAILED`, `CONFLICT_FLAGGED`
- `QA_APPROVED`, `QA_REJECTED`, `RETURNED_FOR_CORRECTION`
- `STATUTORY_APPROVED`, `PERMISSION_BLOCKED`
- `ACCESS_DENIED_401`, `ACCESS_DENIED_403`, `SENSITIVE_COORDS_MASKED`
- `SEDIMENT_VOLUME_BLOCKED` (attempt to read/export volume before `QA_APPROVED`)
- `REPORT_EXPORTED` (with record inclusion/exclusion counts)

---

## 5. Non-Functional Requirements (NFRs)
- **Security:** Fail-closed server-side RBAC (`401`/`403`) on all write, approval, and sensitive-read endpoints; mask sensitive species coordinates for non-privileged roles.
- **Data Integrity:** Deterministic SHA-256 hashing of attached raw evidence (photos, bathymetry, lab PDFs); idempotent submissions (`Idempotency-Key` returning `200 IDEMPOTENT_REPLAY` or `409 IDEMPOTENCY_CONFLICT`).
- **Offline Field Support:** Explicit queue states (`PENDING_SYNC`, `SYNCHRONIZED`, `FAILED`) with conflict detection on reconnect.
- **Provenance & Honesty:** Every displayed figure exposes `data_class`, `source`, `timestamp`, and (for predicted/simulated values) `model_version`, `assumptions`, and `uncertainty`.
- **Availability & Auditability:** Clear error/loading/empty states; no silent fallback to mock or hardcoded records.
- **Accessibility & Language:** Departmental UI supports simple Forest/Watershed terminology in English, Hindi, Marathi (pilot alignment with VANA Ask VANA).
