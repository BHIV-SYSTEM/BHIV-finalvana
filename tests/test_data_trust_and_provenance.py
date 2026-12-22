"""
VANA Day 1 (F01-F07 + Community Provenance) Production Correction Tests
=======================================================================
Verifies real backend & frontend trust fixes aligned with the 3-day task:
  - F01: Station status separates historical record counts from connected/deployed stations.
  - F02: Verification semantics distinguish VALIDATED, EXTRACTED, INTEGRITY CHECKED vs VERIFIED.
  - F03: Test/probe/mock records are flagged and excluded from official/statutory list views by default.
  - F04: Forest-cover arithmetic invariant checks component sum (VDF+MDF+OF) vs reported total.
  - F05: Synthetic/benchmark data is never relabeled as "Live Regional Data" or "100% Live".
  - F06: Unsupported "100% Valid" / "Verified" GPS & calibration claims removed from static UI.
  - Community Data: Static sample wildlife/incident rows are explicitly labeled UNVERIFIED_SAMPLE.
"""

import json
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
def isolated_day1_db(tmp_path, monkeypatch):
    db_file = tmp_path / "day1_trust.db"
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

    ok, _, code, sess = auth_service.authenticate_user("vana@gmail.com", "vana", "ADMIN", db_path=db_url)
    assert ok is True and code == 200
    with TestClient(masterdb_main.app) as client:
        yield {"client": client, "admin_token": sess["access_token"]}


def test_f01_dashboard_summary_separates_historical_records_from_connected_stations(isolated_day1_db):
    client = isolated_day1_db["client"]
    res = client.get("/dashboard/summary")
    assert res.status_code == 200
    regions = res.json()["regional_coverage"]["regions"]
    assert len(regions) >= 10
    for r in regions:
        assert "station_state" in r
        assert "data_class" in r
        assert "has_historical_records" in r
        assert r["connected_station_count"] == 0
        assert r["deployed_station_count"] == 0
        if r["count"] == 0:
            assert r["station_state"] == "NOT_DEPLOYED"
            assert r["data_class"] == "UNAVAILABLE"


def test_f03_and_f04_official_records_exclude_test_rows_and_expose_arithmetic(isolated_day1_db):
    client = isolated_day1_db["client"]
    hdrs = {"Authorization": f"Bearer {isolated_day1_db['admin_token']}"}

    # F04: Valid ISFR 2023 records expose arithmetic reconciliation metadata
    listed = client.get("/official/forest-cover").json()["records"]
    by_state = {r["state"]: r for r in listed}
    assert "Maharashtra" in by_state and "Gujarat" in by_state
    assert by_state["Maharashtra"]["arithmetic"]["arithmetic_valid"] is True
    assert by_state["Maharashtra"]["arithmetic"]["reconciliation_status"] == "TOTAL_INCLUDES_OUTSIDE_RFA_OR_OTHER"
    assert by_state["Gujarat"]["arithmetic"]["arithmetic_valid"] is True
    assert by_state["Gujarat"]["arithmetic"]["reconciliation_status"] == "EXACT_MATCH"
    assert by_state["Gujarat"]["is_test_or_probe"] is False

    # F04: Reject impossible record where VDF+MDF+OF exceeds reported forest_cover_area
    bad_arith = {
        "source": {
            "source_id": "SRC-FSI-ISFR-2023",
            "source_type": "GOVERNMENT_DATASET",
            "source_name": "Forest Survey of India",
            "publisher": "Forest Survey of India",
            "source_url": "http://fsi.nic.in/uploads/isfr2023/isfr_book_eng-vol-1_2023.pdf",
            "retrieved_at": "2026-09-03T05:48:00Z",
        },
        "dataset": {
            "dataset_id": "DS-FSI-ISFR-2023-FOREST-COVER",
            "dataset_name": "India State of Forest Report 2023 Forest Cover",
        },
        "source_record_id": "ARITH-BAD-2023",
        "assessment_year": 2023,
        "geography_level": "STATE",
        "state": "Goa",
        "district": None,
        "forest_cover_area": 100.0,
        "very_dense_forest_area": 50.0,
        "moderately_dense_forest_area": 40.0,
        "open_forest_area": 30.0,
        "unit": "km2",
        "quality_status": "EXTRACTED",
        "provenance_reference": "FSI test arithmetic invariant check",
        "idempotency_key": "IK-ARITH-BAD-2023",
    }
    bad_res = client.post("/official/forest-cover", json=bad_arith, headers=hdrs)
    assert bad_res.status_code == 400
    assert "exceeds reported forest_cover_area" in str(bad_res.json())

    # F03: Test/probe record persists only with marker and is excluded from default official list
    test_row = {
        **bad_arith,
        "source": {
            "source_id": "SRC-TEST-PROBE-01",
            "source_type": "GOVERNMENT_DATASET",
            "source_name": "Probe Test Source",
            "publisher": "QA Probe",
            "source_url": "https://example.invalid/probe",
            "retrieved_at": "2026-12-19T00:00:00Z",
        },
        "dataset": {
            "dataset_id": "DS-TEST-PROBE-GOA",
            "dataset_name": "Probe Test Dataset",
        },
        "source_record_id": "TEST-PROBE-GOA-2023",
        "forest_cover_area": 120.0,
        "idempotency_key": "IK-TEST-PROBE-GOA-2023",
    }
    ins = client.post("/official/forest-cover", json=test_row, headers=hdrs)
    assert ins.status_code == 201
    rec_id = ins.json()["record_id"]

    default_list = client.get("/official/forest-cover").json()["records"]
    assert all(r["record_id"] != rec_id for r in default_list)

    direct = client.get(f"/official/forest-cover/{rec_id}").json()
    assert direct["is_test_or_probe"] is True


def test_f02_f05_f06_and_community_frontend_trust_labels():
    html = (FRONTEND_DIR / "index.html").read_text(encoding="utf-8")
    app_js = (FRONTEND_DIR / "app.js").read_text(encoding="utf-8")

    # F02: No unconditional "100% Verified" or "Official Data (Verified)" defaults
    assert 'id="kpiRecordsValidated">100% Verified<' not in html
    assert 'id="kpiDataIntegrity" data-i18n="kpi.sealedValue">100% Verified<' not in html
    assert 'Official Data (Verified)' not in app_js
    assert 'Official Data (Extracted — Unverified)' in app_js
    assert 'Integrity Checked' in app_js

    # F05: Synthetic batch must never be relabeled as "Live Regional Data" or "100% Live"
    assert 'return tVana("kpi.sensorSub", null, "Live Regional Data");' not in app_js
    assert '100% Live</span>' not in html
    assert '0.1 mm (Live)' not in html

    # F06: Unsupported static "100% Valid" calibration claim removed
    assert 'id="foCalibrationVal">100% Valid<' not in html
    assert 'id="foCalibrationVal">Not Verified<' in html

    # Community data: Sample incidents honestly tagged UNVERIFIED_SAMPLE
    assert 'data_class: "DEMO_SAMPLE_UNVERIFIED"' in app_js
    assert 'status: "UNVERIFIED_SAMPLE"' in app_js
    assert 'Adult leopard movement detected by CT-04. Visual confirmed' not in app_js
