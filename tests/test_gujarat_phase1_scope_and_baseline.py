"""
VANA Gujarat Live Activation — Phase 1 (H0-H1 LEARN) Scope & Baseline Tests
===========================================================================
Verifies Kaushal Yadav's Phase 1 deliverables and repository honesty baseline:
  1. Honest Gujarat pilot dataset manifest (4 study areas, zero-fabrication flags,
     no fabricated Gujarat numbers or assumed universal mangrove presence).
  2. Verified 4-role RBAC baseline preserved (ADMIN, FIELD_AGENT, FOREST_OFFICER,
     FOREST_DWELLER) with fail-closed backend permissions.
  3. Accurate baseline truth checks for unimplemented/blocked intelligence modules
     (STT HTTP 501, Gujarati gu-IN absence in i18n/orchestrator, 32-agent registry).
  4. Phase 1 specification document & acceptance contract T01-T10 completeness.
"""

import json
import sys
from pathlib import Path

from fastapi.testclient import TestClient

REPO_ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = REPO_ROOT / "backend"
MASTERDB_DIR = BACKEND_DIR / "group1-masterdb"
VANNI_DIR = BACKEND_DIR / "vanni_tts"
DOCS_DIR = REPO_ROOT / "docs" / "product"
FRONTEND_DIR = REPO_ROOT / "frontend" / "group5-lineage-dashboard" / "vana-control-center"

for p in (str(BACKEND_DIR), str(MASTERDB_DIR), str(VANNI_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

import auth_service
import agent_orchestrator
from sentinel import main as vanni_main


MANIFEST_PATH = MASTERDB_DIR / "data" / "gujarat_pilot_manifest.json"
PHASE1_DOC_PATH = DOCS_DIR / "GUJARAT_PHASE1_PILOT_SCOPE_AND_ACCEPTANCE.md"


def test_gujarat_pilot_manifest_zero_fabrication_structure():
    assert MANIFEST_PATH.is_file(), "Gujarat pilot manifest must exist for H0-H1 LEARN."
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    assert manifest["pilot_mode"] == "MULTI_REGION_PILOT"
    policy = manifest["zero_fabrication_policy"]
    assert policy["observed_ne_predicted"] is True
    assert policy["predicted_ne_simulated"] is True
    assert policy["simulated_ne_ai_generated"] is True
    assert policy["carbon_stock_ne_sequestration"] is True
    assert policy["assume_mangroves_everywhere"] is False

    areas = {a["study_area_id"]: a for a in manifest["pilot_study_areas"]}
    assert set(areas.keys()) == {"GJ-GIR", "GJ-PBR", "GJ-KUT", "GJ-VAD"}

    # No Gujarat study area may fabricate ingested observations or confirmed boundaries prematurely
    for area in areas.values():
        assert area["state"] == "Gujarat"
        assert area["authoritative_dataset_status"] == "UNAVAILABLE"
        assert area["authoritative_boundary_confirmed"] is False
        assert area["observation_count"] == 0

    # Mangrove expectation must not blindly assume presence in inland Gir or Vadodara
    assert areas["GJ-GIR"]["mangrove_expected"] is False
    assert areas["GJ-VAD"]["mangrove_expected"] is False
    assert areas["GJ-PBR"]["mangrove_expected"] == "CONDITIONAL_ON_AUTHORITATIVE_EXTENT"

    datasets = {d["dataset_id"]: d for d in manifest["datasets"]}
    assert datasets["FSI-ISFR-2023-MH-STATUTORY"]["status_label"] == "REAL"
    assert datasets["FSI-ISFR-2023-GJ-STATUTORY"]["status_label"] == "REAL"
    assert datasets["GJ-GFD-FSI-STUDY-AREA-BOUNDARIES"]["status_label"] == "UNAVAILABLE"
    assert datasets["GJ-ISRO-BHUVAN-WRIS-IMD-LAYERS"]["status_label"] == "UNAVAILABLE"
    assert manifest["acceptance_scenario_ids"] == [f"T{i:02d}" for i in range(1, 11)]


def test_canonical_four_role_rbac_baseline_preserved():
    assert auth_service.VALID_ROLES == {
        "ADMIN",
        "FIELD_AGENT",
        "FOREST_OFFICER",
        "FOREST_DWELLER",
    }
    assert "SUBMIT_OBSERVATION" in auth_service.ROLE_PERMISSIONS["FIELD_AGENT"]
    assert "EXECUTE_WORKFLOW" in auth_service.ROLE_PERMISSIONS["ADMIN"]
    assert "EXECUTE_WORKFLOW" not in auth_service.ROLE_PERMISSIONS["FOREST_OFFICER"]
    assert "SUBMIT_OBSERVATION" not in auth_service.ROLE_PERMISSIONS["FOREST_OFFICER"]
    assert "SUBMIT_OBSERVATION" not in auth_service.ROLE_PERMISSIONS["FOREST_DWELLER"]
    assert "SUBMIT_INCIDENT_REPORT" in auth_service.ROLE_PERMISSIONS["FOREST_DWELLER"]


def test_baseline_honesty_stt_501_and_gujarati_not_implemented():
    # 1. STT endpoint explicitly returns 501 Not Implemented (H0-H1 baseline)
    client = TestClient(vanni_main.app)
    resp = client.post("/v1/stt/transcribe")
    assert resp.status_code == 501

    # 2. Frontend i18n registry contains en/hi/mr and has not yet claimed gu support
    lang_js = (FRONTEND_DIR / "i18n" / "languages.js").read_text(encoding="utf-8")
    for code in ('code: "en"', 'code: "hi"', 'code: "mr"'):
        assert code in lang_js
    assert 'code: "gu"' not in lang_js

    # 3. Backend agent orchestrator currently normalizes gu -> en (matching GJ-BLK-03)
    assert agent_orchestrator.AgentSupervisor._normalize_lang("gu-IN") == "en"
    metrics = agent_orchestrator.orchestrator.get_metrics()
    assert metrics["total_agents"] == 32
    assert metrics["breakdown"]["operational_count"] == 12


def test_phase1_scope_document_covers_all_required_deliverables():
    assert PHASE1_DOC_PATH.is_file(), "Phase 1 scope and acceptance doc must exist."
    doc = PHASE1_DOC_PATH.read_text(encoding="utf-8")

    required_markers = [
        "Gir–Junagadh",
        "Porbandar–coastal belt",
        "Kutch",
        "Vadodara / central Gujarat",
        "ADMIN",
        "FIELD_AGENT",
        "FOREST_OFFICER",
        "FOREST_DWELLER",
        "GJ-BLK-01",
        "GJ-BLK-08",
        "NOT IMPLEMENTED",
        "BLOCKED",
    ]
    for marker in required_markers:
        assert marker in doc, f"Missing Phase 1 deliverable marker: {marker}"

    for tid in [f"T{i:02d}" for i in range(1, 11)]:
        assert tid in doc, f"Missing acceptance scenario {tid} in Phase 1 doc"
