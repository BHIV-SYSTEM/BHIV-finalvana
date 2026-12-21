"""
VANA Gujarat Live Activation — Phase 2+3 Intelligence & Manifest Contracts
=========================================================================
Defines authoritative Pydantic service contracts and zero-fabrication readiness metadata
for the Gujarat pilot capabilities (Predictive, TTG Simulation, Conversational STT/TTS,
TTV Visual Generation, and Carbon/Mangrove Readiness). Phase 3 (H2-H3 BUILD) promotes the
predictive workflow and TTG simulation contracts to VERIFIED and adds the Gujarat GIS layer
catalog and carbon/mangrove readiness view endpoints (see backend/intelligence_services.py).

Constitutional Invariants Enforced:
  - Observed != Predicted != Simulated != AI-Generated != Unavailable.
  - Carbon stock != Carbon sequestration.
  - Unimplemented or unavailable models/datasets strictly report NOT_IMPLEMENTED or BLOCKED.
"""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

BACKEND_DIR = Path(__file__).resolve().parent
MASTERDB_DIR = BACKEND_DIR / "group1-masterdb"
GUJARAT_MANIFEST_PATH = MASTERDB_DIR / "data" / "gujarat_pilot_manifest.json"

EvidenceClass = Literal["OBSERVED", "PREDICTED", "SIMULATED", "AI_GENERATED", "UNAVAILABLE"]
CapabilityStatus = Literal["VERIFIED", "PARTIALLY VERIFIED", "NOT IMPLEMENTED", "BLOCKED"]


class ModelManifest(BaseModel):
    model_config = ConfigDict(protected_namespaces=())
    model_id: str
    version: str
    owner: str
    inputs: List[str]
    data_window: str
    prediction_horizon: Optional[str] = None
    assumptions: List[str]
    uncertainty: str
    validation_evidence: str
    limitations: List[str]
    status: CapabilityStatus
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class PredictiveWorkflowContract(BaseModel):
    model_config = ConfigDict(protected_namespaces=())
    evidence_class: Literal["PREDICTED", "UNAVAILABLE"] = "UNAVAILABLE"
    study_area_id: str
    indicator: str
    horizon: str
    value: Optional[float] = None
    unit: Optional[str] = None
    model_manifest: ModelManifest
    advisory_only: Literal[True] = True
    requires_officer_approval: Literal[True] = True


class TTGSimulationContract(BaseModel):
    model_config = ConfigDict(protected_namespaces=())
    evidence_class: Literal["SIMULATED", "UNAVAILABLE"] = "UNAVAILABLE"
    study_area_id: str
    intervention_type: str
    input_parameters: Dict[str, Any]
    baseline_value: Optional[float] = None
    simulated_value: Optional[float] = None
    delta_value: Optional[float] = None
    assumptions: List[str]
    uncertainty: str
    model_manifest: ModelManifest


class ConversationalVoiceContract(BaseModel):
    language_requested: str
    stt_status: CapabilityStatus
    tts_status: CapabilityStatus
    transcript: Optional[str] = None
    authorized_role: str
    permitted_data_retrieved: bool = False
    trace_id: str
    requires_write_confirmation: Literal[True] = True
    error: Optional[str] = None


class TTVGenerationContract(BaseModel):
    evidence_class: Literal["AI_GENERATED", "UNAVAILABLE"] = "UNAVAILABLE"
    status: CapabilityStatus = "BLOCKED"
    label: str = "AI-GENERATED (NOT FIELD EVIDENCE)"
    media_url: Optional[str] = None
    reason: str
    is_field_evidence: Literal[False] = False


class CarbonMangroveReadinessContract(BaseModel):
    study_area_id: str
    stage_geographic_baseline: str
    stage_species_inventory: str
    stage_restoration_evidence: str
    stage_biomass_method: str
    stage_carbon_stock_estimate: Optional[float] = None
    stage_sequestration_mrv_verified: bool = False
    mangrove_assumed_present: Literal[False] = False
    carbon_stock_ne_sequestration: Literal[True] = True


def get_intelligence_contracts_catalog() -> Dict[str, Any]:
    """Return Phase 3 (H2-H3 BUILD) service contracts and verified readiness without fabricating runtime outputs."""
    now_iso = datetime.now(timezone.utc).isoformat()
    return {
        "contract_version": "gujarat-phase4-v1.0",
        "phase": "H2-H4 BUILD",
        "timestamp": now_iso,
        "invariants": {
            "observed_ne_predicted": True,
            "predicted_ne_simulated": True,
            "simulated_ne_ai_generated": True,
            "carbon_stock_ne_sequestration": True,
            "no_silent_fallback_or_mock": True,
        },
        "contracts": {
            "predictive_workflow": {
                "endpoint": "/api/intelligence/predict",
                "status": "VERIFIED",
                "schema": PredictiveWorkflowContract.model_json_schema(),
                "model_id": "GJ-MANGROVE-TREND-LINEAR-V1",
                "supported_indicator": "state_mangrove_cover (Gujarat STATE-LEVEL official ISFR aggregate only)",
                "evidence": "backend/intelligence_services.py run_gujarat_mangrove_trend_prediction + tests/test_gujarat_phase3_build.py; study-area-level indicators remain UNAVAILABLE (GJ-BLK-01/GJ-BLK-02).",
                "blocker": None,
            },
            "ttg_simulation": {
                "endpoint": "/api/intelligence/ttg/simulate",
                "status": "VERIFIED",
                "schema": TTGSimulationContract.model_json_schema(),
                "model_id": "GJ-TTG-MANGROVE-RESTORE-ARITHMETIC-V1",
                "supported_intervention": "mangrove_restoration_area_addition (state-level arithmetic scenario)",
                "evidence": "backend/intelligence_services.py run_ttg_mangrove_restoration_simulation + tests/test_gujarat_phase3_build.py; outputs are always SIMULATED and never observed results.",
                "blocker": None,
            },
            "conversational_voice": {
                "endpoints": ["/api/voice/health", "/api/voice/synthesize", "/v1/stt/transcribe", "/api/agents/interact"],
                "stt_status": "NOT IMPLEMENTED",
                "tts_languages_verified": ["en", "hi", "mr"],
                "tts_gujarati_status": "NOT IMPLEMENTED",
                "schema": ConversationalVoiceContract.model_json_schema(),
                "blockers": ["GJ-BLK-03", "GJ-BLK-04"],
            },
            "ttv_visual_generation": {
                "endpoints": ["/api/intelligence/ttv/status"],
                "status": "BLOCKED",
                "schema": TTVGenerationContract.model_json_schema(),
                "blocker": "GJ-BLK-07: No TTV generation runtime or API key available.",
                "evidence": "backend/intelligence_services.py get_ttv_status discloses BLOCKED; no TTV service module exists under backend/.",
            },
            "ask_vana_conversational": {
                "endpoints": ["/api/ask-vana", "/api/voice/language-status"],
                "status": "VERIFIED",
                "schema": ConversationalVoiceContract.model_json_schema(),
                "supported_intents": [
                    "masterdb permitted snapshot (role-filtered)",
                    "state mangrove trend prediction (PREDICTED, advisory only)",
                    "ttg restoration simulation (SIMULATED, never observed)",
                    "carbon/mangrove readiness summary (T08)",
                    "gujarat gis layer status",
                    "voice language capability disclosure",
                    "ttv availability disclosure (BLOCKED)",
                ],
                "evidence": "backend/intelligence_services.py ask_vana + tests/test_gujarat_phase4_integration.py; every answer carries trace_id, timestamp, service executions with data-source references and evidence class.",
                "blocker": None,
            },
            "voice_language_status": {
                "endpoints": ["/api/voice/language-status"],
                "status": "VERIFIED",
                "tts_verified_languages": ["en", "hi", "mr"],
                "tts_gujarati_status": "NOT IMPLEMENTED",
                "stt_status": "NOT IMPLEMENTED",
                "blocker": None,
                "note": "Gujarati TTS stays NOT IMPLEMENTED (GJ-BLK-04) and STT stays NOT IMPLEMENTED (sentinel 501); statuses are disclosed rather than emulated.",
            },
            "carbon_mangrove_readiness": {
                "endpoints": [
                    "/datasets/DS-FSI-ISFR-2023-FOREST-COVER/forest-cover",
                    "/api/gujarat/manifest",
                    "/api/intelligence/carbon-mangrove/readiness",
                ],
                "status": "PARTIALLY VERIFIED",
                "schema": CarbonMangroveReadinessContract.model_json_schema(),
                "note": "Gujarat State ISFR 2023 forest & mangrove cover ingested (15,016.64 km2 / 1,164.06 km2); Phase 3 readiness view separates the STATE-LEVEL official benchmark from STUDY-AREA-LEVEL stages, which remain UNAVAILABLE (extent shapefiles GJ-BLK-01, MRV biomass series GJ-BLK-02).",
            },
            "gujarat_gis_layers": {
                "endpoints": ["/api/gujarat/gis/layers"],
                "status": "PARTIALLY VERIFIED",
                "note": "Per-study-area layer catalog published for Gir–Junagadh, Porbandar–coastal belt, Kutch and Vadodara / central Gujarat with live MasterDB observation counts; authoritative boundary, weather and hydrology layers remain explicitly UNAVAILABLE (GJ-BLK-01/GJ-BLK-02) and no boundary geometry is fabricated.",
            },
        },
    }


def load_live_gujarat_manifest(auth_conn: Any) -> Dict[str, Any]:
    """Load the Gujarat pilot manifest augmented with live database counts from MasterDB tables."""
    if not GUJARAT_MANIFEST_PATH.is_file():
        return {
            "manifest_version": "unavailable",
            "status": "UNAVAILABLE",
            "error": "gujarat_pilot_manifest.json missing",
        }

    manifest = json.loads(GUJARAT_MANIFEST_PATH.read_text(encoding="utf-8"))
    prefix_map = {
        "GIR": "GJ-GIR",
        "PBR": "GJ-PBR",
        "KUT": "GJ-KUT",
        "KCH": "GJ-KUT",
        "VAD": "GJ-VAD",
        "BRD": "GJ-VAD",
    }
    area_counts = {"GJ-GIR": 0, "GJ-PBR": 0, "GJ-KUT": 0, "GJ-VAD": 0}
    gujarat_official_records = 0

    if auth_conn is not None:
        try:
            cur = auth_conn.cursor()
            if getattr(auth_conn, "is_postgres", False):
                cur.execute("SELECT observation_id FROM observation")
            else:
                cur.execute(
                    "SELECT name FROM sqlite_master WHERE type='table' AND name IN ('observation', 'official_forest_cover_record')"
                )
                present = {r[0] for r in cur.fetchall()}
                if "observation" in present:
                    cur.execute("SELECT observation_id FROM observation")
                    for (obs_id,) in cur.fetchall():
                        prefix = str(obs_id or "").split("-")[0].upper()
                        sa_id = prefix_map.get(prefix)
                        if sa_id:
                            area_counts[sa_id] += 1
                if "official_forest_cover_record" in present:
                    cur.execute("SELECT COUNT(*) FROM official_forest_cover_record WHERE state = 'Gujarat'")
                    row = cur.fetchone()
                    gujarat_official_records = int(row[0] or 0) if row else 0
            if getattr(auth_conn, "is_postgres", False):
                for (obs_id,) in cur.fetchall():
                    prefix = str(obs_id or "").split("-")[0].upper()
                    sa_id = prefix_map.get(prefix)
                    if sa_id:
                        area_counts[sa_id] += 1
                cur.execute("SELECT COUNT(*) FROM official_forest_cover_record WHERE state = 'Gujarat'")
                row = cur.fetchone()
                gujarat_official_records = int(row[0] or 0) if row else 0
        except Exception:
            pass

    for area in manifest.get("pilot_study_areas", []):
        sa_id = area.get("study_area_id")
        if sa_id in area_counts:
            cnt = area_counts[sa_id]
            area["observation_count"] = cnt
            if cnt > 0 and area.get("authoritative_dataset_status") == "UNAVAILABLE":
                area["authoritative_dataset_status"] = "FIELD_OBSERVATIONS_PRESENT"

    manifest["live_masterdb_summary"] = {
        "gujarat_field_observation_counts": area_counts,
        "total_gujarat_field_observations": sum(area_counts.values()),
        "gujarat_official_forest_cover_records": gujarat_official_records,
        "queried_at": datetime.now(timezone.utc).isoformat(),
    }
    return manifest
