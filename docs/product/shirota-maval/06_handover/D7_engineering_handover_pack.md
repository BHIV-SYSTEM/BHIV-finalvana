# D7 — Engineering Handover Pack (`Phase 6`)

**Document ID:** `BHIV / JSA3.0 / MAVAL-SHIROTA / D7-HANDOVER / V1.0`  
**Owner:** Kaushalendra (Product & Departmental Workflow Owner)  
**Phase:** 6 of 6 — **Handover**  
**Date:** 25 December 2026  

> **Definition of Done Verification:** Every requirement has a unique ID, source/rationale, owner, priority, and testable acceptance criterion. Observed/surveyed/lab-tested/modelled/simulated/certified values are separated. Assumptions & unknowns remain visible. No duplicated capabilities or shadow approvals are specified. Engineering & Pratik can test without verbal interpretation.

---

## 1. Prioritised Engineering Backlog (Post-Definition)

| Priority | Backlog ID | Item | Linked Spec / Tests | Target Owner |
| :---: | :--- | :--- | :--- | :--- |
| **P0** | **BL-01** | Close VANA Day 1 `F01–F07` independent retest on controlled-test VM + investigate 18 vs 19 DB table baseline discrepancy | `VANA_P0_DEFECT_REGISTER.md`, `CLR-05`, `CLR-09` | TBD Backend Owner + Pratik |
| **P0** | **BL-02** | Obtain & ingest official `SRC-01` (JSA 3.0 GR), `SRC-02` (Shirota–Maval DPR), authoritative boundary, reservoir owner & NOC docs | `D1`, `D4` (`VAL-01..06`) | Programme Lead / MahaMitra / Kaushalendra |
| **P0** | **BL-03** | Implement **Reservoir Survey Hard Gate** (`BLOCKED_PENDING_PERMISSION` + `sediment_volume_m3 = NULL` until `QA_APPROVED` bathymetry & hash) | `WF-04`, `FRM-03`, `SM-TC-02`, `SM-TC-03` | TBD Backend Owner + Rhugved |
| **P1** | **BL-04** | Implement Village Water-Budget (`FRM-01`), Water-Asset Inventory (`FRM-02`), Groundwater (`FRM-04`), and Soil/Custody (`FRM-05`) forms & validations | `D2`, `D5`, `SM-TC-01`, `SM-TC-04..06` | TBD Backend Owner + Rhugved |
| **P1** | **BL-05** | Build/harden Officer Review & Approval Queue (`SCR-03`) with strict selected-record binding (no read-only mutation) & `RPT-01` statutory filter | `D5`, `SM-TC-09`, `SM-TC-10` | Rhugved + TBD Backend Owner |
| **P1** | **BL-06** | Complete offline queue state machine (`PENDING_SYNC` / `SYNCHRONIZED` / `FAILED`) & WebCrypto SHA-256 photo hashing in `FRM-06` | `WF-07`, `D5 NFR`, `SM-TC-14` | Rhugved + TBD Backend Owner |
| **P2** | **BL-07** | Submit & resolve MDU canonical schema proposal (`mdu_semantic_proposals.md`) + `knowledge_object_id` vs `event_id + dataset_id` mismatch | `P3`, `CLR-06` | MDU Team + Aman Pal |
| **P2** | **BL-08** | Wire live BharatMala watershed/reservoir layers & Annapurna/AIAIC Maval GSDA extract once owners confirm contracts | `P3`, `DEP-03`, `DEP-05`, `DEP-06` | BharatMala / Annapurna / Aman Pal |
| **P2** | **BL-09** | Deploy Whisper/ASR STT engine + Gujarati TTS weights for `SCR-04` (`Ask VANA / Mitra`) | `CLR-08`, `SM-TC-12` | Aman Pal |

---

## 2. API & Data Needs Summary
- **Reuse existing VANA APIs:** `POST /observations` (v2.2), `GET /official/forest-cover`, `POST /api/intelligence/simulate`, `POST /api/ask-vana`, `GET /api/biqos/consumer-output/{area_id}`.
- **New/extended contracts needed (for TBD Backend Owner + MDU):**
  - Village water-budget CRUD + approval transition API
  - Water-asset registry (distinct `reservoir` type)
  - Reservoir bathymetry survey intake + hard-gated QA approval endpoint
  - Groundwater observation import & quality-flag queue
  - Soil/sediment sample & chain-of-custody ledger
  - Statutory `RPT-01` export with record inclusion/exclusion audit counts

---

## 3. Unresolved Questions Carried Into Handover
1. Official **JSA 3.0 GR** (`SRC-01`) and **Shirota–Maval Draft DPR** (`SRC-02`).
2. Confirmation whether **`bhiv-AIAIC_farmers-Backend`** = **Annapurna** (`SRC-04`).
3. Named **Backend / Data / Deployment Owner** (`SH-05` — **Pritesh Patra is NOT part of this assignment**).
4. Official Shirota–Maval boundary overlap with existing `MV-Z01` (`18.718, 73.473`).
5. Reservoir owner/operator, prior works, NOCs, and Maval-specific GSDA monitoring station extract.

---

## 4. Handover Acknowledgement Table

| Receiving Owner | Role | Scope Received | Acknowledgement Status |
| :--- | :--- | :--- | :---: |
| **Kaushalendra** | Product & Departmental Workflow Owner | Package authored (`D1–D7`, `V1.0`) | `SUBMITTED` |
| **Rhugved** | Frontend / GIS | `D2`, `D5` (`SCR-01..04`, `FRM-01..06`, `RPT-01`), UI guardrails | `PENDING_ACK` |
| **Aman Pal** | Intelligence & Integration | `P3` integration contracts, MDU proposal, TTG/Mitra boundaries | `PENDING_ACK` |
| **Pratik** | Independent Testing | `P4` traceable test cases (`SM-TC-01..14`) & clarification log | `PENDING_ACK` |
| **TBD Backend / Data Owner** | VANA/FIN Team *(NOT Pritesh Patra)* | `D5` APIs, RBAC, hard gates, audit events & `BL-01..06` | `OWNER_TBD` |
