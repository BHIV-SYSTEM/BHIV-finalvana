"""
VANA Phase 3B — Field Officer Observation Ingestion:
Validation (GAP-03), Auth/RBAC Hardening (GAP-04), and Offline Sync Lifecycle (GAP-05)
======================================================================================
All backend tests run against an isolated temporary SQLite DB (`tmp_path`).
All frontend tests execute real `app.js` in Node.js VM.
"""

import json
import shutil
import sqlite3
import subprocess
import sys
import time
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
    """Isolated SQLite database shared by Auth and MasterDB."""
    db_file = tmp_path / "test_phase3b_masterdb.db"
    db_url = f"sqlite:///{db_file.resolve().as_posix()}"

    monkeypatch.setenv("VANA_DATABASE_URL", db_url)
    monkeypatch.setenv("VANA_ENV", "development")
    monkeypatch.setenv("VANA_REQUIRE_AUTH", "0")

    import api.db as masterdb_db
    monkeypatch.setattr(masterdb_db, "DB_URL", db_url)

    import auth_service
    import unified_auth_runtime
    import api.main as masterdb_main
    import api.auth as masterdb_auth

    masterdb_db.initialize_database()
    auth_service.init_users_table(db_path=db_url)
    unified_auth_runtime.init_governance_audit_table()

    tokens = {}
    for email, role in [
        ("vana@gmail.com", "ADMIN"),
        ("feild@gmail.com", "FIELD_AGENT"),
        ("forest@gmail.com", "FOREST_OFFICER"),
        ("dweller@gmail.com", "FOREST_DWELLER"),
    ]:
        ok, msg, code, sess = auth_service.authenticate_user(email, "vana", role, db_path=db_url)
        assert ok is True, f"Failed to auth {role}: {msg}"
        assert code == 200
        tokens[role] = sess["access_token"]

    return {
        "db_file": db_file,
        "db_url": db_url,
        "masterdb_db": masterdb_db,
        "masterdb_main": masterdb_main,
        "masterdb_auth": masterdb_auth,
        "auth_service": auth_service,
        "tokens": tokens,
        "client": TestClient(masterdb_main.app),
    }


def _run_app_js(js_body: str, auth_role: str = "FIELD_AGENT", token: str = "test-token", on_line: bool = True, mock_fetch_js: str = "") -> dict:
    """Executes real app.js inside a Node.js VM harness with full DOM & event stubs."""
    node_exe = shutil.which("node")
    if not node_exe:
        pytest.skip("Node.js not available in PATH")

    app_js_path = str((FRONTEND_DIR / "app.js").resolve())
    default_fetch = """
  async (url, opts) => {
    capturedFetches.push({ url, opts });
    const parsed = JSON.parse(opts.body);
    return {
      status: 201,
      ok: true,
      json: async () => ({
        status: "ACCEPTED",
        observation_id: parsed.observation_id,
        canonical_record_id: "CR-" + parsed.observation_id,
        trace_id: "VANA-TEST"
      }),
    };
  }
"""
    fetch_impl = mock_fetch_js.strip() or default_fetch.strip()
    role_val_js = "null" if auth_role is None else json.dumps({"role": auth_role, "email": f"{auth_role.lower()}@vana.local"})
    is_auth_js = "false" if (auth_role is None or not token) else "true"

    harness = f"""
const fs = require('fs');
const vm = require('vm');
const appJsSource = fs.readFileSync({json.dumps(app_js_path)}, 'utf8');

const elements = {{}};
const windowListeners = {{}};
let alertMessages = [];

function makeEl(id, initialVal = "") {{
  return {{
    id,
    value: initialVal,
    textContent: "",
    innerHTML: "",
    src: "",
    title: "",
    disabled: false,
    files: [],
    style: {{}},
    classList: {{ add(){{}}, remove(){{}}, contains(){{ return false; }} }},
    setAttribute(k, v){{ this[k] = v; }},
    getAttribute(k){{ return this[k] ?? null; }},
    appendChild(){{}},
    options: [],
  }};
}}

[
  ["formObsZone", "TC-Z03"],
  ["formObsParam", "canopy_height"],
  ["formObsValue", "8.4"],
  ["formObsUnit", "m"],
  ["formObsLat", "19.1288"],
  ["formObsLng", "72.9421"],
  ["formObsTimestamp", "2026-08-25T10:00:00Z"],
  ["formObsDeviceId", "G3-SENSOR-999"],
  ["formObsPhotoUrl", ""],
  ["formObsPhotoFile", ""],
  ["formObsPhotoPreview", ""],
  ["formObsPhotoImg", ""],
  ["formObsPhotoName", ""],
  ["obsIdempotencyKey", ""],
  ["obsPayloadTextarea", ""],
  ["obsIngestionResult", ""],
  ["btnSubmitObsPayload", ""],
  ["btnOpenSubmitObsModal", ""],
  ["btnSyncOfflineMonitoring", ""],
  ["observationSubmitModal", ""],
  ["obsFormContainer", ""],
  ["obsJsonContainer", ""],
  ["tabModeForm", ""],
  ["tabModeJson", ""],
  ["modalNetworkStatusText", ""],
  ["modalOfflineCountText", ""],
  ["modalNetworkStatus", ""],
  ["monOfflineStatusBar", ""],
  ["monOfflineStatusText", ""],
  ["foOfflineQueueVal", ""],
  ["gpsStatusMessage", ""],
].forEach(([id, v]) => {{ elements[id] = makeEl(id, v); }});

const capturedFetches = [];
const sandbox = {{
  console: {{ log(){{}}, warn(){{}}, error: (...a) => process.stderr.write(a.map(String).join(" ") + "\\n") }},
  process,
  capturedFetches,
  elements,
  alertMessages,
  alert: (msg) => alertMessages.push(String(msg)),
  URL: {{ createObjectURL: () => "blob:test-preview" }},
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
  navigator: {{ onLine: {"true" if on_line else "false"} }},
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
    addEventListener(evt, fn){{
      if (!windowListeners[evt]) windowListeners[evt] = [];
      windowListeners[evt].push(fn);
    }},
    dispatchEvent(evt){{
      const name = typeof evt === "string" ? evt : evt.type;
      (windowListeners[name] || []).forEach(fn => fn(evt));
    }},
    location: {{ search: "", hash: "" }},
    VANA_CONFIG: {{ G1_BASE: "/proxy/g1", G1_OBSERVATIONS: "/proxy/g1/observations", REQUEST_TIMEOUT_MS: 10000 }},
    VANA_AUTH: {{
      isAuthenticated: () => {is_auth_js},
      getCurrentUser: () => ({role_val_js}),
      getAccessToken: () => {json.dumps(token)},
      getAuthHeader: () => ({{"Authorization": "Bearer " + {json.dumps(token or "")}}}),
    }},
  }},
  fetch: {fetch_impl},
}};
sandbox.window.window = sandbox.window;
sandbox.window.fetch = sandbox.fetch;
sandbox.fetchLive = async () => {{}};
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
    return json.loads(res.stdout.strip())


def _sample_obs(obs_id: str = "TC-Z03-F01-SENSOR-OBS777") -> dict:
    parts = obs_id.split("-")
    mission_id = f"{parts[0]}-{parts[1]}-{parts[2]}"
    return {
        "contract_version": "2.2",
        "schema_version": "2.2",
        "observation_id": obs_id,
        "source_identity": "group3-field-edge",
        "survey_id": parts[0],
        "zone_id": parts[1],
        "flight_id": parts[2],
        "sensor_id": parts[3],
        "observation_seq": parts[4],
        "mission_id": mission_id,
        "observation_timestamp": "2026-08-25T10:00:00Z",
        "source_timestamp": "2026-08-25T10:00:00Z",
        "data_state": "CAPTURED",
        "synthetic_state": "CONTROLLED",
        "quality_state": "CAPTURED",
        "calibration_state": "NOT_VERIFIED",
        "device_id": "G3-SENSOR-999",
        "observation_type": "canopy_height",
        "capture_method": "sensor",
        "processing_status": "raw",
        "measurement": 8.4,
        "unit": "m",
        "accuracy": "NOT_VERIFIED",
        "location": {
            "latitude": 19.1288,
            "longitude": 72.9421,
            "altitude_m": 12.0,
            "gnss_status": "NOT_VERIFIED",
            "position_accuracy_m": None,
        },
        "raw_artifact": "TC-Z03/sensor/log_OBS777.txt",
        "raw_artifact_integrity": {
            "checksum_sha256": None,
            "hash_algorithm": None,
            "artifact_type": "sensor_reading",
        },
        "provenance_reference": "TC-Z03/qa/qa_field.json",
        "provenance": {
            "device_id": "G3-SENSOR-999",
            "mission_id": mission_id,
            "captured_at": "2026-08-25T10:00:00Z",
            "raw_artifact": "TC-Z03/sensor/log_OBS777.txt",
            "operator": "Field Agent",
            "qa_record": "TC-Z03/qa/qa_field.json",
        },
    }


def test_01_field_agent_observation_accepted_and_retrieved(isolated_env):
    client = isolated_env["client"]
    obs = _sample_obs("TC-Z03-F01-SENSOR-OBS801")
    res = client.post(
        "/observations",
        json=obs,
        headers={"Authorization": f"Bearer {isolated_env['tokens']['FIELD_AGENT']}", "Idempotency-Key": f"IK-{obs['observation_id']}"},
    )
    assert res.status_code == 201
    body = res.json()
    assert body["status"] == "ACCEPTED"
    get_res = client.get(f"/observations/{obs['observation_id']}")
    assert get_res.status_code == 200
    assert get_res.json()["observation"]["observation_id"] == obs["observation_id"]


def test_02_admin_observation_accepted(isolated_env):
    client = isolated_env["client"]
    obs = _sample_obs("TC-Z03-F01-SENSOR-OBS802")
    res = client.post(
        "/observations",
        json=obs,
        headers={"Authorization": f"Bearer {isolated_env['tokens']['ADMIN']}"},
    )
    assert res.status_code == 201


def test_03_unauthenticated_and_expired_rejected_401_fail_closed(isolated_env):
    client = isolated_env["client"]
    obs = _sample_obs("TC-Z03-F01-SENSOR-OBS803")

    # Missing header (even with VANA_ENV=development and VANA_REQUIRE_AUTH=0)
    assert client.post("/observations", json=obs).status_code == 401
    assert client.post("/observations", json=obs, headers={"Authorization": "Basic abc"}).status_code == 401
    assert client.post("/observations", json=obs, headers={"Authorization": "Bearer   "}).status_code == 401
    assert client.post("/observations", json=obs, headers={"Authorization": "Bearer bogus-token"}).status_code == 401

    # Expired session token
    conn = sqlite3.connect(isolated_env["db_file"])
    conn.execute(
        "INSERT INTO user_sessions (token, user_id, user_json, created_at, expires_at) VALUES (?, ?, ?, ?, ?)",
        ("expired-tok", "U-EXP", json.dumps({"id": "U-EXP", "role": "FIELD_AGENT"}), 100.0, 200.0),
    )
    conn.commit()
    conn.close()
    assert client.post("/observations", json=obs, headers={"Authorization": "Bearer expired-tok"}).status_code == 401


def test_04_forest_officer_and_forest_dweller_rejected_403(isolated_env):
    client = isolated_env["client"]
    obs = _sample_obs("TC-Z03-F01-SENSOR-OBS804")

    fo_res = client.post(
        "/observations",
        json=obs,
        headers={"Authorization": f"Bearer {isolated_env['tokens']['FOREST_OFFICER']}"},
    )
    assert fo_res.status_code == 403

    fd_res = client.post(
        "/observations",
        json=obs,
        headers={"Authorization": f"Bearer {isolated_env['tokens']['FOREST_DWELLER']}"},
    )
    assert fd_res.status_code == 403


def test_05_api_auth_tuple_unpack_and_fail_closed_session_error(isolated_env, monkeypatch):
    from fastapi import HTTPException
    masterdb_auth = isolated_env["masterdb_auth"]
    masterdb_main = isolated_env["masterdb_main"]

    # api/auth.py must unpack 4-tuple from auth_service.get_session_user correctly
    user = masterdb_auth.require_field_agent_or_admin(f"Bearer {isolated_env['tokens']['FIELD_AGENT']}")
    assert user["role"] == "FIELD_AGENT"

    with pytest.raises(HTTPException) as exc_fo:
        masterdb_auth.require_field_agent_or_admin(f"Bearer {isolated_env['tokens']['FOREST_OFFICER']}")
    assert exc_fo.value.status_code == 403

    with pytest.raises(HTTPException) as exc_bad:
        masterdb_auth.get_current_user("Bearer unknown-token")
    assert exc_bad.value.status_code == 401

    # verify_write_auth fails closed (503) if DB connection fails instead of returning None
    def _boom():
        raise RuntimeError("DB offline")

    monkeypatch.setattr(masterdb_main, "get_connection", _boom)
    res = isolated_env["client"].post(
        "/observations",
        json=_sample_obs("TC-Z03-F01-SENSOR-OBS805"),
        headers={"Authorization": f"Bearer {isolated_env['tokens']['FIELD_AGENT']}"},
    )
    assert res.status_code == 503


def test_06_client_validation_rejects_invalid_fields_without_fetch():
    out = _run_app_js("""
      const cases = [];

      // 1. Out of range latitude (> 90)
      openObservationSubmitModal('form');
      elements['formObsLat'].value = "91.5";
      await submitObservationPayload();
      cases.push({ name: 'bad_lat', html: elements['obsIngestionResult'].innerHTML, fetches: capturedFetches.length });

      // 2. Out of range longitude (< -180)
      openObservationSubmitModal('form');
      elements['formObsLat'].value = "19.1288";
      elements['formObsLng'].value = "-181";
      await submitObservationPayload();
      cases.push({ name: 'bad_lng', html: elements['obsIngestionResult'].innerHTML, fetches: capturedFetches.length });

      // 3. Impossible Gregorian date (2026 non-leap Feb 29 & Feb 30)
      elements['formObsLng'].value = "72.9421";
      elements['formObsTimestamp'].value = "2026-02-29T10:00:00Z";
      await submitObservationPayload();
      cases.push({ name: 'bad_gregorian', html: elements['obsIngestionResult'].innerHTML, fetches: capturedFetches.length });

      // 4. Unregistered device
      elements['formObsTimestamp'].value = "2026-08-25T10:00:00Z";
      elements['formObsDeviceId'].value = "ROGUE-DEVICE-01";
      await submitObservationPayload();
      cases.push({ name: 'bad_device', html: elements['obsIngestionResult'].innerHTML, fetches: capturedFetches.length });

      // 5. Missing unit / blank zone
      elements['formObsDeviceId'].value = "G3-SENSOR-999";
      elements['formObsUnit'].value = "   ";
      elements['formObsZone'].value = "";
      await submitObservationPayload();
      cases.push({ name: 'bad_unit_zone', html: elements['obsIngestionResult'].innerHTML, fetches: capturedFetches.length });

      // 6. Invalid evidence file type and oversize file
      elements['formObsZone'].value = "TC-Z03";
      elements['formObsUnit'].value = "m";
      elements['formObsPhotoFile'].files = [{ name: "malware.exe", type: "application/x-msdownload", size: 1024 }];
      await submitObservationPayload();
      cases.push({ name: 'bad_file_type', html: elements['obsIngestionResult'].innerHTML, fetches: capturedFetches.length });

      elements['formObsPhotoFile'].files = [{ name: "huge.jpg", type: "image/jpeg", size: 15 * 1024 * 1024 }];
      await submitObservationPayload();
      cases.push({ name: 'bad_file_size', html: elements['obsIngestionResult'].innerHTML, fetches: capturedFetches.length });

      process.stdout.write(JSON.stringify({ cases }));
    """)
    for c in out["cases"]:
        assert c["fetches"] == 0, f"Case {c['name']} unexpectedly called fetch"
        assert "Client Validation Failed" in c["html"], f"Missing validation banner for {c['name']}: {c['html']}"


def test_07_client_validation_allows_numeric_zero():
    out = _run_app_js("""
      openObservationSubmitModal('form');
      elements['formObsValue'].value = "0";
      elements['formObsLat'].value = "0";
      elements['formObsLng'].value = "0";
      elements['formObsPhotoFile'].files = [{ name: "canopy.jpg", type: "image/jpeg", size: 2048 }];
      await submitObservationPayload();
      process.stdout.write(JSON.stringify({
        fetches: capturedFetches.length,
        body: JSON.parse(capturedFetches[0].opts.body),
        result: elements['obsIngestionResult'].innerHTML,
      }));
    """)
    assert out["fetches"] == 1
    assert out["body"]["measurement"] == 0
    assert out["body"]["location"]["latitude"] == 0
    assert out["body"]["location"]["longitude"] == 0
    assert "Observation Accepted" in out["result"]


def test_08_frontend_rbac_gating_roles():
    for blocked_role in ("FOREST_OFFICER", "FOREST_DWELLER", None):
        out = _run_app_js(
            """
              applyObservationSubmissionRbac();
              const perm = canSubmitObservations();
              openObservationSubmitModal('form');
              await submitObservationPayload();
              process.stdout.write(JSON.stringify({
                perm,
                btnOpenDisabled: elements['btnOpenSubmitObsModal'].disabled,
                btnSubmitDisabled: elements['btnSubmitObsPayload'].disabled,
                btnSyncDisabled: elements['btnSyncOfflineMonitoring'].disabled,
                fetches: capturedFetches.length,
                resultHtml: elements['obsIngestionResult'].innerHTML,
              }));
            """,
            auth_role=blocked_role,
            token="" if blocked_role is None else "tok",
        )
        assert out["perm"]["allowed"] is False
        assert out["btnOpenDisabled"] is True
        assert out["btnSubmitDisabled"] is True
        assert out["btnSyncDisabled"] is True
        assert out["fetches"] == 0

    for ok_role in ("FIELD_AGENT", "ADMIN"):
        out = _run_app_js(
            """
              applyObservationSubmissionRbac();
              const perm = canSubmitObservations();
              process.stdout.write(JSON.stringify({
                perm,
                btnOpenDisabled: elements['btnOpenSubmitObsModal'].disabled,
                btnSubmitDisabled: elements['btnSubmitObsPayload'].disabled,
              }));
            """,
            auth_role=ok_role,
            token="tok",
        )
        assert out["perm"]["allowed"] is True
        assert out["btnOpenDisabled"] is False
        assert out["btnSubmitDisabled"] is False


def test_09_offline_queue_pending_dedup_and_no_false_masterdb_claim():
    out = _run_app_js(
        """
          openObservationSubmitModal('form');
          await submitObservationPayload();
          const result1 = elements['obsIngestionResult'].innerHTML;
          // Submitting identical key/observation_id again while offline must deduplicate
          await submitObservationPayload();
          const q = getOfflineQueue();
          process.stdout.write(JSON.stringify({
            queueLen: q.length,
            item: q[0],
            result1,
            foStat: elements['foOfflineQueueVal'].textContent,
            fetches: capturedFetches.length,
          }));
        """,
        on_line=False,
    )
    assert out["fetches"] == 0
    assert out["queueLen"] == 1
    assert out["item"]["status"] == "PENDING_SYNC"
    assert out["item"]["observation_id"] == out["item"]["payload"]["observation_id"]
    assert "Not Yet Persisted to MasterDB" in out["result1"]
    assert "PENDING_SYNC" in out["result1"]
    assert "1 Pending Sync" in out["foStat"]


def test_10_offline_auto_sync_on_online_reconnect_lifecycle():
    out = _run_app_js(
        """
          openObservationSubmitModal('form');
          const item = saveToOfflineQueue(JSON.parse((syncFormToJson(), elements['obsPayloadTextarea'].value)), elements['obsIdempotencyKey'].value);
          // Simulate browser coming back online
          navigator.onLine = true;
          window.dispatchEvent('online');
          // Flush microtasks for async syncOfflineQueue triggered by listener
          for (let i = 0; i < 12; i++) await Promise.resolve();
          const q = getOfflineQueue();
          const obsFetches = capturedFetches.filter(f => String(f.url).includes('/observations') && f.opts && f.opts.method === 'POST');
          process.stdout.write(JSON.stringify({
            fetches: obsFetches.length,
            headerKey: obsFetches[0].opts.headers['Idempotency-Key'],
            itemBefore: item.status,
            itemAfter: q[0],
            foStat: elements['foOfflineQueueVal'].textContent,
          }));
        """,
        on_line=False,
    )
    assert out["itemBefore"] == "PENDING_SYNC"
    assert out["fetches"] == 1
    assert out["itemAfter"]["status"] == "SYNCHRONIZED"
    assert out["itemAfter"]["canonical_record_id"] == "CR-" + out["itemAfter"]["observation_id"]
    assert out["headerKey"] == out["itemAfter"]["idempotency_key"]
    assert "0 Pending (1 Synced)" in out["foStat"]


def test_11_offline_sync_failure_403_409_400_and_retry_on_network_error():
    mock_fetch = """
      async (url, opts) => {
        capturedFetches.push({ url, opts });
        const body = JSON.parse(opts.body);
        if (body.observation_id.endsWith("OBS001")) {
          return { status: 409, ok: false, json: async () => ({ status: "IDEMPOTENCY_CONFLICT", message: "Key payload mismatch" }) };
        }
        if (body.observation_id.endsWith("OBS002")) {
          return { status: 403, ok: false, json: async () => ({ detail: "Forbidden role" }) };
        }
        throw new Error("Simulated socket timeout");
      }
    """
    out = _run_app_js(
        """
          saveToOfflineQueue({ observation_id: "TC-Z03-F01-SENSOR-OBS001" }, "IK-OBS001");
          saveToOfflineQueue({ observation_id: "TC-Z03-F01-SENSOR-OBS002" }, "IK-OBS002");
          saveToOfflineQueue({ observation_id: "TC-Z03-F01-SENSOR-OBS003" }, "IK-OBS003");
          const summary = await syncOfflineQueue({ autoTriggered: true });
          const q = getOfflineQueue();
          process.stdout.write(JSON.stringify({ summary, q }));
        """,
        mock_fetch_js=mock_fetch,
    )
    assert out["summary"]["attempted"] == 3
    assert out["summary"]["failed"] == 2
    assert out["summary"]["pending"] == 1

    by_id = {x["observation_id"]: x for x in out["q"]}
    assert by_id["TC-Z03-F01-SENSOR-OBS001"]["status"] == "FAILED"
    assert by_id["TC-Z03-F01-SENSOR-OBS001"]["http_status"] == 409
    assert "Key payload mismatch" in by_id["TC-Z03-F01-SENSOR-OBS001"]["last_error"]

    assert by_id["TC-Z03-F01-SENSOR-OBS002"]["status"] == "FAILED"
    assert by_id["TC-Z03-F01-SENSOR-OBS002"]["http_status"] == 403

    assert by_id["TC-Z03-F01-SENSOR-OBS003"]["status"] == "PENDING_SYNC"
    assert by_id["TC-Z03-F01-SENSOR-OBS003"]["retries"] == 1
    assert "Simulated socket timeout" in by_id["TC-Z03-F01-SENSOR-OBS003"]["last_error"]


def test_12_idempotency_replay_and_conflict_on_masterdb(isolated_env):
    client = isolated_env["client"]
    obs = _sample_obs("TC-Z03-F01-SENSOR-OBS812")
    headers = {
        "Authorization": f"Bearer {isolated_env['tokens']['FIELD_AGENT']}",
        "Idempotency-Key": "IK-PHASE3B-REPLAY-812",
    }
    r1 = client.post("/observations", json=obs, headers=headers)
    assert r1.status_code == 201

    r2 = client.post("/observations", json=obs, headers=headers)
    assert r2.status_code == 200
    assert r2.json()["status"] == "IDEMPOTENT_REPLAY"
    assert r2.json()["canonical_record_id"] == r1.json()["canonical_record_id"]

    mutated = dict(obs)
    mutated["measurement"] = 42.0
    r3 = client.post("/observations", json=mutated, headers=headers)
    assert r3.status_code == 409
    assert r3.json()["status"] == "IDEMPOTENCY_CONFLICT"
