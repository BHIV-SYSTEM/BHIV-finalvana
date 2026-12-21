"""
Test Suite: BIQOS / MDU / TANTRA Contract Validation & Cross-Product Alignment
==============================================================================
Owner: Aman Pal (Service/API Contracts & Provenance)
"""

import sys
from pathlib import Path

import pytest
from fastapi import HTTPException

FINALVANA_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = FINALVANA_DIR / "backend"
MASTERDB_DIR = BACKEND_DIR / "group1-masterdb"

if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))
if str(MASTERDB_DIR) not in sys.path:
    sys.path.insert(0, str(MASTERDB_DIR))

import biqos_adapter
import unified_auth_runtime


def test_biqos_manifest_declares_authority_boundaries():
    manifest = unified_auth_runtime.get_biqos_manifest()
    assert manifest["capability_id"] == "cap-vana-forest-intelligence"
    assert manifest["ecosystem_authority"]["schemas_and_provenance"] == "MDU"
    assert manifest["ecosystem_authority"]["execution_governance"] == "TANTRA"
    assert "DS-FSI-ISFR-2023-FOREST-COVER" in manifest["declared_datasets"]


def test_mdu_envelope_validation_passes_valid_and_rejects_violations():
    valid_env = {
        "dataset_id": "DS-FSI-ISFR-2023-FOREST-COVER",
        "publisher": "Forest Survey of India",
        "source_url": "http://fsi.nic.in/uploads/isfr2023/isfr_book_eng-vol-1_2023.pdf",
        "licence": "Government Open Publication",
        "crs": "EPSG:4326",
        "timestamp": "2026-12-18T10:00:00Z",
        "data_class": "HISTORICAL",
        "status": "HISTORICAL_EXTRACTED",
        "provenance": "FSI ISFR 2023 Table 2.4",
    }
    res_ok = unified_auth_runtime.validate_biqos_mdu_envelope(valid_env)
    assert res_ok["valid"] is True
    assert res_ok["errors"] == []

    # Reject synthetic labelled as LIVE (F05 semantic rule)
    bad_live = dict(valid_env, data_class="SYNTHETIC", status="CONFIRMED_LIVE")
    res_live = unified_auth_runtime.validate_biqos_mdu_envelope(bad_live)
    assert res_live["valid"] is False
    assert any("F05" in e for e in res_live["errors"])

    # Reject carbon stock mislabelled as verified sequestration without MRV
    bad_carbon = dict(valid_env, carbon_stock_tC=500.0, verified_sequestration_claimed=True)
    res_carbon = unified_auth_runtime.validate_biqos_mdu_envelope(bad_carbon)
    assert res_carbon["valid"] is False
    assert any("mrv_evidence_id" in e for e in res_carbon["errors"])

    # Reject prediction marked as confirmed event
    bad_pred = dict(valid_env, data_class="PREDICTED", is_confirmed_event=True)
    res_pred = unified_auth_runtime.validate_biqos_mdu_envelope(bad_pred)
    assert res_pred["valid"] is False


def test_cross_product_alignment_checks():
    ok = unified_auth_runtime.check_biqos_alignment(
        unified_auth_runtime.BiqosAlignmentRequest(
            provider_meta={
                "crs": "EPSG:4326",
                "licence": "Government Open Publication",
                "provenance": "FSI ISFR 2023",
                "timestamp": "2026-12-01T00:00:00Z",
            },
            consumer_meta={
                "crs": "EPSG:4326",
                "intended_use": "ecological_corridor_check",
                "timestamp": "2026-12-18T00:00:00Z",
                "max_staleness_days": 30,
            },
        )
    )
    assert ok["aligned"] is True

    mismatch = unified_auth_runtime.check_biqos_alignment(
        unified_auth_runtime.BiqosAlignmentRequest(
            provider_meta={
                "crs": "EPSG:32643",
                "licence": "PENDING_APPROVAL",
                "provenance": "",
                "timestamp": "2025-01-01T00:00:00Z",
            },
            consumer_meta={
                "crs": "EPSG:4326",
                "timestamp": "2026-12-18T00:00:00Z",
                "max_staleness_days": 30,
            },
        )
    )
    assert mismatch["aligned"] is False
    assert len(mismatch["issues"]) >= 3


def test_consumer_output_export_and_hydrology_contract(monkeypatch):
    monkeypatch.setattr(
        unified_auth_runtime,
        "get_authenticated_user",
        lambda h: {"id": "usr_bharatmala", "role": "APPROVED_CONSUMER"},
    )
    export = unified_auth_runtime.get_biqos_consumer_output(
        area_id="TC-Z03-F02",
        consumer_id="bharatmala-nicai",
        authorization="Bearer ok",
    )
    assert export["domain_logic_copied"] is False
    assert export["store_duplicated"] is False
    assert export["sensitive_coordinates_masked"] is True
    assert export["ecological_summary"]["verified_sequestration_claimed"] is False

    hydro = unified_auth_runtime.get_biqos_hydrology_context_contract()
    assert hydro["status"] == "CONTRACT_DEFINED_PENDING_LIVE_UPSTREAM"
    assert "river" in hydro["feature_types"]

    err = biqos_adapter.build_failure_envelope("SERVICE_UNAVAILABLE", 503, "Upstream down", idempotency_key="ik-1", retryable=True)
    assert err["fail_closed"] is True
    assert err["retryable"] is True

    with pytest.raises(HTTPException) as exc:
        unified_auth_runtime.get_biqos_consumer_output(
            area_id="UNKNOWN-AREA",
            authorization="Bearer ok",
        )
    assert exc.value.status_code == 404
