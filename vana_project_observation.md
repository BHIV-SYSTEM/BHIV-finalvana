# VANA Project — Five-Group Architecture Audit (for Aman)

## Executive Summary

The local VANA source tree contains components for Groups 1–5, but the supplied architecture overview overstated what the local tests prove. The verified data flow is **Group 3 → Group 1 → Group 2 → Group 4 → Group 5**: Group 3 produces a sensor observation, Group 1 validates and persists its canonical record, Group 2 resolves context, Group 4 applies the governed execution gate, and Group 5 displays the resulting lineage.

The local Group 1/Group 4/frontend end-to-end suite passes. A separate cross-group identity fixture check is incomplete because its Group 2 context-result artifact is missing. This is artifact-level verification, not proof that all five groups are live and operational.

## Group Responsibilities and Verified Boundaries

### Group 1 — Foundation and Canonical Records

- The MasterDB API exposes observation ingestion and retrieval and assigns a `canonical_record_id`.
- Observation and raw-artifact metadata are persisted by the Group 1 implementation.
- Relevant code: `backend/group1-masterdb/api/main.py`, `backend/group1-masterdb/api/persistence.py`.

### Group 2 — Context and Decision

- Group 2 context resolution is represented by local integration code and external Niyantran configuration.
- `start_local.py` does not launch the Group 2 service; local dashboard configuration points to the external Group 2 URL by default.
- Fail-closed context behavior is present in the local integration code, but the external service’s live availability and contract are not verified by the local Phase 5 suite.
- Relevant code: `backend/group4-workflow-runtime/group2Context.js`, `frontend/group5-lineage-dashboard/vana-control-center/server.py`.

### Group 3 — Sensor Intake and Provenance

- The Group 3 contract and semantic validators check observation identity, provenance consistency, timestamps, and SHA-256 checksum fields.
- A SHA-256 checksum supports byte-integrity checking; it does not, by itself, authenticate the sensor or prove that the source is genuine.
- Group 3 is an observation producer/contract boundary, not a service launched by `start_local.py`.
- Relevant code: `backend/group3-sensor-contracts/` and `backend/group1-masterdb/api/validation.py`.

### Group 4 — Governed Execution

- The local `/vana/execute` runtime enforces fail-closed `ABSTAIN`/`noop` handling for unverified context or calibration and writes a governance audit record.
- The local implementation does not establish that a ruling came from a live, authoritative Group 2 service in every execution path; local end-to-end tests are not proof of an external Group 2 contract.
- Relevant code: `backend/unified_auth_runtime.py`.

### Group 5 — Lineage Visualization

- The frontend and gateway expose Group 1, Group 2, and Group 4 routes and render their observation and governance data.
- The lineage viewer runs the chain in order: it stops before Group 2 if Group 1 has no canonical record, and stops before Group 4 if Group 2 is unavailable or invalid. The full decision chain is therefore sequential, not concurrent.
- Relevant code: `frontend/group5-lineage-dashboard/vana-control-center/vana-lineage-viewer-1.html`, `server.py`.

## Verification Evidence

| Check | Result | Scope and limitation |
|---|---|---|
| `python -m pytest -q tests/test_phase5_e2e_complete_workflow.py` | **7 passed** | Exercises the local Group 1 MasterDB, Group 4/Auth runtime, and frontend. It does not exercise a live Group 2 service or a deployed five-group pipeline. |
| `python test_identity_survival.py` from `backend/group3-sensor-contracts/group3-vana-integration/integration` | **21/23 checks passed** | The Group 2 context-result artifact `handoff_bundle/4_contextual_result_group2.json` is missing, so the test cannot verify that artifact’s observation ID. Other identity, measurement, provenance, and synthetic-marking checks pass. This is a static-artifact check, not a live integration test. |

The local tree does not contain a test named `test_vana_cross_group_lineage.py`. The closest runtime suite is `tests/test_phase5_e2e_complete_workflow.py`; the identity-survival script checks saved artifacts across group boundaries.

## Corrections to the Supplied Overview

1. Correct the pipeline order from `Group 1 → Group 2 → Group 3 → Group 4 → Group 5` to **`Group 3 → Group 1 → Group 2 → Group 4 → Group 5`**.
2. Do not describe the local tests as proving a complete live Group 1–4 chain: the Phase 5 suite excludes Group 2, and the saved-artifact identity check is missing a Group 2 result.
3. Do not characterize SHA-256 alone as proof against spoofing or as cryptographic authentication.
4. Describe Group 5’s governed decision flow as sequential and fail-closed, rather than concurrent.

## Outstanding Blockers

- The Group 2 context-result artifact required by the identity-survival check must be supplied from a genuine Group 2 run; it must not be fabricated.
- Live Group 2 availability and the external service contract remain outside local test coverage.
- The existing local test results do not establish deployment health, real sensor authenticity, or live end-to-end operation across all five groups.
