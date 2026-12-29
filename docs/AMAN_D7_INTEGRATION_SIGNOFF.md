# Aman D7 Integration Sign-off Package

- **Date:** 29 December 2026
- **Status:** `DRAFT FOR REVIEW — NOT APPROVED OR SIGNED`
- **Repository base:** `e9602c4` (`main`)
**Purpose:** Evidence package for the designated technical and product reviewers. This document does not forge or imply another person's approval.

## 1. Verified Implementation Inventory

| Capability | Local implementation and evidence | Verdict |
| :--- | :--- | :--- |
| Typed contracts / service inventory | `backend/intelligence_contracts.py`, `backend/intelligence_service.py`; service and model manifest contract version `1.0.0`, Gujarat catalog `gujarat-phase4-v1.0`. | Local contract verified by focused tests. |
| Predictive intelligence | Seven baseline predictive models on `POST /api/intelligence/predict`; output includes model version, input fingerprint, assumptions, uncertainty and limitations. | Local heuristics verified. Inputs are caller-supplied (`USER_SUPPLIED_PARAMETERS`); `live_telemetry_connected` is false. The models are not based on live authorized telemetry. The Gujarat state mangrove trend path uses the local seeded official ISFR state record and fails closed when it is unavailable. |
| TTG simulation | `POST /api/intelligence/simulate`, model version `1.0.0`; scenarios: watershed, plantation restoration, fire intervention and mangrove intervention. | Four local deterministic branches verified; output is `SIMULATED`, not an observed or guaranteed outcome. |
| BIQOS adapter | Local manifest, MDU-envelope validation, cross-product alignment and consumer-output adapter, contract version `1.0.0`. | Local checks verified. Sensitive-coordinate masking is tested for Admin, Forest Officer, Field Agent and Forest Dweller. No external BIQOS invocation verified. |
| MASTERDB | Local Group 1 API/SQLite path and temporary-database Ask VANA trace. | Local behavior verified only. External `:30308` host, authentication and dataset retrieval are not configured in this checkout. |
| TANTRA | Local contract/status declarations only. | Blocked: no accessible onboarding configuration, approval or live execution trace. |
| MDU | Local validator and semantic proposal. | External canonical schema remains blocked; proposal is not canonical. Reported schema mismatch and timeout could not be reproduced without an authorized API contract/access. |
| Bucket | `backend/bucket_client.py` and `seal_incident_to_bucket`; failures now disclose `LOCAL_HASH_ONLY` or `UPLOAD_UNCONFIRMED` rather than success-shaped fallback. The API returns a structured HTTP 502 when Bucket rejects a request. | Local failure/forwarding/API tests pass. No authorized live endpoint, upload, retrieval, stable remote reference or duplicate-upload semantics verified. |
| Mitra / Ask VANA | Authenticated `POST /api/ask-vana`, local English trace `GJ-P4-ASK-ec64dbfa4208`; tests exercise English, Hindi and Gujarati Ask VANA requests. Marathi is covered in separate localization tests, not an Ask VANA end-to-end trace. | Local API path verified. Production deployment was not available. |
| BharatMala | Local read-only consumer contract only. | Blocked: approved contract and authoritative watershed/reservoir layers unavailable. |
| Annapurna | No confirmed system binding or live interface available. | Pending product-owner confirmation, authorized source data and interface. |
| Niyantran Kendra | No approved interface contract or operational link available. | Blocked. |
| Pravah | Local proxy/configuration and contract references only. | Live telemetry/correlation linkage not verified. |
| Nagarpranali/community provenance | Local response includes trace/source metadata; lifecycle replay is generated in memory. | Partial: no verified community data feed or durable audit persistence. |
| BUG-006 UI handlers | Both named handlers exist. Local browser test switched all Phase 3 panes and submitted Ask VANA with stubbed auth/API responses. | Local UI wiring passes; production ReferenceError reports remain unverified without deployed app/logs. |
| STT | Sentinel `/v1/stt/transcribe` explicitly returns HTTP 501; no ASR implementation/model is present. | Not implemented; no actual audio transcription verified. |
| Gujarati TTS | UI disables Gujarati; current offline language/model mapping does not provide Gujarati weights. | Not implemented; no Gujarati audio generated. |

## 2. API / Event Contract Versions

| Contract | Version / status |
| :--- | :--- |
| Intelligence and provenance service | `1.0.0` |
| Gujarat intelligence catalog | `gujarat-phase4-v1.0` |
| BIQOS local adapter | `1.0.0` |
| Nagarpranali local contract | `1.0.0` |
| Group 3 observation contract | `2.2` |
| Bucket envelope | `1.0.0`; remote API response and retrieval contract remain unverified |
| TANTRA, MDU, BharatMala, Annapurna, Niyantran Kendra, Pravah | No approved live contract version verified in this checkout |

The local Ask VANA route returned source references and a trace ID, but no request ID/event reference. The separate local BIQOS call had a different trace ID; there is no shared end-to-end correlation. See [AMAN_END_TO_END_TRACE_REPORT.md](./AMAN_END_TO_END_TRACE_REPORT.md).

## 3. Automated and Browser Verification

- Targeted Python integration/regression suite: **78 passed** across 10 relevant test modules.
- Frontend `node --check app.js`: passed.
- Frontend voice-player tests: **3 passed**.
- Local browser: Phase 3 tabs and Ask VANA callback worked with test-only authentication and mocked API responses. This is frontend verification, not production or backend verification.
- Bucket duplicate-upload behavior, remote retrieval, STT audio, Gujarati audio and external-service requests were not verified.

## 4. Outstanding External Blockers

1. **BIQOS / external MASTERDB:** provide the complete approved service URL, authentication contract/credential provisioning, and MDU/BCAES registration approval.
2. **TANTRA:** complete authorized `vana_agent` onboarding and provide an approved permitted/forbidden workflow test contract.
3. **BharatMala:** obtain approved contract and authoritative Shirota–Maval layers with CRS, resolution and vintage.
4. **MDU:** provide canonical API/schema contract and resolve the provenance-field/version mismatch with the MDU owner.
5. **Annapurna:** obtain owner confirmation and authorized Maval-specific agricultural/groundwater data/interface.
6. **Bucket:** provide the authorized API host, upload/retrieval contract, stable evidence reference and idempotency semantics.
7. **Production BUG-006:** provide a reachable deployed environment and browser/backend logs to verify the historical error reports.
8. **STT / Gujarati TTS:** provide an approved ASR endpoint/model and compatible Gujarati TTS weights, then verify generated/transcribed media.
9. **Niyantran Kendra / Pravah:** provide approved interface/event contracts and a traceable runtime endpoint.

No external credentials, onboarding approval, source layers, or reviewer sign-offs were present in the inspected workspace. No canonical MDU definitions were changed and no missing geographic or voice data was fabricated.

## 5. Submission and Approval State

- Base commit inspected: `e9602c4` (`main`).
- Follow-up implementation and documentation changes are local working-tree changes at this draft stage.
- No remote push or pull request was made; authorization to submit to a shared branch was not established.
- Reviewer approvals and acknowledgements remain `PENDING`; this package is prepared for review, not a completed D7 sign-off.
