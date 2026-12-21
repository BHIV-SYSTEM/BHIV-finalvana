import json
import sqlite3
import sys
import time
from pathlib import Path

import pytest
from starlette.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

TEST_DB = ROOT / "test_vana_audit_fixes.db"

import api.db
from api.db import initialize_database
from api.main import app

TEST_AUTH_TOKEN = "test-audit-fixes-admin-token"
client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_database(monkeypatch):
    monkeypatch.setattr(api.db, "DB_URL", f"sqlite:///{TEST_DB}")
    if TEST_DB.exists():
        TEST_DB.unlink()
    initialize_database()
    conn = sqlite3.connect(TEST_DB)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS user_sessions (
            token TEXT PRIMARY KEY,
            user_json TEXT NOT NULL,
            created_at REAL NOT NULL,
            expires_at REAL NOT NULL
        )
        """
    )
    now = time.time()
    conn.execute(
        "INSERT OR REPLACE INTO user_sessions (token, user_json, created_at, expires_at) VALUES (?, ?, ?, ?)",
        (
            TEST_AUTH_TOKEN,
            json.dumps({"id": "USR-TEST-ADMIN", "email": "vana@gmail.com", "role": "ADMIN", "is_active": True}),
            now,
            now + 3600,
        ),
    )
    conn.commit()
    conn.close()
    client.headers["Authorization"] = f"Bearer {TEST_AUTH_TOKEN}"
    yield
    client.headers.pop("Authorization", None)
    if TEST_DB.exists():
        TEST_DB.unlink()


def test_initialize_database_creates_migrations_log_table():
    conn = sqlite3.connect(TEST_DB)
    tables = [
        r[1]
        for r in conn.execute("PRAGMA table_list").fetchall()
        if r[0] == "main" and not r[1].startswith("sqlite_")
    ]
    conn.close()
    assert "_migrations_log" in tables
    assert len(tables) == 17  # 16 MasterDB tables + user_sessions created by fixture


def test_f01_f02_f03_f04_f05_dashboard_and_official_views():
    # 1. Ingest official ISFR 2023 Maharashtra record (EXTRACTED, valid)
    fsi_fixture = ROOT / "data" / "fsi" / "isfr_2023_maharashtra.json"
    official_payload = json.loads(fsi_fixture.read_text(encoding="utf-8"))["records"][0]
    r_off = client.post("/official/forest-cover", json=official_payload)
    assert r_off.status_code == 201

    # 2. Ingest an UNVERIFIED test fixture record (should be filtered from official views)
    test_fixture = json.loads((ROOT / "sample_fsi_isfr_2023_forest_cover.json").read_text(encoding="utf-8"))
    test_fixture["source"]["source_id"] = "SRC-TEST-FSI-2023"
    test_fixture["dataset"]["dataset_id"] = "DS-TEST-FSI-2023"
    r_test_off = client.post("/official/forest-cover", json=test_fixture)
    assert r_test_off.status_code == 201

    # Official list view excludes UNVERIFIED/TEST-* records (F03)
    list_res = client.get("/official/forest-cover")
    assert list_res.status_code == 200
    assert list_res.json()["count"] == 1
    rec = list_res.json()["records"][0]
    # F04 reconciliation fields
    assert rec["component_sum_km2"] == 36110.93
    assert rec["reconciliation_delta_km2"] == 14747.6
    assert rec["reconciliation_status"] == "PARTIAL_COMPONENTS_OUTSIDE_RFA"

    # 3. Ingest a controlled synthetic observation + an UNVERIFIED observation
    obs_pkg = json.loads((ROOT / "sample_mission_package.v2.2.json").read_text(encoding="utf-8"))["observations"][0]
    obs_pkg["synthetic_state"] = "CONTROLLED"
    r_obs = client.post("/observations", json=obs_pkg)
    assert r_obs.status_code == 201

    # Dashboard summary checks (F01, F02, F03, F04, F05)
    summary = client.get("/api/v1/dashboard/summary").json()
    # F01: separate station counts
    assert "station_counts" in summary
    assert "station_status" in summary
    assert summary["station_counts"]["distinct_locations"] == 1
    assert summary["station_counts"]["total_observations"] == 1
    # F02: distinct verification states
    assert "verification_states" in summary
    assert "quality_status" in summary["verification_states"]
    assert "synthetic_state" in summary["verification_states"]
    assert "calibration_status" in summary["verification_states"]
    # F04: forest cover reconciliation
    assert summary["forest_cover"]["component_sum_km2"] == 36110.93
    assert summary["forest_cover"]["reconciliation_delta_km2"] == 14747.6
    # F05: never label synthetic/controlled batches as CONFIRMED_LIVE
    assert summary["kpis"]["sensor_events"]["status"] != "CONFIRMED_LIVE"
    assert summary["kpis"]["sensor_events"]["status"] == "CONTROLLED_SYNTHETIC"
    for reg in summary["regional_coverage"]["regions"]:
        assert reg["status"] != "CONFIRMED_LIVE"


def test_f04_rejects_components_exceeding_total_forest_cover():
    fsi_fixture = ROOT / "data" / "fsi" / "isfr_2023_maharashtra.json"
    bad_payload = json.loads(fsi_fixture.read_text(encoding="utf-8"))["records"][0]
    bad_payload["source_record_id"] = "MH-BAD-MATH-2023"
    bad_payload["idempotency_key"] = "IK-BAD-MATH-2023"
    bad_payload["forest_cover_area"] = 1000.0  # smaller than VDF+MDF+OF
    res = client.post("/official/forest-cover", json=bad_payload)
    assert res.status_code == 400


def test_f07_vana_execute_requires_explicit_observation_id():
    import unified_auth_runtime

    auth_client = TestClient(unified_auth_runtime.app)
    unified_auth_runtime.app.dependency_overrides = {}

    # Bypass auth dependency/helper by monkeypatching get_authenticated_user
    orig_get_user = unified_auth_runtime.get_authenticated_user
    unified_auth_runtime.get_authenticated_user = lambda auth=None: {
        "id": "USR-TEST-ADMIN",
        "email": "vana@gmail.com",
        "role": "ADMIN",
        "permissions": ["EXECUTE_WORKFLOW"],
    }
    try:
        res_missing = auth_client.post("/vana/execute", json={"ruling": "ALLOW"})
        assert res_missing.status_code == 400
        assert "observation_id" in res_missing.json()["detail"]

        res_blank = auth_client.post("/vana/execute", json={"observation_id": "   ", "ruling": "ALLOW"})
        assert res_blank.status_code == 400
    finally:
        unified_auth_runtime.get_authenticated_user = orig_get_user


def test_cd01_citizen_view_includes_provenance_source_status():
    import nagarpranali_adapter

    mapped = nagarpranali_adapter.format_citizen_ux_card(lat=19.1288, lon=72.9421, lang="en")
    assert mapped["status"] == "VERIFIED_PROTECTED_ZONE"
    assert isinstance(mapped["source"], dict) and mapped["source"]["source_id"]
    assert isinstance(mapped["provenance"], dict) and mapped["provenance"]["trace_id"]

    unmapped = nagarpranali_adapter.format_citizen_ux_card(lat=28.6139, lon=77.2090, lang="en")
    assert unmapped["status"] == "UNMAPPED_ABSTAIN"
    assert isinstance(unmapped["source"], dict) and unmapped["source"]["source_id"]
    assert isinstance(unmapped["provenance"], dict) and unmapped["provenance"]["abstention_id"]
