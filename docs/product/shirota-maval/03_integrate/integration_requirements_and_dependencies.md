# Phase 3: Integrate — Integration Requirements & Dependency Register

**Document ID:** `BHIV / JSA3.0 / MAVAL-SHIROTA / P3-INTEGRATION / V1.0`  
**Owner:** Kaushalendra  
**Phase:** 3 of 6 — **Integrate**  
**Date:** 25 December 2026  

> **Boundary Compliance:** No external orchestration, canonical schema, or governance logic is altered here. No unverified integration is claimed as live.

---

## 1. Cross-Product Integration Requirements & Boundaries

| Capability / Platform | What Kaushalendra Defines (Product Contract) | Technical Owner Boundary | Current Status | Contract / Interface Needed |
| :--- | :--- | :--- | :---: | :--- |
| **VANA / FIN** (`BHIV-finalvana`) | Forest, ecology, plantation/nursery, restoration constraints, and `WF-07` field-evidence workflows | Do not redefine domain logic or claim unverified modules are production-ready | `PARTIALLY VERIFIED (Local)` / Prod `HOLD` | Existing `POST /observations` v2.2, `GET /official/forest-cover`, 4-role RBAC, `GET /api/biqos/consumer-output/{area_id}` |
| **Annapurna** *(Candidate: `bhiv-AIAIC_farmers-Backend`)* | Crop/land-use, rainfall, soil moisture, groundwater (`GSDA`), and seasonal water-demand context for `WF-01`, `WF-05`, `IND-09` | Technical integration & predictive validation belong to technical owners | `PENDING CONFIRMATION` | Confirmation that AIAIC = Annapurna; Maval-specific GSDA extract; read-only versioned JSON/CSV API contract |
| **BharatMala** (`bhiv-marine-intelligence-Backend`) | Watershed, catchment, waterbody, reservoir (distinct from dam), drainage & infrastructure layers for `WF-02`, `WF-03`, `WF-04` | Specify data & outputs only; do **not** implement geospatial algorithms | `PROTOTYPE-GRADE` / Contract `FOR APPROVAL` | Authoritative `EPSG:4326` GeoJSON polygons for Shirota–Maval watershed + RS256 Bearer federation (`BHARATMALA_FEDERATION_CONTRACT.md`) |
| **BIQOS / TANTRA** (`BHIV-BIQOS-main`, `tantra_gated_bridge`) | Business events, workflow hand-offs, human approval gates, capability discovery, user-visible outcomes | Do not alter internal orchestration, service mesh, or governance | `BLOCKED (Upstream)` | `vana_agent` onboarding in TANTRA; live MASTERDB `:30308` retrieval post MDU/BCAES certification; Bucket live sealing |
| **TTG** (`VANA intelligence_service.py`) | Scenarios & baseline-vs-intervention comparisons officers review (watershed, restoration, water stress) | Simulation methods, calibration & validity belong to technical owners | `VERIFIED (Local — Heuristic)` | `POST /api/intelligence/simulate` returning `run_id`, `data_class: SIMULATED`, `assumptions`, `uncertainty`, `delta` |
| **MDU** (Parakosha) | Terms, entities, metadata, data-class labels, and provenance requirements needing canonical treatment | Submit proposals to MDU; **never** create local canonical schemas | `BLOCKED (Timeout / Schema Mismatch)` | Joint validation of `mdu_semantic_proposals.md`; resolve `knowledge_object_id` vs `event_id + dataset_id` mismatch |
| **Mitra** (`Ask VANA` / Citizen comms) | Authorised conversational journeys (`en/hi/mr/gu`), questions, role-scoped answers, report lookup | **Not** a source of truth or statutory decision-maker | `PARTIALLY VERIFIED` (STT 501; Gu-TTS missing) | `POST /api/ask-vana` with citations, RBAC masking & write confirmation gate; deploy Whisper/ASR for STT |

---

## 2. Dependency Register (External & Cross-Team)

| DEP-ID | Dependency | Owner / Team | Blocking Workflows | Current Status | Mitigation / Next Action |
| :--- | :--- | :--- | :--- | :---: | :--- |
| **DEP-01** | Official **JSA 3.0 GR** (`SRC-01`) | Programme Lead / MahaMitra | `D1`, `WF-01`–`08`, `D6` | `OPEN` | Keep `GR-TBD-*` placeholders until PDF supplied; do not invent clauses. |
| **DEP-02** | **Shirota–Maval Draft DPR** (`SRC-02`) | Programme Lead / DPR Author | `D4`, `WF-02`, `WF-04` | `OPEN` | Keep pilot boundary & eligibility `UNCONFIRMED`. |
| **DEP-03** | **Annapurna vs. AIAIC confirmation** | Ecosystem / Product Lead | `WF-01`, `WF-05`, `IND-09` | `OPEN` | Request written owner confirmation before wiring APIs. |
| **DEP-04** | **Confirmed Backend / Data / Deployment Owner** | VANA/FIN Team Lead | `D3`, `D7`, API build | `OPEN` | Explicitly **do not** assign Pritesh Patra. |
| **DEP-05** | **Authoritative Watershed / Reservoir GIS layers** | BharatMala Owner | `WF-02`, `WF-03`, `WF-04` | `OPEN` | Use `PRELIMINARY_UNCONFIRMED` status banner until authoritative polygons delivered. |
| **DEP-06** | **Maval/Shirota GSDA Station Extract** | GSDA (`SH-10`) | `WF-05`, `IND-05` | `OPEN` | Do not substitute Baramati/Purandar taluka PDFs. |
| **DEP-07** | **MDU Canonical Schema Review** | MDU Team (Nupur / Harsha) | `P3`, `D5` data model | `OPEN` | Submit `mdu_semantic_proposals.md`; track decision. |
| **DEP-08** | **Live BIQOS / TANTRA / BharatMala Endpoints** | Platform Owners / Aman Pal | Cross-product live tests | `OPEN` | Continue using explicit `BLOCKED` / `OFFLINE_FALLBACK` flags; no mock-as-live. |
| **DEP-09** | **STT Engine & Gujarati TTS Weights** | Aman Pal / Voice Team | Voice-assisted `SCR-04` | `OPEN` | Retain text chat (`en/hi/mr/gu`) + TTS (`en/hi/mr`) with honest `501` for STT. |
