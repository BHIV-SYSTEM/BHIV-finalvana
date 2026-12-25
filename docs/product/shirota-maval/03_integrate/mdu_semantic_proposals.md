# Phase 3: Integrate — Formal Proposal to MDU (Canonical Semantics)

**Document ID:** `BHIV / JSA3.0 / MAVAL-SHIROTA / MDU-PROPOSAL / V1.0`  
**From:** Kaushalendra (Product & Departmental Workflow Owner — Shirota–Maval Pilot)  
**To:** MDU Team (Nupur / Harsha)  
**Status:** `SUBMITTED FOR REVIEW — NOT A LOCAL CANONICAL SCHEMA`  

> **Governance Note:** Per BHIV ecosystem authority rules, MDU owns canonical schemas, ontology, and provenance semantics. This document requests MDU review and canonicalization of the entities and invariants needed by the Shirota–Maval JSA 3.0 pilot — following the existing precedent of `PROPOSAL_TO_MDU_LEGAL_SCHEMA.md` (`BHIV-BIQOS-main`) and `AQIAIC_MDU_REQUIREMENTS.md` (`bhiv-AIAIC_farmers-Backend`).

---

## 1. Entities Proposed for Canonical Treatment

1. `VillageWaterBudget` (`village_code`, `season`, `year`, `boundary_ref`, `source_refs[]`, `demand_inputs[]`, `data_class`, `approval_status`, `approver_id`)
2. `WatershedCatchment` (`watershed_id`, `crs`, `boundary_source`, `area_ha`, `authority_status`, `vintage`)
3. `WaterAsset` (`asset_id`, `asset_type`, `owner_authority`, `gps_coords`, `condition_state`, `prior_works[]`, `last_inspection_at`) — *distinct from `dam`; supports `reservoir` explicitly*
4. `ReservoirBathymetrySurvey` (`survey_id`, `reservoir_id`, `owner_permission_ref`, `survey_date`, `datum_crs`, `raw_artifact_hash`, `qa_status`, `qa_reviewer_id`, `sediment_volume_m3` nullable hard-gated)
5. `GroundwaterObservation` (`station_id`, `measurement_date`, `season`, `value`, `unit`, `source`, `quality_flag`)
6. `SoilSedimentSample` (`sample_id`, `collection_gps`, `chain_of_custody[]`, `lab_id`, `lab_result`, `ecological_constraints`, `suitability_status`, `approval_status`)
7. `FieldExecutionTask` (`task_id`, `assignee_id`, `location_gps`, `gnss_status`, `photo_hash[]`, `submitted_at`, `officer_review_status`, `closure_evidence_ref`)
8. `ProgrammeWorkRecord` (`work_id`, `scheme_code`, `approval_ref`, `budget_status`, `progress_state`, `evidence_completeness_flag`, `outcome_indicator_refs[]`)

---

## 2. Mandatory Semantic Invariants Requested
- **`data_class` enum:** `OBSERVED | SURVEYED | LABORATORY_TESTED | MODELLED | PREDICTED | SIMULATED | OFFICIALLY_CERTIFIED | DEMO_SAMPLE_UNVERIFIED | UNAVAILABLE`
- **Verification states (`F02`):** `CAPTURED | VALIDATED | PROVENANCE_CHECKED | INTEGRITY_CHECKED | CALIBRATED | QA_APPROVED | VERIFIED | OFFICIALLY_CERTIFIED` (plus hold/reject states: `DRAFT_INCOMPLETE`, `QA_REJECTED`, `BLOCKED_PENDING_PERMISSION`, `ABSTAIN`, `RETURNED_FOR_CORRECTION`).
- **Hard gate on `ReservoirBathymetrySurvey.sediment_volume_m3`:** Must remain `null` / rejected unless `qa_status == "QA_APPROVED"` and `raw_artifact_hash` + `owner_permission_ref` are present.
- **No silent overwrites on conflicts:** Preserve competing records with lineage references and route to human review.
- **Sensitive data tag:** Protect species locations, enforcement data, and personal/community info (`public_unmasked: false` by default).

---

## 3. Decisions Requested from MDU
1. Confirm schema format & registry workflow (JSON Schema draft 2020-12 / Avro / Parakosha API).
2. Resolve the existing provenance envelope mismatch (`knowledge_object_id` + `lineage_reference` vs. append-only `event_id` + `dataset_id`).
3. Confirm whether existing `PlantObservation` / `bhiv.aqiaic` schemas (`AIAIC`) and VANA `v2.2` observation contract can be reused directly without introducing new envelopes.
