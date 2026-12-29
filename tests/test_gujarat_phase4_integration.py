"""
VANA Gujarat Live Activation — Phase 4 (H3-H4 INTEGRATION) Test Suite
=====================================================================
Verifies the Phase 4 intelligence integration deliverables:
  1. Ask VANA conversational endpoint over authenticated, permitted MasterDB data
     (RBAC fail-closed, role-filtered payloads, trace/timestamp/source contracts).
  2. Voice language capability disclosure: TTS verified for en/hi/mr, Gujarati
     NOT IMPLEMENTED (GJ-BLK-04), STT NOT IMPLEMENTED (sentinel HTTP 501).
  3. Phase 3 predictive + TTG outputs surfaced through the conversational route
     with PREDICTED / SIMULATED evidence classes and provenance.
  4. TTV availability check: BLOCKED with no genuine service (and no repo module).
  5. Unavailable-data behaviour on an unseeded database (no fabricated answers).
  6. Frontend Phase 4 wiring markers (index.html, app.js, config.js).
"""

import random
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

REPO_ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = REPO_ROOT / "backend"
MASTERDB_DIR = BACKEND_DIR / "group1-masterdb"
VANNI_DIR = BACKEND_DIR / "vanni_tts"
FRONTEND_DIR = REPO_ROOT / "frontend" / "group5-lineage-dashboard" / "vana-control-center"

for p in (str(BACKEND_DIR), str(MASTERDB_DIR), str(VANNI_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)


@pytest.fixture()
def isolated_phase4_env(tmp_path, monkeypatch):
    db_file = tmp_path / "phase4_gujarat.db"
    db_url = f"sqlite:///{db_file.resolve().as_posix()}"

    monkeypatch.setenv("VANA_DATABASE_URL", db_url)
    monkeypatch.setenv("VANA_ENV", "development")
    # Force the TTS upstream to be unreachable so speak-path assertions stay deterministic.
    monkeypatch.setenv("VAANI_TTS_URL", "http://127.0.0.1:9")
    monkeypatch.setenv("VAANI_VOICE_ENABLED", "true")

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

    tokens = {}
    for email, role in (
        ("feild@gmail.com", "FIELD_AGENT"),
        ("forest@gmail.com", "FOREST_OFFICER"),
        ("dweller@gmail.com", "FOREST_DWELLER"),
        ("vana@gmail.com", "ADMIN"),
    ):
        ok, _, code, sess = auth_service.authenticate_user(email, "vana", role, db_path=db_url)
        assert ok is True and code == 200, f"login failed for {role}"
        tokens[role] = sess["access_token"]

    with TestClient(masterdb_main.app) as mdb_client, TestClient(unified_auth_runtime.app) as auth_client:
        yield {
            "mdb": mdb_client,
            "auth": auth_client,
            "tokens": tokens,
            "db_url": db_url,
        }


@pytest.fixture()
def empty_unseeded_phase4_env(tmp_path, monkeypatch):
    db_file = tmp_path / "phase4_empty.db"
    db_url = f"sqlite:///{db_file.resolve().as_posix()}"

    monkeypatch.setenv("VANA_DATABASE_URL", db_url)
    monkeypatch.setenv("VANA_ENV", "development")
    monkeypatch.setenv("VAANI_TTS_URL", "http://127.0.0.1:9")
    monkeypatch.setenv("VAANI_VOICE_ENABLED", "true")

    import api.db as masterdb_db
    monkeypatch.setattr(masterdb_db, "DB_URL", db_url)

    import auth_service
    import unified_auth_runtime

    masterdb_db.initialize_database()
    auth_service.init_users_table(db_path=db_url)
    unified_auth_runtime.init_governance_audit_table()

    ok, _, code, sess = auth_service.authenticate_user("forest@gmail.com", "vana", "FOREST_OFFICER", db_path=db_url)
    assert ok is True and code == 200

    with TestClient(unified_auth_runtime.app) as auth_client:
        yield {"auth": auth_client, "officer_token": sess["access_token"], "db_url": db_url}


def _hdr(token):
    return {"Authorization": f"Bearer {token}"}


def _ask(auth, token, question, lang="en", speak=False, extra=None):
    body = {"question": question, "lang": lang, "speak": speak}
    if extra:
        body.update(extra)
    return auth.post("/api/ask-vana", json=body, headers=_hdr(token))


def _ingest_one_gir_observation(mdb, token):
    obs_seq = f"OBS{random.randint(100000, 999999)}"
    obs_id = f"GIR-Z01-F01-SENSOR-{obs_seq}"
    ts = "2026-12-18T11:00:00Z"
    payload = {
        "contract_version": "2.2",
        "schema_version": "2.2",
        "observation_id": obs_id,
        "source_identity": "group3-field-edge",
        "survey_id": "GIR",
        "zone_id": "Z01",
        "flight_id": "F01",
        "sensor_id": "SENSOR",
        "observation_seq": obs_seq,
        "mission_id": "GIR-Z01-F01",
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
        "measurement": 6.2,
        "unit": "m",
        "accuracy": "NOT_VERIFIED",
        "location": {
            "latitude": 21.1243,
            "longitude": 70.8242,
            "altitude_m": 14.0,
            "gnss_status": "NOT_VERIFIED",
            "position_accuracy_m": None,
        },
        "raw_artifact": f"GIR-Z01/sensor/log_{obs_seq}.txt",
        "raw_artifact_integrity": {"checksum_sha256": None, "hash_algorithm": None, "artifact_type": "sensor_reading"},
        "provenance_reference": "GIR-Z01/qa/qa_field.json",
        "provenance": {
            "device_id": "G3-SENSOR-999",
            "mission_id": "GIR-Z01-F01",
            "captured_at": ts,
            "raw_artifact": f"GIR-Z01/sensor/log_{obs_seq}.txt",
            "operator": "Field Agent",
            "qa_record": "GIR-Z01/qa/qa_field.json",
        },
        "idempotency_key": f"IK-{obs_id}",
    }
    res = mdb.post("/observations", json=payload, headers={**_hdr(token), "Idempotency-Key": payload["idempotency_key"]})
    assert res.status_code == 201, res.text
    return obs_id


# ---------------------------------------------------------------------------
# 1. Ask VANA RBAC + permitted MasterDB data
# ---------------------------------------------------------------------------

def test_10_ask_vana_auth_and_contract_shape(isolated_phase4_env):
    auth = isolated_phase4_env["auth"]
    tokens = isolated_phase4_env["tokens"]

    # Auth-first fail-closed behaviour.
    assert auth.post("/api/ask-vana", json={"question": "status"}).status_code == 401
    assert auth.post("/api/ask-vana", json={}).status_code == 401

    # Empty question is a uniform 400 REJECTED contract (trace_id + errors).
    rejected = auth.post("/api/ask-vana", json={"question": "   "}, headers=_hdr(tokens["FOREST_OFFICER"]))
    assert rejected.status_code == 400
    rj = rejected.json()
    assert rj["status"] == "REJECTED"
    assert rj["trace_id"].startswith("GJ-P4-ASK-")
    assert any("question" in str(e) for e in rj["errors"])


def test_11_ask_vana_masterdb_intent_permitted_data_and_sources(isolated_phase4_env):
    env = isolated_phase4_env
    auth, tokens = env["auth"], env["tokens"]

    obs_id = _ingest_one_gir_observation(env["mdb"], tokens["FIELD_AGENT"])

    res = _ask(auth, tokens["FOREST_OFFICER"], "What is the current MasterDB observation status and latest record?")
    assert res.status_code == 200
    body = res.json()

    assert body["status"] == "COMPLETED"
    assert body["trace_id"].startswith("GJ-P4-ASK-")
    assert body["timestamp"]
    assert body["user_context"]["role"] == "FOREST_OFFICER"
    assert body["user_context"]["intent"] == "masterdb_status"

    answer = body["answer"]
    assert answer["evidence_class"] == "OBSERVED"
    assert obs_id in answer["text"]
    assert "Forest Survey of India" in " ".join(answer["sources"]) or any("MasterDB" in s for s in answer["sources"])

    payload = body["payload"]
    assert payload["total_observations"] == 1
    assert payload["gujarat_field_observation_counts"]["GJ-GIR"] == 1
    assert payload["latest_observation"]["observation_id"] == obs_id
    assert any(r["state"] == "Gujarat" and r["mangrove_area_km2"] == 1164.06 for r in payload["official_state_records"])

    executions = {(e["service"], e["status"]) for e in body["service_executions"]}
    assert ("masterdb_permitted_snapshot", "AVAILABLE") in executions
    assert ("official_state_baseline_lookup", "COMPLETED") in executions
    assert ("agent_guide_interaction", "SUCCESS") in executions
    for ex in body["service_executions"]:
        assert ex["data_source_reference"]
        assert isinstance(ex["latency_ms"], (int, float))

    # Dweller role: permitted aggregate view only, no observation detail leaked.
    dw = _ask(auth, tokens["FOREST_DWELLER"], "Show me the MasterDB dataset and observation status")
    assert dw.status_code == 200
    dw_body = dw.json()
    assert dw_body["user_context"]["role"] == "FOREST_DWELLER"
    assert dw_body["answer"]["evidence_class"] == "OBSERVED"
    assert obs_id not in dw_body["answer"]["text"]
    assert dw_body["payload"]["latest_observation"] is None
    assert dw_body["payload"]["total_observations"] == 1
    role_filter_exec = next(e for e in dw_body["service_executions"] if e["service"] == "masterdb_permitted_snapshot")
    assert role_filter_exec["role_filtered"] is True
    assert role_filter_exec["permitted_data_retrieved"] is True


def test_12_ask_vana_rbac_denial_for_predict_and_ttg_intents(isolated_phase4_env):
    auth = isolated_phase4_env["auth"]
    dweller = isolated_phase4_env["tokens"]["FOREST_DWELLER"]

    pred = _ask(auth, dweller, "Please forecast the mangrove cover trend for Gujarat")
    assert pred.status_code == 403
    assert pred.json()["status"] == "FORBIDDEN"
    assert pred.json()["payload"]["rbac_denied"] is True

    sim = _ask(auth, dweller, "Simulate a mangrove restoration intervention scenario for me")
    assert sim.status_code == 403


# ---------------------------------------------------------------------------
# 2. Voice language capability + STT/TTV honesty
# ---------------------------------------------------------------------------

def test_20_voice_language_status_view(isolated_phase4_env):
    auth = isolated_phase4_env["auth"]
    tokens = isolated_phase4_env["tokens"]

    assert auth.get("/api/voice/language-status").status_code == 401

    res = auth.get("/api/voice/language-status", headers=_hdr(tokens["FOREST_OFFICER"]))
    assert res.status_code == 200
    body = res.json()

    assert body["tts"]["verified_languages"] == ["en", "hi", "mr"]
    assert body["tts"]["gujarati_status"] == "NOT IMPLEMENTED"
    assert body["tts"]["gujarati_blocker"] == "GJ-BLK-04"
    assert body["stt"]["status"] == "NOT IMPLEMENTED"
    assert body["ttv"]["status"] == "BLOCKED"
    assert body["ttv"]["blocker"] == "GJ-BLK-07"

    langs = {entry["language"]: entry for entry in body["languages"]}
    assert set(langs.keys()) >= {"en", "hi", "mr", "gu"}
    for code in ("en", "hi", "mr"):
        assert langs[code]["tts_status"] == "VERIFIED"
        assert langs[code]["stt_status"] == "NOT IMPLEMENTED"
    assert langs["gu"]["tts_status"] == "NOT IMPLEMENTED"
    assert langs["gu"]["tts_blocker"] == "GJ-BLK-04"

    # Live probe is honestly reported: healthy (with advertised languages) or an explicit
    # offline/disabled/unreachable status — never a fabricated availability claim.
    probe = body["live_health_probe"]
    assert probe["status"] in ("healthy", "disabled", "unreachable", "UNAVAILABLE", "error")
    if probe.get("status") == "healthy":
        assert isinstance(probe.get("available_languages", []), list)


def test_21_stt_sentinel_remains_explicitly_not_implemented():
    from sentinel import main as vanni_main

    client = TestClient(vanni_main.app)
    resp = client.post("/v1/stt/transcribe")
    assert resp.status_code == 501


def test_22_ttv_status_blocked_and_no_service_module_exists(isolated_phase4_env):
    auth = isolated_phase4_env["auth"]

    res = auth.get("/api/intelligence/ttv/status")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "BLOCKED"
    assert body["blocker"] == "GJ-BLK-07"
    assert body["evidence_class"] == "UNAVAILABLE"
    assert body["is_field_evidence"] is False
    assert body["label"] == "BLOCKED (NO GENUINE SERVICE)"

    # Reproducible absence proof: no TTS/TTV generation service module exists in backend/.
    ttv_files = [p.name for p in BACKEND_DIR.rglob("*") if "ttv" in p.name.lower()]
    assert ttv_files == []


# ---------------------------------------------------------------------------
# 3. Conversational predictive + TTG integration (Phase 3 outputs)
# ---------------------------------------------------------------------------

def test_30_ask_vana_prediction_intent_carries_phase3_output(isolated_phase4_env):
    auth = isolated_phase4_env["auth"]
    tokens = isolated_phase4_env["tokens"]

    res = _ask(auth, tokens["FOREST_OFFICER"], "Predict the Gujarat state mangrove cover trend", lang="hi")
    assert res.status_code == 200
    body = res.json()

    assert body["user_context"]["language_primary"] == "hi"
    answer = body["answer"]
    assert answer["evidence_class"] == "PREDICTED"
    assert answer["advisory_only"] is True
    assert answer["requires_officer_approval"] is True
    assert answer["model_id"] == "GJ-MANGROVE-TREND-LINEAR-V1"
    assert "1127.67" in answer["text"]
    assert "PREDICTED" in answer["text"]

    payload = body["payload"]
    assert payload["value_km2"] == 1127.67
    assert payload["model_manifest"]["limitations"]
    pred_exec = next(e for e in body["service_executions"] if e["service"] == "predictive_workflow")
    assert pred_exec["evidence_class"] == "PREDICTED"
    assert pred_exec["model_id"] == "GJ-MANGROVE-TREND-LINEAR-V1"
    assert "ISFR 2023 Table 3.3" in pred_exec["data_source_reference"]


def test_31_ask_vana_ttg_intent_simulated_output_and_validation(isolated_phase4_env):
    auth = isolated_phase4_env["auth"]
    tokens = isolated_phase4_env["tokens"]

    res = _ask(
        auth, tokens["FIELD_AGENT"],
        "Run a TTG mangrove restoration intervention simulation",
        extra={"ttg_parameters": {"restoration_area_km2": 10, "survival_rate": 0.8, "assessment_cycles": 2}},
    )
    assert res.status_code == 200
    body = res.json()

    answer = body["answer"]
    assert answer["evidence_class"] == "SIMULATED"
    assert answer["simulated_not_observed"] is True
    assert answer["model_id"] == "GJ-TTG-MANGROVE-RESTORE-ARITHMETIC-V1"
    assert "SIMULATED" in answer["text"]
    assert "1164.06" in answer["text"]

    payload = body["payload"]
    assert payload["baseline_value"] == 1164.06
    assert payload["delta_value"] == 6.4
    assert payload["simulated_value"] == 1170.46

    ttg_exec = next(e for e in body["service_executions"] if e["service"] == "ttg_simulation")
    assert ttg_exec["evidence_class"] == "SIMULATED"

    # Invalid operator parameters are rejected through the conversational route too.
    bad = _ask(
        auth, tokens["FOREST_OFFICER"],
        "Run a TTG mangrove restoration intervention simulation",
        extra={"ttg_parameters": {"restoration_area_km2": -3, "survival_rate": 2.5, "assessment_cycles": 0}},
    )
    assert bad.status_code == 400
    bad_body = bad.json()
    assert bad_body["status"] == "REJECTED"
    assert bad_body["trace_id"].startswith("GJ-P4-ASK-")
    assert bad_body["errors"]


def test_32_ask_vana_readiness_gis_voice_and_ttv_intents(isolated_phase4_env):
    auth = isolated_phase4_env["auth"]
    tokens = isolated_phase4_env["tokens"]

    readiness = _ask(auth, tokens["ADMIN"], "What is the carbon and mangrove baseline readiness status?")
    assert readiness.status_code == 200
    rb = readiness.json()
    assert rb["user_context"]["intent"] == "readiness"
    assert rb["answer"]["evidence_class"] == "OBSERVED"
    assert rb["answer"]["data_scope"] == "STATE_LEVEL_OFFICIAL_ONLY"
    assert "STUDY-AREA-LEVEL stages" in rb["answer"]["text"]
    assert rb["payload"]["status"] == "PARTIALLY VERIFIED"

    gis = _ask(auth, tokens["ADMIN"], "Show the Gujarat GIS boundary and layer status")
    assert gis.status_code == 200
    gb = gis.json()
    assert gb["user_context"]["intent"] == "gis_layers"
    assert gb["answer"]["boundary_geometry_emitted"] is False
    assert "GJ-BLK-01" in gb["answer"]["text"] and "GJ-BLK-02" in gb["answer"]["text"]
    assert gb["payload"]["zero_fabrication_policy"]["boundary_geometry_emitted"] is False

    voice = _ask(auth, tokens["ADMIN"], "Which voice languages are supported for TTS and STT?")
    assert voice.status_code == 200
    vb = voice.json()
    assert vb["user_context"]["intent"] == "voice_languages"
    assert "English, Hindi and Marathi" in vb["answer"]["text"]
    assert "NOT IMPLEMENTED" in vb["answer"]["text"]
    assert "BLOCKED" in vb["answer"]["text"]

    ttv = _ask(auth, tokens["ADMIN"], "Can you generate a TTV video of the mangrove area?")
    assert ttv.status_code == 200
    tb = ttv.json()
    assert tb["user_context"]["intent"] == "ttv"
    assert tb["answer"]["evidence_class"] == "UNAVAILABLE"
    assert tb["payload"]["status"] == "BLOCKED"


def test_33_ask_vana_speak_path_language_honesty(isolated_phase4_env):
    auth = isolated_phase4_env["auth"]
    tokens = isolated_phase4_env["tokens"]

    # Gujarati speak request: NOT IMPLEMENTED, never a silent English fallback.
    gu = _ask(auth, tokens["FOREST_OFFICER"], "What is the MasterDB observation status?", lang="gu-IN", speak=True)
    assert gu.status_code == 200
    gu_body = gu.json()
    assert gu_body["speak"]["status"] == "NOT IMPLEMENTED"
    assert gu_body["speak"]["blocker"] == "GJ-BLK-04"
    assert "audio_b64" not in gu_body["speak"]
    assert gu_body["answer"]["evidence_class"] == "OBSERVED"

    # Verified language speak request with unreachable upstream: UNAVAILABLE with error code (fail-closed).
    hi = _ask(auth, tokens["FOREST_OFFICER"], "What is the MasterDB observation status?", lang="hi", speak=True)
    assert hi.status_code == 200
    hi_speak = hi.json()["speak"]
    assert hi_speak["status"] in ("SYNTHESIZED", "UNAVAILABLE")
    if hi_speak["status"] == "SYNTHESIZED":
        assert hi_speak["audio_b64"] and hi_speak["audio_bytes"] > 0
    else:
        assert hi_speak["error_code"]

    # No speak requested: block stays NOT_REQUESTED.
    none_speak = _ask(auth, tokens["FOREST_OFFICER"], "What is the MasterDB observation status?")
    assert none_speak.json()["speak"]["status"] == "NOT_REQUESTED"


# ---------------------------------------------------------------------------
# 4. Unavailable-data behaviour (unseeded database)
# ---------------------------------------------------------------------------

def test_40_ask_vana_degrades_to_unavailable_without_official_inputs(empty_unseeded_phase4_env):
    auth = empty_unseeded_phase4_env["auth"]
    officer = empty_unseeded_phase4_env["officer_token"]

    pred = _ask(auth, officer, "Predict the Gujarat state mangrove cover trend")
    assert pred.status_code == 503
    pb = pred.json()
    assert pb["status"] == "UNAVAILABLE"
    assert pb["answer"]["evidence_class"] == "UNAVAILABLE"
    assert pb["payload"]["value_km2"] is None

    sim = _ask(auth, officer, "Simulate a mangrove restoration intervention scenario")
    assert sim.status_code == 503
    sb = sim.json()
    assert sb["answer"]["evidence_class"] == "UNAVAILABLE"
    assert sb["payload"]["simulated_value"] is None

    readiness = _ask(auth, officer, "What is the carbon and mangrove baseline readiness status?")
    assert readiness.status_code == 503
    rb = readiness.json()
    assert rb["answer"]["evidence_class"] == "UNAVAILABLE"
    assert rb["payload"]["state_official_benchmark"]["status"] == "UNAVAILABLE"

    # MasterDB status intent still answers honestly with zero counts and no fabricated numbers.
    status_res = _ask(auth, officer, "What is the current MasterDB observation status?")
    assert status_res.status_code == 200
    stb = status_res.json()
    assert stb["payload"]["total_observations"] == 0
    assert stb["payload"]["latest_observation"] is None
    assert "not currently available" in stb["answer"]["text"]


# ---------------------------------------------------------------------------
# 5. Frontend Phase 4 wiring markers
# ---------------------------------------------------------------------------

def test_50_frontend_phase4_wiring_markers():
    html = (FRONTEND_DIR / "index.html").read_text(encoding="utf-8")
    app_js = (FRONTEND_DIR / "app.js").read_text(encoding="utf-8")
    config_js = (FRONTEND_DIR / "config.js").read_text(encoding="utf-8")

    for marker in (
        "askVanaSection",
        "askVanaQuestion",
        "askVanaLanguage",
        "askVanaSpeak",
        "btnAskVana",
        "btnAskVanaStt",
        "askVanaAnswer",
        "askVanaExecutions",
        "askVanaTrace",
    ):
        assert marker in html, marker

    # Gujarati option is visibly disabled with its blocker; STT button disabled with 501 reason.
    assert 'value="gu" disabled' in html
    assert "GJ-BLK-04" in html
    assert "Voice input (STT) — NOT IMPLEMENTED" in html
    assert "HTTP 501" in html

    for marker in (
        "ASK_VANA",
        "VOICE_LANGUAGE_STATUS",
        "INTELLIGENCE_TTV_STATUS",
        "/api/ask-vana",
        "/api/voice/language-status",
        "/api/intelligence/ttv/status",
    ):
        assert marker in config_js, marker

    for marker in (
        "askVanaSubmit",
        "window.askVanaSubmit = askVanaSubmit;",
        "loadVoiceLanguageStatusBadge",
        "PREDICTED (advisory only — not an observed result)",
        "SIMULATED (scenario output — not an observed result)",
        "NOT IMPLEMENTED",
        "BLOCKED",
        "trace_id",
    ):
        assert marker in app_js, marker
    assert "onclick=\"window.askVanaSubmit()\"" in html
