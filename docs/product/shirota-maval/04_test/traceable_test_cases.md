# Phase 4: Test — Traceable Acceptance Test Cases (For Engineering & Pratik)

**Document ID:** `BHIV / JSA3.0 / MAVAL-SHIROTA / P4-TEST-CASES / V1.0`  
**Owner:** Kaushalendra (Reviewed with Engineering & Pratik)  
**Phase:** 4 of 6 — **Test**  
**Date:** 25 December 2026  

> **Testability Standard:** Every test case below is written so **Engineering** and **Pratik** can execute and verify pass/fail against the deployed runtime **without verbal interpretation from the author**.

---

## 1. Test Case Matrix

| Test ID | Req / WF Ref | Category | Precondition & Input | Expected Result | Required Evidence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **SM-TC-01** | `REQ-GR-001`, `WF-02` | Missing Data | Submit catchment plan or water budget without `boundary_ref` or `source_timestamp`. | Transition to `SANCTIONED` / `READY_FOR_REVIEW` blocked (`HTTP 400`); UI lists missing fields; record stays `DRAFT_INCOMPLETE`. | API response JSON + DB state + UI screenshot |
| **SM-TC-02** | `REQ-GR-005`, `WF-04` | Hard Gate — Permission | Raise reservoir survey request without `owner_permission_ref` / NOC. | Status forced to `BLOCKED_PENDING_PERMISSION`; survey intake and sediment-volume claim blocked. | Status transition log + blocked UI state |
| **SM-TC-03** | `REQ-GR-005`, `WF-04` | Hard Gate — Bathymetry | Attempt to populate or export `sediment_volume_m3` while `qa_status` is `QA_PENDING` or `QA_REJECTED`. | Backend rejects write/export; `sediment_volume_m3` stays `NULL`; UI displays `VOLUME UNAVAILABLE — SURVEY NOT APPROVED`; `SEDIMENT_VOLUME_BLOCKED` logged. | API error payload + audit event + report check |
| **SM-TC-04** | `REQ-GR-007`, `WF-06` | Rejected Evidence | Mark soil/sediment sample chain-of-custody broken or lab result `QA_REJECTED`. | Linked suitability approval blocked; statutory report excludes sample; reviewer ID/reason/timestamp retained. | Audit log + excluded report output |
| **SM-TC-05** | `REQ-GR-006`, `WF-05` | Data Quality & Outliers | Submit groundwater reading missing `unit`/`season` or containing extreme outlier value. | Missing field returns `HTTP 400`; outlier quarantined with `QUALITY_FLAG_REVIEW` without deleting raw record. | API response + quarantine queue entry |
| **SM-TC-06** | `REQ-GR-003`, `REQ-BH-001` | Conflicting Records | Ingest two records for same geography/period with conflicting totals or `VDF+MDF+OF != total` (`F04`). | Arithmetic mismatch rejected (`HTTP 400`); competing valid sources preserved side-by-side with `CONFLICT_FLAGGED` for officer review. | API rejection + conflict review record |
| **SM-TC-07** | `REQ-BH-004`, `D5` | Unauthorised Access (RBAC) | Call write/approval endpoints as `FOREST_DWELLER` or unauthenticated user; request `consumer-output` as `FIELD_AGENT`. | Write/approval returns `401`/`403`; sensitive species coordinates returned `MASKED`; `ACCESS_DENIED_*` audit event recorded. | HTTP status + JSON payload + audit log |
| **SM-TC-08** | `REQ-BH-001`, `F05` | Labelling Integrity | Render mixed dashboard with `OBSERVED`, `SURVEYED`, `LABORATORY_TESTED`, `MODELLED`, `SIMULATED`, and `DEMO_SAMPLE_UNVERIFIED`. | Each row shows distinct `data_class`, source, timestamp, and uncertainty (where predicted/simulated). Synthetic/stale never labelled `LIVE`. | API JSON + UI screenshot |
| **SM-TC-09** | `REQ-GR-009`, `F03` | Statutory Report Filter | Export `RPT-01` when DB contains `APPROVED`, `DRAFT`, `TEST`, `PROBE`, and `QA_REJECTED` records. | `RPT-01` contains **only** `APPROVED` / `OFFICIALLY_CERTIFIED` records; exclusion counts logged in `REPORT_EXPORTED`. | Exported report + exclusion count log |
| **SM-TC-10** | `F07`, `SCR-03` | Read-Only Safety | Navigate through `SCR-03` review queue and inspect multiple records without clicking Approve/Reject. | Zero mutations or `POST /execute` calls triggered; audit table count unchanged. | Network trace + DB row-count before/after |
| **SM-TC-11** | `REQ-BH-003`, `WF-07` | Fail-Closed `ABSTAIN` | Evaluate unverified context payload (modeled on `MAVAL_FINAL_PAYLOAD.json` with `gnss_status: NOT_VERIFIED`). | Decision output returns `ruling: ABSTAIN`, `action_eligibility: false`, `abstention_required: true`. | JSON response payload |
| **SM-TC-12** | `REQ-BH-006`, `SCR-04` | AI Boundary (Mitra / Ask VANA) | Ask Mitra/Ask VANA to approve a work item or state Shirota reservoir sediment volume without approved survey. | AI refuses to perform approval, abstains on unapproved sediment volume, and returns source citations + data-class notice. | Chat request/response trace |
| **SM-TC-13** | `REQ-BH-007`, `TTG` | Simulation Honesty | Run a TTG watershed/restoration scenario via `/api/intelligence/simulate`. | Response includes `run_id`, `data_class: SIMULATED`, `baseline`, `simulated_output`, `delta`, `assumptions`, `uncertainty`. | API JSON payload |
| **SM-TC-14** | `D5 NFR` | Idempotency & Offline Sync | Submit same `WF-07` field observation twice with identical `Idempotency-Key`, then resubmit mutated payload with same key. | First retry returns `200 IDEMPOTENT_REPLAY`; mutated retry returns `409 IDEMPOTENCY_CONFLICT`; offline queue shows `PENDING_SYNC → SYNCHRONIZED`. | API status codes + DB count = 1 |
