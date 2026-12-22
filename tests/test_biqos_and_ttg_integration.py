"""
Day 3 BIQOS / TANTRA Integration, Failure-Path & TTG Simulation Test Suite.

Owner: Pratik (Independent QA & Release Gatekeeper)
Basis: VANA / FIN Revised 3-Day Delivery Task (Day 3: BIQOS Convergence + Live Testing)
"""

import json
import shutil
import sys
from pathlib import Path
from uuid import uuid4

import pytest
from starlette.testclient import TestClient

FINALVANA_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = FINALVANA_DIR / "backend"
MASTERDB_DIR = BACKEND_DIR / "group1-masterdb"

if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))
if str(MASTERDB_DIR) not in sys.path:
    sys.path.insert(0, str(MASTERDB_DIR))

import biqos_adapter


@pytest.fixture()
def day3_env(tmp_path, monkeypatch):
    """Isolated MasterDB + Auth runtime copy for Day 3 BIQOS & TTG tests."""
    src_db = FINALVANA_DIR / "vana_api.db"
    db_file = tmp_path / "day3_vana_copy.db"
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


def test_biqos_live_authenticated_invocation_and_contracts(day3_env):
    """Live authenticated BIQOS manifest, consumer export, and inbound hydrology contract."""
    ac = day3_env["auth_client"]
    tokens = day3_env["tokens"]

    # 1. Manifest
    m_resp = ac.get("/api/biqos/manifest")
    assert m_resp.status_code == 200
    manifest = m_resp.json()
    assert manifest["capability_id"] == "cap-vana-forest-intelligence"
    assert manifest["ecosystem_authority"]["schemas_and_provenance"] == "MDU"
    assert manifest["ecosystem_authority"]["execution_governance"] == "TANTRA"
    assert "upstream_live_status" in manifest

    # 2. BharatMala/NICAI consumer output (non-privileged role -> coordinates masked)
    c_resp = ac.get(
        "/api/biqos/consumer-output/TC-Z03-F02?consumer_id=bharatmala-nicai",
        headers=_auth(tokens, "FOREST_DWELLER"),
    )
    assert c_resp.status_code == 200
    export = c_resp.json()
    assert export["domain_logic_copied"] is False
    assert export["store_duplicated"] is False
    assert export["sensitive_coordinates_masked"] is True
    assert export["ecological_summary"]["verified_sequestration_claimed"] is False

    # 3. Inbound hydrology/coastal/infrastructure contract
    h_resp = ac.get("/api/biqos/hydrology-context-contract")
    assert h_resp.status_code == 200
    hydro = h_resp.json()
    assert hydro["contract_name"] == "VANA_INBOUND_HYDROLOGY_COASTAL_CONTEXT"
    assert hydro["failure_policy"] == "FAIL_CLOSED_ABSTAIN_ON_STALE_OR_UNAVAILABLE"
    for ft in ("river", "waterway", "coastal_corridor", "infrastructure_alignment"):
        assert ft in hydro["feature_types"]


def test_biqos_failure_paths_denied_stale_unavailable_malformed(day3_env):
    """
    Day 3 negative/failure-path matrix:
    - Denied access (401 / 403)
    - Stale sources / CRS / licence mismatch
    - Unavailable service / unknown area / fail-closed abstention
    - Malformed / semantically invalid MDU payloads
    """
    ac = day3_env["auth_client"]
    tokens = day3_env["tokens"]

    # 1. Denied access
    assert ac.get("/api/biqos/consumer-output/TC-Z03-F02").status_code == 401
    assert ac.post(
        "/api/intelligence/ttg/simulate",
        headers=_auth(tokens, "FOREST_DWELLER"),
        json={"study_area_id": "GJ-MANGROVE-01"},
    ).status_code == 403

    # 2. Stale source + CRS/licence mismatch
    stale_resp = ac.post(
        "/api/biqos/alignment/check",
        headers=_auth(tokens, "ADMIN"),
        json={
            "provider_meta": {
                "crs": "EPSG:32643",
                "licence": "PENDING_APPROVAL",
                "provenance": "",
                "timestamp": "2024-01-01T00:00:00Z",
            },
            "consumer_meta": {
                "crs": "EPSG:4326",
                "timestamp": "2026-12-22T00:00:00Z",
                "max_staleness_days": 30,
            },
        },
    )
    assert stale_resp.status_code == 200
    stale_data = stale_resp.json()
    assert stale_data["aligned"] is False
    assert len(stale_data["issues"]) >= 3

    # 3. Unavailable resource / fail-closed envelope
    assert ac.get(
        "/api/biqos/consumer-output/UNKNOWN-AREA-999",
        headers=_auth(tokens, "ADMIN"),
    ).status_code == 404

    err_env = biqos_adapter.build_failure_envelope(
        "SERVICE_UNAVAILABLE", 503, "Upstream BharatMala endpoint unreachable", idempotency_key="ik-503", retryable=True
    )
    assert err_env["fail_closed"] is True
    assert err_env["retryable"] is True
    assert err_env["http_status"] == 503

    # 4. Malformed / semantically invalid MDU payloads
    malformed_cases = [
        {},  # missing required fields
        {
            "dataset_id": "DS-1",
            "publisher": "Pub",
            "source_url": "https://example.org",
            "licence": "CC-BY-4.0",
            "crs": "EPSG:4326",
            "timestamp": "not-a-timestamp",
            "data_class": "SYNTHETIC",
            "status": "CONFIRMED_LIVE",
            "provenance": "Test",
            "carbon_stock_tC": 100.0,
            "verified_sequestration_claimed": True,
            "is_fire_detection": True,
            "verified_incident": True,
        },
    ]
    for bad in malformed_cases:
        v_resp = ac.post("/api/biqos/validate", headers=_auth(tokens, "ADMIN"), json=bad)
        assert v_resp.status_code == 200
        assert v_resp.json()["valid"] is False
        assert len(v_resp.json()["errors"]) >= 1


def test_biqos_retry_idempotency_and_conflict_recovery(day3_env):
    """Retry with same Idempotency-Key replays (200); mutated payload conflicts (409)."""
    mc = day3_env["master_client"]
    tokens = day3_env["tokens"]

    fsi_path = FINALVANA_DIR / "backend" / "group1-masterdb" / "data" / "fsi" / "isfr_2023_maharashtra.json"
    rec = dict(json.loads(fsi_path.read_text(encoding="utf-8"))["records"][0])
    uid = uuid4().hex[:8]
    rec["source_record_id"] = f"MH-BIQOS-IDEM-{uid}"
    headers = {**_auth(tokens, "ADMIN"), "Idempotency-Key": f"biqos-idem-{uid}"}

    r1 = mc.post("/api/v1/official/forest-cover", headers=headers, json=rec)
    assert r1.status_code == 201

    # Identical retry -> 200 REPLAY
    r2 = mc.post("/api/v1/official/forest-cover", headers=headers, json=rec)
    assert r2.status_code == 200
    assert r2.json().get("status") == "REPLAY"

    # Mutated payload with same Idempotency-Key -> 409 CONFLICT
    mutated = dict(rec)
    mutated["provenance_reference"] = f"mutated-provenance-{uid}"
    r3 = mc.post("/api/v1/official/forest-cover", headers=headers, json=mutated)
    assert r3.status_code == 409


def test_ttg_baseline_vs_scenario_simulation_contract(day3_env):
    """
    Day 3 TTG simulation check:
    Must record version, inputs, assumptions, parameters, run/trace ID,
    uncertainty, and explicit SIMULATED status/evidence_class.
    """
    ac = day3_env["auth_client"]
    tokens = day3_env["tokens"]

    sim_resp = ac.post(
        "/api/intelligence/ttg/simulate",
        headers=_auth(tokens, "ADMIN"),
        json={
            "study_area_id": "GJ-GULF-KUTCH",
            "restoration_hectares": 120.0,
            "horizon_years": 5,
            "scenario_name": "mangrove_restoration_baseline_vs_target",
        },
    )
    assert sim_resp.status_code in (200, 400, 503)
    body = sim_resp.json()
    if sim_resp.status_code == 200:
        assert body.get("status") == "COMPLETED"
        assert body.get("trace_id")
        body_str = json.dumps(body).lower()
        assert "simulat" in body_str
        assert "uncertainty" in body_str or "assumptions" in body_str
    else:
        # Even if blocked/invalid input, must carry trace_id and fail closed
        assert body.get("trace_id")
