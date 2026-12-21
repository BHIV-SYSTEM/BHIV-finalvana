"""
VANA Phase 3A — MasterDB Initialization & Canonical Schema Compatibility Tests
==============================================================================
Tests (isolated test SQLite DB — never mutates production/local vana_api.db):
  1. Database initialization (MasterDB + Auth + Governance Audit tables).
  2. Shared database connection across Auth and Group 1 MasterDB.
  3. Observation POST (201 ACCEPTED) & GET (200 RETRIEVED).
  4. Actual frontend app.js payload generation (via Node.js DOM harness) validated
     against backend Draft202012 + semantic v2.2 validator.
  5. Provenance validation (rejects provenance.station_id, requires captured_at & raw_artifact).
  6. Registered device identifiers (G3-SENSOR-999, G3-EXT-OPENMETEO-01; rejects unregistered).
  7. Numeric zero preservation (measurement=0, latitude=0, longitude=0) across frontend & MasterDB.
  8. Observation ID stability across repeated syncFormToJson() calls and retries.
  9. User-entered Idempotency-Key preservation in HTTP header & replay/conflict behavior.
 10. Persistence and full canonical read-back verification.
"""

import json
import os
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path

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
def isolated_env(tmp_path, monkeypatch):
    """Provides a fresh isolated SQLite DB shared by Auth and MasterDB."""
    db_file = tmp_path / "test_phase3a_masterdb.db"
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

    return {
        "db_file": db_file,
        "db_url": db_url,
        "masterdb_db": masterdb_db,
        "masterdb_main": masterdb_main,
        "auth_service": auth_service,
        "client": TestClient(masterdb_main.app),
    }


def _run_frontend_harness(js_body: str) -> dict:
    """
    Executes the real frontend app.js observation intake functions in Node.js
    with a minimal DOM harness and returns parsed JSON output.
    """
    node_exe = shutil.which("node")
    if not node_exe:
        pytest.skip("Node.js not available in PATH for frontend JS harness")

    index_html = (FRONTEND_DIR / "index.html").read_text(encoding="utf-8")

    # Extract default device_id from index.html to verify HTML default matches
    marker = 'id="formObsDeviceId"'
    idx = index_html.find(marker)
    assert idx != -1
    snippet = index_html[idx: idx + 200]
    app_js_path = str((FRONTEND_DIR / "app.js").resolve())

    harness = f"""
const fs = require('fs');
const vm = require('vm');
const appJsSource = fs.readFileSync({json.dumps(app_js_path)}, 'utf8');

const elements = {{}};
function makeEl(id, initialVal = "") {{
  return {{
    id,
    value: initialVal,
    textContent: "",
    innerHTML: "",
    disabled: false,
    style: {{}},
    classList: {{ add(){{}}, remove(){{}}, contains(){{ return false; }} }},
    setAttribute(){{}},
    appendChild(){{}},
    options: [],
  }};
}}

elements["formObsZone"] = makeEl("formObsZone", "TC-Z03");
elements["formObsParam"] = makeEl("formObsParam", "canopy_height");
elements["formObsValue"] = makeEl("formObsValue", "8.4");
elements["formObsUnit"] = makeEl("formObsUnit", "m");
elements["formObsLat"] = makeEl("formObsLat", "19.1288");
elements["formObsLng"] = makeEl("formObsLng", "72.9421");
elements["formObsTimestamp"] = makeEl("formObsTimestamp", "2026-08-25T10:00:00Z");
elements["formObsDeviceId"] = makeEl("formObsDeviceId", "G3-SENSOR-999");
elements["formObsPhotoUrl"] = makeEl("formObsPhotoUrl", "");
elements["obsIdempotencyKey"] = makeEl("obsIdempotencyKey", "");
elements["obsPayloadTextarea"] = makeEl("obsPayloadTextarea", "");
elements["obsIngestionResult"] = makeEl("obsIngestionResult", "");
elements["btnSubmitObsPayload"] = makeEl("btnSubmitObsPayload", "");
elements["observationSubmitModal"] = makeEl("observationSubmitModal", "");
elements["obsFormContainer"] = makeEl("obsFormContainer", "");
elements["obsJsonContainer"] = makeEl("obsJsonContainer", "");
elements["tabModeForm"] = makeEl("tabModeForm", "");
elements["tabModeJson"] = makeEl("tabModeJson", "");
elements["modalNetworkStatusText"] = makeEl("modalNetworkStatusText", "");
elements["modalOfflineCountText"] = makeEl("modalOfflineCountText", "");
elements["modalNetworkStatus"] = makeEl("modalNetworkStatus", "");
elements["gpsStatusMessage"] = makeEl("gpsStatusMessage", "");

const capturedFetches = [];
const sandbox = {{
  console: {{ log(){{}}, warn(){{}}, error: (...a) => process.stderr.write(a.map(String).join(" ") + "\\n") }},
  process,
  capturedFetches,
  elements,
  Math,
  Date,
  JSON,
  Number,
  String,
  Boolean,
  Array,
  Object,
  RegExp,
  Error,
  Map,
  Set,
  URLSearchParams,
  AbortController: typeof AbortController !== "undefined" ? AbortController : class {{ abort(){{}} }},
  setTimeout: () => 0,
  clearTimeout: () => {{}},
  navigator: {{ onLine: true }},
  localStorage: {{
    _d: {{}},
    getItem(k){{ return this._d[k] ?? null; }},
    setItem(k, v){{ this._d[k] = String(v); }},
    removeItem(k){{ delete this._d[k]; }},
  }},
  sessionStorage: {{
    _d: {{}},
    getItem(k){{ return this._d[k] ?? null; }},
    setItem(k, v){{ this._d[k] = String(v); }},
  }},
  document: {{
    addEventListener(){{}},
    getElementById(id){{ return elements[id] || null; }},
    querySelector(){{ return null; }},
    querySelectorAll(){{ return []; }},
    createElement(tag){{ return makeEl(tag); }},
    body: {{ appendChild(){{}} }},
  }},
  window: {{
    addEventListener(){{}},
    location: {{ search: "", hash: "" }},
    VANA_CONFIG: {{ G1_BASE: "/proxy/g1", G1_OBSERVATIONS: "/proxy/g1/observations", REQUEST_TIMEOUT_MS: 10000 }},
    VANA_AUTH: {{
      isAuthenticated: () => true,
      getCurrentUser: () => ({{ role: "FIELD_AGENT", email: "feild@gmail.com" }}),
      getAccessToken: () => "test-token",
      getAuthHeader: () => ({{ Authorization: "Bearer test-token" }}),
    }},
  }},
  fetch: async (url, opts) => {{
    capturedFetches.push({{ url, opts }});
    return {{
      status: 201,
      ok: true,
      json: async () => ({{ status: "ACCEPTED", observation_id: JSON.parse(opts.body).observation_id, canonical_record_id: "CR-test", trace_id: "VANA-test" }}),
    }};
  }},
}};
sandbox.window.window = sandbox.window;
vm.createContext(sandbox);
vm.runInContext(appJsSource, sandbox);
vm.runInContext(`(async () => {{
  {js_body}
}})().catch(err => {{
  console.error(err);
  process.exit(1);
}});`, sandbox);
"""
    res = subprocess.run([node_exe, "-"], input=harness, capture_output=True, text=True)
    if res.returncode != 0:
        raise AssertionError(f"Node harness failed (rc={res.returncode}):\nSTDERR: {res.stderr}\nSTDOUT: {res.stdout}")
    data = json.loads(res.stdout.strip())
    data["_html_device_snippet"] = snippet
    return data


def test_01_database_initialization_and_tables(isolated_env):
    """Verify MasterDB and Auth tables initialize cleanly in the shared DB."""
    conn = sqlite3.connect(isolated_env["db_file"])
    tables = {
        r[0]
        for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()
    }
    conn.close()

    expected = {
        "schema_version",
        "source",
        "dataset",
        "geo_location",
        "observation",
        "field_observation_meta",
        "measurement",
        "raw_artifact",
        "processing_run",
        "idempotency_record",
        "provenance",
        "official_forest_cover_record",
        "governance_decision_record",
        "sensor_calibration_registry",
        "statutory_dispatch_ledger",
        "users",
        "user_sessions",
        "governance_execution_audit",
    }
    assert expected.issubset(tables)


def test_02_shared_database_connection_auth_and_masterdb(isolated_env):
    """Verify Auth writes user_sessions and MasterDB verifies Bearer token from the same DB."""
    auth_service = isolated_env["auth_service"]
    db_url = isolated_env["db_url"]
    client = isolated_env["client"]

    ok, msg, code, sess = auth_service.authenticate_user(
        "feild@gmail.com", "vana", "FIELD_AGENT", db_path=db_url
    )
    assert ok is True
    assert code == 200
    token = sess["access_token"]

    # Forest Officer token must be rejected with 403 on POST /observations
    ok_fo, _, _, fo_sess = auth_service.authenticate_user(
        "forest@gmail.com", "vana", "FOREST_OFFICER", db_path=db_url
    )
    assert ok_fo is True
    fo_res = client.post(
        "/observations",
        json={"observation_id": "BAD"},
        headers={"Authorization": f"Bearer {fo_sess['access_token']}"},
    )
    assert fo_res.status_code == 403

    # Field Agent token is accepted to enter validation
    fa_res = client.post(
        "/observations",
        json={"observation_id": "BAD"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert fa_res.status_code == 400


def test_03_frontend_form_payload_validates_and_persists(isolated_env):
    """Verify default Field Capture Form payload from app.js passes v2.2 validator and persists via POST + GET."""
    from api.validation import validate_observation

    out = _run_frontend_harness("""
      openObservationSubmitModal('form');
      syncFormToJson();
      const payload = JSON.parse(elements['obsPayloadTextarea'].value);
      process.stdout.write(JSON.stringify({
        payload,
        key: elements['obsIdempotencyKey'].value
      }));
    """)
    assert 'value="G3-SENSOR-999"' in out["_html_device_snippet"]

    payload = out["payload"]
    key = out["key"]

    assert "station_id" not in payload["provenance"]
    assert payload["provenance"]["captured_at"] == payload["observation_timestamp"]
    assert payload["provenance"]["raw_artifact"] == payload["raw_artifact"]
    assert payload["device_id"] == "G3-SENSOR-999"
    assert validate_observation(payload) == []

    auth_service = isolated_env["auth_service"]
    _, _, _, sess = auth_service.authenticate_user("feild@gmail.com", "vana", "FIELD_AGENT", db_path=isolated_env["db_url"])
    headers = {"Authorization": f"Bearer {sess['access_token']}", "Idempotency-Key": key}

    client = isolated_env["client"]
    post_res = client.post("/observations", json=payload, headers=headers)
    assert post_res.status_code == 201
    body = post_res.json()
    assert body["status"] == "ACCEPTED"
    assert body["observation_id"] == payload["observation_id"]
    assert body["canonical_record_id"].startswith("CR-")

    get_res = client.get(f"/observations/{payload['observation_id']}")
    assert get_res.status_code == 200
    obs = get_res.json()["observation"]
    assert obs["observation_id"] == payload["observation_id"]
    assert obs["canonical_record_id"] == body["canonical_record_id"]
    assert obs["device_id"] == "G3-SENSOR-999"
    assert obs["calibration_state"] == "NOT_VERIFIED"
    assert obs["measurements"][0]["value"] == 8.4
    assert obs["raw_artifacts"][0]["storage_ref"] == payload["raw_artifact"]


def test_04_sample_weather_and_canopy_payloads_pass_validator():
    """Verify both SAMPLE_CANOPY_PAYLOAD and corrected SAMPLE_WEATHER_PAYLOAD pass v2.2 validator."""
    from api.validation import validate_observation

    out = _run_frontend_harness("""
      process.stdout.write(JSON.stringify({
        canopy: SAMPLE_CANOPY_PAYLOAD,
        weather: SAMPLE_WEATHER_PAYLOAD
      }));
    """)
    assert out["weather"]["device_id"] == "G3-EXT-OPENMETEO-01"
    assert validate_observation(out["canopy"]) == []
    assert validate_observation(out["weather"]) == []


def test_05_provenance_and_unregistered_device_validation():
    """Verify backend continues rejecting provenance.station_id and unregistered device IDs (no weakened rules)."""
    from api.validation import validate_observation

    out = _run_frontend_harness("""
      openObservationSubmitModal('form');
      syncFormToJson();
      process.stdout.write(JSON.stringify({ payload: JSON.parse(elements['obsPayloadTextarea'].value) }));
    """)
    base = out["payload"]

    bad_prov = json.loads(json.dumps(base))
    bad_prov["provenance"]["station_id"] = "TC-Z03-STN"
    errs_prov = validate_observation(bad_prov)
    assert any("station_id" in e for e in errs_prov)

    bad_dev = json.loads(json.dumps(base))
    bad_dev["device_id"] = "FIELD-G3-DEV-001"
    bad_dev["provenance"]["device_id"] = "FIELD-G3-DEV-001"
    errs_dev = validate_observation(bad_dev)
    assert any("device_id" in e for e in errs_dev)


def test_06_numeric_zero_preservation_end_to_end(isolated_env):
    """Verify measurement=0, latitude=0, longitude=0 are preserved in frontend sync AND MasterDB read-back."""
    from api.validation import validate_observation

    out = _run_frontend_harness("""
      openObservationSubmitModal('form');
      elements['formObsValue'].value = "0";
      elements['formObsLat'].value = "0";
      elements['formObsLng'].value = "0";
      syncFormToJson();
      const payload = JSON.parse(elements['obsPayloadTextarea'].value);
      elements['formObsValue'].value = "";
      elements['formObsLat'].value = "";
      elements['formObsLng'].value = "";
      syncJsonToForm();
      process.stdout.write(JSON.stringify({
        payload,
        restoredVal: elements['formObsValue'].value,
        restoredLat: elements['formObsLat'].value,
        restoredLng: elements['formObsLng'].value
      }));
    """)
    payload = out["payload"]
    assert payload["measurement"] == 0
    assert payload["location"]["latitude"] == 0
    assert payload["location"]["longitude"] == 0
    assert out["restoredVal"] == 0
    assert out["restoredLat"] == 0
    assert out["restoredLng"] == 0
    assert validate_observation(payload) == []

    auth_service = isolated_env["auth_service"]
    _, _, _, sess = auth_service.authenticate_user("feild@gmail.com", "vana", "FIELD_AGENT", db_path=isolated_env["db_url"])
    headers = {"Authorization": f"Bearer {sess['access_token']}"}

    client = isolated_env["client"]
    res = client.post("/observations", json=payload, headers=headers)
    assert res.status_code == 201

    obs = client.get(f"/observations/{payload['observation_id']}").json()["observation"]
    assert obs["measurements"][0]["value"] == 0.0
    assert obs["location"]["latitude"] == 0.0
    assert obs["location"]["longitude"] == 0.0


def test_07_observation_id_stability_and_custom_idempotency_key_preservation(isolated_env):
    """Verify observation_id does not mutate across syncFormToJson/retries and user-entered Idempotency-Key is preserved."""
    out = _run_frontend_harness("""
      openObservationSubmitModal('form');
      syncFormToJson();
      const id1 = JSON.parse(elements['obsPayloadTextarea'].value).observation_id;
      const art1 = JSON.parse(elements['obsPayloadTextarea'].value).raw_artifact;
      syncFormToJson();
      const id2 = JSON.parse(elements['obsPayloadTextarea'].value).observation_id;
      const art2 = JSON.parse(elements['obsPayloadTextarea'].value).raw_artifact;

      elements['obsIdempotencyKey'].value = "CUSTOM-USER-KEY-2026-001";
      await submitObservationPayload();
      const sentHeaders = capturedFetches[0].opts.headers;
      const sentBody = JSON.parse(capturedFetches[0].opts.body);

      process.stdout.write(JSON.stringify({
        id1, id2, art1, art2,
        keyAfterSubmit: elements['obsIdempotencyKey'].value,
        headerKey: sentHeaders["Idempotency-Key"],
        sentBody
      }));
    """)
    assert out["id1"] == out["id2"]
    assert out["art1"] == out["art2"]
    assert out["keyAfterSubmit"] == "CUSTOM-USER-KEY-2026-001"
    assert out["headerKey"] == "CUSTOM-USER-KEY-2026-001"

    client = isolated_env["client"]
    payload = out["sentBody"]
    custom_key = out["headerKey"]

    auth_service = isolated_env["auth_service"]
    _, _, _, sess = auth_service.authenticate_user("feild@gmail.com", "vana", "FIELD_AGENT", db_path=isolated_env["db_url"])
    headers = {"Authorization": f"Bearer {sess['access_token']}", "Idempotency-Key": custom_key}

    r1 = client.post("/observations", json=payload, headers=headers)
    assert r1.status_code == 201
    r2 = client.post("/observations", json=payload, headers=headers)
    assert r2.status_code == 200
    assert r2.json()["status"] == "IDEMPOTENT_REPLAY"
    assert r2.json()["canonical_record_id"] == r1.json()["canonical_record_id"]

    mutated = dict(payload)
    mutated["measurement"] = 99.5
    r3 = client.post("/observations", json=mutated, headers=headers)
    assert r3.status_code == 409
    assert r3.json()["status"] == "IDEMPOTENCY_CONFLICT"
