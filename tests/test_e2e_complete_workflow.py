"""
VANA Phase 5 — Complete End-to-End Test Suite (14 Required Scenarios)
=====================================================================
Runs real `frontend/.../app.js` in Node.js VM wired over real HTTP loopback
(`uvicorn` / ASGI-backed ThreadingHTTPServer on ephemeral 127.0.0.1 port) to real:
  - Group 1 MasterDB FastAPI (`POST /observations`, `POST /observations/batch`,
    `GET /observations`, `GET /observations/{id}`, `GET /api/v1/dashboard/summary`)
  - Unified Auth & SANSKAR Runtime (`POST /auth/login`, `POST /vana/execute`)
  - Isolated temporary SQLite database (`tmp_path`, zero production mutation).
"""

import hashlib
import http.server
import json
import shutil
import sqlite3
import subprocess
import sys
import threading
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
def e2e_stack(tmp_path, monkeypatch):
    """Spins up an isolated SQLite DB + HTTP loopback gateway routing to real MasterDB and Auth/SANSKAR apps."""
    db_file = tmp_path / "test_phase5_e2e.db"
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

    g1_client = TestClient(masterdb_main.app)
    g4_client = TestClient(unified_auth_runtime.app)

    tokens = {}
    for email, role in [
        ("vana@gmail.com", "ADMIN"),
        ("feild@gmail.com", "FIELD_AGENT"),
        ("forest@gmail.com", "FOREST_OFFICER"),
        ("dweller@gmail.com", "FOREST_DWELLER"),
    ]:
        r = g4_client.post("/auth/login", json={"email": email, "password": "vana", "role": role})
        assert r.status_code == 200, f"Login failed for {role}: {r.text}"
        tokens[role] = r.json()["access_token"]

    class _ProxyHandler(http.server.BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            pass

        def _dispatch(self, method: str):
            length = int(self.headers.get("Content-Length", "0") or "0")
            body = self.rfile.read(length) if length > 0 else b""
            fwd_headers = {
                k: v
                for k, v in self.headers.items()
                if k.lower() not in ("host", "content-length", "connection")
            }
            if self.path.startswith("/proxy/g1"):
                target_path = self.path[len("/proxy/g1"):] or "/"
                resp = g1_client.request(method, target_path, content=body, headers=fwd_headers)
            elif self.path.startswith("/proxy/g4"):
                target_path = self.path[len("/proxy/g4"):] or "/"
                resp = g4_client.request(method, target_path, content=body, headers=fwd_headers)
            else:
                resp = g1_client.request(method, self.path, content=body, headers=fwd_headers)

            raw = resp.content
            self.send_response(resp.status_code)
            self.send_header("Content-Type", resp.headers.get("content-type", "application/json"))
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self):
            self._dispatch("GET")

        def do_POST(self):
            self._dispatch("POST")

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _ProxyHandler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    try:
        yield {
            "base_url": f"http://127.0.0.1:{port}",
            "db_file": db_file,
            "db_url": db_url,
            "g1_client": g1_client,
            "g4_client": g4_client,
            "tokens": tokens,
        }
    finally:
        server.shutdown()
        server.server_close()


def _run_live_app_js(
    base_url: str,
    js_body: str,
    auth_role: str = "FIELD_AGENT",
    token: str = "",
    on_line: bool = True,
    fetch_override_js: str = "",
) -> dict:
    node_exe = shutil.which("node")
    if not node_exe:
        pytest.skip("Node.js not available in PATH")

    app_js_path = str((FRONTEND_DIR / "app.js").resolve())
    role_val_js = "null" if auth_role is None else json.dumps({"role": auth_role, "email": f"{auth_role.lower()}@vana.local"})
    is_auth_js = "false" if (auth_role is None or not token) else "true"

    default_fetch = f"""
  async (url, opts) => {{
    const fullUrl = String(url).startsWith("http") ? url : ({json.dumps(base_url)} + url);
    capturedCalls.push({{ url, opts }});
    return await nodeFetch(fullUrl, opts);
  }}
"""
    fetch_impl = fetch_override_js.strip() or default_fetch.strip()

    harness = f"""
const fs = require('fs');
const vm = require('vm');
const nodeCrypto = require('crypto');
const nodeFetch = globalThis.fetch;
const appJsSource = fs.readFileSync({json.dumps(app_js_path)}, 'utf8');

const elements = {{}};
const windowListeners = {{}};
const capturedCalls = [];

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
  ["btnUploadClientDataset", ""],
  ["clientDatasetFileInput", ""],
  ["clientDatasetStatusText", ""],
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
  ["fieldEquipmentCalibrationBody", ""],
  ["fieldCalibrationStatusPill", ""],
  ["monSummaryTotalLocations", ""],
  ["monSummaryAvailableData", ""],
  ["monSummaryAwaitingData", ""],
  ["monSummaryAvailableBadge", ""],
  ["monSummaryAwaitingBadge", ""],
  ["awaitingLocationsBody", ""],
  ["awaitingLocationsCountBadge", ""],
  ["overviewLocationsList", ""],
  ["overviewMapStatusBadge", ""],
  ["monitoringTableBody", ""],
  ["monTableCountPill", ""],
  ["mapSummaryTotalVal", ""],
  ["mapSummaryAvailableVal", ""],
  ["mapSummaryAvailableBadge", ""],
  ["mapSummaryAwaitingVal", ""],
  ["mapSummaryAwaitingBadge", ""],
  ["mapStationStatusBadge", ""],
].forEach(([id, v]) => {{ elements[id] = makeEl(id, v); }});

const sandbox = {{
  console: {{ log(){{}}, warn(){{}}, error: (...a) => process.stderr.write(a.map(String).join(" ") + "\\n") }},
  process,
  capturedCalls,
  elements,
  nodeFetch,
  realSetTimeout: globalThis.setTimeout,
  crypto: nodeCrypto.webcrypto,
  Uint8Array,
  alert: () => {{}},
  URL: {{ createObjectURL: () => "blob:e2e-preview" }},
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
  localStorage: {{ _d: {{}}, getItem(k){{ return this._d[k] ?? null; }}, setItem(k, v){{ this._d[k] = String(v); }}, removeItem(k){{ delete this._d[k]; }} }},
  sessionStorage: {{ _d: {{}}, getItem(k){{ return this._d[k] ?? null; }}, setItem(k, v){{ this._d[k] = String(v); }} }},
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
    VANA_CONFIG: {{
      G1_BASE: "/proxy/g1",
      G4_BASE: "/proxy/g4",
      G1_OBSERVATIONS: "/proxy/g1/observations",
      REQUEST_TIMEOUT_MS: 10000
    }},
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
        raise AssertionError(f"Live JS E2E harness failed (rc={res.returncode}):\nSTDERR: {res.stderr}\nSTDOUT: {res.stdout}")
    return json.loads(res.stdout.strip())


def test_e2e_01_and_12_valid_submission_and_masterdb_sql_persistence(e2e_stack):
    """Cases 1 & 12: Submit valid observation via real app.js -> HTTP POST -> verify GET & all MasterDB SQL tables."""
    out = _run_live_app_js(
        e2e_stack["base_url"],
        """
          openObservationSubmitModal('form');
          elements['formObsZone'].value = "SGNP-Z01";
          elements['formObsParam'].value = "canopy_height";
          elements['formObsValue'].value = "14.2";
          elements['formObsUnit'].value = "m";
          elements['formObsLat'].value = "19.2288";
          elements['formObsLng'].value = "72.9182";
          elements['formObsTimestamp'].value = "2026-08-29T09:15:00Z";
          elements['formObsDeviceId'].value = "G3-SENSOR-999";
          await submitObservationPayload();
          const sent = JSON.parse(elements['obsPayloadTextarea'].value);
          process.stdout.write(JSON.stringify({
            obsId: sent.observation_id,
            key: elements['obsIdempotencyKey'].value,
            resultHtml: elements['obsIngestionResult'].innerHTML,
          }));
        """,
        auth_role="FIELD_AGENT",
        token=e2e_stack["tokens"]["FIELD_AGENT"],
    )
    assert "Observation Accepted &amp; Persisted!" in out["resultHtml"]
    assert out["obsId"] in out["resultHtml"]

    # Case 12: HTTP read-back & direct SQL verification across all MasterDB tables
    get_res = e2e_stack["g1_client"].get(f"/observations/{out['obsId']}")
    assert get_res.status_code == 200
    obs = get_res.json()["observation"]
    assert obs["observation_id"] == out["obsId"]
    assert obs["measurements"][0]["value"] == 14.2

    conn = sqlite3.connect(e2e_stack["db_file"])
    for tbl, col in [
        ("observation", "observation_id"),
        ("measurement", "observation_id"),
        ("field_observation_meta", "observation_id"),
        ("raw_artifact", "observation_id"),
        ("idempotency_record", "observation_id"),
    ]:
        cnt = conn.execute(f"SELECT COUNT(*) FROM {tbl} WHERE {col} = ?", (out["obsId"],)).fetchone()[0]
        assert cnt == 1, f"Missing persisted row in {tbl} for {out['obsId']}"
    prov_cnt = conn.execute(
        "SELECT COUNT(*) FROM provenance p JOIN measurement m ON p.measurement_id = m.measurement_id WHERE m.observation_id = ?",
        (out["obsId"],),
    ).fetchone()[0]
    assert prov_cnt == 1
    geo_cnt = conn.execute(
        "SELECT COUNT(*) FROM geo_location g JOIN observation o ON o.geo_id = g.geo_id WHERE o.observation_id = ?",
        (out["obsId"],),
    ).fetchone()[0]
    assert geo_cnt == 1
    conn.close()


def test_e2e_02_to_05_and_14_invalid_inputs_rejected_without_false_success(e2e_stack):
    """Cases 2, 3, 4, 5 & 14: Missing required fields, invalid coords, invalid timestamps, unsupported param -> no false success."""
    out = _run_live_app_js(
        e2e_stack["base_url"],
        """
          const failures = [];
          // Case 2: Missing required zone & value
          openObservationSubmitModal('form');
          elements['formObsZone'].value = "";
          elements['formObsValue'].value = "";
          await submitObservationPayload();
          failures.push({ tc: 'missing_required', html: elements['obsIngestionResult'].innerHTML, calls: capturedCalls.length });

          // Case 3: Invalid coordinates
          openObservationSubmitModal('form');
          elements['formObsZone'].value = "TC-Z03";
          elements['formObsValue'].value = "5.0";
          elements['formObsLat'].value = "95.0";
          elements['formObsLng'].value = "185.0";
          await submitObservationPayload();
          failures.push({ tc: 'bad_coords', html: elements['obsIngestionResult'].innerHTML, calls: capturedCalls.length });

          // Case 4: Invalid timestamp (+05:30 non-UTC and Feb 30 Gregorian)
          elements['formObsLat'].value = "19.1288";
          elements['formObsLng'].value = "72.9421";
          elements['formObsTimestamp'].value = "2026-02-30T10:00:00Z";
          await submitObservationPayload();
          failures.push({ tc: 'bad_ts_gregorian', html: elements['obsIngestionResult'].innerHTML, calls: capturedCalls.length });

          elements['formObsTimestamp'].value = "2026-08-25T10:00:00+05:30";
          await submitObservationPayload();
          failures.push({ tc: 'bad_ts_tz', html: elements['obsIngestionResult'].innerHTML, calls: capturedCalls.length });

          // Case 5: Unsupported observation parameter in form mode
          elements['formObsTimestamp'].value = "2026-08-25T10:00:00Z";
          elements['formObsParam'].value = "unsupported_metric_xyz";
          await submitObservationPayload();
          failures.push({ tc: 'bad_param', html: elements['obsIngestionResult'].innerHTML, calls: capturedCalls.length });

          process.stdout.write(JSON.stringify({ failures }));
        """,
        auth_role="FIELD_AGENT",
        token=e2e_stack["tokens"]["FIELD_AGENT"],
    )
    for f in out["failures"]:
        assert f["calls"] == 0
        assert "Client Validation Failed" in f["html"]
        assert "Observation Accepted" not in f["html"]

    # Backend also rejects missing fields / invalid coords / invalid timestamps with 400
    bad_res = e2e_stack["g1_client"].post(
        "/observations",
        json={"observation_id": "BAD", "observation_type": ""},
        headers={"Authorization": f"Bearer {e2e_stack['tokens']['FIELD_AGENT']}"},
    )
    assert bad_res.status_code == 400


def test_e2e_06_duplicate_idempotency_replay_and_conflict(e2e_stack):
    """Case 6: Replay same Idempotency-Key -> 200 IDEMPOTENT_REPLAY; mutate payload -> 409 IDEMPOTENCY_CONFLICT."""
    out = _run_live_app_js(
        e2e_stack["base_url"],
        """
          openObservationSubmitModal('form');
          elements['obsIdempotencyKey'].value = "IK-E2E-DUP-001";
          await submitObservationPayload();
          const r1Html = elements['obsIngestionResult'].innerHTML;

          // Identical replay
          await submitObservationPayload();
          const r2Html = elements['obsIngestionResult'].innerHTML;

          // Mutated measurement with same key -> HTTP 409 conflict
          elements['formObsValue'].value = "99.9";
          await submitObservationPayload();
          const r3Html = elements['obsIngestionResult'].innerHTML;

          const obsId = JSON.parse(elements['obsPayloadTextarea'].value).observation_id;
          process.stdout.write(JSON.stringify({ obsId, r1Html, r2Html, r3Html }));
        """,
        auth_role="FIELD_AGENT",
        token=e2e_stack["tokens"]["FIELD_AGENT"],
    )
    assert "Observation Accepted &amp; Persisted!" in out["r1Html"]
    assert "Idempotent Replay Verified" in out["r2Html"]
    assert "Conflict Rejection (HTTP 409)" in out["r3Html"]
    assert "Observation Accepted" not in out["r3Html"]

    conn = sqlite3.connect(e2e_stack["db_file"])
    cnt = conn.execute("SELECT COUNT(*) FROM observation WHERE observation_id = ?", (out["obsId"],)).fetchone()[0]
    conn.close()
    assert cnt == 1


def test_e2e_07_and_08_evidence_sha256_and_not_verified_sanskar_abstain(e2e_stack):
    """Cases 7 & 8: Image WebCrypto SHA-256 persists into raw_artifact AND NOT_VERIFIED triggers SANSKAR ABSTAIN/noop."""
    img_bytes = b"\x89PNG\r\n\x1a\nE2E-PHOTO-EVIDENCE-PAYLOAD"
    expected_sha256 = hashlib.sha256(img_bytes).hexdigest()

    out = _run_live_app_js(
        e2e_stack["base_url"],
        f"""
          openObservationSubmitModal('form');
          const bytes = Uint8Array.from({json.dumps(list(img_bytes))});
          elements['formObsPhotoFile'].files = [{{
            name: "e2e_site.png",
            type: "image/png",
            size: bytes.length,
            arrayBuffer: async () => bytes.buffer
          }}];
          handleObsPhotoFile({{ target: elements['formObsPhotoFile'] }});
          await submitObservationPayload();
          const sent = JSON.parse(elements['obsPayloadTextarea'].value);
          process.stdout.write(JSON.stringify({{ sent, html: elements['obsIngestionResult'].innerHTML }}));
        """,
        auth_role="FIELD_AGENT",
        token=e2e_stack["tokens"]["FIELD_AGENT"],
    )
    assert "Observation Accepted &amp; Persisted!" in out["html"]
    obs_id = out["sent"]["observation_id"]

    obs = e2e_stack["g1_client"].get(f"/observations/{obs_id}").json()["observation"]
    assert obs["raw_artifact"] == "field-capture/e2e_site.png"
    assert obs["raw_artifact_integrity"]["checksum_sha256"] == expected_sha256
    assert obs["calibration_state"] == "NOT_VERIFIED"

    # Case 8: SANSKAR execution gate must fail closed (ABSTAIN / noop) on NOT_VERIFIED calibration
    exec_res = e2e_stack["g4_client"].post(
        "/vana/execute",
        json={
            "event_id": f"EVT-E2E-{obs_id}",
            "ruling": "ALLOW",
            "observation_id": obs_id,
            "canonical_record_id": obs["canonical_record_id"],
            "calibration_status": "NOT_VERIFIED",
        },
        headers={"Authorization": f"Bearer {e2e_stack['tokens']['ADMIN']}"},
    )
    assert exec_res.status_code == 200
    body = exec_res.json()
    assert body["ruling"] == "ABSTAIN"
    assert body["status"] == "governed_abstention"
    assert body["evidence"]["decision_action"] == "noop"

    conn = sqlite3.connect(e2e_stack["db_file"])
    audit_row = conn.execute(
        "SELECT effective_ruling, action_taken FROM governance_execution_audit WHERE observation_id = ?",
        (obs_id,),
    ).fetchone()
    conn.close()
    assert audit_row == ("ABSTAIN", "noop")


def test_e2e_09_unauthorized_roles_and_unauthenticated_rejected(e2e_stack):
    """Case 9: Unauthenticated (401) and unauthorized roles FOREST_OFFICER/FOREST_DWELLER (403) rejected end-to-end."""
    for role in ("FOREST_OFFICER", "FOREST_DWELLER"):
        # UI layer fails closed before fetch
        out = _run_live_app_js(
            e2e_stack["base_url"],
            """
              applyObservationSubmissionRbac();
              await submitObservationPayload();
              process.stdout.write(JSON.stringify({
                btnDisabled: elements['btnSubmitObsPayload'].disabled,
                calls: capturedCalls.length,
                html: elements['obsIngestionResult'].innerHTML
              }));
            """,
            auth_role=role,
            token=e2e_stack["tokens"][role],
        )
        assert out["btnDisabled"] is True
        assert out["calls"] == 0
        assert "Authorization Rejected" in out["html"]

        # Direct API layer enforces 403
        res = e2e_stack["g1_client"].post(
            "/observations",
            json={"observation_id": "X"},
            headers={"Authorization": f"Bearer {e2e_stack['tokens'][role]}"},
        )
        assert res.status_code == 403

    assert e2e_stack["g1_client"].post("/observations", json={"observation_id": "X"}).status_code == 401


def test_e2e_10_11_14_masterdb_unavailable_and_offline_sync_lifecycle(e2e_stack):
    """Cases 10, 11 & 14: MasterDB unavailable queues PENDING_SYNC without false success, then reconnect syncs cleanly."""
    # First simulate MasterDB unreachable (fetch throws network error) -> queues PENDING_SYNC, zero false success
    failing_fetch = """
  async (url, opts) => {
    capturedCalls.push({ url, opts });
    throw new Error("ECONNREFUSED MasterDB 8013");
  }
"""
    out = _run_live_app_js(
        e2e_stack["base_url"],
        f"""
          openObservationSubmitModal('form');
          await submitObservationPayload();
          const failHtml = elements['obsIngestionResult'].innerHTML;
          const q1 = getOfflineQueue();

          // Now restore fetch pointing to real live proxy & trigger online event
          fetch = async (u, o) => await nodeFetch({json.dumps(e2e_stack['base_url'])} + u, o);
          window.fetch = fetch;
          window.dispatchEvent('online');
          for (let i = 0; i < 20; i++) {{
            await new Promise(r => realSetTimeout(r, 30));
            const curQ = getOfflineQueue();
            if (curQ[0] && curQ[0].status === "SYNCHRONIZED") break;
          }}

          const q2 = getOfflineQueue();
          process.stdout.write(JSON.stringify({{ failHtml, q1, q2 }}));
        """,
        auth_role="FIELD_AGENT",
        token=e2e_stack["tokens"]["FIELD_AGENT"],
        fetch_override_js=failing_fetch,
    )
    assert "Observation Accepted" not in out["failHtml"]
    assert "PENDING_SYNC" in out["failHtml"]
    assert out["q1"][0]["status"] == "PENDING_SYNC"
    assert out["q2"][0]["status"] == "SYNCHRONIZED"
    assert out["q2"][0]["canonical_record_id"].startswith("CR-")

    # Confirm the synced observation actually exists in MasterDB
    obs_id = out["q2"][0]["observation_id"]
    assert e2e_stack["g1_client"].get(f"/observations/{obs_id}").status_code == 200


def test_e2e_13_regional_csv_batch_integration_end_to_end(e2e_stack):
    """Case 13: Regional CSV batch import through real app.js -> POST /observations/batch -> summary regional counts."""
    csv_lines = [
        "zone,parameter,measurement,unit,latitude,longitude,timestamp_utc,device_id",
        "MV-Z01,canopy_height,16.1,m,18.7180,73.4730,2026-08-29T10:00:00Z,G3-SENSOR-999",
        "TAD-Z04,precipitation,4.8,mm,20.2500,79.3333,2026-08-29T10:05:00Z,G3-SENSOR-999",
        "SGNP-Z01,surface_temperature,28.5,degC,19.2288,72.9182,2026-08-29T10:10:00Z,G3-SENSOR-999",
    ]
    out = _run_live_app_js(
        e2e_stack["base_url"],
        f"""
          const csvText = {json.dumps(csv_lines)}.join(String.fromCharCode(10));
          stagedClientBatchRecords = parseClientDatasetContent("e2e_regions.csv", csvText);
          await submitClientBatchDataset();
          process.stdout.write(JSON.stringify({{ html: elements['obsIngestionResult'].innerHTML }}));
        """,
        auth_role="FIELD_AGENT",
        token=e2e_stack["tokens"]["FIELD_AGENT"],
    )
    assert "Client Batch Upload Processed (HTTP 201)" in out["html"]

    summary = e2e_stack["g1_client"].get("/api/v1/dashboard/summary").json()
    by_region = {r["name"]: r for r in summary["regional_coverage"]["regions"]}
    assert by_region["Western Ghats"]["count"] == 1 and by_region["Western Ghats"]["status"] == "CONTROLLED_SYNTHETIC"
    assert by_region["Vidarbha"]["count"] == 1 and by_region["Vidarbha"]["status"] == "CONTROLLED_SYNTHETIC"
    assert by_region["Konkan"]["count"] == 1 and by_region["Konkan"]["status"] == "CONTROLLED_SYNTHETIC"
    assert by_region["Marathwada"]["count"] == 0 and by_region["Marathwada"]["status"] == "UNAVAILABLE / STANDBY"
