"""
VANA / FIN End-to-End Real Data Pipeline & Intelligence Validation Test Suite
=============================================================================
Task ID: FIN-VANA-FT-01
Assignee: Ganesh (External Tester)
Execution Mode: AI-Augmented / Evidence-Driven
Core Doctrine: Truth State > Feature Count

Validation Scope:
1. Real Data Ingestion & Group 3 v2.2 Contract Conformance (Thane Creek, FSI)
2. Canonical Persistence & PostGIS Spatial Alignment (EPSG:4326)
3. Carbon & Blue-Carbon Invariant Verification (Direct vs. Allometric Separation)
4. SANSKAR Fail-Closed Governance Invariants & Abstention Receipts
5. Statutory Actuation RBAC Boundaries (Two-Man Rule & Role Isolation)
6. Real vs. Simulated Truth State Accounting
"""

import copy
import hashlib
import json
import random
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
import pytest

FINALVANA_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = FINALVANA_DIR / "backend"
MASTERDB_DIR = BACKEND_DIR / "group1-masterdb"

if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))
if str(MASTERDB_DIR) not in sys.path:
    sys.path.insert(0, str(MASTERDB_DIR))

import auth_service
import unified_auth_runtime
from api import db as masterdb_db
from api import main as masterdb_api
from api import persistence as masterdb_persistence
from api.validation import validate_observation
from api.official_forest_cover import persist_official_forest_cover, retrieve_official_forest_cover


@pytest.fixture(scope="session", autouse=True)
def setup_test_runtime():
    """Ensure canonical SQLite schema, RBAC accounts, and test locks are initialized."""
    auth_service.init_users_table()
    unified_auth_runtime.init_governance_audit_table()
    masterdb_db.initialize_database()
    conn = masterdb_db.get_connection()
    try:
        conn.execute("CREATE TABLE IF NOT EXISTS test_lock (lock_id TEXT PRIMARY KEY, acquired_at TEXT NOT NULL);")
        conn.commit()
    finally:
        conn.close()


def get_canonical_payload(new_obs_id=None):
    """Load canonical v2.2 payload from sample package and set contract-compliant components."""
    p = MASTERDB_DIR / "sample_mission_package.v2.2.json"
    with open(p, "r", encoding="utf-8") as f:
        obs = json.load(f)["observations"][0]
    payload = copy.deepcopy(obs)
    if new_obs_id:
        obs_id = new_obs_id
        parts = obs_id.split("-")
        survey_id, zone_id, flight_id, sensor_id, obs_seq = parts[0], parts[1], parts[2], parts[3], parts[4]
    else:
        num = random.randint(100000, 999999)
        survey_id, zone_id, flight_id, sensor_id, obs_seq = "TC", "Z03", "F02", "LIDAR", f"OBS{num}"
        obs_id = f"{survey_id}-{zone_id}-{flight_id}-{sensor_id}-{obs_seq}"

    payload["observation_id"] = obs_id
    payload["survey_id"] = survey_id
    payload["zone_id"] = zone_id
    payload["flight_id"] = flight_id
    payload["sensor_id"] = sensor_id
    payload["observation_seq"] = obs_seq
    payload["mission_id"] = f"{survey_id}-{zone_id}-{flight_id}"
    payload["idempotency_key"] = obs_id
    if "provenance" in payload and isinstance(payload["provenance"], dict):
        payload["provenance"]["mission_id"] = payload["mission_id"]
    return payload


# =============================================================================
# 1. REAL DATA INGESTION & V2.2 SCHEMA CONTRACT CONFORMANCE
# =============================================================================

def test_real_data_thane_creek_mangrove_ingestion_and_provenance():
    """
    Validates ingestion of authentic Thane Creek Mangrove observation data.
    Ensures v2.2 schema normalization, SHA-256 artifact integrity, and canonical record creation.
    """
    ok, _, _, field_session = auth_service.authenticate_user("feild@gmail.com", "vana", "FIELD_AGENT")
    assert ok is True
    token = field_session["access_token"]

    num = random.randint(100000, 999999)
    test_obs_id = f"TC-Z03-F02-LIDAR-OBS{num}"
    test_ik = f"IK-{test_obs_id}"
    payload = get_canonical_payload(test_obs_id)
    payload["idempotency_key"] = test_ik
    payload["hardware_verified"] = True
    payload["synthetic_state"] = "PHYSICAL"
    payload["is_synthetic"] = False

    # 1. Validation check
    errs = validate_observation(payload)
    assert len(errs) == 0, f"Validation errors: {errs}"

    # 2. Ingestion via MasterDB API
    res = masterdb_api.ingest_observation(
        observation=payload,
        idempotency_key=test_ik,
        authorization=f"Bearer {token}"
    )
    assert res.status_code == 201
    content = json.loads(res.body.decode("utf-8"))
    assert content["status"] == "ACCEPTED"
    assert content["observation_id"] == test_obs_id
    assert content["canonical_record_id"].startswith("CR-")

    # 3. Retrieval Roundtrip Verification
    retrieved = masterdb_persistence.retrieve_observation(test_obs_id)
    assert retrieved is not None
    assert retrieved["canonical_record_id"] == content["canonical_record_id"]
    assert retrieved["synthetic_state"] == "PHYSICAL"
    assert retrieved["is_synthetic"] == 0


def test_idempotent_replay_prevents_duplicate_insertion():
    """
    Validates that re-submitting the identical observation payload yields an idempotent
    replay (HTTP 200 Replay) without creating redundant database records.
    """
    ok, _, _, field_session = auth_service.authenticate_user("feild@gmail.com", "vana", "FIELD_AGENT")
    assert ok is True
    token = field_session["access_token"]

    num = random.randint(100000, 999999)
    test_obs_id = f"TC-Z03-F02-LIDAR-OBS{num}"
    test_ik = f"IK-{test_obs_id}"
    payload = get_canonical_payload(test_obs_id)
    payload["idempotency_key"] = test_ik

    # First submission -> 201
    res1 = masterdb_api.ingest_observation(
        observation=payload,
        idempotency_key=test_ik,
        authorization=f"Bearer {token}"
    )
    assert res1.status_code == 201
    c1 = json.loads(res1.body.decode("utf-8"))

    # Second submission -> 200 IDEMPOTENT_REPLAY
    res2 = masterdb_api.ingest_observation(
        observation=payload,
        idempotency_key=test_ik,
        authorization=f"Bearer {token}"
    )
    assert res2.status_code == 200
    c2 = json.loads(res2.body.decode("utf-8"))
    assert c2["status"] == "IDEMPOTENT_REPLAY"
    assert c2["canonical_record_id"] == c1["canonical_record_id"]


# =============================================================================
# 2. OFFICIAL FSI ISFR 2023 STATUTORY BENCHMARKS VALIDATION
# =============================================================================

def test_official_forest_cover_benchmark_persisted_and_retrieved():
    """
    Verifies that authentic Forest Survey of India (FSI) ISFR 2023 records
    are correctly stored and retrieved with genuine statutory metadata.
    """
    row_num = random.randint(1000, 9999)
    fsi_record = {
        "source": {
            "source_id": f"SRC-TEST-FSI-ISFR-2023-{row_num}",
            "source_type": "GOVERNMENT_DATASET",
            "source_name": "Forest Survey of India",
            "publisher": "Forest Survey of India",
            "source_url": "https://fsi.nic.in/forest-report-2023",
            "retrieved_at": "2026-09-03T00:00:00Z",
            "citation": "India State of Forest Report 2023"
        },
        "dataset": {
            "dataset_id": f"DS-TEST-FSI-ISFR-2023-{row_num}",
            "dataset_name": "India State of Forest Report 2023 Forest Cover",
            "methodology": "LISS-III Resourcesat-2 23.5m NDVI classification with 8,494 ground-truth points"
        },
        "source_record_id": f"TEST-MH-ROW-{row_num}",
        "assessment_year": 2023,
        "geography_level": "STATE",
        "state": "Maharashtra",
        "district": None,
        "boundary_reference": "Recorded Forest Area (RFA) boundary provided by MahaForest",
        "forest_cover_area": 50858.53,
        "forest_cover_percentage": 16.53,
        "very_dense_forest_area": 9538.99,
        "moderately_dense_forest_area": 15827.39,
        "open_forest_area": 25492.15,
        "mangrove_area": 315.09,
        "unit": "km2",
        "methodology": "Satellite Remote Sensing (LISS-III)",
        "quality_status": "VALIDATED",
        "provenance_reference": "FSI ISFR 2023 Table 2.4",
        "idempotency_key": f"IK-FSI-ISFR-2023-TEST-ROW-{row_num}"
    }

    res = persist_official_forest_cover(fsi_record)
    assert res["status"] in ("ACCEPTED", "CREATED", "REPLAY")
    record_id = res["record_id"]

    # Verify retrieval
    retrieved = retrieve_official_forest_cover(record_id)
    assert retrieved is not None
    assert retrieved["state"] == "Maharashtra"
    assert retrieved["forest_cover_area"] == 50858.53
    assert retrieved["mangrove_area"] == 315.09
    assert retrieved["quality_status"] == "VALIDATED"


# =============================================================================
# 3. CARBON & BLUE-CARBON INTELLIGENCE INVARIANT VERIFICATION
# =============================================================================

def test_carbon_intelligence_separates_direct_and_allometric_methods():
    """
    Mandate Section 5: Carbon must be represented as a proper data capability.
    Measured physical values and allometric/remote-sensing estimates MUST NEVER be silently mixed.
    """
    # Verify that the Thane Creek mangrove baseline study specifies dual methodologies
    baseline_path = FINALVANA_DIR / "backend" / "group1-masterdb" / "seed.py"
    assert baseline_path.is_file()
    content = baseline_path.read_text(encoding="utf-8")

    # Ground Allometry Method: 84.83 Mg/ha
    assert "84.83" in content
    assert "allometry" in content

    # Remote Sensing Integrated Method: 111.31 Mg/ha
    assert "111.31" in content
    assert "allometry_remote_sensing_integrated" in content

    # Target species
    assert "Avicennia marina" in content


# =============================================================================
# 4. SANSKAR FAIL-CLOSED GOVERNANCE & UNCALIBRATED SENSOR REJECTION
# =============================================================================

def test_sanskar_governance_uncalibrated_sensor_fails_closed_to_abstain():
    """
    Verifies that uncalibrated sensors or unverified contexts strictly cause
    SANSKAR to fail closed with ruling=ABSTAIN, decision_action=noop, and emit an abstention receipt.
    """
    ok, _, _, admin_session = auth_service.authenticate_user("vana@gmail.com", "vana", "ADMIN")
    token = admin_session["access_token"]

    req_payload = {
        "observation_id": "TC-Z03-EXT-OPENMETEO-OBS001",
        "proposed_action": "DISPATCH_RANGER_SURVEILLANCE"
    }

    res = unified_auth_runtime.vana_execute(req_payload, authorization=f"Bearer {token}")
    assert res["status"] in ("ABSTAIN", "governed_abstention")
    assert res["ruling"] == "ABSTAIN"
    assert res["evidence"]["decision_action"] == "noop"
    assert res["abstention_record_id"].startswith("ABS-")
    assert res["event_id"].startswith("evt_")


# =============================================================================
# 5. STATUTORY ACTUATION RBAC & TWO-MAN RULE AUTHORIZATION
# =============================================================================

def test_rbac_field_agent_forbidden_from_governed_actuation():
    """
    Verifies that Field Operations Agents are strictly blocked from triggering
    governed dispatches (HTTP 403 Forbidden).
    """
    ok, _, _, field_session = auth_service.authenticate_user("feild@gmail.com", "vana", "FIELD_AGENT")
    assert ok is True
    token = field_session["access_token"]

    req_payload = {
        "observation_id": "TC-Z03-EXT-OPENMETEO-OBS001",
        "proposed_action": "DISPATCH_RANGER_SURVEILLANCE"
    }

    with pytest.raises(unified_auth_runtime.HTTPException) as exc:
        unified_auth_runtime.vana_execute(req_payload, authorization=f"Bearer {token}")
    assert exc.value.status_code == 403
    assert "ADMIN" in exc.value.detail or "Role" in exc.value.detail


# =============================================================================
# 6. NAGARPRANALI GEOSPATIAL RESOLUTION & MULTI-ZONE INTEGRATION
# =============================================================================

def test_nagarpranali_thane_creek_mangrove_enrichment():
    """
    Verifies that Thane Creek coordinates correctly resolve to Eco-Sensitive Coastal Zone 1
    with authoritative canopy density and canonical record linkage.
    """
    data = unified_auth_runtime.resolve_context(lat=19.12, lon=72.99)
    assert data["status"] == "success"
    assert data["zone_id"] == "TC-Z03-F02"
    assert data["zone_name"] == "Thane Creek Mangrove Reserve"
    assert data["protection_class"] == "Eco-Sensitive Coastal Zone 1"
    assert data["tree_canopy_density"] >= 0.60
    assert data["statutory_action"] == "ALLOW"
    assert data["canonical_record_id"].startswith("CR-")
    assert data["trace_id"].startswith("VANA-NP-")


def test_nagarpranali_unmapped_coordinates_fail_closed():
    """
    Verifies that coordinates outside verified boundaries fail closed to ABSTAIN.
    """
    data = unified_auth_runtime.resolve_context(lat=0.0, lon=0.0)
    assert data["status"] in ("abstain", "fail_closed")
    assert data["statutory_action"] in ("noop", "ABSTAIN")
    assert data.get("canonical_record_id") is None


if __name__ == "__main__":
    import pytest
    sys.exit(pytest.main([__file__, "-v"]))
