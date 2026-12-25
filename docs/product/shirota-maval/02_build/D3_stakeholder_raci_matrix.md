# D3 — Stakeholder Register & Responsibility (RACI) Matrix (`WP3`)

**Document ID:** `BHIV / JSA3.0 / MAVAL-SHIROTA / D3-STAKEHOLDER-RACI / V1.0`  
**Owner:** Kaushalendra  
**Work Package:** WP3 — Stakeholders  
**Phase:** 2 of 6 — **Build**  
**Date:** 25 December 2026  

> **No Assumed Approvals Notice:** Listing a department, officer, or asset owner below does **not** imply their approval, NOC, or data-sharing consent has been granted. All external authorities remain `PENDING_CONFIRMATION`.
> **Team Boundary Notice (PDF Sec. 8):** **Pritesh Patra is NOT part of this team assignment.** Backend / Data / Deployment ownership remains **`TBD — to be confirmed by the VANA/FIN team`**.

---

## 1. Stakeholder Register

| SH-ID | Stakeholder / Role | Organisation / Team | Interest / Responsibility | Decision Authority | Confirmation Status |
| :--- | :--- | :--- | :--- | :--- | :---: |
| **SH-01** | **Kaushalendra** | BHIV Product | Product & Departmental Workflow Owner (`D1–D7`) | Owns product/workflow specs (not statutory policy or engineering code) | `CONFIRMED` |
| **SH-02** | **Rhugved** | BHIV Engineering | Frontend / GIS experience implementation | Technical UI/GIS implementation | `CONFIRMED` |
| **SH-03** | **Aman Pal** | BHIV Engineering | Intelligence & Integration (predict, TTG, voice, BIQOS contracts) | Technical integration architecture (not departmental approvals) | `CONFIRMED` |
| **SH-04** | **Pratik** | BHIV Independent QA | Independent testing, acceptance evidence & release verdict | Independent verification & pass/fail verdict | `CONFIRMED` |
| **SH-05** | **Backend / Data / Deployment Owner** | VANA/FIN Team | APIs, DB, RBAC, ingestion, deployment & recovery *(NOT Pritesh Patra)* | Technical backend/deployment | `TBD — PENDING CONFIRMATION` |
| **SH-06** | **MahaMitra / MITRA** | Govt. of Maharashtra | JSA 3.0 programme coordination, pilot eligibility, governance guidance | Programme eligibility & guidance | `PENDING_CONFIRMATION` |
| **SH-07** | **Competent Dept. Approving Authority** | District / State Dept. (Water/Agri/Forest) | Statutory sanctions, NOCs, work approvals, official reports | **Sole human approval gate** for departmental actions | `PENDING_CONFIRMATION` |
| **SH-08** | **Reservoir Owner / Operator** | Irrigation / Water Resources Dept. *(TBD)* | Reservoir ownership, access permission, bathymetry survey approval | Survey permission & asset ownership confirmation | `PENDING_CONFIRMATION` |
| **SH-09** | **Forest Department** | Maharashtra Forest Dept. | Forest boundary, ecology, protected species & restoration clearances | Forest-land intervention clearance | `PENDING_CONFIRMATION` |
| **SH-10** | **GSDA** | Groundwater Surveys & Dev. Agency | Authoritative groundwater station data & hydrogeological reports | Groundwater data authority | `PENDING_CONFIRMATION` |
| **SH-11** | **Field Officers & Asset Inspectors** | Block / Village Level | Geotagged observations, source/asset inventory, photo evidence | Field data capture (`FIELD_AGENT` role) | `PENDING_CONFIRMATION` |
| **SH-12** | **Gram Panchayat / Local Community** | Shirota–Maval Villages | Local water-security context, community inputs, grievance feedback | Local consultation / participation | `PENDING_CONFIRMATION` |
| **SH-13** | **MDU / BIQOS / TANTRA / BharatMala / Annapurna Owners** | BHIV Shared Platform Teams | Canonical schemas (MDU), capability discovery (BIQOS), execution (TANTRA), GIS (BharatMala), agri/water (Annapurna/AIAIC) | Respective platform governance & contracts | `PENDING_CONFIRMATION` |

---

## 2. RACI Matrix (Product-Definition & Pilot Workflows)

*Legend: **R** = Responsible (does the work), **A** = Accountable (final sign-off), **C** = Consulted, **I** = Informed.*

| Activity / Workflow | Kaushalendra (`SH-01`) | Rhugved (`SH-02`) | Aman (`SH-03`) | Pratik (`SH-04`) | Backend Owner (`SH-05 TBD`) | MahaMitra / Dept. (`SH-06/07`) | Asset / Reservoir Owner (`SH-08`) | MDU / Platform Owners (`SH-13`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| GR traceability (`D1`) | **R / A** | I | C | C | I | **C** *(source)* | I | I |
| Departmental workflows & PRS (`D2`, `D5`) | **R / A** | C | C | C | C | **C** | C | C |
| Shirota boundary, eligibility & NOC confirmation (`D4`) | **R** | I | I | I | I | **A** | **A** *(asset)* | I |
| Canonical schema / semantic proposals (MDU) | **R** | I | C | I | C | I | I | **A** *(MDU)* |
| Reservoir survey permission & QA approval (`WF-04`) | I | I | I | I | I | **C** | **A / R** | I |
| Departmental work sanction & official sign-off | I | I | I | I | I | **A / R** | C | I |
| UI / GIS / Frontend implementation | C | **R / A** | C | I | C | I | I | I |
| Intelligence, TTG & BIQOS contract integration | C | C | **R / A** | I | C | I | I | C |
| Backend API, RBAC, DB & ingestion | C | C | C | I | **R / A** | I | I | C |
| Independent acceptance testing & verdict | C | I | I | **R / A** | C | I | I | I |
| Engineering handover pack (`D7`) | **R / A** | C *(ack)* | C *(ack)* | C *(ack)* | C *(ack)* | I | I | I |
