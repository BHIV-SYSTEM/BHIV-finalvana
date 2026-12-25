# Phase 4: Test — Defect & Clarification Log

**Document ID:** `BHIV / JSA3.0 / MAVAL-SHIROTA / P4-CLARIFICATIONS / V1.0`  
**Owner:** Kaushalendra / Pratik  
**Phase:** 4 of 6 — **Test**  
**Date:** 25 December 2026  

---

## 1. Open Product Clarifications & Pre-Implementation Findings

| ID | Type | Severity | Linked Item | Description | Owner | Status |
| :--- | :--- | :---: | :--- | :--- | :--- | :---: |
| **CLR-01** | Missing Source | **HIGH** | `D1`, `SRC-01` | Official JSA 3.0 GR PDF missing — `GR-TBD-01..10` cannot be finalized to exact statutory clauses. | Programme Lead / MahaMitra | `OPEN` |
| **CLR-02** | Missing Source | **HIGH** | `D4`, `SRC-02` | Shirota–Maval Draft DPR missing — pilot boundary, eligibility, reservoir owner, and quantum feasibility unconfirmed. | Programme Lead / DPR Author | `OPEN` |
| **CLR-03** | Scope Clarification | **HIGH** | `SRC-04`, `D3` | Confirm whether `bhiv-AIAIC_farmers-Backend` is the official repo for **Annapurna**. | Ecosystem / Product Lead | `OPEN` |
| **CLR-04** | Team Assignment | **HIGH** | `D3`, `D7` | Backend / Data / Deployment owner for VANA/FIN team is `TBD` (Pritesh Patra excluded per PDF Sec. 8). | VANA/FIN Team Lead | `OPEN` |
| **CLR-05** | Existing Repo Defect | **MEDIUM** | `VANA_P0_DEFECT_REGISTER.md` | Local `vana_api.db` had 18 tables vs expected 19 in baseline `test_cloud_db_hardening.py`. Verify before Shirota implementation. | TBD Backend Owner | `OPEN` |
| **CLR-06** | Upstream Blocker | **MEDIUM** | `P3`, `MDU` | MDU live read timeout & `knowledge_object_id` vs `event_id + dataset_id` mismatch. | MDU Team (Nupur / Harsha) | `OPEN` |
| **CLR-07** | Upstream Blocker | **MEDIUM** | `P3`, `BharatMala` | Missing watershed, reservoir (distinct from dam), wetland, floodplain, and admin boundary layers. | BharatMala Owner | `OPEN` |
| **CLR-08** | Feature Gap | **LOW** | `SCR-04`, `Ask VANA` | STT returns HTTP `501` (no Whisper/ASR deployed); Gujarati offline TTS weights missing. | Aman Pal | `OPEN` |
| **CLR-09** | Prod Acceptance Hold | **HIGH** | `VANA_3DAY_ACCEPTANCE_AND_VISIBILITY_MATRIX.md` | VANA Day 1 `F01–F07` fixes are local only; independent retest on controlled-test VM still pending. | Pratik | `OPEN` |

---

## 2. Walkthrough Execution Log Template *(For Pratik & Engineering)*

| Run Date | Test ID | Environment / Build | Tester | Actual Result | Pass / Fail / Blocked | Evidence Link / Trace ID |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| *Pending* | `SM-TC-01`–`14` | *Controlled test VM (post-build)* | Pratik | *Not yet executed — product-definition stage* | `NOT_RUN` | *TBD* |
