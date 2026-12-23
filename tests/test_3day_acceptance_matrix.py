"""
Focused automated checks backing docs/product/VANA_3DAY_ACCEPTANCE_AND_VISIBILITY_MATRIX.md
(Product Semantics, Roles, Visibility Matrix & Acceptance).

Read-only verification against source contracts and BIQOS adapter logic:
  - Server-side RBAC role sets match the documented visibility matrix.
  - BIQOS consumer-output masks sensitive coordinates for non-privileged roles.
  - BIQOS MDU validator rejects synthetic-as-live, unmasked sensitive data,
    and prediction-as-confirmed-event payloads.
"""

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = REPO_ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

import biqos_adapter
import intelligence_service
import intelligence_services


def test_documented_role_sets_match_backend_constants():
    assert set(intelligence_services.PREDICT_ALLOWED_ROLES) == {"ADMIN", "FOREST_OFFICER", "FIELD_AGENT"}
    assert set(intelligence_services.TTG_ALLOWED_ROLES) == {"ADMIN", "FOREST_OFFICER", "FIELD_AGENT"}
    assert set(intelligence_services.ASKVANA_ALLOWED_ROLES) == {
        "ADMIN",
        "FOREST_OFFICER",
        "FIELD_AGENT",
        "FOREST_DWELLER",
    }
    assert "ADMIN" in intelligence_service.PRIVILEGED_SENSITIVE_ROLES
    assert "FOREST_OFFICER" in intelligence_service.PRIVILEGED_SENSITIVE_ROLES
    assert "FIELD_AGENT" not in intelligence_service.PRIVILEGED_SENSITIVE_ROLES
    assert "FOREST_DWELLER" not in intelligence_service.PRIVILEGED_SENSITIVE_ROLES


def test_biqos_consumer_output_masks_sensitive_coordinates_by_role():
    study_areas = intelligence_service.get_study_areas()
    area_id = (
        study_areas[0]["study_area_id"]
        if isinstance(study_areas, list)
        else study_areas["study_areas"][0]["study_area_id"]
    )

    dweller_out = biqos_adapter.export_consumer_environmental_output(area_id, user_role="FOREST_DWELLER")
    agent_out = biqos_adapter.export_consumer_environmental_output(area_id, user_role="FIELD_AGENT")
    officer_out = biqos_adapter.export_consumer_environmental_output(area_id, user_role="FOREST_OFFICER")
    admin_out = biqos_adapter.export_consumer_environmental_output(area_id, user_role="ADMIN")

    assert dweller_out["sensitive_coordinates_masked"] is True
    assert agent_out["sensitive_coordinates_masked"] is True
    assert officer_out["sensitive_coordinates_masked"] is False
    assert admin_out["sensitive_coordinates_masked"] is False
    assert admin_out["ecological_summary"]["verified_sequestration_claimed"] is False


def test_biqos_mdu_validator_enforces_day2_safety_invariants():
    bad_sensitive = biqos_adapter.validate_mdu_envelope(
        {
            "sensitivity": "HIGH_PROTECTED_SPECIES",
            "public_unmasked": True,
        }
    )
    assert bad_sensitive["valid"] is False
    assert any("public_unmasked" in e for e in bad_sensitive["errors"])

    bad_pred = biqos_adapter.validate_mdu_envelope(
        {
            "data_class": "PREDICTED",
            "is_confirmed_event": True,
        }
    )
    assert bad_pred["valid"] is False
    assert any("is_confirmed_event" in e for e in bad_pred["errors"])


def test_phase3_community_patrol_and_scheme_claims_are_honest():
    frontend_dir = REPO_ROOT / "frontend" / "group5-lineage-dashboard" / "vana-control-center"
    html = (frontend_dir / "index.html").read_text(encoding="utf-8")
    app_js = (frontend_dir / "app.js").read_text(encoding="utf-8")

    # Unsupported static patrol coverage / QRT / dispatch / verified defaults removed
    assert '100%</span> Patrol Coverage' not in html
    assert 'Real-time field incident' not in html
    assert 'Verified environmental reading from monitored location' not in html
    assert 'Patrol: Pending Feed' in html
    assert 'Sample Schemes' in html

    # Browser-only incident / scheme handlers must not claim live backend dispatch/notification
    assert 'status: "PENDING_BACKEND_DISPATCH"' in app_js
    assert 'data_class: "LOCAL_SESSION_UNVERIFIED"' in app_js
    assert 'dispatched to Forest Patrol & QRT!' not in app_js
    assert 'Van Dhan Kendra / Tribal Dept notified!' not in app_js


def test_phase4_f07_read_only_fetch_live_does_not_trigger_execution():
    frontend_dir = REPO_ROOT / "frontend" / "group5-lineage-dashboard" / "vana-control-center"
    app_js = (frontend_dir / "app.js").read_text(encoding="utf-8")

    # fetchLive must default to read-only (executeGate !== true) so navigation never mutates or emits NOOP
    assert "async function fetchLive(targetObservationId, options)" in app_js
    assert "const executeGate = Boolean(options && options.executeGate === true);" in app_js
    assert "if (g1Success && g2Success && !executeGate)" in app_js
    assert 'status: "NOT_EXECUTED_READ_ONLY"' in app_js
    # Only explicit replay action opts into execution gate
    assert "await fetchLive(undefined, { executeGate: true });" in app_js
