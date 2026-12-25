# Phase 5: Document — Decision Log, Assumptions & Risk Register

**Document ID:** `BHIV / JSA3.0 / MAVAL-SHIROTA / P5-DECISIONS-RISKS / V1.0`  
**Owner:** Kaushalendra  
**Phase:** 5 of 6 — **Document**  
**Date:** 25 December 2026  

---

## 1. Decision Log

| DEC-ID | Date | Decision | Rationale | Decided By | Status |
| :--- | :--- | :--- | :--- | :--- | :---: |
| **DEC-01** | 2026-12-25 | Use `GR-TBD-01..10` placeholders in `D1` instead of inventing GR clauses. | Official JSA 3.0 GR (`SRC-01`) is not present in workspace repos; zero-fabrication policy. | Kaushalendra | `ACTIVE` |
| **DEC-02** | 2026-12-25 | Do **not** silently equate `bhiv-AIAIC_farmers-Backend` with **Annapurna**. | Overlaps strongly with agri/water/groundwater scope, but requires formal owner confirmation. | Kaushalendra | `ACTIVE` |
| **DEC-03** | 2026-12-25 | Do **not** assign Pritesh Patra to Backend / Data / Deployment. | Explicit instruction in Task Assignment PDF Section 8. | Task Authority | `ACTIVE` |
| **DEC-04** | 2026-12-25 | Enforce hard gate: `sediment_volume_m3` remains `NULL`/blocked until `QA_APPROVED` bathymetry survey exists. | Prevents unsupported sediment-volume or desilting claims (`WF-04`). | Task Authority | `ACTIVE` |
| **DEC-05** | 2026-12-25 | Submit domain terms as proposals to **MDU** rather than creating local canonical schemas. | BHIV anti-parallel mandate; MDU retains sole canonical schema ownership. | BHIV Governance | `ACTIVE` |
| **DEC-06** | 2026-12-25 | Keep all departmental approvals as **human authority gates**; Mitra/AI remains read-only decision support. | Statutory accountability cannot be delegated to software or AI. | Task Authority | `ACTIVE` |

---

## 2. Key Risk Register

| RISK-ID | Risk | Likelihood | Impact | Mitigation / Contingency | Owner |
| :--- | :--- | :---: | :---: | :--- | :--- |
| **RSK-01** | Missing JSA 3.0 GR & Draft DPR delays statutory alignment (`D1`, `D4`). | High | High | Keep placeholders explicitly flagged; reconcile immediately upon receipt of `SRC-01` & `SRC-02`. | Programme Lead / Kaushalendra |
| **RSK-02** | Unconfirmed pilot boundary (`MV-Z01` vs official Shirota–Maval polygon) causes wrong geography. | Medium | High | Display `PRELIMINARY_UNCONFIRMED` banner; block statutory sanction until signed boundary ingested. | Survey / District / BharatMala |
| **RSK-03** | Reservoir/sediment claims made without owner NOC or approved bathymetry. | Medium | Critical | Hard software gate (`BLOCKED_PENDING_PERMISSION`, `sediment_volume_m3 = NULL` until `QA_APPROVED`). | Reservoir Owner / Backend |
| **RSK-04** | Unassigned Backend/Data/Deployment owner delays engineering pickup after handover. | High | High | Escalate immediately to VANA/FIN Team Lead before Phase 6 sign-off (`VAL-10`). | VANA/FIN Team Lead |
| **RSK-05** | Upstream BIQOS/TANTRA/MDU/BharatMala timeouts block live cross-product E2E. | High | Medium | Design workflows with explicit `BLOCKED` / `OFFLINE_FALLBACK` transparency; avoid mock-as-live. | Platform Owners / Aman Pal |
| **RSK-06** | Existing VANA production `HOLD` (local-only `F01–F07` fixes) carried into pilot. | Medium | High | Require controlled-test VM deployment and Pratik's independent retest before live pilot claims. | Pratik / TBD Backend Owner |
