"""
VANA Gujarat Live Activation — Phase 2 (H1-H2 BUILD) Integration Tests
======================================================================
Verifies Phase 2 deliverables across backend MasterDB, dataset ingestion,
initial frontend multi-region wiring, and agreed intelligence contracts:
  1. Seeding both Maharashtra and Gujarat FSI ISFR 2023 statutory records
     idempotently into MasterDB (/datasets/DS-FSI-ISFR-2023-FOREST-COVER/forest-cover).
  2. Multi-region observation ingestion & region/zone resolution for all 4 Gujarat
     pilot study areas (GIR-Z01, PBR-Z01, KUT-Z01, VAD-Z01) alongside Maharashtra.
  3. Live /api/gujarat/manifest dynamic counts and /api/intelligence/contracts
     honesty invariants (zero-fabrication & explicit evidence classes).
  4. Frontend multi-region wiring in index.html, geospatial.js, and app.js.
"""

import json
import random
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

REPO_ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = REPO_ROOT / "backend"
MASTERDB_DIR = BACKEND_DIR / "group1-masterdb"
FRONTEND_DIR = REPO_ROOT / "frontend" / "group5-lineage-dashboard" / "vana-control-center"

for p in (str(BACKEND_DIR), str(MASTERDB_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)


@pytest.fixture()
def isolated_phase2_env(tmp_path, monkeypatch):
    db_file = tmp_path / "phase2_gujarat.db"
    db_url = f"sqlite:///{db_file.resolve().as_posix()}"

    monkeypatch.setenv("VANA_DATABASE_URL", db_url)
    monkeypatch.setenv("VANA_ENV", "development")

    import api.db as masterdb_db
    monkeypatch.setattr(masterdb_db, "DB_URL", db_url)

    import auth_service
    import unified_auth_runtime
    import api.main as masterdb_main
    from seed_official_forest_cover import seed_official_forest_cover

    masterdb_db.initialize_database()
    auth_service.init_users_table(db_path=db_url)
    unified_auth_runtime.init_governance_audit_table()
    seed_official_forest_cover()

    ok, _, code, sess = auth_service.authenticate_user("feild@gmail.com", "vana", "FIELD_AGENT", db_path=db_url)
    assert ok is True and code == 200
    field_token = sess["access_token"]

    with TestClient(masterdb_main.app) as mdb_client, TestClient(unified_auth_runtime.app) as auth_client:
        yield {
            "mdb": mdb_client,
            "auth": auth_client,
            "field_token": field_token,
            "db_url": db_url,
        }


def _make_gujarat_obs(prefix: str, zone_id: str, lat: float, lon: float) -> dict:
    obs_seq = f"OBS{random.randint(100000, 999999)}"
    obs_id = f"{prefix}-{zone_id}-F01-SENSOR-{obs_seq}"
    ts = "2026-12-17T10:30:00Z"
    return {
        "contract_version": "2.2",
        "schema_version": "2.2",
        "observation_id": obs_id,
        "source_identity": "group3-field-edge",
        "survey_id": prefix,
        "zone_id": zone_id,
        "flight_id": "F01",
        "sensor_id": "SENSOR",
        "observation_seq": obs_seq,
        "mission_id": f"{prefix}-{zone_id}-F01",
        "observation_timestamp": ts,
        "source_timestamp": ts,
        "data_state": "CAPTURED",
        "synthetic_state": "CONTROLLED",
        "quality_state": "CAPTURED",
        "calibration_state": "NOT_VERIFIED",
        "device_id": "G3-SENSOR-999",
        "observation_type": "canopy_height",
        "capture_method": "sensor",
        "processing_status": "raw",
        "measurement": 4.2,
        "unit": "m",
        "accuracy": "NOT_VERIFIED",
        "location": {
            "latitude": lat,
            "longitude": lon,
            "altitude_m": 18.0,
            "gnss_status": "NOT_VERIFIED",
            "position_accuracy_m": None,
        },
        "raw_artifact": f"{prefix}-{zone_id}/sensor/log_{obs_seq}.txt",
        "raw_artifact_integrity": {
            "checksum_sha256": None,
            "hash_algorithm": None,
            "artifact_type": "sensor_reading",
        },
        "provenance_reference": f"{prefix}-{zone_id}/qa/qa_field.json",
        "provenance": {
            "device_id": "G3-SENSOR-999",
            "mission_id": f"{prefix}-{zone_id}-F01",
            "captured_at": ts,
            "raw_artifact": f"{prefix}-{zone_id}/sensor/log_{obs_seq}.txt",
            "operator": "Field Agent",
            "qa_record": f"{prefix}-{zone_id}/qa/qa_field.json",
        },
        "idempotency_key": f"IK-{obs_id}",
    }


def test_01_gujarat_and_maharashtra_official_fsi_datasets_seeded(isolated_phase2_env):
    mdb = isolated_phase2_env["mdb"]

    res = mdb.get("/datasets/DS-FSI-ISFR-2023-FOREST-COVER/forest-cover")
    assert res.status_code == 200
    body = res.json()
    by_state = {rec["state"]: rec for rec in body["records"]}

    assert "Maharashtra" in by_state
    assert "Gujarat" in by_state

    gj = by_state["Gujarat"]
    assert gj["assessment_year"] == 2023
    assert gj["geography_level"] == "STATE"
    assert gj["forest_cover_area"] == 15016.64
    assert gj["forest_cover_percentage"] == 7.65
    assert gj["very_dense_forest_area"] == 419.71
    assert gj["moderately_dense_forest_area"] == 4902.2
    assert gj["open_forest_area"] == 9694.73
    assert gj["mangrove_area"] == 1164.06
    assert gj["quality_status"] == "EXTRACTED"

    summary = mdb.get("/dashboard/summary")
    assert summary.status_code == 200
    sjson = summary.json()
    assert len(sjson["forest_cover_records"]) == 2
    assert {r["state"] for r in sjson["forest_cover_records"]} == {"Maharashtra", "Gujarat"}


def test_02_gujarat_four_study_areas_ingest_resolve_and_manifest_updates(isolated_phase2_env):
    mdb = isolated_phase2_env["mdb"]
    auth = isolated_phase2_env["auth"]
    hdrs = {"Authorization": f"Bearer {isolated_phase2_env['field_token']}"}

    # Baseline manifest before ingestion shows 0 field observations and 1 official Gujarat record
    m0 = auth.get("/api/gujarat/manifest")
    assert m0.status_code == 200
    m0_json = m0.json()
    assert m0_json["live_masterdb_summary"]["total_gujarat_field_observations"] == 0
    assert m0_json["live_masterdb_summary"]["gujarat_official_forest_cover_records"] == 1

    samples = [
        ("GIR", "Z01", "Gir–Junagadh", 21.1243, 70.8242, "Gir–Junagadh"),
        ("PBR", "Z01", "Porbandar–coastal belt", 21.6417, 69.6293, "Porbandar–coastal belt"),
        ("KUT", "Z01", "Kutch", 23.7337, 69.8597, "Kutch"),
        ("VAD", "Z01", "Vadodara / central Gujarat", 22.3072, 73.1812, "Vadodara / central Gujarat"),
    ]
    for prefix, zid, _, lat, lon, expected_region in samples:
        payload = _make_gujarat_obs(prefix, zid, lat, lon)
        post_res = mdb.post("/observations", json=payload, headers={**hdrs, "Idempotency-Key": payload["idempotency_key"]})
        assert post_res.status_code == 201, post_res.text

        q_res = mdb.get(f"/observations?region={expected_region}")
        assert q_res.status_code == 200
        assert any(o["observation_id"] == payload["observation_id"] for o in q_res.json()["observations"])

    summary = mdb.get("/dashboard/summary").json()
    by_region = {r["name"]: r for r in summary["regional_coverage"]["regions"]}
    for _, _, _, _, _, region_name in samples:
        assert by_region[region_name]["count"] == 1
        assert by_region[region_name]["status"] == "CONTROLLED_SYNTHETIC"
    assert by_region["Thane Creek"]["count"] == 0

    m1 = auth.get("/api/gujarat/manifest").json()
    assert m1["live_masterdb_summary"]["total_gujarat_field_observations"] == 4
    counts = m1["live_masterdb_summary"]["gujarat_field_observation_counts"]
    assert counts == {"GJ-GIR": 1, "GJ-PBR": 1, "GJ-KUT": 1, "GJ-VAD": 1}


def test_03_intelligence_contracts_endpoint_honesty_and_schemas(isolated_phase2_env):
    auth = isolated_phase2_env["auth"]
    res = auth.get("/api/intelligence/contracts")
    assert res.status_code == 200
    body = res.json()

    # Phase 3 (H2-H3 BUILD) promoted the data-backed predictive workflow (T04) and the
    # parameterised TTG simulation (T06) contracts to VERIFIED; Phase 4 (H2-H4) adds the
    # Ask VANA conversational contract and keeps unavailable modules honestly marked.
    assert body["phase"] == "H2-H4 BUILD"
    inv = body["invariants"]
    assert inv["observed_ne_predicted"] is True
    assert inv["predicted_ne_simulated"] is True
    assert inv["simulated_ne_ai_generated"] is True
    assert inv["carbon_stock_ne_sequestration"] is True

    contracts = body["contracts"]
    assert contracts["predictive_workflow"]["status"] == "VERIFIED"
    assert contracts["predictive_workflow"]["endpoint"] == "/api/intelligence/predict"
    assert contracts["ttg_simulation"]["status"] == "VERIFIED"
    assert contracts["ttg_simulation"]["endpoint"] == "/api/intelligence/ttg/simulate"
    assert contracts["ttv_visual_generation"]["status"] == "BLOCKED"
    assert contracts["conversational_voice"]["stt_status"] == "NOT IMPLEMENTED"
    assert contracts["conversational_voice"]["tts_gujarati_status"] == "NOT IMPLEMENTED"
    assert contracts["carbon_mangrove_readiness"]["status"] == "PARTIALLY VERIFIED"
    assert contracts["gujarat_gis_layers"]["status"] == "PARTIALLY VERIFIED"
    # Phase 4 (H2-H4) additions: conversational contract VERIFIED; honest module statuses preserved.
    assert contracts["ask_vana_conversational"]["status"] == "VERIFIED"
    assert contracts["voice_language_status"]["status"] == "VERIFIED"
    assert contracts["voice_language_status"]["tts_gujarati_status"] == "NOT IMPLEMENTED"
    assert contracts["voice_language_status"]["stt_status"] == "NOT IMPLEMENTED"
    assert contracts["ttv_visual_generation"]["status"] == "BLOCKED"


def test_04_frontend_gujarat_multi_region_wiring():
    html = (FRONTEND_DIR / "index.html").read_text(encoding="utf-8")
    geo_js = (FRONTEND_DIR / "geospatial.js").read_text(encoding="utf-8")
    app_js = (FRONTEND_DIR / "app.js").read_text(encoding="utf-8")

    for zone_code in ("GIR-Z01", "PBR-Z01", "KUT-Z01", "VAD-Z01"):
        assert zone_code in html
        assert zone_code in geo_js
        assert zone_code in app_js

    for zone_key in ("gir_junagadh", "porbandar_coast", "kutch", "vadodara"):
        assert zone_key in html
        assert zone_key in geo_js
        assert zone_key in app_js
