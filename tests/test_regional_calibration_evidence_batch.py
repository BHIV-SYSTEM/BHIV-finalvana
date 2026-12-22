"""
VANA Phase 4 — Regional Unification & Live Counts (GAP-06),
Photo Evidence WebCrypto SHA-256 Integrity (GAP-07),
and Client Dataset CSV/JSON Batch Ingestion Verification
==============================================================
Isolated temporary SQLite DB (`tmp_path`) + real `app.js` in Node.js VM.
Zero mutation of production/local `vana_api.db`.
"""

import hashlib
import json
import shutil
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
    db_file = tmp_path / "test_phase4_masterdb.db"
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

    return {
        "db_file": db_file,
        "db_url": db_url,
        "tokens": tokens,
        "client": TestClient(masterdb_main.app),
    }


def _make_obs(survey_id: str, zone_id: str, obs_seq: str, lat: float, lon: float, val: float = 12.4, unit: str = "m", obs_type: str = "canopy_height") -> dict:
    flight_id = "EXT"
    sensor_id = "SENSOR"
    obs_id = f"{survey_id}-{zone_id}-{flight_id}-{sensor_id}-{obs_seq}"
    mission_id = f"{survey_id}-{zone_id}-{flight_id}"
    return {
        "contract_version": "2.2",
        "schema_version": "2.2",
        "observation_id": obs_id,
        "source_identity": "client-regional-import",
        "survey_id": survey_id,
        "zone_id": zone_id,
        "flight_id": flight_id,
        "sensor_id": sensor_id,
        "observation_seq": obs_seq,
        "mission_id": mission_id,
        "observation_timestamp": "2026-08-28T11:30:00Z",
        "source_timestamp": "2026-08-28T11:30:00Z",
        "data_state": "CAPTURED",
        "synthetic_state": "CONTROLLED",
        "quality_state": "CAPTURED",
        "calibration_state": "NOT_VERIFIED",
        "device_id": "G3-SENSOR-999",
        "observation_type": obs_type,
        "capture_method": "external_api",
        "processing_status": "raw",
        "measurement": val,
        "unit": unit,
        "accuracy": "NOT_VERIFIED",
        "location": {
            "latitude": lat,
            "longitude": lon,
            "altitude_m": 110.0,
            "gnss_status": "NOT_VERIFIED",
            "position_accuracy_m": None,
        },
        "raw_artifact": f"{survey_id}-{zone_id}/regional/sample_{obs_seq}.json",
        "raw_artifact_integrity": {
            "checksum_sha256": None,
            "hash_algorithm": None,
            "artifact_type": "other",
        },
        "provenance_reference": f"{survey_id}-{zone_id}/qa/qa.json",
        "provenance": {
            "device_id": "G3-SENSOR-999",
            "mission_id": mission_id,
            "captured_at": "2026-08-28T11:30:00Z",
            "raw_artifact": f"{survey_id}-{zone_id}/regional/sample_{obs_seq}.json",
            "operator": "Regional Client Import",
            "qa_record": f"{survey_id}-{zone_id}/qa/qa.json",
        },
        "idempotency_key": f"IK-{obs_id}",
    }


def _run_app_js_phase4(js_body: str, auth_role: str = "FIELD_AGENT", token: str = "tok", mock_fetch_js: str = "") -> dict:
    node_exe = shutil.which("node")
    if not node_exe:
        pytest.skip("Node.js not available in PATH")

    app_js_path = str((FRONTEND_DIR / "app.js").resolve())
    default_fetch = """
  async (url, opts) => {
    capturedFetches.push({ url, opts });
    const parsed = opts && opts.body ? JSON.parse(opts.body) : {};
    if (String(url).includes('/observations/batch')) {
      const recs = parsed.records || [];
      return {
        status: 201,
        ok: true,
        json: async () => ({ status: "BATCH_PROCESSED", total: recs.length, accepted_count: recs.length, replayed_count: 0, conflicted_count: 0, rejected_count: 0, results: [] }),
      };
    }
    return {
      status: 201,
      ok: true,
      json: async () => ({ status: "ACCEPTED", observation_id: parsed.observation_id || "OBS", canonical_record_id: "CR-test", trace_id: "VANA-TEST" }),
    };
  }
"""
    fetch_impl = mock_fetch_js.strip() or default_fetch.strip()
    role_val_js = "null" if auth_role is None else json.dumps({"role": auth_role, "email": f"{auth_role.lower()}@vana.local"})
    is_auth_js = "false" if (auth_role is None or not token) else "true"

    harness = f"""
const fs = require('fs');
const vm = require('vm');
const nodeCrypto = require('crypto');
const appJsSource = fs.readFileSync({json.dumps(app_js_path)}, 'utf8');

const elements = {{}};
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

const capturedFetches = [];
const sandbox = {{
  console: {{ log(){{}}, warn(){{}}, error: (...a) => process.stderr.write(a.map(String).join(" ") + "\\n") }},
  process,
  capturedFetches,
  elements,
  crypto: nodeCrypto.webcrypto,
  Uint8Array,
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
  navigator: {{ onLine: true }},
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
    addEventListener(){{}},
    location: {{ search: "", hash: "" }},
    VANA_CONFIG: {{ G1_BASE: "/proxy/g1", G4_BASE: "/proxy/g4", G1_OBSERVATIONS: "/proxy/g1/observations", REQUEST_TIMEOUT_MS: 10000 }},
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
        raise AssertionError(f"Node harness failed (rc={res.returncode}):\nSTDERR: {res.stderr}\nSTDOUT: {res.stdout}")
    return json.loads(res.stdout.strip())


def test_01_dynamic_regional_summary_and_zero_fabrication(isolated_env):
    client = isolated_env["client"]

    # Empty DB -> zero counts across all 6 regions
    s0 = client.get("/api/v1/dashboard/summary")
    assert s0.status_code == 200
    b0 = s0.json()
    assert b0["live_zones_count"] == 0
    assert all(r["count"] == 0 and r["percentage"] == 0 and r["status"] == "UNAVAILABLE / STANDBY" for r in b0["regional_coverage"]["regions"])

    # Ingest genuine observations across 3 distinct regions: Thane Creek, Western Ghats (MV-Z01), Vidarbha (TAD-Z04)
    headers = {"Authorization": f"Bearer {isolated_env['tokens']['FIELD_AGENT']}"}
    assert client.post("/observations", json=_make_obs("TC", "Z03", "OBS101", 19.1288, 72.9421), headers=headers).status_code == 201
    assert client.post("/observations", json=_make_obs("MV", "Z01", "OBS102", 18.7180, 73.4730), headers=headers).status_code == 201
    assert client.post("/observations", json=_make_obs("TAD", "Z04", "OBS103", 20.2500, 79.3333), headers=headers).status_code == 201

    s1 = client.get("/api/v1/dashboard/summary").json()
    by_region = {r["name"]: r for r in s1["regional_coverage"]["regions"]}
    assert by_region["Thane Creek"]["count"] == 1 and by_region["Thane Creek"]["status"] == "CONTROLLED_SYNTHETIC"
    assert by_region["Western Ghats"]["count"] == 1 and by_region["Western Ghats"]["status"] == "CONTROLLED_SYNTHETIC"
    assert by_region["Vidarbha"]["count"] == 1 and by_region["Vidarbha"]["status"] == "CONTROLLED_SYNTHETIC"
    assert by_region["Marathwada"]["count"] == 0 and by_region["Marathwada"]["status"] == "UNAVAILABLE / STANDBY"
    assert s1["zone_summaries"]["TC-Z03"] == 1
    assert s1["zone_summaries"]["MV-Z01"] == 1
    assert s1["zone_summaries"]["TAD-Z04"] == 1
    assert s1["live_zones_count"] == 3


def test_02_observations_list_endpoint_filters_and_readback(isolated_env):
    client = isolated_env["client"]
    headers = {"Authorization": f"Bearer {isolated_env['tokens']['FIELD_AGENT']}"}
    assert client.post("/observations", json=_make_obs("SMR", "Z01", "OBS201", 19.2220, 72.9560, 0.0, "mm", "precipitation"), headers=headers).status_code == 201
    assert client.post("/observations", json=_make_obs("KOY", "Z06", "OBS202", 17.4000, 73.7500, 14.5, "m", "canopy_height"), headers=headers).status_code == 201

    all_res = client.get("/observations?limit=50")
    assert all_res.status_code == 200
    assert all_res.json()["count"] == 2

    konkan_res = client.get("/observations?region=Konkan")
    assert konkan_res.status_code == 200
    assert konkan_res.json()["count"] == 1
    assert konkan_res.json()["observations"][0]["zone_id"] == "SMR-Z01"
    assert konkan_res.json()["observations"][0]["measurement"] == 0.0

    koy_res = client.get("/observations?zone_id=KOY-Z06")
    assert koy_res.status_code == 200
    assert koy_res.json()["count"] == 1
    assert koy_res.json()["observations"][0]["region"] == "Western Ghats"


def test_03_batch_dataset_ingestion_rbac_and_partial_validation(isolated_env):
    client = isolated_env["client"]
    records = [
        _make_obs("CHAN", "Z05", "OBS301", 17.1500, 73.8500),
        _make_obs("NAV", "Z02", "OBS302", 21.0500, 80.0800),
    ]

    # Unauthenticated -> 401
    assert client.post("/observations/batch", json={"records": records}).status_code == 401
    # Forest Officer / Forest Dweller -> 403
    assert client.post("/observations/batch", json={"records": records}, headers={"Authorization": f"Bearer {isolated_env['tokens']['FOREST_OFFICER']}"}).status_code == 403
    assert client.post("/observations/batch", json={"records": records}, headers={"Authorization": f"Bearer {isolated_env['tokens']['FOREST_DWELLER']}"}).status_code == 403

    # Field Agent -> 201
    fa_hdr = {"Authorization": f"Bearer {isolated_env['tokens']['FIELD_AGENT']}", "Idempotency-Key": "IK-BATCH-300"}
    r_ok = client.post("/observations/batch", json={"records": records}, headers=fa_hdr)
    assert r_ok.status_code == 201
    assert r_ok.json()["accepted_count"] == 2

    # Replay -> 200
    r_rep = client.post("/observations/batch", json={"records": records}, headers=fa_hdr)
    assert r_rep.status_code == 200
    assert r_rep.json()["replayed_count"] == 2

    # Mixed batch (1 valid new zone + 1 invalid schema row) -> 207 without fabricating invalid row
    bad_rec = _make_obs("TC", "Z03", "OBS399", 99.9, 72.9)  # Invalid lat > 90
    mixed = [_make_obs("SGNP", "Z01", "OBS303", 19.2288, 72.9182), bad_rec]
    r_mix = client.post("/observations/batch", json={"records": mixed}, headers=fa_hdr)
    assert r_mix.status_code == 207
    assert r_mix.json()["accepted_count"] == 1
    assert r_mix.json()["rejected_count"] == 1


def test_04_webcrypto_photo_sha256_computed_and_persisted(isolated_env):
    sample_bytes = b"\x89PNG\r\n\x1a\nVANA-FIELD-CANOPY-PHOTO-2026"
    expected_sha256 = hashlib.sha256(sample_bytes).hexdigest()

    out = _run_app_js_phase4(
        f"""
          openObservationSubmitModal('form');
          const bytes = Uint8Array.from({json.dumps(list(sample_bytes))});
          const mockFile = {{
            name: "canopy_evidence.png",
            type: "image/png",
            size: bytes.length,
            arrayBuffer: async () => bytes.buffer
          }};
          elements['formObsPhotoFile'].files = [mockFile];
          handleObsPhotoFile({{ target: elements['formObsPhotoFile'] }});
          await submitObservationPayload();

          const withPhotoPayload = JSON.parse(capturedFetches[0].opts.body);

          // Reset for URI-only submission (no file bytes -> checksum must be null, never fabricated)
          openObservationSubmitModal('form');
          elements['formObsPhotoUrl'].value = "TC-Z03/drone/remote_frame.jpg";
          syncFormToJson();
          const uriOnlyPayload = JSON.parse(elements['obsPayloadTextarea'].value);

          process.stdout.write(JSON.stringify({{ withPhotoPayload, uriOnlyPayload }}));
        """
    )

    p_photo = out["withPhotoPayload"]
    assert p_photo["raw_artifact"] == "field-capture/canopy_evidence.png"
    assert p_photo["raw_artifact_integrity"]["artifact_type"] == "image"
    assert p_photo["raw_artifact_integrity"]["hash_algorithm"] == "sha256"
    assert p_photo["raw_artifact_integrity"]["checksum_sha256"] == expected_sha256

    p_uri = out["uriOnlyPayload"]
    assert p_uri["raw_artifact_integrity"]["checksum_sha256"] is None
    assert p_uri["raw_artifact_integrity"]["hash_algorithm"] is None

    # Persist photo payload into MasterDB and verify real hash round-trip
    client = isolated_env["client"]
    res = client.post(
        "/observations",
        json=p_photo,
        headers={"Authorization": f"Bearer {isolated_env['tokens']['FIELD_AGENT']}"},
    )
    assert res.status_code == 201
    got = client.get(f"/observations/{p_photo['observation_id']}").json()["observation"]
    assert got["raw_artifact_integrity"]["checksum_sha256"] == expected_sha256
    assert got["raw_artifact_integrity"]["hash_algorithm"] == "sha256"


def test_05_frontend_dynamic_monitoring_calibration_and_csv_batch():
    csv_lines = [
        "zone,parameter,measurement,unit,latitude,longitude,timestamp_utc,device_id",
        "MV-Z01,canopy_height,15.4,m,18.7180,73.4730,2026-08-28T10:00:00Z,G3-SENSOR-999",
        "TAD-Z04,precipitation,3.2,mm,20.2500,79.3333,2026-08-28T10:05:00Z,G3-SENSOR-999",
    ]
    out = _run_app_js_phase4(
        f"""
          // 1. Calibration panel empty -> honest NOT_VERIFIED
          renderFieldCalibrationPanel({{ calibrations: {{ calibrations: [] }} }});
          const emptyCalPill = elements['fieldCalibrationStatusPill'].textContent;
          const emptyCalBody = elements['fieldEquipmentCalibrationBody'].innerHTML;

          // 2. Calibration panel with live DB record
          renderFieldCalibrationPanel({{
            calibrations: {{
              calibrations: [{{ device_id: "G3-LIDAR-001", sensor_type: "lidar", calibration_cert_sha256: "abcdef1234567890", status: "VALID" }}]
            }}
          }});
          const liveCalPill = elements['fieldCalibrationStatusPill'].textContent;
          const liveCalBody = elements['fieldEquipmentCalibrationBody'].innerHTML;

          // 3. Dynamic monitoring count when TC-Z03 & MV-Z01 are live (2 available, 4 pending)
          renderMonitoring({{
            group1: {{ failed: false }},
            summary: {{ zone_summaries: {{ "TC-Z03": 1, "MV-Z01": 1 }}, kpis: {{ sensor_events: {{ count: 2 }} }} }}
          }});
          const monAvail = elements['monSummaryAvailableData'].textContent;
          const monWait = elements['monSummaryAwaitingData'].textContent;
          const waitBadge = elements['awaitingLocationsCountBadge'].textContent;

          // 4. Client CSV parse & batch submit
          const csvText = {json.dumps(csv_lines)}.join(String.fromCharCode(10));
          const parsed = parseClientDatasetContent("regional.csv", csvText);
          stagedClientBatchRecords = parsed;
          await submitClientBatchDataset();

          process.stdout.write(JSON.stringify({{
            emptyCalPill, emptyCalBody,
            liveCalPill, liveCalBody,
            monAvail, monWait, waitBadge,
            parsedCount: parsed.length,
            parsedZones: parsed.map(r => r.survey_id + "-" + r.zone_id),
            parsedRecords: parsed,
            batchFetchUrl: capturedFetches[0].url,
            batchSentLen: JSON.parse(capturedFetches[0].opts.body).records.length,
            batchResultHtml: elements['obsIngestionResult'].innerHTML,
          }}));
        """
    )
    assert out["emptyCalPill"] in ("Pending Check", "NOT_VERIFIED")
    assert ("No verified device calibration records" in out["emptyCalBody"]) or ("Fail-Closed NOT_VERIFIED" in out["emptyCalBody"])
    assert out["liveCalPill"] == "1 Verified"
    assert "G3-LIDAR-001" in out["liveCalBody"]
    assert out["monAvail"] == "2"
    assert out["monWait"] == "8"
    assert "8 Pending" in out["waitBadge"]
    assert out["parsedCount"] == 2
    assert out["parsedZones"] == ["MV-Z01", "TAD-Z04"]
    # Also assert parsed CSV records pass real backend v2.2 schema + semantic validator
    from api.validation import validate_observation
    for rec in out["parsedRecords"]:
        assert validate_observation(rec) == []
    assert out["batchFetchUrl"].endswith("/observations/batch")
    assert out["batchSentLen"] == 2
    assert "Client Batch Upload Processed" in out["batchResultHtml"]
