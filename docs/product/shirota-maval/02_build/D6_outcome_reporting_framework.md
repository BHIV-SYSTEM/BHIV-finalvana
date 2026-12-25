# D6 — Outcome Measurement & GR-Aligned Reporting Framework (`WP6`)

**Document ID:** `BHIV / JSA3.0 / MAVAL-SHIROTA / D6-OUTCOMES / V1.0`  
**Owner:** Kaushalendra  
**Work Package:** WP6 — Outcomes  
**Phase:** 2 of 6 — **Build**  
**Date:** 25 December 2026  

> **Attribution Guardrail:** **No** recharge, storage gain, groundwater rise, carbon benefit, or crop-yield improvement may be claimed without **validated baseline + repeated post-intervention measurement**. Weather/rainfall variance and confounding external factors must always be disclosed in attribution limits.

---

## 1. Outcome Indicators & Reporting Matrix

| IND-ID | Indicator | Unit | Baseline Source | Reporting Frequency | Responsible Department | Verification Method | Attribution Limits & Guardrails |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **IND-01** | **Evidence-Complete Approved Works** | `%` (count / total) | Programme work register (`WF-08`) | Monthly / PMC checkpoint | Programme / Reporting Officer | Automated completeness check + audit of linked evidence hashes | Measures administrative completeness, **not** hydrological impact. |
| **IND-02** | **Village Water-Budget Coverage** | `%` of pilot villages | `WF-01` approved budgets | Seasonal (pre-/post-monsoon) | Block / Watershed Officer | Signed `APPROVED` water-budget records | Requires official village list from `SRC-01`/`SRC-02`. |
| **IND-03** | **Verified Water-Asset Condition** | Count by condition class | `WF-03` asset register | Semi-annual + post-monsoon | Asset-Owning Dept. / Irrigation | Geotagged inspection evidence + officer review | Unverified ownership assets counted separately (`OWNERSHIP_PENDING`). |
| **IND-04** | **Reservoir Sediment Volume Status** | `m³` *(only when approved)* / status count | `WF-04` `QA_APPROVED` bathymetry survey | Per approved survey cycle | Reservoir Owner / Technical QA | Approved survey report + datum/CRS + QA sign-off | **Must display `UNAVAILABLE` unless `QA_APPROVED` bathymetry exists.** |
| **IND-05** | **Groundwater Level Change (SWL)** | `m bgl` (delta vs baseline) | GSDA station series (`WF-05`) | Seasonal (pre-/post-monsoon) | GSDA (`SH-10`) | Station reading + `quality_flag` + multi-year comparison | Affected by monsoon rainfall & pumping; cannot attribute solely to works without control analysis. |
| **IND-06** | **Soil / Sediment Suitability Clearance** | Count (`SUITABLE` / `RESTRICTED` / `REJECTED`) | Accredited lab reports (`WF-06`) | Per sampling batch | Soil / Forest / Restoration Dept. | Intact chain of custody + lab report hash + officer sign-off | Lab suitability ≠ approval for excavation/reuse without statutory NOC. |
| **IND-07** | **Field Execution Closure Rate** | `%` closed with verified evidence | `WF-07` execution tasks | Monthly | Field / Reviewing Officer | Geotagged photo hash + officer acceptance | Offline pending tasks excluded from closed count. |
| **IND-08** | **Ecological / Restoration Area Status** | `ha` by verification class | `VANA/FIN` baseline + field monitoring | Annual / seasonal | Forest Dept. (`SH-09`) | Repeated field/satellite observation (`OBSERVED`/`SURVEYED`) | **Carbon stock ≠ sequestration**; never claim sequestration without repeated MRV measurements. |
| **IND-09** | **Seasonal Crop / Water-Demand Context** | `ha` / `mm` / seasonal index | Annapurna / AIAIC *(pending confirmation)* | Seasonal | Agriculture Dept. | Authoritative agri/IMD records | Crop-yield gains cannot be claimed without controlled before/after data. |

---

## 2. Standard GR-Aligned Reporting Cadence
- **SETU PMC Checkpoints:** Progress summary covering completed artefacts, evidence links, blockers, decisions required, dependency owner, and next milestone.
- **Monthly Operational Pack:** `IND-01`, `IND-07`, open defects/exceptions, `PENDING_PERMISSION` / `QA_REJECTED` items.
- **Seasonal (Pre- & Post-Monsoon) Pack:** `IND-02`, `IND-03`, `IND-05`, `IND-09` with explicit rainfall context and before/after baseline comparison.
- **Annual / Audit Pack:** Full verified register (`IND-01`–`IND-09`), excluding all `DRAFT`, `TEST`, `PROBE`, `DEMO_SAMPLE_UNVERIFIED`, and `QA_REJECTED` records.
