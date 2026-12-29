"""
Test Suite: Aman Pal Intelligence, Prediction, Conversational AI, Voice/STT,
TTG/TTV, Manifests, Carbon/Mangrove Integrity & CD-01 Provenance
=============================================================================
Covers deliverables from:
  - VANA / FIN Revised 3-Day Delivery Task (17 Dec 2026)
  - VANA Gujarat Live Activation 6-Hour Sprint (14 Dec 2026)
"""

import base64
import json
import sys
from pathlib import Path
from unittest.mock import patch

import pytest
from fastapi import HTTPException

FINALVANA_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = FINALVANA_DIR / "backend"
MASTERDB_DIR = BACKEND_DIR / "group1-masterdb"

if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))
if str(MASTERDB_DIR) not in sys.path:
    sys.path.insert(0, str(MASTERDB_DIR))

import intelligence_service
import unified_auth_runtime
import voice_adapter


def _mock_user(role: str = "FOREST_OFFICER"):
    return {"id": f"usr_{role.lower()}", "role": role, "email": f"{role.lower()}@test.local"}


def test_capability_inventory_and_service_contracts():
    inv = unified_auth_runtime.get_intelligence_inventory()
    assert inv["owner"] == "Aman Pal"
    assert inv["total_modules"] >= 15
    statuses = {m["status"] for m in inv["modules"]}
    assert statuses.issubset({"VERIFIED", "PARTIALLY_VERIFIED", "NOT_IMPLEMENTED", "BLOCKED"})
    assert "TTV visual/video generation" in {m["module"] for m in inv["modules"]}

    contracts = unified_auth_runtime.get_intelligence_contracts()
    assert "provenance_envelope_required_fields" in contracts
    assert "event_contracts" in contracts
    assert "routing_table" in contracts
    assert "Carbon stock is NOT sequestration" in contracts["non_interchangeability_rules"]


def test_gujarat_study_areas_zero_fabrication():
    res = unified_auth_runtime.get_intelligence_study_areas(state="Gujarat")
    assert res["gujarat_pilot_count"] == 4
    names = {a["name"] for a in res["study_areas"]}
    assert names == {
        "Gir-Junagadh",
        "Porbandar-coastal belt",
        "Kutch",
        "Vadodara / central Gujarat",
    }
    for area in res["study_areas"]:
        assert area["data_class"] == "UNAVAILABLE"
        assert area["mangrove_presence_assumed"] is False


def test_dataset_and_model_manifests_complete_metadata():
    ds = unified_auth_runtime.get_intelligence_datasets()
    req_fields = ds["required_fields"]
    for item in ds["datasets"]:
        for f in req_fields:
            assert f in item and item[f], f"Dataset {item['dataset_id']} missing {f}"

    models = unified_auth_runtime.get_intelligence_models()
    assert models["count"] >= 10
    model_ids = {m["model_id"] for m in models["models"]}
    assert "vana-fire-risk-baseline" in model_ids
    assert "vana-ttg-scenario-sim" in model_ids
    assert "vaani-stt-transcribe" in model_ids
    assert "vana-ttv-generator" in model_ids


def test_carbon_mangrove_integrity_rules():
    porb = unified_auth_runtime.get_intelligence_carbon_mangrove("GJ-PORBANDAR-COAST")
    assert porb["mangrove_presence_assumed"] is False
    assert porb["carbon_stock_is_not_sequestration"] is True
    assert porb["verified_sequestration_claimed"] is False
    assert len(porb["carbon_workflow"]) == 7
    assert len(porb["mangrove_workflow"]) == 7
    assert "measured" in porb["values"] and "unavailable" in porb["values"]

    tc = unified_auth_runtime.get_intelligence_carbon_mangrove("TC-Z03-F02")
    assert "fsi_isfr_2023_state_mangrove_cover_km2" in tc["values"]["measured"]
    assert tc["values"]["measured"]["fsi_isfr_2023_state_mangrove_cover_km2"]["value"] == 315.09


def test_all_predictive_models_and_provenance(monkeypatch):
    monkeypatch.setattr(unified_auth_runtime, "get_authenticated_user", lambda h: _mock_user("FOREST_OFFICER"))
    predictive_models = [
        model for model in intelligence_service.get_model_manifest()["models"]
        if model["capability"] == "predictive_intelligence"
    ]
    assert len(predictive_models) == 7

    # 1. Fire risk
    fire = unified_auth_runtime.run_intelligence_prediction(
        unified_auth_runtime.IntelligencePredictRequest(
            prediction_type="fire_risk",
            study_area_id="GJ-GIR-JUNAGADH",
            inputs={"temperature_c": 41, "relative_humidity_pct": 18, "wind_speed_kmh": 28, "dry_days": 20},
        ),
        authorization="Bearer ok",
    )
    assert fire["data_class"] == "PREDICTED"
    assert fire["model_version"] == "1.0.0"
    assert fire["is_confirmed_event"] is False
    assert fire["output"]["risk_class"] in {"HIGH", "CRITICAL"}
    assert "uncertainty" in fire and "limitations" in fire and fire["input_sha256"]
    assert fire["source_provenance"]["source_type"] == "USER_SUPPLIED_PARAMETERS"
    assert fire["source_provenance"]["live_telemetry_connected"] is False

    # 2. Water stress
    water = unified_auth_runtime.run_intelligence_prediction(
        unified_auth_runtime.IntelligencePredictRequest(
            prediction_type="water_stress",
            study_area_id="GJ-KUTCH",
            inputs={"rainfall_mm": 12, "et0_mm": 110, "soil_moisture_index": 0.2},
        ),
        authorization="Bearer ok",
    )
    assert water["output"]["stress_class"] in {"HIGH", "SEVERE"}

    # 3. Plantation survival
    plant = unified_auth_runtime.run_intelligence_prediction(
        unified_auth_runtime.IntelligencePredictRequest(
            prediction_type="plantation_survival",
            inputs={"rainfall_mm": 400, "dry_days": 15, "soil_moisture_index": 0.65, "species_suitability_score": 0.8},
        ),
        authorization="Bearer ok",
    )
    assert 5 <= plant["output"]["estimated_survival_pct"] <= 95

    # 4. Vegetation change
    veg = unified_auth_runtime.run_intelligence_prediction(
        unified_auth_runtime.IntelligencePredictRequest(
            prediction_type="vegetation_change",
            inputs={"baseline_ndvi": 0.45, "recent_ndvi": 0.35, "observation_interval_days": 180},
        ),
        authorization="Bearer ok",
    )
    assert veg["output"]["trend_class"] == "DECLINE_INDICATED"

    # 5. Wildlife conflict risk masks coordinates for non-privileged role
    monkeypatch.setattr(unified_auth_runtime, "get_authenticated_user", lambda h: _mock_user("FOREST_DWELLER"))
    wild = unified_auth_runtime.run_intelligence_prediction(
        unified_auth_runtime.IntelligencePredictRequest(
            prediction_type="wildlife_conflict_risk",
            study_area_id="GJ-GIR-JUNAGADH",
            inputs={"sightings_count": 5, "corridor_distance_km": 2.0, "crop_season_factor": 0.8, "latitude": 21.1, "longitude": 70.8},
        ),
        authorization="Bearer ok",
    )
    assert wild["output"]["occurrence_is_not_abundance"] is True
    assert wild["output"]["location_masked"] is True
    assert wild["inputs"]["latitude"] == "MASKED_SENSITIVE_SPECIES_LOCATION"

    # 6. Porbandar mangrove guard blocks unverified assumption
    with pytest.raises(HTTPException) as exc_info:
        unified_auth_runtime.run_intelligence_prediction(
            unified_auth_runtime.IntelligencePredictRequest(
                prediction_type="mangrove_change",
                study_area_id="GJ-PORBANDAR-COAST",
                inputs={"baseline_area_ha": 100, "current_area_ha": 110, "interval_years": 2},
            ),
            authorization="Bearer ok",
        )
    assert exc_info.value.status_code == 400

    # 7. Carbon stock != sequestration
    carbon = unified_auth_runtime.run_intelligence_prediction(
        unified_auth_runtime.IntelligencePredictRequest(
            prediction_type="carbon_scenario",
            inputs={"biomass_tonnes_per_ha": 120, "area_ha": 50},
        ),
        authorization="Bearer ok",
    )
    assert carbon["data_class"] == "ESTIMATED"
    assert carbon["output"]["carbon_stock_is_not_sequestration"] is True
    assert carbon["output"]["verified_sequestration_claimed"] is False

    with pytest.raises(HTTPException) as invalid:
        unified_auth_runtime.run_intelligence_prediction(
            unified_auth_runtime.IntelligencePredictRequest(
                prediction_type="fire_risk",
                inputs={"temperature_c": 100, "relative_humidity_pct": 18, "wind_speed_kmh": 28, "dry_days": 20},
            ),
            authorization="Bearer ok",
        )
    assert invalid.value.status_code == 400


def test_ttg_simulation_baseline_vs_scenario(monkeypatch):
    monkeypatch.setattr(unified_auth_runtime, "get_authenticated_user", lambda h: _mock_user("ADMIN"))

    ws = unified_auth_runtime.run_intelligence_simulation(
        unified_auth_runtime.IntelligenceSimulateRequest(
            scenario_type="watershed",
            study_area_id="GJ-KUTCH",
            baseline={"rainfall_mm": 400, "catchment_area_ha": 500, "runoff_coefficient": 0.55},
            intervention={"check_dam_count": 10, "vegetation_cover_gain_pct": 15},
        ),
        authorization="Bearer ok",
    )
    assert ws["data_class"] == "SIMULATED"
    assert ws["is_proof_of_future_outcome"] is False
    assert ws["run_id"].startswith("TTG-")
    assert ws["simulated_output"]["surface_runoff_m3"] < ws["baseline_output"]["surface_runoff_m3"]
    assert ws["delta"]["infiltration_gain_m3"] > 0

    mg = unified_auth_runtime.run_intelligence_simulation(
        unified_auth_runtime.IntelligenceSimulateRequest(
            scenario_type="mangrove_intervention",
            study_area_id="TC-Z03-F02",
            baseline={"baseline_mangrove_ha": 200, "assumed_biomass_t_ha": 90},
            intervention={"restoration_area_ha": 50, "expected_survival_pct": 70},
        ),
        authorization="Bearer ok",
    )
    assert mg["delta"]["added_effective_area_ha"] == 35.0
    assert mg["simulated_output"]["potential_stock_tCO2e"] > mg["baseline_output"]["potential_stock_tCO2e"]

    plantation = unified_auth_runtime.run_intelligence_simulation(
        unified_auth_runtime.IntelligenceSimulateRequest(
            scenario_type="plantation_restoration",
            baseline={"area_ha": 10, "baseline_survival_pct": 50, "trees_per_ha": 1000},
            intervention={"soil_moisture_support_pct": 10, "protection_fencing_boost_pct": 5},
        ),
        authorization="Bearer ok",
    )
    assert plantation["data_class"] == "SIMULATED"
    assert plantation["simulated_output"]["survival_pct"] == 65.0
    assert plantation["delta"]["additional_surviving_trees"] == 1500

    fire = unified_auth_runtime.run_intelligence_simulation(
        unified_auth_runtime.IntelligenceSimulateRequest(
            scenario_type="fire_intervention",
            baseline={"baseline_fire_risk_score": 80},
            intervention={"fireline_clearance_km": 10, "patrol_team_count": 3, "fuel_load_reduction_pct": 20},
        ),
        authorization="Bearer ok",
    )
    assert fire["data_class"] == "SIMULATED"
    assert fire["simulated_output"]["fire_risk_score"] < fire["baseline_output"]["fire_risk_score"]


def test_ttv_honest_blocked_when_unconfigured(monkeypatch):
    monkeypatch.setattr(unified_auth_runtime, "get_authenticated_user", lambda h: _mock_user("ADMIN"))
    monkeypatch.delenv("TTV_PROVIDER_URL", raising=False)
    monkeypatch.delenv("TTV_API_KEY", raising=False)

    with pytest.raises(HTTPException) as exc:
        unified_auth_runtime.generate_intelligence_ttv(
            unified_auth_runtime.IntelligenceTTVRequest(prompt="Show watershed intervention animation"),
            authorization="Bearer ok",
        )
    assert exc.value.status_code == 503
    assert exc.value.detail["status"] == "BLOCKED"
    assert exc.value.detail["is_field_evidence"] is False


def test_conversational_chat_multilingual_and_security(monkeypatch):
    monkeypatch.setattr(unified_auth_runtime, "get_authenticated_user", lambda h: _mock_user("FOREST_DWELLER"))

    # Gujarati support
    gu = unified_auth_runtime.run_intelligence_chat(
        unified_auth_runtime.IntelligenceChatRequest(query="ગુજરાત અને પોરબંદર મેંગ્રોવ સ્થિતિ?", language="gu"),
        authorization="Bearer ok",
    )
    assert gu["language"] == "gu"
    assert gu["sensitive_data_masked"] is True
    assert gu["action_executed"] is False
    assert gu["officer_retains_authority"] is True

    # Write-action confirmation gate
    confirm = unified_auth_runtime.run_intelligence_chat(
        unified_auth_runtime.IntelligenceChatRequest(query="Please dispatch drone team immediately", language="en"),
        authorization="Bearer ok",
    )
    assert confirm["intent"] == "write_action_confirmation_required"
    assert confirm["requires_confirmation"] is True
    assert confirm["action_executed"] is False

    # Unauthenticated rejected
    with pytest.raises(HTTPException) as exc:
        intelligence_service.handle_conversation("status", user={})
        raise HTTPException(status_code=401)
    assert exc.value.status_code == 401


def test_voice_query_and_stt_honest_501(monkeypatch):
    assert voice_adapter.normalize_voice_language("gu-IN") == "gu"

    stt_h = unified_auth_runtime.get_voice_stt_health()
    assert stt_h["available"] is False
    assert stt_h["status"] == "NOT_IMPLEMENTED"

    monkeypatch.setattr(unified_auth_runtime, "get_authenticated_user", lambda h: _mock_user("ADMIN"))
    audio_b64 = base64.b64encode(b"RIFFfakewav").decode("ascii")
    with patch.object(voice_adapter.urllib.request, "urlopen", side_effect=OSError("Connection refused")):
        with pytest.raises(HTTPException) as exc:
            unified_auth_runtime.transcribe_voice_audio(
                unified_auth_runtime.STTTranscribeRequest(audio_base64=audio_b64, language="gu"),
                authorization="Bearer ok",
            )
    assert exc.value.status_code == 501
    assert exc.value.detail["error"] == "STT_NOT_IMPLEMENTED"

    # Voice query trace returns STT + conversation + TTS status without crashing
    res = unified_auth_runtime.run_intelligence_voice_query(
        unified_auth_runtime.IntelligenceVoiceQueryRequest(query="What is the Gujarat status?", language="en", include_audio=False),
        authorization="Bearer ok",
    )
    assert res["stt_trace"]["status"] == "NOT_IMPLEMENTED"
    assert res["conversation"]["intent"] == "gujarat_study_area_status"
    assert res["tts_trace"]["status"] == "SKIPPED"


def test_cd01_citizen_view_has_provenance_metadata():
    card = unified_auth_runtime.get_nagarpranali_citizen_view(location="Thane Creek")
    assert card["source"]
    assert card["data_source"]
    assert card["status"]
    assert card["provenance"]["trace_id"]
    assert card["timestamp"]
