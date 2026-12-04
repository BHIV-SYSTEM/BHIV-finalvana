"""
Test Suite: Multilingual Support (en / hi / mr) for VANA Backend Endpoints
==========================================================================
Verifies language selection via query param, request body, and Accept-Language
headers on:
  - GET /api/nagarpranali/citizen-view (unified_auth_runtime.get_nagarpranali_citizen_view)
  - POST /api/agents/interact (unified_auth_runtime.interact_with_agent)
While confirming canonical governance codes and schema integrity remain untranslated.
"""

import sys
from pathlib import Path

FINALVANA_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = FINALVANA_DIR / "backend"
MASTERDB_DIR = BACKEND_DIR / "group1-masterdb"

if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))
if str(MASTERDB_DIR) not in sys.path:
    sys.path.insert(0, str(MASTERDB_DIR))

import unified_auth_runtime
from agent_orchestrator import orchestrator


def test_citizen_view_query_param_languages():
    d_en = unified_auth_runtime.get_nagarpranali_citizen_view(location="Thane Creek", lang="en")
    d_hi = unified_auth_runtime.get_nagarpranali_citizen_view(location="Thane Creek", lang="hi")
    d_mr = unified_auth_runtime.get_nagarpranali_citizen_view(location="Thane Creek", lang="mr")

    assert d_en["language"] == "en"
    assert d_hi["language"] == "hi"
    assert d_mr["language"] == "mr"

    # Canonical ecological status & receipt ID remain invariant across languages
    assert d_en["receipt_id"] == d_hi["receipt_id"] == d_mr["receipt_id"]
    assert d_en["badge"]["color"] == d_hi["badge"]["color"] == d_mr["badge"]["color"] == "green"
    assert d_en["badge"]["type"] == d_hi["badge"]["type"] == d_mr["badge"]["type"] == "ecological_protected"

    # Narratives & AI guidance are localized
    assert d_en["badge"]["text"] == "Protected Green Zone"
    assert "संरक्षित हरित क्षेत्र" in d_hi["badge"]["text"]
    assert "संरक्षित हरित क्षेत्र" in d_mr["badge"]["text"]
    assert d_hi["screen_title"] != d_en["screen_title"]
    assert d_mr["headline"] != d_hi["headline"]
    assert d_en.get("ai_guidance") and d_hi.get("ai_guidance") and d_mr.get("ai_guidance")


def test_citizen_view_accept_language_and_invalid_fallback():
    d_header_mr = unified_auth_runtime.get_nagarpranali_citizen_view(
        location="Thane Creek",
        accept_language="mr-IN,en;q=0.8",
    )
    assert d_header_mr["language"] == "mr"
    assert "परिसर" in d_header_mr["screen_title"]

    d_invalid = unified_auth_runtime.get_nagarpranali_citizen_view(
        location="Thane Creek",
        lang="xx",
    )
    assert d_invalid["language"] == "en"
    assert d_invalid["screen_title"] == "Area Environmental Check"


def test_agent_interact_multilingual_and_backward_compatibility():
    orchestrator.toggle_agent("AGT-GOV-SANSKAR-01", enabled=True)
    orchestrator.toggle_agent("AGT-UI-GUIDE-01", enabled=True)

    # Default (no lang) preserves English for backward compatibility
    body_def = unified_auth_runtime.interact_with_agent(
        unified_auth_runtime.AgentInteractRequest(
            agent_id="AGT-GOV-SANSKAR-01",
            user_prompt="Why abstain?",
            context={"ruling": "ABSTAIN", "decision_reason": "Sensor uncalibrated"},
            session_id="i18n_test_default",
        )
    )
    assert body_def["status"] == "SUCCESS"
    assert body_def["language"] == "en"
    assert "ABSTAIN (noop)" in body_def["response"]
    assert body_def["governance_bounds"]["can_execute_physical_actions"] is False

    # Hindi via request body lang
    body_hi = unified_auth_runtime.interact_with_agent(
        unified_auth_runtime.AgentInteractRequest(
            agent_id="AGT-GOV-SANSKAR-01",
            user_prompt="Why abstain?",
            context={"ruling": "ABSTAIN", "decision_reason": "Sensor uncalibrated"},
            session_id="i18n_test_hi",
            lang="hi",
        )
    )
    assert body_hi["language"] == "hi"
    assert "SANSKAR" in body_hi["response"] and "ABSTAIN (noop)" in body_hi["response"]
    assert "व्याख्या" in body_hi["response"]

    # Marathi via Accept-Language header
    body_mr = unified_auth_runtime.interact_with_agent(
        unified_auth_runtime.AgentInteractRequest(
            agent_id="AGT-UI-GUIDE-01",
            user_prompt="sensor calibration",
            session_id="i18n_test_mr",
        ),
        accept_language="mr-IN",
    )
    assert body_mr["language"] == "mr"
    assert "ABSTAIN (noop)" in body_mr["response"]
    assert "कॅलिब्रेशन" in body_mr["response"]
