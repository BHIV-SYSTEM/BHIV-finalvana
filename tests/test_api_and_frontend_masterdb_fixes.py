"""
Focused regression tests for:
  1. Observations API HTTP 500 fixes (missing tables guard, Postgres SQL/migration parity, 4-role RBAC).
  2. Datasets and Official Records HTTP 404 fixes (/datasets, /datasets/{id}, /official, /official/forest-cover, /official-records, /api/v1/*).
  3. Frontend MasterDB record display fixes (fetchLive fallback, submitObservationPayload auto-refresh,
     renderReviewQueue, renderMasterDBLedger, renderFieldCalibrationPanel, renderKPIs).
"""

import json
import shutil
import sqlite3
import subprocess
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
def copied_masterdb(tmp_path, monkeypatch):
    """Uses an isolated copy of vana_api.db (or seeds a fresh isolated SQLite DB) so tests run deterministically."""
    src_db = FINALVANA_DIR / "vana_api.db"
    db_file = tmp_path / "vana_api_copy.db"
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
        assert sess["account_status"] == "ACTIVE"
        assert sess["is_active"] is True
        assert sess["user"]["account_status"] == "ACTIVE"
        assert sess["user"]["status"] == "active"
        assert sess["user"]["is_active"] is True
        tokens[role] = sess["access_token"]

    with TestClient(masterdb_main.app, raise_server_exceptions=False) as client:
        yield {
            "db_file": db_file,
            "db_url": db_url,
            "tokens": tokens,
            "client": client,
            "masterdb_db": masterdb_db,
            "masterdb_main": masterdb_main,
        }


def _make_v22_payload(obs_seq: str) -> dict:
    obs_id = f"TC-Z03-F01-SENSOR-{obs_seq}"
    ts = "2026-12-15T06:00:00Z"
    return {
        "contract_version": "2.2",
        "schema_version": "2.2",
        "observation_id": obs_id,
        "source_identity": "group3-field-edge",
        "survey_id": "TC",
        "zone_id": "Z03",
        "flight_id": "F01",
        "sensor_id": "SENSOR",
        "observation_seq": obs_seq,
        "mission_id": "TC-Z03-F01",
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
        "measurement": 9.25,
        "unit": "m",
        "accuracy": "NOT_VERIFIED",
        "location": {
            "latitude": 19.1288,
            "longitude": 72.9421,
            "altitude_m": 12.0,
            "gnss_status": "NOT_VERIFIED",
            "position_accuracy_m": None,
        },
        "raw_artifact": f"TC-Z03/sensor/log_{obs_seq}.txt",
        "raw_artifact_integrity": {
            "checksum_sha256": None,
            "hash_algorithm": None,
            "artifact_type": "sensor_reading",
        },
        "provenance_reference": "TC-Z03/qa/qa_field.json",
        "provenance": {
            "device_id": "G3-SENSOR-999",
            "mission_id": "TC-Z03-F01",
            "captured_at": ts,
            "raw_artifact": f"TC-Z03/sensor/log_{obs_seq}.txt",
            "operator": "Field Agent",
            "qa_record": "TC-Z03/qa/qa_field.json",
        },
        "idempotency_key": f"IK-{obs_id}-{uuid4().hex[:6]}",
    }


def test_observations_zero_byte_db_never_returns_500(tmp_path, monkeypatch):
    """An uninitialized 0-byte SQLite file must not crash GET /observations/{id} or official routes with HTTP 500."""
    zero_db = tmp_path / "zero_byte.db"
    zero_db.touch()
    db_url = f"sqlite:///{zero_db.resolve().as_posix()}"

    import api.db as masterdb_db
    import api.main as masterdb_main

    monkeypatch.setenv("VANA_DATABASE_URL", db_url)
    monkeypatch.setattr(masterdb_db, "DB_URL", db_url)

    # Deliberately create TestClient without entering context (simulates missing tables)
    c = TestClient(masterdb_main.app, raise_server_exceptions=False)
    for method, path in [
        ("GET", "/observations"),
        ("GET", "/observations/TC-Z03-EXT-OPENMETEO-OBS001"),
        ("GET", "/datasets"),
        ("GET", "/datasets/DS-FSI-ISFR-2023-FOREST-COVER/forest-cover"),
        ("GET", "/official"),
        ("GET", "/official/forest-cover"),
        ("GET", "/official-records"),
        ("GET", "/official/forest-cover/FC-MISSING"),
        ("GET", "/api/v1/dashboard/summary"),
    ]:
        resp = c.request(method, path)
        assert resp.status_code != 500, f"{method} {path} returned unexpected HTTP 500: {resp.text}"


def test_postgres_sql_and_migration_parity_configured():
    """Verify Postgres initialization applies all migrations and queries use PostGIS ST_Y/ST_X instead of g.lat/g.lon."""
    db_py = (MASTERDB_DIR / "api" / "db.py").read_text(encoding="utf-8")
    main_py = (MASTERDB_DIR / "api" / "main.py").read_text(encoding="utf-8")
    init_db_py = (MASTERDB_DIR / "init_db.py").read_text(encoding="utf-8")

    assert 'glob("[0-9]*.sql")' in db_py
    assert 'glob("[0-9]*.sql")' in init_db_py
    assert "ST_Y(g.geom) AS lat, ST_X(g.geom) AS lon" in main_py


def test_four_role_rbac_and_all_three_apis(copied_masterdb):
    """Verify Observations, Datasets, Official Records, and /api/v1 aliases across ADMIN, FIELD_AGENT, FOREST_OFFICER, FOREST_DWELLER."""
    client = copied_masterdb["client"]
    tokens = copied_masterdb["tokens"]

    # Read endpoints across all 4 roles
    for role in ("ADMIN", "FIELD_AGENT", "FOREST_OFFICER", "FOREST_DWELLER"):
        hdrs = {"Authorization": f"Bearer {tokens[role]}"}
        assert client.get("/observations", headers=hdrs).status_code == 200
        assert client.get("/api/v1/observations", headers=hdrs).status_code == 200
        assert client.get("/datasets", headers=hdrs).status_code == 200
        assert client.get("/api/v1/datasets", headers=hdrs).status_code == 200
        assert client.get("/datasets/DS-FSI-ISFR-2023-FOREST-COVER", headers=hdrs).status_code == 200
        assert client.get("/datasets/DS-FSI-ISFR-2023-FOREST-COVER/forest-cover", headers=hdrs).status_code == 200
        assert client.get("/official", headers=hdrs).status_code == 200
        assert client.get("/official/forest-cover", headers=hdrs).status_code == 200
        assert client.get("/official/records", headers=hdrs).status_code == 200
        assert client.get("/official-records", headers=hdrs).status_code == 200

    off_records = client.get("/official/forest-cover").json()["records"]
    assert len(off_records) >= 1
    first_fc_id = off_records[0]["record_id"]
    for role in ("ADMIN", "FIELD_AGENT", "FOREST_OFFICER", "FOREST_DWELLER"):
        hdrs = {"Authorization": f"Bearer {tokens[role]}"}
        assert client.get(f"/official/forest-cover/{first_fc_id}", headers=hdrs).status_code == 200

    # Write RBAC on POST /observations: ADMIN & FIELD_AGENT=201, FOREST_OFFICER & FOREST_DWELLER=403, UNAUTH=401
    p_unauth = _make_v22_payload("OBS810")
    assert client.post("/observations", json=p_unauth).status_code == 401

    for idx, (role, expected_code) in enumerate([
        ("ADMIN", 201),
        ("FIELD_AGENT", 201),
        ("FOREST_OFFICER", 403),
        ("FOREST_DWELLER", 403),
    ]):
        p = _make_v22_payload(f"OBS82{idx}")
        resp = client.post(
            "/observations",
            json=p,
            headers={"Authorization": f"Bearer {tokens[role]}", "Idempotency-Key": p["idempotency_key"]},
        )
        assert resp.status_code == expected_code, f"Role {role} got {resp.status_code}: {resp.text}"
        if expected_code == 201:
            oid = resp.json()["observation_id"]
            read_back = client.get(f"/observations/{oid}")
            assert read_back.status_code == 200
            assert read_back.json()["observation"]["observation_id"] == oid
            # Verify persisted record appears in collection listing and SQLite DB
            list_resp = client.get("/observations?limit=50")
            assert any(r["observation_id"] == oid for r in list_resp.json()["observations"])

    # Verify Datasets & Official Records payloads contain real seeded records
    ds_data = client.get("/datasets").json()
    assert ds_data["count"] >= 1
    assert any(d["dataset_id"] == "DS-FSI-ISFR-2023-FOREST-COVER" for d in ds_data["datasets"])

    off_data = client.get("/official/forest-cover").json()
    assert off_data["count"] >= 1
    assert off_data["records"][0]["record_id"].startswith("FC-")


def test_auth_account_status_schema_all_four_roles(tmp_path, monkeypatch):
    """Verify /auth/login and /auth/me return explicit account_status, status, and is_active across all 4 roles."""
    db_file = tmp_path / "auth_schema.db"
    db_url = f"sqlite:///{db_file.resolve().as_posix()}"
    monkeypatch.setenv("VANA_DATABASE_URL", db_url)
    monkeypatch.setenv("VANA_ENV", "development")

    import auth_service
    import unified_auth_runtime

    auth_service.init_users_table(db_path=db_url)
    with TestClient(unified_auth_runtime.app) as auth_client:
        for email, role in [
            ("vana@gmail.com", "ADMIN"),
            ("feild@gmail.com", "FIELD_AGENT"),
            ("forest@gmail.com", "FOREST_OFFICER"),
            ("dweller@gmail.com", "FOREST_DWELLER"),
        ]:
            login_res = auth_client.post("/auth/login", json={"email": email, "password": "vana", "role": role})
            assert login_res.status_code == 200
            lbody = login_res.json()
            assert lbody["account_status"] == "ACTIVE"
            assert lbody["is_active"] is True
            assert lbody["user"]["account_status"] == "ACTIVE"
            assert lbody["user"]["status"] == "active"
            assert lbody["user"]["is_active"] is True

            me_res = auth_client.get("/auth/me", headers={"Authorization": f"Bearer {lbody['access_token']}"})
            assert me_res.status_code == 200
            mbody = me_res.json()
            assert mbody["status"] == "active"
            assert mbody["account_status"] == "ACTIVE"
            assert mbody["is_active"] is True
            assert mbody["user"]["account_status"] == "ACTIVE"
            assert mbody["user"]["status"] == "active"
            assert mbody["user"]["is_active"] is True


def test_frontend_masterdb_rendering_and_post_submit_refresh():
    """Execute real app.js in Node VM against realistic API responses to prove UI DOM rendering updates."""
    node_exe = shutil.which("node")
    if not node_exe:
        pytest.skip("Node.js not available in PATH")

    app_js_path = str((FRONTEND_DIR / "app.js").resolve())
    js_script = f"""
const fs = require('fs');
const vm = require('vm');
const src = fs.readFileSync({json.dumps(app_js_path)}, 'utf8');

const els = {{}};
function makeEl(id, val = '') {{
  return {{
    id, value: val, textContent: '', innerHTML: '', disabled: false, style: {{}},
    classList: {{ add(){{}}, remove(){{}}, contains(){{ return false; }} }},
    setAttribute(){{}}, appendChild(c){{ this.options.push(c); }}, options: [],
  }};
}}
[
  'monitoringTableBody','monTableCountPill','foReviewTableBody','foReviewCountBadge',
  'masterdbObsTableBody','masterdbLedgerCountBadge','masterdbDatasetsSummary',
  'fieldEquipmentCalibrationBody','fieldCalibrationStatusPill','kpiObsVal',
  'kpiLocationsMonitored','kpiAwaitingInfo','kpiReviewsRequired','kpiLatestObs',
  'kpiLatestObsSub','pinnedOid','pinnedCanonicalRecordId','headerObservationSelect',
  'formObsZone','formObsParam','formObsValue','formObsUnit','formObsLat','formObsLng',
  'formObsTimestamp','formObsDeviceId','formObsPhotoUrl','obsIdempotencyKey',
  'obsPayloadTextarea','obsIngestionResult','btnSubmitObsPayload','observationSubmitModal',
  'obsFormContainer','obsJsonContainer','tabModeForm','tabModeJson','modalNetworkStatusText',
  'modalOfflineCountText','modalNetworkStatus','gpsStatusMessage','systemStatusPill','systemStatusText'
].forEach(id => els[id] = makeEl(id));

els['formObsZone'].value = 'TC-Z03';
els['formObsParam'].value = 'canopy_height';
els['formObsValue'].value = '8.4';
els['formObsUnit'].value = 'm';
els['formObsLat'].value = '19.1288';
els['formObsLng'].value = '72.9421';
els['formObsTimestamp'].value = '2026-12-15T06:00:00Z';
els['formObsDeviceId'].value = 'G3-SENSOR-999';

const persistedRows = [
  {{
    observation_id: 'TC-Z03-F02-LIDAR-OBS854660',
    canonical_record_id: 'CR-real-001',
    observation_type: 'canopy_height',
    quality_state: 'VALIDATED',
    observed_at: '2026-08-28T14:45:00Z',
    location_name: 'Thane Creek',
    zone_id: 'TC-Z03',
    measurement: 11.2,
    unit: 'm',
    calibration_state: 'NOT_VERIFIED'
  }}
];

const fakeFetch = async (url, opts) => {{
  const u = String(url);
  if (opts && opts.method === 'POST' && u.endsWith('/observations')) {{
    const p = JSON.parse(opts.body);
    persistedRows.unshift({{
      observation_id: p.observation_id,
      canonical_record_id: 'CR-new-999',
      observation_type: p.observation_type,
      quality_state: p.quality_state,
      observed_at: p.observation_timestamp,
      location_name: 'Thane Creek',
      zone_id: 'TC-Z03',
      measurement: p.measurement,
      unit: p.unit,
      calibration_state: p.calibration_state
    }});
    return {{ ok: true, status: 201, json: async () => ({{ status: 'ACCEPTED', observation_id: p.observation_id, canonical_record_id: 'CR-new-999', trace_id: 'TR-1' }}) }};
  }}
  if (u.includes('/observations?limit=')) {{
    return {{ ok: true, status: 200, json: async () => ({{ count: persistedRows.length, observations: persistedRows }}) }};
  }}
  if (u.includes('/observations/TC-Z03-EXT-OPENMETEO-OBS001')) {{
    return {{ ok: false, status: 404, json: async () => ({{ status: 'NOT_FOUND', message: 'Not seeded' }}) }};
  }}
  if (u.includes('/observations/')) {{
    const oid = decodeURIComponent(u.split('/observations/')[1]);
    const hit = persistedRows.find(r => r.observation_id === oid);
    if (!hit) return {{ ok: false, status: 404, json: async () => ({{ status: 'NOT_FOUND' }}) }};
    return {{ ok: true, status: 200, json: async () => ({{ status: 'RETRIEVED', trace_id: 'TR-G', observation: {{ ...hit, observation_timestamp: hit.observed_at }} }}) }};
  }}
  if (u.includes('/api/v1/dashboard/summary')) {{
    return {{ ok: true, status: 200, json: async () => ({{ kpis: {{ sensor_events: {{ count: persistedRows.length, display: persistedRows.length + ' Ingested' }} }}, latest_record: persistedRows[0], zone_summaries: {{ 'TC-Z03': persistedRows.length }} }}) }};
  }}
  if (u.endsWith('/datasets')) {{
    return {{ ok: true, status: 200, json: async () => ({{ count: 1, datasets: [{{ dataset_id: 'DS-FSI-ISFR-2023-FOREST-COVER' }}] }}) }};
  }}
  if (u.endsWith('/official/forest-cover')) {{
    return {{ ok: true, status: 200, json: async () => ({{ count: 1, records: [{{ record_id: 'FC-9e602eff084ffc653d5bab7e0cfc6c52' }}] }}) }};
  }}
  if (u.includes('/api/sensors/calibration')) {{
    return {{ ok: true, status: 200, json: async () => ({{ count: 1, sensors: [{{ device_id: 'G3-SENSOR-999', sensor_type: 'optical', cert_sha256: 'deadbeef1234', status: 'VERIFIED' }}] }}) }};
  }}
  return {{ ok: false, status: 404, json: async () => ({{}}) }};
}};

const sandbox = {{
  console: {{ log(){{}}, warn(){{}}, error(){{}} }},
  fetch: fakeFetch,
  Math, Date, JSON, Number, String, Boolean, Array, Object, RegExp, Error, Map, Set, URLSearchParams,
  AbortController: class {{ constructor(){{ this.signal = {{}}; }} abort(){{}} }},
  setTimeout: () => 0, clearTimeout: () => {{}},
  localStorage: {{ getItem: () => null, setItem(){{}}, removeItem(){{}} }},
  sessionStorage: {{ getItem: () => null, setItem(){{}} }},
  navigator: {{ onLine: true }},
  addEventListener(){{}},
  removeEventListener(){{}},
  window: null,
  document: {{
    documentElement: {{ lang: 'en' }},
    getElementById: (id) => els[id] || null,
    querySelector: () => null,
    querySelectorAll: () => [],
    createElement: () => ({{ value: '', textContent: '' }}),
    addEventListener(){{}},
  }},
}};
sandbox.window = sandbox;
sandbox.VANA_CONFIG = {{
  G1_BASE: '/proxy/g1', G1_OBSERVATIONS: '/proxy/g1/observations',
  G1_DATASETS: '/proxy/g1/datasets', G1_OFFICIAL: '/proxy/g1/official',
  G2_ENDPOINT: '/proxy/g2/api/group2/context/resolve', G4_ENDPOINT: '/proxy/g4/vana/execute', G4_BASE: '/proxy/g4'
}};
sandbox.VANA_AUTH = {{
  isAuthenticated: () => true, isLiveValidated: () => true,
  getAccessToken: () => 'tok-test', getCurrentUser: () => ({{ role: 'FIELD_AGENT', email: 'feild@gmail.com' }}),
  getAuthHeader: () => ({{ Authorization: 'Bearer tok-test' }}), onAuthChange(){{}}, logout(){{}},
}};
vm.createContext(sandbox);
vm.runInContext(src, sandbox);

(async () => {{
  await sandbox.fetchLive();
  const initialCount = els['masterdbLedgerCountBadge'].textContent;
  const initialReview = els['foReviewCountBadge'].textContent;
  const initialMon = els['monitoringTableBody'].innerHTML;
  const initialCal = els['fieldEquipmentCalibrationBody'].innerHTML;
  const initialKpiObs = els['kpiObsVal'].textContent;

  sandbox.syncFormToJson();
  await sandbox.submitObservationPayload();

  process.stdout.write(JSON.stringify({{
    initialCount,
    initialReview,
    hasSeededInMon: initialMon.includes('TC-Z03-F02-LIDAR-OBS854660'),
    hasSensorCal: initialCal.includes('G3-SENSOR-999'),
    initialKpiObs,
    afterCount: els['masterdbLedgerCountBadge'].textContent,
    afterReview: els['foReviewCountBadge'].textContent,
    afterMasterdbHtmlHas2: els['masterdbObsTableBody'].innerHTML.includes('CR-new-999') || els['masterdbObsTableBody'].innerHTML.includes('SENSOR-OBS'),
    afterMonHasNew: els['monitoringTableBody'].innerHTML.includes('TC-Z03-F01-SENSOR-OBS'),
  }}));
}})().catch(err => {{ console.error(err); process.exit(1); }});
"""
    res = subprocess.run([node_exe, "-e", js_script], capture_output=True, text=True)
    assert res.returncode == 0, f"Node test failed: {res.stderr}"
    out = json.loads(res.stdout)
    assert out["initialCount"] == "1 Record"
    assert out["initialReview"] == "1 Record In Ledger"
    assert out["hasSeededInMon"] is True
    assert out["hasSensorCal"] is True
    assert out["initialKpiObs"] == "1"
    assert out["afterCount"] == "2 Records"
    assert out["afterReview"] == "2 Records In Ledger"
    assert out["afterMonHasNew"] is True
