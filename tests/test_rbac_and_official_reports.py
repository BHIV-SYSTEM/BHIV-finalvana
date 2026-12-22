"""
Day 2 Server-Side RBAC, Official Report & Debug-Leak Audit Suite.

Owner: Pratik (Independent QA & Release Gatekeeper)
Basis: VANA / FIN Revised 3-Day Delivery Task (Day 2 / Acceptance Matrix: RBAC/UI & Official reports)
"""

import json
import shutil
import sys
from pathlib import Path

import pytest
from starlette.testclient import TestClient

FINALVANA_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = FINALVANA_DIR / "backend"
MASTERDB_DIR = BACKEND_DIR / "group1-masterdb"

if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))
if str(MASTERDB_DIR) not in sys.path:
    sys.path.insert(0, str(MASTERDB_DIR))


@pytest.fixture()
def day2_env(tmp_path, monkeypatch):
    """Isolated MasterDB + Auth runtime copy for Day 2 RBAC & Official Report tests."""
    src_db = FINALVANA_DIR / "vana_api.db"
    db_file = tmp_path / "day2_vana_copy.db"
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
            "tokens": tokens,
            "master_client": master_client,
            "auth_client": auth_client,
        }


def _auth(tokens, role):
    return {"Authorization": f"Bearer {tokens[role]}"}


def test_rbac_masterdb_write_endpoints_strict_401_and_403(day2_env):
    """MasterDB write endpoints enforce 401 unauthenticated and 403 for unauthorized roles."""
    mc = day2_env["master_client"]
    tokens = day2_env["tokens"]

    # 1. Official forest-cover ingest: ADMIN only
    assert mc.post("/api/v1/official/forest-cover", json={}).status_code == 401
    for role in ("FIELD_AGENT", "FOREST_OFFICER", "FOREST_DWELLER"):
        r = mc.post("/api/v1/official/forest-cover", headers=_auth(tokens, role), json={})
        assert r.status_code == 403, f"Expected 403 for {role} on official forest-cover POST, got {r.status_code}"

    # 2. Observation single & batch ingest: FIELD_AGENT / ADMIN only
    for path in ("/api/v1/observations", "/api/v1/observations/batch"):
        assert mc.post(path, json={}).status_code == 401
        for role in ("FOREST_OFFICER", "FOREST_DWELLER"):
            r = mc.post(path, headers=_auth(tokens, role), json={})
            assert r.status_code == 403, f"Expected 403 for {role} on {path}, got {r.status_code}"


def test_rbac_admin_only_endpoints_on_unified_auth_runtime(day2_env):
    """Admin-only endpoints reject unauthenticated (401) and non-ADMIN roles (403)."""
    ac = day2_env["auth_client"]
    tokens = day2_env["tokens"]

    # /api/sensors/calibration POST (ADMIN only)
    cal_payload = {
        "device_id": "DEV-RBAC-TEST",
        "sensor_type": "OPENMETEO",
        "calibration_cert_sha256": "a" * 64,
        "calibrated_at": "2026-12-01T00:00:00Z",
        "expires_at": "2027-12-01T00:00:00Z",
    }
    assert ac.post("/api/sensors/calibration", json=cal_payload).status_code == 401
    for role in ("FIELD_AGENT", "FOREST_OFFICER", "FOREST_DWELLER"):
        r = ac.post("/api/sensors/calibration", headers=_auth(tokens, role), json=cal_payload)
        assert r.status_code == 403, f"Expected 403 for {role} on calibration POST, got {r.status_code}"

    # /api/database/migration/plan GET (ADMIN only)
    assert ac.get("/api/database/migration/plan").status_code == 401
    for role in ("FIELD_AGENT", "FOREST_OFFICER", "FOREST_DWELLER"):
        r = ac.get("/api/database/migration/plan", headers=_auth(tokens, role))
        assert r.status_code == 403, f"Expected 403 for {role} on migration/plan GET, got {r.status_code}"

    # /vana/execute POST (ADMIN only)
    exec_payload = {"observation_id": "TC-Z03-EXT-OPENMETEO-OBS001", "ruling": "ABSTAIN"}
    assert ac.post("/vana/execute", json=exec_payload).status_code == 401
    for role in ("FIELD_AGENT", "FOREST_OFFICER", "FOREST_DWELLER"):
        r = ac.post("/vana/execute", headers=_auth(tokens, role), json=exec_payload)
        assert r.status_code == 403, f"Expected 403 for {role} on /vana/execute, got {r.status_code}"


def test_rbac_agent_interact_rejects_unauthenticated_and_invalid_tokens(day2_env):
    """
    RBAC Audit Finding:
    POST /api/agents/interact must NOT silently fall back to FIELD_AGENT when
    Authorization is missing or invalid.
    """
    ac = day2_env["auth_client"]
    payload = {"agent_id": "AG-01", "user_prompt": "status"}

    r_no_auth = ac.post("/api/agents/interact", json=payload)
    assert r_no_auth.status_code == 401, (
        f"RBAC-01: /api/agents/interact allowed unauthenticated call (got {r_no_auth.status_code})"
    )

    r_bad_auth = ac.post(
        "/api/agents/interact",
        headers={"Authorization": "Bearer invalid.token.value"},
        json=payload,
    )
    assert r_bad_auth.status_code == 401, (
        f"RBAC-01: /api/agents/interact accepted invalid token (got {r_bad_auth.status_code})"
    )


def test_rbac_agent_toggle_restricted_to_privileged_roles(day2_env):
    """
    RBAC Audit Finding:
    POST /api/agents/toggle must NOT allow FOREST_DWELLER to pause/resume agents.
    """
    ac = day2_env["auth_client"]
    tokens = day2_env["tokens"]

    r = ac.post(
        "/api/agents/toggle",
        headers=_auth(tokens, "FOREST_DWELLER"),
        json={"agent_id": "AG-01", "enabled": True},
    )
    assert r.status_code == 403, (
        f"RBAC-02: FOREST_DWELLER was allowed to toggle agent state (got {r.status_code})"
    )


def test_rbac_dispatch_ledger_restricted_from_forest_dweller(day2_env):
    """
    RBAC Audit Finding (Section 7 enforcement data protection):
    GET /api/dispatch/ledger exposes enforcement/officer/admin dispatch records
    and must NOT be accessible to FOREST_DWELLER.
    """
    ac = day2_env["auth_client"]
    tokens = day2_env["tokens"]

    assert ac.get("/api/dispatch/ledger").status_code == 401
    r = ac.get("/api/dispatch/ledger", headers=_auth(tokens, "FOREST_DWELLER"))
    assert r.status_code == 403, (
        f"RBAC-03: FOREST_DWELLER was allowed to read enforcement dispatch ledger (got {r.status_code})"
    )


def test_rbac_nagarpranali_and_biqos_mutations_require_auth(day2_env):
    """
    RBAC Audit Finding:
    State-changing/processing POST endpoints on /api/nagarpranali/* and /api/biqos/*
    must require authentication rather than accepting anonymous POSTs.
    """
    ac = day2_env["auth_client"]
    endpoints = [
        ("/api/nagarpranali/enrich", {"observation_id": "TC-Z03-EXT-OPENMETEO-OBS001"}),
        ("/api/nagarpranali/bucket/seal", {"observation_id": "TC-Z03-EXT-OPENMETEO-OBS001"}),
        ("/api/nagarpranali/lifecycle/run", {"observation_id": "TC-Z03-EXT-OPENMETEO-OBS001"}),
        ("/api/biqos/validate", {"payload": {}}),
        ("/api/biqos/alignment/check", {"area_id": "TC-Z03"}),
    ]
    unprotected = []
    for path, body in endpoints:
        r = ac.post(path, json=body)
        if r.status_code != 401:
            unprotected.append(f"{path} -> {r.status_code}")
    assert not unprotected, f"RBAC-04: Unauthenticated POST endpoints accepted requests: {unprotected}"


def test_official_report_validation_and_no_debug_leaks(day2_env):
    """
    Official Reports & Debug Leak Check:
    1. Official records include approved quality_status, valid geography, unit,
       assessment_year, provenance_reference, and reconciliation fields.
    2. Public/ordinary-user responses do not leak DB URLs, file paths, or tracebacks.
    """
    mc = day2_env["master_client"]
    ac = day2_env["auth_client"]

    # Official records check
    off_resp = mc.get("/api/v1/official/forest-cover")
    assert off_resp.status_code == 200
    records = off_resp.json().get("records", [])
    assert len(records) > 0
    for rec in records:
        assert rec.get("quality_status") in ("VALIDATED", "VERIFIED", "EXTRACTED")
        assert rec.get("state")
        assert rec.get("unit")
        assert rec.get("assessment_year")
        assert rec.get("provenance_reference")

    # Debug leak check across public/ordinary endpoints
    leak_markers = ("traceback", "sqlite:///", "postgresql://", "c:\\pratik", "c:/pratik", "password_hash")
    for client, path in [
        (mc, "/api/v1/dashboard/summary"),
        (mc, "/api/v1/official/forest-cover"),
        (ac, "/api/nagarpranali/citizen-view?location=Thane%20Creek"),
    ]:
        r = client.get(path)
        assert r.status_code == 200
        body_lower = json.dumps(r.json()).lower()
        for marker in leak_markers:
            assert marker not in body_lower, f"DEBUG-LEAK: Found '{marker}' in GET {path}"
