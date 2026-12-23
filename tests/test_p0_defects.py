"""
Day 1 P0 Defect Reproduction & Verification Suite (F01-F07 + Community Data).

Owner: Pratik (Independent QA & Release Gatekeeper)
Basis: VANA / FIN Revised 3-Day Delivery Task (17 Dec 2026)

Each test encodes the Day 1 acceptance condition against an isolated copy of
the local MasterDB/Auth database. Failures on the current baseline represent
reproduced P0 defects to be logged in the Defect Register with before/after
evidence.
"""

import shutil
import sqlite3
import sys
from pathlib import Path
from uuid import uuid4

import pytest
from starlette.testclient import TestClient

FINALVANA_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = FINALVANA_DIR / "backend"
MASTERDB_DIR = BACKEND_DIR / "group1-masterdb"
FRONTEND_DIR = FINALVANA_DIR / "frontend" / "group5-lineage-dashboard" / "vana-control-center"

if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))
if str(MASTERDB_DIR) not in sys.path:
    sys.path.insert(0, str(MASTERDB_DIR))


@pytest.fixture()
def day1_env(tmp_path, monkeypatch):
    """Isolated MasterDB + Auth runtime copy so Day 1 tests never mutate vana_api.db."""
    src_db = FINALVANA_DIR / "vana_api.db"
    db_file = tmp_path / "day1_vana_copy.db"
    has_src = src_db.exists()
    if has_src:
        shutil.copy2(src_db, db_file)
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

    if not has_src:
        from seed_official_forest_cover import seed_official_forest_cover
        seed_official_forest_cover()

    tokens = {}
    for email, role in [
        ("vana@gmail.com", "ADMIN"),
        ("feild@gmail.com", "FIELD_AGENT"),
        ("forest@gmail.com", "FOREST_OFFICER"),
        ("dweller@gmail.com", "FOREST_DWELLER"),
    ]:
        ok, _, code, sess = auth_service.authenticate_user(email, "vana", role, db_path=db_url)
        assert ok is True and code == 200
        tokens[role] = sess["access_token"]

    with TestClient(masterdb_main.app, raise_server_exceptions=False) as master_client, \
         TestClient(unified_auth_runtime.app, raise_server_exceptions=False) as auth_client:
        yield {
            "db_file": db_file,
            "db_url": db_url,
            "tokens": tokens,
            "master_client": master_client,
            "auth_client": auth_client,
        }


def test_f01_station_status_distinguishes_historical_connected_deployed(day1_env):
    """
    F01 Station status:
    Dashboard/station views must distinguish historical data availability,
    connected stations, and deployed/commissioned stations rather than
    reporting historical observation counts as connected/live stations.
    """
    resp = day1_env["master_client"].get("/api/v1/dashboard/summary")
    assert resp.status_code == 200
    data = resp.json()

    kpis = data.get("kpis", {})
    station_metrics = data.get("station_status") or kpis.get("station_status")
    assert station_metrics is not None, (
        "F01: Dashboard summary lacks explicit separated station_status counts "
        "(historical_available vs connected vs deployed_commissioned)."
    )
    for key in ("historical_available", "connected", "deployed_commissioned"):
        assert key in station_metrics, f"F01: Missing '{key}' in station_status."


def test_f02_verification_semantics_distinct_states(day1_env):
    """
    F02 Verification semantics:
    CAPTURED, VALIDATED, VERIFIED, CALIBRATED, provenance-checked and
    integrity-checked states must be separated and reflect authoritative state.
    """
    resp = day1_env["master_client"].get("/api/v1/dashboard/summary")
    assert resp.status_code == 200
    data = resp.json()

    integrity = data.get("kpis", {}).get("data_integrity", {})
    # Hardcoded '100% Sealed' without checking observation integrity/provenance fails F02
    if data.get("kpis", {}).get("sensor_events", {}).get("count", 0) > 0:
        assert "verification_states" in data or "provenance_checked" in integrity, (
            "F02: Dashboard must expose distinct verification/provenance/integrity states "
            "instead of a blanket '100% Sealed' label."
        )


def test_f03_official_views_exclude_test_probe_and_unverified_records(day1_env):
    """
    F03 Official/test records:
    Exclude test, probe, incomplete and unverified records from statutory/official views.
    """
    db_file = day1_env["db_file"]
    probe_id = f"FC-TEST-PROBE-{uuid4().hex[:8]}"

    conn = sqlite3.connect(db_file)
    try:
        conn.execute(
            """
            INSERT INTO official_forest_cover_record (
                record_id, dataset_id, source_record_id, assessment_year, geography_level,
                state, district, boundary_reference, forest_cover_area, forest_cover_percentage,
                very_dense_forest_area, moderately_dense_forest_area, open_forest_area,
                mangrove_area, unit, methodology, quality_status, provenance_reference,
                request_fingerprint, idempotency_key, created_at
            )
            SELECT ?, dataset_id, 'TEST-PROBE-REC', 2025, 'STATE',
                   'TestProbeState', NULL, 'TEST-BOUNDARY', 999.0, 50.0,
                   100.0, 200.0, 699.0, 0.0, 'km2', 'TEST_PROBE',
                   'UNVERIFIED', 'test://probe', ?, ?, CURRENT_TIMESTAMP
            FROM official_forest_cover_record LIMIT 1
            """,
            (probe_id, f"fp-{uuid4().hex}", f"idem-{uuid4().hex}"),
        )
        conn.commit()
    finally:
        conn.close()

    resp = day1_env["master_client"].get("/api/v1/official/forest-cover")
    assert resp.status_code == 200
    records = resp.json().get("records", [])
    returned_ids = {r.get("record_id") for r in records}
    assert probe_id not in returned_ids, (
        "F03: UNVERIFIED/test probe record appeared in official statutory view /api/v1/official/forest-cover."
    )


def test_f04_forest_cover_arithmetic_invariant(day1_env):
    """
    F04 Forest-cover arithmetic:
    Totals must reconcile with the selected record's actual components (VDF + MDF + OF)
    within rounding tolerance, with valid units and geography.
    """
    resp = day1_env["master_client"].get("/api/v1/official/forest-cover")
    assert resp.status_code == 200
    records = resp.json().get("records", [])
    assert len(records) > 0, "F04: No official forest cover records found to validate."

    for rec in records:
        vdf = rec.get("very_dense_forest_area")
        mdf = rec.get("moderately_dense_forest_area")
        of = rec.get("open_forest_area")
        total = rec.get("forest_cover_area")
        if None not in (vdf, mdf, of, total):
            component_sum = round(float(vdf) + float(mdf) + float(of), 2)
            assert component_sum <= float(total) + 0.05, (
                f"F04: Components exceed total on {rec.get('record_id')}: "
                f"VDF({vdf}) + MDF({mdf}) + OF({of}) = {component_sum} > total({total})"
            )
            assert rec.get("component_sum_km2") == component_sum, (
                f"F04: Missing/mismatched component_sum_km2 on {rec.get('record_id')}"
            )
            expected_delta = round(float(total) - component_sum, 2)
            assert rec.get("reconciliation_delta_km2") == expected_delta, (
                f"F04: Missing/mismatched reconciliation_delta_km2 on {rec.get('record_id')}"
            )
            assert rec.get("reconciliation_status") in (
                "EXACT_MATCH",
                "PARTIAL_COMPONENTS_OUTSIDE_RFA",
                "TOTAL_INCLUDES_OUTSIDE_RFA_OR_OTHER",
            ), f"F04: Unexpected reconciliation_status={rec.get('reconciliation_status')}"
        assert rec.get("unit"), f"F04: Missing unit on {rec.get('record_id')}"
        assert rec.get("state"), f"F04: Missing geography/state on {rec.get('record_id')}"


def test_f05_synthetic_or_stale_never_labelled_live(day1_env):
    """
    F05 Live/synthetic/historical:
    Display data class, source timestamp, last-received time and freshness.
    Never label synthetic, benchmark or stale data as live (CONFIRMED_LIVE).
    """
    resp = day1_env["master_client"].get("/api/v1/dashboard/summary")
    assert resp.status_code == 200
    data = resp.json()

    sensor_kpi = data.get("kpis", {}).get("sensor_events", {})
    badge = str(sensor_kpi.get("badge", "")).lower()
    status = str(sensor_kpi.get("status", "")).upper()

    if "synthetic" in badge or "controlled" in badge:
        assert "LIVE" not in status, (
            f"F05: Sensor KPI badge is '{sensor_kpi.get('badge')}' but status is '{status}' (labelled LIVE)."
        )

    for reg in data.get("regional_coverage", {}).get("regions", []):
        note = str(reg.get("note", "")).lower()
        rstatus = str(reg.get("status", "")).upper()
        if "controlled" in note or "synthetic" in note:
            assert "LIVE" not in rstatus, (
                f"F05: Region '{reg.get('name')}' has synthetic/controlled data ({reg.get('note')}) "
                f"but is labelled '{rstatus}'."
            )


def test_f06_field_readiness_no_unsupported_100_percent_claims(day1_env):
    """
    F06 Field readiness:
    Derive calibration/GPS/sensor readiness only from verified device evidence;
    remove unsupported 100% accuracy/calibration claims.
    """
    app_js = FRONTEND_DIR / "app.js"
    assert app_js.exists()
    content = app_js.read_text(encoding="utf-8", errors="ignore")

    # Check backend /api/sensors/calibration requires auth and reflects registry
    unauth = day1_env["auth_client"].get("/api/sensors/calibration")
    assert unauth.status_code == 401

    auth_resp = day1_env["auth_client"].get(
        "/api/sensors/calibration",
        headers={"Authorization": f"Bearer {day1_env['tokens']['ADMIN']}"},
    )
    assert auth_resp.status_code == 200

    # Check frontend does not hardcode unsupported 100% accuracy/calibration claims
    assert "100% accuracy" not in content.lower(), "F06: Found unsupported '100% accuracy' claim in app.js."
    assert "100% calibrated" not in content.lower(), "F06: Found unsupported '100% calibrated' claim in app.js."


def test_f07_review_context_no_hardcoded_fallback_and_readonly_no_mutation(day1_env):
    """
    F07 Review context:
    Bind assessment to selected observation (no silent hardcoded fallback);
    read-only navigation must not trigger unintended execution or NOOP mutation.
    """
    conn = sqlite3.connect(day1_env["db_file"])
    try:
        before_audit = conn.execute("SELECT count(*) FROM governance_execution_audit").fetchone()[0]
    finally:
        conn.close()

    # Read-only endpoints must not mutate governance_execution_audit
    for path in ("/api/v1/dashboard/summary", "/api/v1/observations", "/api/v1/official/forest-cover"):
        r = day1_env["master_client"].get(path)
        assert r.status_code == 200

    conn = sqlite3.connect(day1_env["db_file"])
    try:
        after_audit = conn.execute("SELECT count(*) FROM governance_execution_audit").fetchone()[0]
    finally:
        conn.close()
    assert after_audit == before_audit, "F07: Read-only GET requests mutated governance_execution_audit."

    # /vana/execute without observation_id must NOT silently bind to a hardcoded observation
    exec_resp = day1_env["auth_client"].post(
        "/vana/execute",
        headers={"Authorization": f"Bearer {day1_env['tokens']['ADMIN']}"},
        json={"ruling": "ALLOW"},
    )
    assert exec_resp.status_code in (400, 422), (
        f"F07: /vana/execute without observation_id returned {exec_resp.status_code} "
        f"instead of rejecting missing observation context (body: {exec_resp.json()})."
    )


def test_community_data_provenance_and_unverified_labelling(day1_env):
    """
    Community data:
    Verify wildlife alerts, response estimates, patrol coverage and scheme/subsidy
    data have authoritative source, timestamp and status or are explicitly restricted.
    """
    resp = day1_env["auth_client"].get("/api/nagarpranali/citizen-view?location=Thane%20Creek")
    assert resp.status_code == 200
    card = resp.json()

    # Citizen view must include provenance/source/status rather than unattributed claims
    has_source_meta = any(k in card for k in ("source", "provenance", "data_source", "status"))
    assert has_source_meta, (
        "Community data: /api/nagarpranali/citizen-view response lacks source/provenance/status metadata."
    )
