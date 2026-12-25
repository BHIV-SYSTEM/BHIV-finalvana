# Phase 1: Learn — Capability Reuse & Gap List

**Document ID:** `BHIV / JSA3.0 / MAVAL-SHIROTA / REUSE-GAP / V1.0`  
**Owner:** Kaushalendra  
**Rule:** *No duplicated capability may be specified where an existing BHIV capability can be reused.*

---

## 1. Reuse vs. Gap Matrix

| Capability / Platform | Existing Status (Verified from Repo Evidence) | Reusable Components | Key Gaps for Shirota–Maval Pilot |
| :--- | :---: | :--- | :--- |
| **VANA / FIN** (`BHIV-finalvana`) | **PARTIALLY VERIFIED (Local)** / Production **HOLD** | • MasterDB observation & official forest-cover APIs (`F01–F07` fixed locally)<br>• 4-role server-side RBAC (`ADMIN`, `FIELD_AGENT`, `FOREST_OFFICER`, `FOREST_DWELLER`)<br>• Fail-closed `ABSTAIN` logic (`MAVAL_FINAL_PAYLOAD.json`)<br>• 4 TTG simulation scenarios (`watershed`, `plantation_restoration`, `fire_intervention`, `mangrove_intervention`)<br>• Grounded Ask VANA text chat (`en/hi/mr/gu`) & Vanni-TTS (`en/hi/mr`)<br>• Sensitive-species coordinate masking | • Production deployment & Pratik independent retest pending<br>• STT returns HTTP 501; Gujarati TTS weights missing<br>• TTV returns HTTP 503 (`BLOCKED` — provider/key unset)<br>• Shirota-specific baseline & live sensor feeds absent<br>• 18 vs 19 table discrepancy noted in baseline test report |
| **Annapurna** *(Candidate: `bhiv-AIAIC_farmers-Backend`)* | **PENDING CONFIRMATION** | • Maharashtra GSDA groundwater reports (`GWDI-2023.pdf`, `GWDI-Oct2025.pdf`, `GWRE-State-Report-2022-23_compressed.pdf`)<br>• CWC reservoir weekly CSVs (`reservoir-prep/`)<br>• Surface-water, rainfall, river/canal/reservoir discharge, suspended sediment CSVs (`surface-water-prep/`)<br>• Soil moisture CSVs (`soil-moisture-prep/`)<br>• Deterministic provenance & `uncalibrated: true` honesty invariant (`AQIAIC_MDU_REQUIREMENTS.md`) | • Programme confirmation required: is AIAIC = Annapurna?<br>• No Maval/Shirota-specific taluka hydrogeological PDF found (visible named talukas: Baramati, Purandar, Tasgaon)<br>• Live integration contract with VANA not yet wired |
| **BharatMala** (`bhiv-marine-intelligence-Backend`) | **PROTOTYPE-GRADE** / Federation Contract **FOR APPROVAL** | • `EPSG:4326` GeoJSON baseline (`10` rivers, `5` NWs, `20` infra nodes, flood-risk overlay)<br>• Provenance guide & validation block (`spatial_truth_export.json`)<br>• RS256 Bearer federation contract (`BHARATMALA_FEDERATION_CONTRACT.md`) | • Missing **reservoirs** (distinct from dams), **watersheds**, **wetlands**, **floodplains**, and **administrative boundaries**<br>• Coordinates are approximate (not surveyed shapefiles)<br>• Live upstream URL & credentials unconfirmed |
| **BIQOS** (`BHIV-BIQOS-main`) | **VERIFIED LIVE (Discovery)** / External VANA Retrieval **BLOCKED** | • Read-only capability inventory & census reconciliation<br>• MASTERDB `:30308` discovery/BCAES catalog<br>• VANA local manifest & validation adapter (`/api/biqos/*`) | • VANA external MASTERDB status is `REGISTERED_NOT_RETRIEVABLE`<br>• Upstream MDU certification & BCAES registration pending<br>• Centralized IAM/SSO not yet deployed |
| **TANTRA** (`bhiv-main-TANTRA-Gated-Bridge-Infrastructure`) | **LOCAL / PENDING** | • Gated bridge, execution contracts, replay persistence, InsightFlow observability contracts | • `vana_agent` onboarding in `agent_configs.json` is `PENDING`<br>• MANTRA/YANTRA/VAJRA live endpoints not wired<br>• Bucket live sealing uses `OFFLINE_FALLBACK` in VANA |
| **MDU** (Parakosha) | **BLOCKED (Timeout / Schema Mismatch)** | • Authoritative canonical schema & provenance governance role<br>• Reference proposal pattern (`PROPOSAL_TO_MDU_LEGAL_SCHEMA.md` in BIQOS; `AQIAIC_MDU_REQUIREMENTS.md` in AIAIC) | • Schema mismatch (`knowledge_object_id` vs `event_id + dataset_id`)<br>• Live read timeout & pending joint validation<br>• Shirota–Maval domain terms not yet submitted to MDU |
| **Mitra** | **PARTIAL (Reference Tests Only)** | • Signed citizen-message delivery verification pattern in `bhiv-AIAIC_farmers-Backend` | • Conversational/statutory boundary must remain read-only decision support (not source of truth or decision-maker)<br>• Live JSA 3.0 MITRA governance role requires `SRC-01` (GR) confirmation |

---

## 2. Explicit "Do Not Duplicate" Decisions

1. Do **not** build a separate VANA geospatial layer for national rivers/waterways — request watershed/reservoir extensions through **BharatMala** contracts.
2. Do **not** create a local canonical schema registry — submit Shirota–Maval entities/terms to **MDU**.
3. Do **not** build a shadow approval engine or parallel evidence store — use departmental human authority gates and **Bucket / MASTERDB / TANTRA** when live.
4. Do **not** create a separate rainfall/groundwater/soil-moisture ingestion stack if **AIAIC/Annapurna** is confirmed as the owner.
