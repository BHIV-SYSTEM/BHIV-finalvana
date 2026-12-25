# Phase 1: Learn — Departmental Glossary & Proposed MDU Terms

**Document ID:** `BHIV / JSA3.0 / MAVAL-SHIROTA / GLOSSARY-MDU / V1.0`  
**Owner:** Kaushalendra  
**Governance Note:** *Terms below are **proposals for MDU review**, NOT local canonical schemas. MDU (Nupur / Harsha) retains sole authority over canonical schema definitions, ontology, and provenance semantics.*

---

## 1. Data-Class & Trust Semantics (Non-Negotiable Distinctions)

| Term | Definition | Permitted Statutory Use? |
| :--- | :--- | :---: |
| **`OBSERVED`** | Directly recorded field or calibrated instrument reading with source, timestamp, and coordinates. | Only after officer/QA validation |
| **`SURVEYED`** | Authoritative engineering/bathymetric/topographic survey backed by approved survey report and datum/CRS. | Yes *(when `QA_APPROVED`)* |
| **`LABORATORY_TESTED`** | Result returned by an accredited lab with linked `sample_id` and intact chain of custody. | Yes *(when `QA_APPROVED`)* |
| **`MODELLED` / `PREDICTED`** | Output of a mathematical, ML, or heuristic model; must carry `model_id`, `version`, `horizon`, `uncertainty`, and `limitations`. | Decision support only (never as confirmed event) |
| **`SIMULATED`** | Parameterised what-if scenario run (e.g., TTG baseline-vs-intervention); must carry `run_id`, `inputs`, `assumptions`, `uncertainty`. | Decision support only |
| **`OFFICIALLY_CERTIFIED`** | Signed/approved record issued by a competent statutory authority (e.g., GR, NOC, approved DPR). | Yes |
| **`DEMO_SAMPLE_UNVERIFIED`** | Placeholder/test/probe/synthetic record used for demos or verification. | **Never** in statutory/official reports |
| **`UNAVAILABLE`** | Authoritative data is missing or not yet ingested. | Display honestly as unavailable |

---

## 2. Verification Lifecycle States (Aligned with VANA `F02`)

`CAPTURED` → `VALIDATED` (schema/arithmetic/CRS check) → `PROVENANCE_CHECKED` / `INTEGRITY_CHECKED` (checksum/lineage) → `CALIBRATED` (device/instrument evidence only) → `QA_APPROVED` / `VERIFIED` (human authority review) → `OFFICIALLY_CERTIFIED` (statutory approval).

*Rejection / Hold states:* `DRAFT_INCOMPLETE`, `QA_REJECTED`, `BLOCKED_PENDING_PERMISSION`, `ABSTAIN` (fail-closed when evidence threshold is not met), `RETURNED_FOR_CORRECTION`.

---

## 3. Proposed Domain Entities for MDU Canonical Review

| Proposed Entity / Term | Departmental Meaning | Minimum Required Metadata / Provenance | Open MDU Review Question |
| :--- | :--- | :--- | :--- |
| **`VillageWaterBudget`** | Seasonal supply-vs-demand balance for a village/catchment under JSA 3.0. | `village_code`, `season`, `year`, `boundary_ref`, `source_refs[]`, `demand_inputs[]`, `data_class`, `approval_status`, `approver_id` | Align with JSA 3.0 GR format once `SRC-01` is provided. |
| **`WatershedCatchment`** | Official watershed/sub-catchment polygon with terrain, drainage, and treatment constraints. | `watershed_id`, `crs` (`EPSG:4326`), `boundary_source`, `area_ha`, `authority_status`, `vintage` | Should BharatMala publish this canonical polygon? |
| **`WaterAsset`** | Existing water structure (check dam, weir, pond, tank, bund, well) with ownership and condition. | `asset_id`, `asset_type`, `owner_authority`, `gps_coords`, `condition_state`, `prior_works[]`, `last_inspection_at` | Distinguish `reservoir` from `dam` (gap noted in BharatMala). |
| **`ReservoirBathymetrySurvey`** | Survey request + raw bathymetry + QA review record governing sediment-volume claims. | `survey_id`, `reservoir_id`, `owner_permission_ref`, `survey_date`, `datum_crs`, `raw_artifact_hash`, `qa_status`, `qa_reviewer_id`, `sediment_volume_m3` *(null unless `qa_status=QA_APPROVED`)* | Confirm hard-gate schema constraint in MDU. |
| **`GroundwaterObservation`** | Monitoring well/station reading with seasonality and quality flag. | `station_id`, `measurement_date`, `season` (pre/post-monsoon), `value`, `unit` (`m bgl`), `source` (e.g., GSDA), `quality_flag` | Reconcile with GSDA PDF reports (`GWDI-2023`, `GWDI-Oct2025`). |
| **`SoilSedimentSample`** | Physical sample tracked from field collection through lab testing to suitability review. | `sample_id`, `collection_gps`, `chain_of_custody[]`, `lab_id`, `lab_result`, `ecological_constraints`, `suitability_status`, `approval_status` | Ensure no unapproved sediment-reuse recommendations. |
| **`FieldExecutionTask`** | Assigned departmental action with geotagged field evidence, review, and closure. | `task_id`, `assignee_id`, `location_gps`, `photo_hash[]`, `submitted_at`, `officer_review_status`, `closure_evidence_ref` | Confirm alignment with VANA `POST /observations` v2.2 contract. |
| **`ProgrammeWorkRecord`** | Approved JSA 3.0 work item linked to scheme mapping, progress, QA, and outcomes. | `work_id`, `scheme_code`, `approval_ref`, `budget_status`, `progress_state`, `evidence_completeness_flag`, `outcome_indicator_refs[]` | Separate mandatory GR fields from BHIV enhancements. |

---

## 4. Scientific Guardrails (Preserved Across All Phases)

- **Carbon stock ≠ sequestration** (no verified sequestration without repeated defensible MRV measurements).
- **Wildlife occurrence ≠ population abundance**.
- **Fire detection ≠ verified incident**.
- **Prediction / simulation ≠ confirmed outcome**.
- **Sediment-volume claim requires approved bathymetry + QA evidence**.
- **Mitra / AI assistant ≠ source of truth or statutory decision-maker**.
