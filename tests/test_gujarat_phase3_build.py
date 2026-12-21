"""
VANA Gujarat Live Activation — Phase 3 (H2-H3 BUILD) Integration Tests
=======================================================================
Verifies the Phase 3 deliverables on isolated SQLite MasterDB instances:
  1. Gujarat GIS layer catalog (per study area) with honest layer statuses and
     live region/zone selection through the MasterDB observation endpoints.
  2. Carbon/mangrove baseline readiness views (T08): STATE-LEVEL official
     benchmark separated from STUDY-AREA-LEVEL stages; no fabricated numbers.
  3. Data-backed predictive workflow (T04): provenance, input validation,
     reproduction of the linear-trend value, model manifest completeness and
     explicit PREDICTED evidence class.
  4. Parameterised TTG intervention simulation (T06): parameter validation,
     baseline-versus-simulated output arithmetic and SIMULATED labelling.
  5. RBAC enforcement and fail-closed UNAVAILABLE behaviour on an empty,
     unseeded database (no fabricated values).
  6. Frontend Phase 3 wiring (index.html, app.js, geospatial.js, config.js).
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
def isolated_phase3_env(tmp_path, monkeypatch):
    db_file = tmp_path / "phase3_gujarat.db"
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

    tokens = {}
    for email, role in (
        ("feild@gmail.com", "FIELD_AGENT"),
        ("forest@gmail.com", "FOREST_OFFICER"),
        ("dweller@gmail.com", "FOREST_DWELLER"),
        ("vana@gmail.com", "ADMIN"),
    ):
        ok, _, code, sess = auth_service.authenticate_user(email, "vana", role, db_path=db_url)
        assert ok is True and code == 200, f"login failed for {role}"
        tokens[role] = sess["access_token"]

    with TestClient(masterdb_main.app) as mdb_client, TestClient(unified_auth_runtime.app) as auth_client:
        yield {
            "mdb": mdb_client,
            "auth": auth_client,
            "tokens": tokens,
            "db_url": db_url,
        }


@pytest.fixture()
def empty_unseeded_env(tmp_path, monkeypatch):
    """Same runtime, but with NO official dataset seeding: every intelligence value must degrade to UNAVAILABLE."""
    db_file = tmp_path / "phase3_empty.db"
    db_url = f"sqlite:///{db_file.resolve().as_posix()}"

    monkeypatch.setenv("VANA_DATABASE_URL", db_url)
    monkeypatch.setenv("VANA_ENV", "development")

    import api.db as masterdb_db
    monkeypatch.setattr(masterdb_db, "DB_URL", db_url)

    import auth_service
    import unified_auth_runtime
    import api.main as masterdb_main

    masterdb_db.initialize_database()
    auth_service.init_users_table(db_path=db_url)
    unified_auth_runtime.init_governance_audit_table()

    ok, _, code, sess = auth_service.authenticate_user("forest@gmail.com", "vana", "FOREST_OFFICER", db_path=db_url)
    assert ok is True and code == 200
    officer_token = sess["access_token"]

    with TestClient(unified_auth_runtime.app) as auth_client:
        yield {"auth": auth_client, "officer_token": officer_token, "db_url": db_url}


def _hdr(token):
    return {"Authorization": f"Bearer {token}"}


def _make_gujarat_obs(prefix: str, zone_id: str, lat: float, lon: float) -> dict:
    obs_seq = f"OBS{random.randint(100000, 999999)}"
    obs_id = f"{prefix}-{zone_id}-F01-SENSOR-{obs_seq}"
    ts = "2026-12-18T09:30:00Z"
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
        "measurement": 5.1,
        "unit": "m",
        "accuracy": "NOT_VERIFIED",
        "location": {
            "latitude": lat,
            "longitude": lon,
            "altitude_m": 12.0,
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


# ---------------------------------------------------------------------------
# 1. GIS layer catalog + region selection
# ---------------------------------------------------------------------------

def test_10_gis_layer_catalog_statuses_and_live_counts(isolated_phase3_env):
    auth = isolated_phase3_env["auth"]
    mdb = isolated_phase3_env["mdb"]
    agent = _hdr(isolated_phase3_env["tokens"]["FIELD_AGENT"])

    res = auth.get("/api/gujarat/gis/layers")
    assert res.status_code == 200
    catalog = res.json()
    assert catalog["phase"] == "H2-H3 BUILD"
    assert catalog["zero_fabrication_policy"]["no_fabricated_boundaries"] is True
    assert catalog["zero_fabrication_policy"]["boundary_geometry_emitted"] is False

    areas = {a["study_area_id"]: a for a in catalog["study_areas"]}
    assert set(areas.keys()) == {"GJ-GIR", "GJ-PBR", "GJ-KUT", "GJ-VAD"}
    assert areas["GJ-GIR"]["zone_ids"] == ["GIR-Z01"]
    assert areas["GJ-KUT"]["survey_prefixes"] == ["KUT", "KCH"]
    assert areas["GJ-VAD"]["survey_prefixes"] == ["VAD", "BRD"]

    for area in areas.values():
        layers = {l["layer_id"]: l for l in area["layers"]}
        # Boundary layer must be explicitly unavailable and carry no geometry.
        assert layers["study_area_boundary"]["status"] == "UNAVAILABLE"
        assert layers["study_area_boundary"]["geometry"] is None
        assert layers["study_area_boundary"]["blocker"] == "GJ-BLK-01"
        # Weather / hydrology dependencies stay explicitly UNAVAILABLE.
        assert layers["weather_context_layer"]["status"] == "UNAVAILABLE"
        assert layers["weather_context_layer"]["blocker"] == "GJ-BLK-02"
        assert layers["hydrology_context_layer"]["status"] == "UNAVAILABLE"
        assert layers["hydrology_context_layer"]["blocker"] == "GJ-BLK-02"
        # State official baseline resolves from the seeded ISFR 2023 record.
        assert layers["official_state_forest_cover_baseline"]["status"] == "AVAILABLE"
        assert layers["official_state_forest_cover_baseline"]["data_scope"] == "STATE_LEVEL_OFFICIAL"
        assert layers["official_state_mangrove_baseline"]["status"] == "AVAILABLE"
        assert layers["official_state_mangrove_baseline"]["study_area_mangrove_extent_status"] == "UNAVAILABLE"
        # Field observation layer reflects the live ledger (empty before ingestion).
        assert layers["field_observation_records"]["status"] == "UNAVAILABLE"
        assert layers["field_observation_records"]["record_count"] == 0

    baseline = catalog["state_official_baseline"]
    assert baseline["status"] == "AVAILABLE"
    assert baseline["values"]["forest_cover_area_km2"] == 15016.64
    assert baseline["values"]["mangrove_area_km2"] == 1164.06
    assert baseline["observation_period"] == "ISFR 2023 (assessment year 2023)"
    assert baseline["quality_status"] == "EXTRACTED"

    # Ingest one field observation per Gujarat study area; catalog counts must update live.
    samples = [
        ("GIR", "Z01", 21.1243, 70.8242, "Gir–Junagadh"),
        ("PBR", "Z01", 21.6417, 69.6293, "Porbandar–coastal belt"),
        ("KUT", "Z01", 23.7337, 69.8597, "Kutch"),
        ("VAD", "Z01", 22.3072, 73.1812, "Vadodara / central Gujarat"),
    ]
    for prefix, zid, lat, lon, region in samples:
        payload = _make_gujarat_obs(prefix, zid, lat, lon)
        post = mdb.post(
            "/observations",
            json=payload,
            headers={**agent, "Idempotency-Key": payload["idempotency_key"]},
        )
        assert post.status_code == 201, post.text

        listed = mdb.get(f"/observations?region={region}")
        assert listed.status_code == 200
        assert any(o["observation_id"] == payload["observation_id"] for o in listed.json()["observations"])

        zoned = mdb.get(f"/observations?zone_id={prefix}-{zid}")
        assert zoned.status_code == 200
        assert any(o["observation_id"] == payload["observation_id"] for o in zoned.json()["observations"])

    catalog2 = auth.get("/api/gujarat/gis/layers").json()
    areas2 = {a["study_area_id"]: a for a in catalog2["study_areas"]}
    for area in areas2.values():
        layers = {l["layer_id"]: l for l in area["layers"]}
        assert layers["field_observation_records"]["status"] == "AVAILABLE"
        assert layers["field_observation_records"]["record_count"] == 1
        # Boundary remains unavailable even after field records arrive.
        assert layers["study_area_boundary"]["status"] == "UNAVAILABLE"


# ---------------------------------------------------------------------------
# 2. Carbon / mangrove baseline readiness (T08)
# ---------------------------------------------------------------------------

def test_20_carbon_mangrove_readiness_state_vs_study_area_separation(isolated_phase3_env):
    auth = isolated_phase3_env["auth"]

    res = auth.get("/api/intelligence/carbon-mangrove/readiness")
    assert res.status_code == 200
    payload = res.json()
    assert payload["status"] == "PARTIALLY VERIFIED"

    bench = payload["state_official_benchmark"]
    assert bench["status"] == "AVAILABLE"
    assert bench["data_scope"] == "STATE_LEVEL_OFFICIAL"
    assert bench["values"]["forest_cover_area_km2"] == 15016.64
    assert bench["values"]["forest_cover_percentage"] == 7.65
    assert bench["values"]["mangrove_area_km2"] == 1164.06
    assert bench["observation_period"] == "ISFR 2023 (assessment year 2023)"
    assert bench["crs"].startswith("N/A")
    assert bench["quality_status"] == "EXTRACTED"
    assert "Forest Survey of India" in bench["source"]

    areas = {a["study_area_id"]: a for a in payload["study_areas"]}
    assert set(areas.keys()) == {"GJ-GIR", "GJ-PBR", "GJ-KUT", "GJ-VAD"}
    for area in areas.values():
        st = area["stages"]
        assert area["boundary_confirmed"] is False
        assert st["stage_geographic_baseline"] == "STATE_LEVEL_OFFICIAL_AVAILABLE__STUDY_AREA_BOUNDARY_UNAVAILABLE"
        assert st["stage_species_inventory"] == "UNAVAILABLE"
        assert st["stage_restoration_evidence"] == "UNAVAILABLE"
        assert st["stage_biomass_method"] == "UNAVAILABLE"
        assert st["stage_carbon_stock_estimate"] is None
        assert st["stage_sequestration_mrv_verified"] is False
        assert st["mangrove_assumed_present"] is False
        # State mangrove reference is exposed as a STATE-LEVEL number only.
        assert st["mangrove_state_reference_km2"] == 1164.06
        assert st["mangrove_state_reference_scope"] == "STATE_LEVEL_OFFICIAL_ONLY"
        assert st["mangrove_study_area_extent_status"] == "UNAVAILABLE"

    assert payload["invariants"]["carbon_stock_ne_sequestration"] is True
    assert payload["invariants"]["mangrove_assumed_present"] is False

    # Single-area query and unknown-area rejection.
    one = auth.get("/api/intelligence/carbon-mangrove/readiness?study_area_id=GJ-PBR")
    assert one.status_code == 200
    assert [a["study_area_id"] for a in one.json()["study_areas"]] == ["GJ-PBR"]

    bad = auth.get("/api/intelligence/carbon-mangrove/readiness?study_area_id=GJ-XXX")
    assert bad.status_code == 400


# ---------------------------------------------------------------------------
# 3. Predictive workflow (T04)
# ---------------------------------------------------------------------------

def test_30_prediction_rbac_and_input_validation(isolated_phase3_env):
    auth = isolated_phase3_env["auth"]
    tokens = isolated_phase3_env["tokens"]

    # Unauthenticated -> fail-closed 401 (auth precedes body validation).
    assert auth.post("/api/intelligence/predict", json={}).status_code == 401

    # Unsupported indicator (study-area level) -> 400 with explicit unavailable-data reason.
    unsupported = auth.post(
        "/api/intelligence/predict",
        json={"indicator": "gir_carbon_stock", "geography": "GJ-GIR", "target_year": 2025},
        headers=_hdr(tokens["FOREST_OFFICER"]),
    )
    assert unsupported.status_code == 400
    assert any("state_mangrove_cover" in str(e) for e in unsupported.json()["errors"])

    # Study-area geography is rejected: no study-area prediction inputs exist.
    geo_rejected = auth.post(
        "/api/intelligence/predict",
        json={"indicator": "state_mangrove_cover", "geography": "GJ-GIR", "target_year": 2025},
        headers=_hdr(tokens["FOREST_OFFICER"]),
    )
    assert geo_rejected.status_code == 400

    # Invalid horizon year -> 400.
    bad_year = auth.post(
        "/api/intelligence/predict",
        json={"indicator": "state_mangrove_cover", "geography": "GJ-STATE", "target_year": 2023},
        headers=_hdr(tokens["FOREST_OFFICER"]),
    )
    assert bad_year.status_code == 400

    # Non-integer target year -> 400 (strict raw-body validation, no silent coercion).
    bad_type = auth.post(
        "/api/intelligence/predict",
        json={"indicator": "state_mangrove_cover", "geography": "GJ-STATE", "target_year": "2027"},
        headers=_hdr(tokens["FOREST_OFFICER"]),
    )
    assert bad_type.status_code == 400
    assert bad_type.json()["status"] == "REJECTED"
    assert bad_type.json()["trace_id"].startswith("GJ-P3-PRED-")


def test_31_prediction_output_value_provenance_and_manifest(isolated_phase3_env):
    auth = isolated_phase3_env["auth"]
    tokens = isolated_phase3_env["tokens"]

    res = auth.post(
        "/api/intelligence/predict",
        json={"indicator": "state_mangrove_cover", "geography": "GJ-STATE", "target_year": 2025},
        headers=_hdr(tokens["FOREST_OFFICER"]),
    )
    assert res.status_code == 200, res.text
    body = res.json()

    assert body["status"] == "COMPLETED"
    assert body["trace_id"].startswith("GJ-P3-PRED-")
    assert body["evidence_class"] == "PREDICTED"
    assert "PREDICTED" in body["label"] and "NOT AN OBSERVED RESULT" in body["label"]
    assert body["advisory_only"] is True
    assert body["requires_officer_approval"] is True
    assert body["indicator_scope"].startswith("Gujarat STATE-LEVEL")
    assert body["target_year"] == 2025

    # Reproduce the linear-trend arithmetic exactly from the official inputs:
    # 2021 revised = 1200.45 km2, 2023 = 1164.06 km2 -> slope = -18.195 km2/yr.
    expected = round(1164.06 + ((1164.06 - 1200.45) / 2) * 2, 4)
    assert body["value_km2"] == expected
    assert body["unit"] == "km2"
    assert body["interval_km2"]["lower"] < body["value_km2"] < body["interval_km2"]["upper"]
    assert body["baseline"]["latest_official_year"] == 2023
    assert body["baseline"]["prior_official_year"] == 2021
    assert body["baseline"]["observed_annual_trend_km2_per_year"] == -18.195

    # Every model-provenance field required by the Phase 3 contract must be present.
    manifest = body["model_manifest"]
    assert manifest["model_id"] == "GJ-MANGROVE-TREND-LINEAR-V1"
    assert manifest["version"] == "1.0.0"
    assert manifest["owner"]
    assert isinstance(manifest["inputs"], list) and manifest["inputs"]
    assert manifest["data_window"].startswith("ISFR Gujarat state mangrove assessment points 2021")
    assert "2025" in manifest["prediction_horizon"]
    assert isinstance(manifest["assumptions"], list) and manifest["assumptions"]
    assert manifest["uncertainty"] and manifest["uncertainty_km2"] == 36.39
    assert manifest["validation_evidence"]
    assert isinstance(manifest["limitations"], list) and manifest["limitations"]
    assert manifest["status"] == "VERIFIED"
    assert manifest["timestamp"]

    # Input provenance: two official series points plus the MasterDB cross-check record.
    inputs = {i["input_id"]: i for i in body["inputs"]}
    assert "ISFR-MANGROVE-GJ-2021" in inputs
    assert "ISFR-MANGROVE-GJ-2023" in inputs
    assert any(k.startswith("MASTERDB-FC-RECORD-") for k in inputs)
    for inp in body["inputs"]:
        assert inp["source"]
        assert inp["observation_period"]
        assert inp["geography_level"] == "STATE"
        assert inp["quality_status"] == "EXTRACTED"
    assert inputs["ISFR-MANGROVE-GJ-2021"]["value_km2"] == 1200.45
    assert inputs["ISFR-MANGROVE-GJ-2023"]["value_km2"] == 1164.06

    # Longer horizon follows the same documented trend.
    res_2027 = auth.post(
        "/api/intelligence/predict",
        json={"indicator": "state_mangrove_cover", "geography": "GJ-STATE", "target_year": 2027},
        headers=_hdr(tokens["FIELD_AGENT"]),
    )
    assert res_2027.status_code == 200
    assert res_2027.json()["value_km2"] == round(1164.06 + ((1164.06 - 1200.45) / 2) * 4, 4)


# ---------------------------------------------------------------------------
# 4. TTG intervention simulation (T06)
# ---------------------------------------------------------------------------

def test_40_ttg_parameter_validation(isolated_phase3_env):
    auth = isolated_phase3_env["auth"]
    tokens = isolated_phase3_env["tokens"]

    assert auth.post("/api/intelligence/ttg/simulate", json={}).status_code == 401
    unsupported = auth.post(
        "/api/intelligence/ttg/simulate",
        json={"intervention_type": "afforestation_drone_swarm", "input_parameters": {"x": 1}},
        headers=_hdr(tokens["FOREST_OFFICER"]),
    )
    assert unsupported.status_code == 400

    invalid_cases = [
        {"restoration_area_km2": 0, "survival_rate": 0.8, "assessment_cycles": 2},
        {"restoration_area_km2": -5, "survival_rate": 0.8, "assessment_cycles": 2},
        {"restoration_area_km2": 1500, "survival_rate": 0.8, "assessment_cycles": 2},
        {"restoration_area_km2": 10, "survival_rate": 0, "assessment_cycles": 2},
        {"restoration_area_km2": 10, "survival_rate": 1.5, "assessment_cycles": 2},
        {"restoration_area_km2": 10, "survival_rate": 0.8, "assessment_cycles": 0},
        {"restoration_area_km2": 10, "survival_rate": 0.8, "assessment_cycles": 9},
        {"restoration_area_km2": "ten", "survival_rate": 0.8, "assessment_cycles": 2},
    ]
    for params in invalid_cases:
        res = auth.post(
            "/api/intelligence/ttg/simulate",
            json={"intervention_type": "mangrove_restoration_area_addition", "input_parameters": params},
            headers=_hdr(tokens["FOREST_OFFICER"]),
        )
        assert res.status_code == 400, params


def test_41_ttg_baseline_versus_simulated_output(isolated_phase3_env):
    auth = isolated_phase3_env["auth"]
    tokens = isolated_phase3_env["tokens"]

    res = auth.post(
        "/api/intelligence/ttg/simulate",
        json={
            "intervention_type": "mangrove_restoration_area_addition",
            "input_parameters": {"restoration_area_km2": 10, "survival_rate": 0.8, "assessment_cycles": 2},
        },
        headers=_hdr(tokens["FOREST_OFFICER"]),
    )
    assert res.status_code == 200, res.text
    body = res.json()

    assert body["status"] == "COMPLETED"
    assert body["trace_id"].startswith("GJ-P3-TTG-")
    assert body["evidence_class"] == "SIMULATED"
    assert "SIMULATED" in body["label"] and "NOT AN OBSERVED RESULT" in body["label"]
    assert body["baseline_value"] == 1164.06  # official ISFR 2023 state baseline anchor
    expected_delta = round(10 * (0.8 ** 2), 4)
    assert body["delta_value"] == expected_delta
    assert body["simulated_value"] == round(1164.06 + expected_delta, 4)
    assert body["unit"] == "km2"
    assert body["baseline_source"]["observation_period"] == "ISFR 2023 (assessment year 2023)"
    assert body["baseline_source"]["quality_status"] == "EXTRACTED"
    assert body["baseline_source"]["record_id"]

    manifest = body["model_manifest"]
    assert manifest["model_id"] == "GJ-TTG-MANGROVE-RESTORE-ARITHMETIC-V1"
    assert manifest["version"] == "1.0.0"
    assert manifest["formula"] == "simulated_value = baseline + restoration_area_km2 * (survival_rate ** assessment_cycles)"
    assert isinstance(manifest["assumptions"], list) and manifest["assumptions"]
    assert manifest["uncertainty"]
    assert isinstance(manifest["limitations"], list) and manifest["limitations"]
    assert any("SIMULATED" in lim for lim in manifest["limitations"])
    assert manifest["status"] == "VERIFIED"

    # ADMIN may also run the simulation.
    admin_res = auth.post(
        "/api/intelligence/ttg/simulate",
        json={
            "intervention_type": "mangrove_restoration_area_addition",
            "input_parameters": {"restoration_area_km2": 25, "survival_rate": 0.5, "assessment_cycles": 1},
        },
        headers=_hdr(tokens["ADMIN"]),
    )
    assert admin_res.status_code == 200
    admin_body = admin_res.json()
    assert admin_body["delta_value"] == round(25 * 0.5, 4)
    assert admin_body["simulated_value"] == round(1164.06 + 12.5, 4)


# ---------------------------------------------------------------------------
# 5. RBAC boundaries + unavailable-data fail-closed behaviour
# ---------------------------------------------------------------------------

def test_50_rbac_role_boundaries_for_intelligence_workflows(isolated_phase3_env):
    auth = isolated_phase3_env["auth"]
    tokens = isolated_phase3_env["tokens"]

    dweller_headers = _hdr(tokens["FOREST_DWELLER"])

    pred = auth.post(
        "/api/intelligence/predict",
        json={"indicator": "state_mangrove_cover", "geography": "GJ-STATE", "target_year": 2025},
        headers=dweller_headers,
    )
    assert pred.status_code == 403

    ttg = auth.post(
        "/api/intelligence/ttg/simulate",
        json={
            "intervention_type": "mangrove_restoration_area_addition",
            "input_parameters": {"restoration_area_km2": 10, "survival_rate": 0.8, "assessment_cycles": 2},
        },
        headers=dweller_headers,
    )
    assert ttg.status_code == 403

    # Officer and field agent remain authorized (advisory workflows).
    for role in ("FOREST_OFFICER", "FIELD_AGENT", "ADMIN"):
        ok = auth.post(
            "/api/intelligence/predict",
            json={"indicator": "state_mangrove_cover", "geography": "GJ-STATE", "target_year": 2025},
            headers=_hdr(tokens[role]),
        )
        assert ok.status_code == 200
        assert ok.json()["authorized_role"] == role


def test_51_unseeded_database_degrades_every_phase3_value_to_unavailable(empty_unseeded_env):
    auth = empty_unseeded_env["auth"]
    officer = _hdr(empty_unseeded_env["officer_token"])

    catalog = auth.get("/api/gujarat/gis/layers")
    assert catalog.status_code == 200
    cat = catalog.json()
    assert cat["state_official_baseline"]["status"] == "UNAVAILABLE"
    assert cat["state_official_baseline"]["values"] is None
    for area in cat["study_areas"]:
        layers = {l["layer_id"]: l for l in area["layers"]}
        assert layers["official_state_forest_cover_baseline"]["status"] == "UNAVAILABLE"
        assert layers["official_state_mangrove_baseline"]["status"] == "UNAVAILABLE"
        assert layers["field_observation_records"]["record_count"] == 0

    readiness = auth.get("/api/intelligence/carbon-mangrove/readiness")
    assert readiness.status_code == 200
    ready = readiness.json()
    assert ready["status"] == "NOT IMPLEMENTED"
    assert ready["state_official_benchmark"]["status"] == "UNAVAILABLE"
    assert ready["state_official_benchmark"]["values"] is None
    for area in ready["study_areas"]:
        st = area["stages"]
        assert st["stage_geographic_baseline"] == "UNAVAILABLE"
        assert st["stage_carbon_stock_estimate"] is None
        assert st["stage_sequestration_mrv_verified"] is False
        assert st["mangrove_state_reference_km2"] is None

    pred = auth.post(
        "/api/intelligence/predict",
        json={"indicator": "state_mangrove_cover", "geography": "GJ-STATE", "target_year": 2025},
        headers=officer,
    )
    assert pred.status_code == 503
    pred_body = pred.json()
    assert pred_body["evidence_class"] == "UNAVAILABLE"
    assert pred_body["value_km2"] is None
    assert pred_body["status"] == "UNAVAILABLE"
    assert pred_body["trace_id"].startswith("GJ-P3-PRED-")

    ttg = auth.post(
        "/api/intelligence/ttg/simulate",
        json={
            "intervention_type": "mangrove_restoration_area_addition",
            "input_parameters": {"restoration_area_km2": 10, "survival_rate": 0.8, "assessment_cycles": 2},
        },
        headers=officer,
    )
    assert ttg.status_code == 503
    ttg_body = ttg.json()
    assert ttg_body["evidence_class"] == "UNAVAILABLE"
    assert ttg_body["simulated_value"] is None
    assert ttg_body["baseline_value"] is None
    assert ttg_body["status"] == "UNAVAILABLE"
    assert ttg_body["trace_id"].startswith("GJ-P3-TTG-")


# ---------------------------------------------------------------------------
# 6. Frontend Phase 3 wiring
# ---------------------------------------------------------------------------

def test_60_frontend_phase3_wiring_markers():
    html = (FRONTEND_DIR / "index.html").read_text(encoding="utf-8")
    geo_js = (FRONTEND_DIR / "geospatial.js").read_text(encoding="utf-8")
    app_js = (FRONTEND_DIR / "app.js").read_text(encoding="utf-8")
    config_js = (FRONTEND_DIR / "config.js").read_text(encoding="utf-8")

    # Panel + interactive controls exist.
    for marker in (
        "phase3IntelligencePanel",
        "phase3GisLayerList",
        "phase3ReadinessList",
        "phase3PredictTargetYear",
        "btnPhase3RunPrediction",
        "phase3TtgArea",
        "phase3TtgSurvival",
        "phase3TtgCycles",
        "btnPhase3RunTtg",
        "phase3IntelligenceOutput",
    ):
        assert marker in html, marker

    # Honest labelling in markup: PREDICTED / SIMULATED disclaimers.
    assert "PREDICTED — Advisory Only" in html
    assert "SIMULATED — Not an Observed Result" in html

    # Endpoint configuration for all four Phase 3 routes.
    for marker in (
        "GUJARAT_GIS_LAYERS",
        "GUJARAT_CARBON_READINESS",
        "INTELLIGENCE_PREDICT",
        "INTELLIGENCE_TTG_SIMULATE",
        "/api/gujarat/gis/layers",
        "/api/intelligence/carbon-mangrove/readiness",
        "/api/intelligence/predict",
        "/api/intelligence/ttg/simulate",
    ):
        assert marker in config_js, marker

    # Geospatial registry exposes honest Gujarat layer statuses.
    for marker in (
        "GUJARAT_GIS_LAYER_STATUS",
        "GJ-BLK-01",
        "GJ-BLK-02",
        "Gujarat Study-Area Boundaries",
        "UNAVAILABLE",
    ):
        assert marker in geo_js, marker

    # app.js binds the Phase 3 loaders/runners with zero-fabrication rendering.
    for marker in (
        "loadGujaratPhase3Panels",
        "runPhase3Prediction",
        "runPhase3TtgSimulation",
        "PREDICTED (ADVISORY ONLY — NOT AN OBSERVED RESULT)",
        "SIMULATED (SCENARIO OUTPUT — NOT AN OBSERVED RESULT)",
        "UNAVAILABLE",
    ):
        assert marker in app_js, marker
