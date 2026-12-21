"""
VANA BIQOS / MDU / TANTRA Contract & Provenance Adapter
=======================================================
Owner: Aman Pal (Service/API Contracts, Provenance & Intelligence Integration)

Provides governed contract validation, cross-product GIS/temporal/licence/provenance
alignment checks, versioned consumer outputs (BharatMala / NICAI), and standardized
fail-closed error envelopes — WITHOUT duplicating registries, modifying external
BIQOS/TANTRA repos, or exposing internal orchestration signals in departmental UI.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

try:
    import intelligence_service
except ImportError:
    from backend import intelligence_service

CONTRACT_VERSION = "1.0.0"

REQUIRED_MDU_FIELDS = (
    "dataset_id",
    "publisher",
    "source_url",
    "licence",
    "crs",
    "timestamp",
    "data_class",
    "provenance",
)

ALLOWED_DATA_CLASSES = {
    "OBSERVED",
    "PREDICTED",
    "SIMULATED",
    "ESTIMATED",
    "AI_GENERATED",
    "HISTORICAL",
    "SYNTHETIC",
    "UNAVAILABLE",
}


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _trace(prefix: str = "VANA-BIQOS") -> str:
    return f"{prefix}-{uuid.uuid4().hex[:12].upper()}"


def get_biqos_capability_manifest() -> Dict[str, Any]:
    """BIQOS-aligned capability discovery manifest for VANA."""
    return {
        "manifest_version": CONTRACT_VERSION,
        "capability_id": "cap-vana-forest-intelligence",
        "owner": "Aman Pal (contracts & provenance) / VANA Team",
        "repository": "BHIV-SYSTEM/BHIV-finalvana",
        "ecosystem_authority": {
            "strategy": "TMS",
            "governance": "GC",
            "schemas_and_provenance": "MDU",
            "intelligence_coordination": "BIQOS",
            "execution_governance": "TANTRA",
            "retrieval": "MASTERDB",
            "artifact_storage": "Bucket",
            "observability": "InsightFlow/Pravah",
            "accountability": "SETU PMC",
        },
        "upstream_live_status": {
            "masterdb_external": "REGISTERED_NOT_RETRIEVABLE (upstream MDU/BCAES blockers)",
            "mdu_validator": "LOCAL_CONTRACT_ADAPTER_ACTIVE",
            "tantra_core_attach": "PENDING_UPSTREAM_AGENT_ONBOARDING",
            "bharatmala_nicai_live": "PENDING_UPSTREAM_COUNTERPART_CONFIRMATION",
            "mantra_yantra_vajra": "NOT_WIRED_NO_VERIFIED_LIVE_ENDPOINTS",
        },
        "declared_datasets": [
            "DS-FSI-ISFR-2023-FOREST-COVER",
            "DS-VANA-SPATIAL-LAYERS",
            "DS-VANA-THANE-CREEK-BLUE-CARBON",
        ],
        "departmental_ui_hygiene": "Keep internal orchestration, service mesh and Bucket/Core signals out of departmental UI.",
        "timestamp": _utc_now(),
    }


def validate_mdu_envelope(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validates schema, semantics, data-class honesty, and safety invariants
    aligning with MDU canonical expectations & PDF Day 1–3 rules.
    """
    errors: List[str] = []
    warnings: List[str] = []

    if not isinstance(payload, dict):
        return {
            "valid": False,
            "trace_id": _trace(),
            "errors": ["Payload must be a JSON object."],
            "warnings": [],
            "timestamp": _utc_now(),
        }

    for field in REQUIRED_MDU_FIELDS:
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            errors.append(f"Missing required MDU metadata field: '{field}'.")

    data_class = str(payload.get("data_class") or "").strip().upper()
    if data_class and data_class not in ALLOWED_DATA_CLASSES:
        errors.append(f"Invalid data_class '{data_class}'. Allowed: {sorted(ALLOWED_DATA_CLASSES)}.")

    # Semantic honesty rule F05: synthetic/historical/benchmark must never be labelled LIVE
    status_label = str(payload.get("status") or payload.get("freshness") or "").strip().upper()
    if data_class in {"SYNTHETIC", "HISTORICAL", "SIMULATED", "ESTIMATED"} and "LIVE" in status_label:
        errors.append(
            f"Semantic violation (F05): data_class '{data_class}' cannot carry LIVE status '{status_label}'."
        )

    # ISO-8601 timestamp check
    ts_raw = payload.get("timestamp")
    if isinstance(ts_raw, str) and ts_raw.strip():
        try:
            datetime.fromisoformat(ts_raw.strip().replace("Z", "+00:00"))
        except ValueError:
            errors.append(f"Invalid ISO-8601 timestamp: '{ts_raw}'.")

    # Safety rules: carbon stock != sequestration; fire detection != verified incident; occurrence != abundance
    if payload.get("carbon_stock_tC") is not None and payload.get("verified_sequestration_claimed") is True:
        if not payload.get("mrv_evidence_id"):
            errors.append("Safety violation: verified_sequestration_claimed=true requires mrv_evidence_id.")

    if payload.get("is_fire_detection") is True and payload.get("verified_incident") is True:
        if not payload.get("human_verification_id"):
            errors.append("Safety violation: fire detection cannot be marked verified_incident without human_verification_id.")

    if payload.get("sensitivity") in {"HIGH", "HIGH_PROTECTED_SPECIES", "ENFORCEMENT"}:
        if payload.get("public_unmasked") is True:
            errors.append("Privacy/safety violation: sensitive species or enforcement data must not be public_unmasked=true.")

    if data_class == "PREDICTED" and payload.get("is_confirmed_event") is True:
        errors.append("Semantic violation: prediction cannot be marked is_confirmed_event=true.")

    if not payload.get("quality"):
        warnings.append("Field 'quality' not provided; consumers should treat record quality as UNSPECIFIED.")

    return {
        "valid": len(errors) == 0,
        "trace_id": _trace(),
        "contract_version": CONTRACT_VERSION,
        "errors": errors,
        "warnings": warnings,
        "timestamp": _utc_now(),
    }


def validate_cross_product_alignment(
    provider_meta: Dict[str, Any],
    consumer_meta: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Checks CRS, temporal overlap, licence compatibility, and provenance presence
    for cross-product exchange (e.g. VANA <-> BharatMala / NICAI).
    """
    issues: List[str] = []
    checks: Dict[str, Any] = {}

    p_crs = str(provider_meta.get("crs") or "").strip().upper()
    c_crs = str(consumer_meta.get("crs") or "").strip().upper()
    crs_match = bool(p_crs and c_crs and p_crs == c_crs)
    checks["crs_alignment"] = {"provider_crs": p_crs or "MISSING", "consumer_crs": c_crs or "MISSING", "aligned": crs_match}
    if not crs_match:
        issues.append(f"CRS mismatch or missing ({p_crs or 'MISSING'} vs {c_crs or 'MISSING'}). Explicit reprojection required.")

    p_lic = str(provider_meta.get("licence") or "").strip()
    c_purpose = str(consumer_meta.get("intended_use") or "").strip()
    lic_ok = bool(p_lic) and "PENDING" not in p_lic.upper() and "UNVERIFIED" not in p_lic.upper()
    checks["licence_check"] = {"provider_licence": p_lic or "MISSING", "intended_use": c_purpose or "UNSPECIFIED", "verified": lic_ok}
    if not lic_ok:
        issues.append("Provider licence is missing or unverified; free access does not mean unrestricted reuse.")

    p_prov = str(provider_meta.get("provenance") or "").strip()
    checks["provenance_present"] = bool(p_prov)
    if not p_prov:
        issues.append("Provider provenance reference is missing.")

    p_time = str(provider_meta.get("timestamp") or "").strip()
    c_time = str(consumer_meta.get("timestamp") or "").strip()
    time_ok = False
    if p_time and c_time:
        try:
            dt_p = datetime.fromisoformat(p_time.replace("Z", "+00:00"))
            dt_c = datetime.fromisoformat(c_time.replace("Z", "+00:00"))
            delta_days = abs((dt_c - dt_p).total_seconds()) / 86400.0
            max_days = float(consumer_meta.get("max_staleness_days", 365))
            time_ok = delta_days <= max_days
            checks["temporal_alignment"] = {"delta_days": round(delta_days, 2), "max_staleness_days": max_days, "aligned": time_ok}
            if not time_ok:
                issues.append(f"Temporal alignment stale: delta {delta_days:.1f} days exceeds max_staleness_days={max_days}.")
        except Exception:
            issues.append("Invalid ISO-8601 timestamps for temporal alignment.")
            checks["temporal_alignment"] = {"aligned": False, "error": "INVALID_TIMESTAMP"}
    else:
        issues.append("Both provider and consumer timestamps are required for temporal alignment.")
        checks["temporal_alignment"] = {"aligned": False, "error": "MISSING_TIMESTAMP"}

    return {
        "aligned": len(issues) == 0,
        "trace_id": _trace(),
        "checks": checks,
        "issues": issues,
        "timestamp": _utc_now(),
    }


def export_consumer_environmental_output(
    area_id: str,
    consumer_id: str = "bharatmala-nicai",
    user_role: str = "APPROVED_CONSUMER",
) -> Dict[str, Any]:
    """
    Versioned read-only contract allowing BharatMala / NICAI to consume approved
    VANA ecological/environmental outputs without duplicating domain logic or stores.
    """
    area = intelligence_service.STUDY_AREAS.get(area_id)
    if not area:
        raise KeyError(f"Unknown study area '{area_id}'.")

    cm = intelligence_service.get_carbon_mangrove_readiness(area_id)
    role_upper = (user_role or "").upper()
    masked = role_upper not in intelligence_service.PRIVILEGED_SENSITIVE_ROLES

    return {
        "contract_name": "VANA_ECOLOGICAL_OUTPUT_EXPORT",
        "contract_version": CONTRACT_VERSION,
        "trace_id": _trace("VANA-EXP"),
        "consumer_id": consumer_id,
        "area_id": area_id,
        "state": area["state"],
        "crs": area["crs"],
        "data_class": area["data_class"],
        "boundary_status": area["boundary_status"],
        "sensitive_coordinates_masked": masked,
        "ecological_summary": {
            "mangrove_presence_assumed": area["mangrove_presence_assumed"],
            "verified_sequestration_claimed": False,
            "measured": cm["values"]["measured"],
            "unavailable_count": len(cm["values"]["unavailable"]),
        },
        "licence_note": "Verify dataset-level licence before redistribution.",
        "provenance": "VANA intelligence_service + FSI ISFR 2023 (where ingested)",
        "domain_logic_copied": False,
        "store_duplicated": False,
        "timestamp": _utc_now(),
    }


def get_hydrology_context_contract() -> Dict[str, Any]:
    """Versioned inbound contract for VANA to consume river/waterway/coastal/infra context."""
    return {
        "contract_name": "VANA_INBOUND_HYDROLOGY_COASTAL_CONTEXT",
        "contract_version": CONTRACT_VERSION,
        "status": "CONTRACT_DEFINED_PENDING_LIVE_UPSTREAM",
        "expected_providers": ["BharatMala", "NICAI", "India-WRIS", "HydroSHEDS"],
        "required_fields": [
            "context_id",
            "provider_id",
            "feature_type",
            "crs",
            "geometry_ref",
            "observed_at",
            "freshness_status",
            "licence",
            "provenance",
        ],
        "feature_types": ["river", "waterway", "watershed", "coastal_corridor", "infrastructure_alignment"],
        "failure_policy": "FAIL_CLOSED_ABSTAIN_ON_STALE_OR_UNAVAILABLE",
        "timestamp": _utc_now(),
    }


def build_failure_envelope(
    error_code: str,
    http_status: int,
    detail: str,
    idempotency_key: Optional[str] = None,
    retryable: bool = False,
) -> Dict[str, Any]:
    """Standardized error envelope for denied access, stale source, unavailable service, malformed payload."""
    return {
        "status": "ERROR",
        "error_code": error_code,
        "http_status": http_status,
        "detail": detail,
        "retryable": retryable,
        "idempotency_key": idempotency_key,
        "trace_id": _trace("VANA-ERR"),
        "fail_closed": True,
        "timestamp": _utc_now(),
    }
