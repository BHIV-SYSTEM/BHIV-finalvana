"""
VANA Unified Authentication & SANSKAR Governed Execution Service
================================================================
Fulfills the backend contracts for:
  - POST /auth/login
  - GET  /auth/me
  - POST /auth/logout
  - POST /auth/register (strictly disabled -> 403)
  - POST /vana/execute
  - GET  /health
"""

import json
import os
import subprocess
import sys
import threading
import time
import urllib.parse
import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import Body, Depends, FastAPI, Header, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel

BACKEND_DIR = Path(__file__).resolve().parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))
import auth_service
import pravah_service
import nagarpranali_adapter
import voice_adapter
import intelligence_service
import biqos_adapter
import bucket_client
from agent_orchestrator import orchestrator as agent_orchestrator
from dispatch_adapter import dispatch_adapter
from db_migration_tool import migration_manager
import intelligence_contracts

# Initialize users, session, and governance audit tables on service start
auth_service.init_users_table()


def init_governance_audit_table():
    conn = None
    try:
        conn = auth_service._open_connection()
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS governance_execution_audit (
                audit_id VARCHAR(64) PRIMARY KEY,
                event_id VARCHAR(64) NOT NULL,
                execution_id VARCHAR(64),
                abstention_record_id VARCHAR(64),
                observation_id VARCHAR(128),
                canonical_record_id VARCHAR(128),
                caller_ruling VARCHAR(32),
                effective_ruling VARCHAR(32) NOT NULL,
                action_taken VARCHAR(32) NOT NULL,
                operator_id VARCHAR(64),
                operator_role VARCHAR(64),
                decision_reason TEXT,
                payload_json TEXT,
                recorded_at TEXT NOT NULL
            )
        """)
        conn.commit()
    except Exception as e:
        print(f"[Governance Audit] Table init note: {e}")
    finally:
        if conn is not None:
            conn.close()


init_governance_audit_table()


def _parse_cors_origins() -> List[str]:
    raw = os.environ.get("VANA_CORS_ORIGINS", "").strip()
    if raw:
        origins = [o.strip().rstrip("/") for o in raw.split(",") if o.strip()]
        if origins:
            return origins
    # Safe local dev defaults when VANA_CORS_ORIGINS is not configured
    return ["http://localhost:8080", "http://127.0.0.1:8080"]


_CORS_ORIGINS = _parse_cors_origins()
_ALLOW_CREDENTIALS = "*" not in _CORS_ORIGINS

_VAANI_SUBPROC = None
_VAANI_BOOT_LOCK = threading.Lock()


def _is_vaani_enabled() -> bool:
    return os.environ.get("VAANI_VOICE_ENABLED", "true").strip().lower() in ("1", "true", "yes", "on")


def _ensure_local_vaani_started(force_check: bool = False) -> bool:
    """
    Ensure local Vanni-TTS Sentinel is running when VAANI_VOICE_ENABLED is true
    and the configured upstream is either unreachable or points to local :8016.
    """
    global _VAANI_SUBPROC
    if not _is_vaani_enabled():
        return False

    vaani_dir = BACKEND_DIR / "vanni_tts"
    if not (vaani_dir / "sentinel" / "main.py").is_file():
        return False

    with _VAANI_BOOT_LOCK:
        health = voice_adapter.check_voice_health()
        if health.get("available"):
            return True

        configured_url = voice_adapter.get_vaani_base_url()
        parsed = urllib.parse.urlparse(configured_url)
        host = (parsed.hostname or "").lower()
        is_local = host in ("127.0.0.1", "localhost", "0.0.0.0", "")
        is_missing_compose_default = host == "vaani-sentinel"

        # Respect external remote endpoints unless using the dead compose placeholder
        if not is_local and not is_missing_compose_default:
            return False

        vaani_port = os.environ.get("VAANI_TTS_PORT") or (str(parsed.port) if parsed.port else "8016")
        local_url = f"http://127.0.0.1:{vaani_port}"
        if configured_url != local_url:
            os.environ["VAANI_TTS_URL"] = local_url

        if not force_check and _VAANI_SUBPROC is not None and _VAANI_SUBPROC.poll() is None:
            return voice_adapter.check_voice_health().get("available", False)

        # Avoid spawning duplicate process if port already answers
        if voice_adapter.check_voice_health().get("available"):
            return True

        env_vaani = os.environ.copy()
        env_vaani["PYTHONPATH"] = str(vaani_dir)
        env_vaani.setdefault("PORT", vaani_port)
        try:
            _VAANI_SUBPROC = subprocess.Popen(
                [
                    sys.executable,
                    "-m",
                    "uvicorn",
                    "sentinel.main:app",
                    "--host",
                    "127.0.0.1",
                    "--port",
                    str(vaani_port),
                    "--log-level",
                    "warning",
                ],
                cwd=str(vaani_dir),
                env=env_vaani,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
        except Exception as exc:
            print(f"[Vaani Bootstrap] Failed to spawn local Vanni-TTS Sentinel: {exc}")
            return False

        deadline = time.time() + 6.0
        while time.time() < deadline:
            if _VAANI_SUBPROC.poll() is not None:
                break
            if voice_adapter.check_voice_health().get("available"):
                return True
            time.sleep(0.25)
        return voice_adapter.check_voice_health().get("available", False)


def _shutdown_local_vaani() -> None:
    global _VAANI_SUBPROC
    if _VAANI_SUBPROC is None:
        return
    try:
        if _VAANI_SUBPROC.poll() is None:
            _VAANI_SUBPROC.terminate()
            _VAANI_SUBPROC.wait(timeout=3)
    except Exception:
        try:
            _VAANI_SUBPROC.kill()
        except Exception:
            pass
    _VAANI_SUBPROC = None


@asynccontextmanager
async def _app_lifespan(fastapi_app: FastAPI):
    fastapi_app.state.vaani_runtime_started = True
    try:
        _ensure_local_vaani_started()
    except Exception as exc:
        print(f"[Vaani Bootstrap] Startup note: {exc}")
    try:
        yield
    finally:
        fastapi_app.state.vaani_runtime_started = False
        _shutdown_local_vaani()


app = FastAPI(
    title="VANA Unified Auth & Execution Runtime",
    version="1.0.0",
    description="Unified backend auth and SANSKAR governed execution runtime for VANA",
    lifespan=_app_lifespan,
)
app.state.vaani_runtime_started = False

app.add_middleware(
    CORSMiddleware,
    allow_origins=_CORS_ORIGINS,
    allow_credentials=_ALLOW_CREDENTIALS,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_authenticated_user(authorization: Optional[str]) -> dict:
    """
    Validates the Authorization Bearer header against DB-persisted sessions.
    Strictly fail-closed: rejects missing, malformed, expired, or unauthenticated tokens with HTTP 401.
    """
    ok, msg, code, user = auth_service.get_session_user(authorization)
    if not ok:
        raise HTTPException(status_code=code, detail=msg)
    return user


class LoginRequest(BaseModel):
    email: Optional[str] = None
    username: Optional[str] = None
    password: str
    role: Optional[str] = None
    selected_role: Optional[str] = None


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "VANA Unified Auth & Execution Runtime",
        "version": "1.0.0",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.post("/auth/login")
def login(req: LoginRequest, request: Request):
    identifier = (req.email or req.username or "").strip().lower()
    if not identifier:
        raise HTTPException(status_code=400, detail="Email or username is required.")

    selected_role = req.role or req.selected_role
    client_ip = request.client.host if request.client else None

    ok, msg, code, session_data = auth_service.authenticate_user(
        email=identifier,
        password=req.password,
        selected_role=selected_role,
        client_ip=client_ip,
    )
    if not ok:
        raise HTTPException(status_code=code, detail=msg)

    return session_data


@app.get("/auth/me")
def me(authorization: Optional[str] = Header(None)):
    user = get_authenticated_user(authorization)
    is_active_flag = bool(user.get("is_active", True))
    normalized_user = dict(user)
    normalized_user.setdefault("is_active", is_active_flag)
    normalized_user.setdefault("status", "active" if is_active_flag else "disabled")
    normalized_user.setdefault("account_status", "ACTIVE" if is_active_flag else "DISABLED")
    return {
        "status": normalized_user["status"],
        "account_status": normalized_user["account_status"],
        "is_active": normalized_user["is_active"],
        "user": normalized_user,
        "permissions": normalized_user.get("permissions", []),
    }


@app.post("/auth/logout")
def logout(authorization: Optional[str] = Header(None)):
    ok, msg, code = auth_service.revoke_token(authorization)
    return {
        "status": "success" if ok else "error",
        "message": msg,
        "revoked_at": datetime.now(timezone.utc).isoformat(),
    }


@app.post("/auth/register", status_code=403)
def register():
    """
    Public registration is strictly disabled.
    VANA operates under a closed, role-based access control architecture.
    """
    raise HTTPException(
        status_code=403,
        detail="Public registration is disabled. VANA operates under a strict predefined role-based access control policy.",
    )


# -----------------------------------------------------------------------------
# PHASE 1 ECOSYSTEM ADAPTERS: PRAVAH CONTEXT & SENSOR CALIBRATION REGISTRY
# -----------------------------------------------------------------------------

@app.get("/api/ecosystem/health")
def ecosystem_health():
    """
    Returns live connectivity and health metrics across all 5 ecosystem boundaries.
    """
    pravah_status = pravah_service.probe_pravah_live()
    calibrated_sensors = []
    table_count = 0
    try:
        conn = auth_service._open_connection()
        cur = conn.cursor()
        cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [t[0] for t in cur.fetchall()]
        table_count = len(tables)
        if "sensor_calibration_registry" in tables:
            cur.execute("SELECT device_id, sensor_type, status, expires_at FROM sensor_calibration_registry")
            calibrated_sensors = [
                {"device_id": r[0], "sensor_type": r[1], "status": r[2], "expires_at": r[3]}
                for r in cur.fetchall()
            ]
        conn.close()
    except Exception:
        pass

    return {
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "ecosystem": {
            "group1_masterdb": {
                "status": "ACTIVE",
                "engine": "SQLite",
                "verified_tables": table_count,
            },
            "group2_pravah": {
                "status": "LIVE" if pravah_status["reachable"] else "STANDIN_ACTIVE",
                "endpoint": pravah_status["endpoint"],
                "reachable": pravah_status["reachable"],
                "active_mode": pravah_service.PRAVAH_MODE,
                "fail_closed_safe": True,
            },
            "group3_sensor_calibration": {
                "status": "OPERATIONAL",
                "registered_sensors": len(calibrated_sensors),
                "sensors": calibrated_sensors,
            },
            "group4_sanskar_governance": {
                "status": "ENFORCED",
                "policy": "FAIL_CLOSED_ABSTAIN",
                "noop_guaranteed": True,
            },
            "group5_observability": {
                "status": "ACTIVE",
                "dashboard_connected": True,
                "audit_table": "governance_execution_audit",
            },
        },
    }


@app.get("/api/context/resolve")
def resolve_context(
    observation_id: Optional[str] = None,
    zone_id: Optional[str] = None,
    lat: Optional[float] = None,
    lon: Optional[float] = None,
    location: Optional[str] = None,
    allow_standin: bool = True,
):
    """
    Context resolution endpoint supporting observation-ID lookup (Pravah)
    and geospatial/location enrichment for Nagarpranali (UCCIS).
    """
    # 1. Nagarpranali geospatial / location alias query
    if lat is not None or lon is not None or location is not None:
        return nagarpranali_adapter.resolve_environmental_context(
            lat=lat,
            lon=lon,
            location_name=location,
            zone_id=zone_id,
            observation_id=observation_id,
        )

    # 2. Zone ID alone
    if zone_id and not observation_id:
        return nagarpranali_adapter.resolve_environmental_context(
            zone_id=zone_id,
            observation_id=observation_id,
        )

    # 3. Observation ID lookup delegating to Pravah
    if observation_id:
        return pravah_service.resolve_pravah_context(
            observation_id=observation_id,
            zone_id=zone_id,
            allow_standin=allow_standin,
        )

    raise HTTPException(
        status_code=400,
        detail="Missing query parameters: specify either observation_id, lat/lon, location, or zone_id.",
    )


class NagarpranaliEnrichRequest(BaseModel):
    signal_type: Optional[str] = None
    signalType: Optional[str] = None
    location: Optional[str] = None
    location_name: Optional[str] = None
    lat: Optional[float] = None
    lon: Optional[float] = None
    incident_type: Optional[str] = None
    incidentType: Optional[str] = None
    severity: Optional[str] = "MEDIUM"


@app.post("/api/nagarpranali/enrich")
def enrich_nagarpranali(req: NagarpranaliEnrichRequest):
    """
    Enriches a Nagarpranali civic incident payload with authoritative VANA
    environmental context, canopy density, and governance status.
    Automatically generates a BIQOS Bucket compliant envelope in 'bucket_envelope'.
    """
    return nagarpranali_adapter.enrich_nagarpranali_incident(req.model_dump())


class NagarpranaliBucketSealRequest(BaseModel):
    signal_type: Optional[str] = "Flood Alert"
    signalType: Optional[str] = None
    location: Optional[str] = "Thane Creek Zone A"
    location_name: Optional[str] = None
    incident_type: Optional[str] = "Mangrove Encroachment"
    incidentType: Optional[str] = None
    severity: Optional[str] = "HIGH"
    lat: Optional[float] = None
    lon: Optional[float] = None
    bucket_url: Optional[str] = None


@app.post("/api/nagarpranali/bucket/seal")
def seal_nagarpranali_bucket(req: NagarpranaliBucketSealRequest):
    """
    Executes the 3-step BIQOS Bucket cryptographic sealing protocol:
    1. GET /bucket/latest-hash
    2. Build strict envelope with payload isolation
    3. POST /bucket/artifact
    """
    try:
        return nagarpranali_adapter.seal_incident_to_bucket(
            incident_data=req.model_dump(),
            bucket_url=req.bucket_url,
        )
    except bucket_client.BucketRequestError as exc:
        raise HTTPException(
            status_code=502,
            detail={
                "error": "BUCKET_REQUEST_REJECTED",
                "message": "Bucket rejected the request; remote persistence is not confirmed.",
            },
        ) from exc


@app.get("/api/nagarpranali/contract")
def get_nagarpranali_contract():
    """
    Returns the interface contract specification for Nagarpranali integration.
    """
    return nagarpranali_adapter.get_contract_specification()


class NagarpranaliLifecycleRequest(BaseModel):
    signal_type: Optional[str] = "Flood Alert"
    signalType: Optional[str] = None
    location: Optional[str] = "Thane Creek Zone A"
    location_name: Optional[str] = None
    incident_type: Optional[str] = "Mangrove Encroachment & Flood Threat"
    incidentType: Optional[str] = None
    severity: Optional[str] = "HIGH"
    lat: Optional[float] = None
    lon: Optional[float] = None


@app.post("/api/nagarpranali/lifecycle/run")
def run_nagarpranali_lifecycle(req: NagarpranaliLifecycleRequest):
    """
    Executes the 5-stage Nagarpranali + VANA operational lifecycle simulation.
    """
    return nagarpranali_adapter.simulate_nagarpranali_lifecycle(
        signal_type=req.signal_type or req.signalType or "Flood Alert",
        location=req.location or req.location_name or "Thane Creek Zone A",
        incident_type=req.incident_type or req.incidentType or "Mangrove Encroachment & Flood Threat",
        severity=req.severity or "HIGH",
        lat=req.lat,
        lon=req.lon,
    )


@app.get("/api/nagarpranali/components/status")
def get_nagarpranali_component_status():
    """
    Returns the mandatory sprint status matrix disclosing WORKING, PARTIAL,
    BLOCKED, DESIGN-ONLY, and NOT STARTED components across the ecosystem.
    """
    return nagarpranali_adapter.get_component_status()


def _resolve_request_lang(lang: Optional[str] = None, accept_language: Optional[str] = None) -> str:
    """Resolve UI/API language from explicit parameter or Accept-Language header, guarding FastAPI HeaderInfo objects."""
    if isinstance(lang, str) and lang.strip():
        return nagarpranali_adapter._normalize_lang(lang)
    if isinstance(accept_language, str) and accept_language.strip():
        return nagarpranali_adapter._normalize_lang(accept_language)
    return "en"


@app.get("/api/nagarpranali/citizen-view")
def get_nagarpranali_citizen_view(
    lat: Optional[float] = None,
    lon: Optional[float] = None,
    location: Optional[str] = None,
    signal_type: Optional[str] = "Civic / Environmental Report",
    lang: Optional[str] = None,
    accept_language: Optional[str] = Header(None),
):
    """
    Returns a plain-language, first-time-user UX view card formatted
    strictly per Section 5 UX requirements (one primary action, no dark patterns).
    """
    resolved_lang = _resolve_request_lang(lang, accept_language)
    return nagarpranali_adapter.format_citizen_ux_card(
        lat=lat,
        lon=lon,
        location_name=location,
        signal_type=signal_type,
        lang=resolved_lang,
    )






class CalibrationRegisterRequest(BaseModel):
    device_id: str
    sensor_type: str
    calibration_cert_sha256: str
    calibrated_at: str
    expires_at: str
    status: str = "VERIFIED"


@app.get("/api/sensors/calibration")
def list_sensor_calibrations(authorization: Optional[str] = Header(None)):
    """
    Lists all attested sensors and their calibration validity.
    Accessible to authenticated users.
    """
    get_authenticated_user(authorization)
    try:
        conn = auth_service._open_connection()
        cur = conn.cursor()
        cur.execute("SELECT device_id, sensor_type, calibration_cert_sha256, calibrated_at, expires_at, status, registered_at FROM sensor_calibration_registry")
        rows = cur.fetchall()
        conn.close()
        return {
            "count": len(rows),
            "sensors": [
                {
                    "device_id": r[0],
                    "sensor_type": r[1],
                    "cert_sha256": r[2],
                    "calibrated_at": r[3],
                    "expires_at": r[4],
                    "status": r[5],
                    "registered_at": r[6],
                }
                for r in rows
            ],
        }
    except Exception as exc:
        return {"count": 0, "sensors": [], "note": str(exc)}


def require_admin_user(authorization: Optional[str] = Header(None)) -> dict:
    user = get_authenticated_user(authorization)
    if user.get("role") != "ADMIN":
        raise HTTPException(
            status_code=403,
            detail=f"Only Platform Administrators can register sensor calibration certificates. Caller role: {user.get('role')}.",
        )
    return user


@app.post("/api/sensors/calibration", dependencies=[Depends(require_admin_user)])
def register_sensor_calibration(req: CalibrationRegisterRequest, authorization: Optional[str] = Header(None)):
    """
    Registers a signed sensor calibration certificate in the MasterDB registry.
    Strictly restricted to ADMIN users.
    """
    now_iso = datetime.now(timezone.utc).isoformat()
    try:
        conn = auth_service._open_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO sensor_calibration_registry (
                device_id, sensor_type, calibration_cert_sha256, calibrated_at, expires_at, status, registered_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(device_id) DO UPDATE SET
                sensor_type = excluded.sensor_type,
                calibration_cert_sha256 = excluded.calibration_cert_sha256,
                calibrated_at = excluded.calibrated_at,
                expires_at = excluded.expires_at,
                status = excluded.status,
                registered_at = excluded.registered_at
        """, (
            req.device_id, req.sensor_type, req.calibration_cert_sha256,
            req.calibrated_at, req.expires_at, req.status, now_iso
        ))
        conn.commit()
        conn.close()
        return {
            "status": "REGISTERED",
            "device_id": req.device_id,
            "sensor_type": req.sensor_type,
            "calibration_status": req.status,
            "registered_at": now_iso,
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to register calibration: {exc}")


# -----------------------------------------------------------------------------
# PHASE 2 GOVERNED AI AGENT ECOSYSTEM (30+ TARGET)
# -----------------------------------------------------------------------------

class AgentInteractRequest(BaseModel):
    agent_id: str
    user_prompt: str = ""
    context: Optional[Dict[str, Any]] = None
    session_id: Optional[str] = "default_session"
    lang: Optional[str] = None


class AgentToggleRequest(BaseModel):
    agent_id: str
    enabled: bool


@app.get("/api/agents/registry")
def get_agent_registry():
    """
    Returns the comprehensive 32-agent declarative registry with live supervisor telemetry.
    """
    return agent_orchestrator.get_registry()


@app.get("/api/agents/metrics")
def get_agent_metrics():
    """
    Returns live ecosystem operational metrics, breakdown counts, and supervisor telemetry.
    """
    return agent_orchestrator.get_metrics()


@app.post("/api/agents/interact")
def interact_with_agent(
    req: AgentInteractRequest,
    authorization: Optional[str] = Header(None),
    accept_language: Optional[str] = Header(None),
):
    """
    Controlled interaction with a registered agent.
    Applies user-pause checks, rate limiting, and fail-closed governance bounds.
    """
    user_role = "FIELD_AGENT"
    if isinstance(authorization, str) and authorization:
        try:
            user = get_authenticated_user(authorization)
            user_role = user.get("role", "FIELD_AGENT")
        except Exception:
            pass

    resolved_lang = _resolve_request_lang(req.lang, accept_language)
    return agent_orchestrator.interact(
        agent_id=req.agent_id,
        user_prompt=req.user_prompt,
        context=req.context,
        user_role=user_role,
        session_id=req.session_id or "default_session",
        lang=resolved_lang,
    )


@app.post("/api/agents/toggle")
def toggle_agent(
    req: AgentToggleRequest,
    authorization: Optional[str] = Header(None)
):
    """
    Allows user to pause or resume an agent (User Supervisory Control).
    Requires authenticated user session.
    """
    get_authenticated_user(authorization)
    return agent_orchestrator.toggle_agent(agent_id=req.agent_id, enabled=req.enabled)


# -----------------------------------------------------------------------------
# PHASE 3 HUMAN-IN-THE-LOOP (HITL) STATUTORY ACTUATION & DISPATCH FRAMEWORK
# -----------------------------------------------------------------------------

class DispatchProposalRequest(BaseModel):
    observation_id: str
    proposed_action: str = "DISPATCH_RANGER_SURVEILLANCE"
    dispatch_mode: str = "DRY_RUN"  # "DRY_RUN" or "PHYSICAL_GATED"
    target_zone: Optional[str] = "Z03"


class DispatchSignRequest(BaseModel):
    dispatch_id: str
    signature_note: Optional[str] = "Statutory verification signed."


@app.post("/api/dispatch/propose")
def propose_dispatch(
    req: DispatchProposalRequest,
    authorization: Optional[str] = Header(None)
):
    """
    Proposes a field dispatch. Accessible to Forest Officers and Admins.
    Field Agents are strictly rejected with HTTP 403.
    """
    user = get_authenticated_user(authorization)
    role = user.get("role", "").upper()
    if role not in ("ADMIN", "FOREST_OFFICER"):
        raise HTTPException(
            status_code=403,
            detail=f"Only Forest Officers and Admins can propose dispatches. Caller role: {role}."
        )

    ts_ms = int(time.time() * 1000)
    dispatch_id = f"disp_{ts_ms}_{uuid.uuid4().hex[:4]}"
    now_iso = datetime.now(timezone.utc).isoformat()
    officer_id = user.get("id") if role == "FOREST_OFFICER" else None
    admin_id = user.get("id") if role == "ADMIN" else None

    # Execute pending check
    res = dispatch_adapter.execute_statutory_dispatch(
        dispatch_id=dispatch_id,
        observation_id=req.observation_id,
        target_zone=req.target_zone or "Z03",
        latitude=19.1288,
        longitude=72.9421,
        proposed_action=req.proposed_action,
        officer_id=officer_id,
        admin_id=admin_id,
        dispatch_mode=req.dispatch_mode,
    )

    try:
        conn = auth_service._open_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO statutory_dispatch_ledger (
                dispatch_id, observation_id, mission_id, target_zone, proposed_action,
                officer_id, admin_id, quorum_met, dispatch_mode, status,
                flight_plan_json, receipt_sha256, dispatched_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            dispatch_id, req.observation_id, f"MISS-{dispatch_id}", req.target_zone,
            req.proposed_action, officer_id, admin_id, 0, req.dispatch_mode,
            res["status"], None, res["receipt_sha256"], now_iso
        ))
        conn.commit()
        conn.close()
    except Exception as exc:
        print(f"[Dispatch Ledger Note]: {exc}")

    return res


@app.post("/api/dispatch/sign")
def sign_dispatch(
    req: DispatchSignRequest,
    authorization: Optional[str] = Header(None)
):
    """
    Signs a pending dispatch proposal. Fulfills the Two-Man Rule.
    Requires the counterpart role (Forest Officer <-> Admin).
    """
    user = get_authenticated_user(authorization)
    role = user.get("role", "").upper()
    if role not in ("ADMIN", "FOREST_OFFICER"):
        raise HTTPException(
            status_code=403,
            detail=f"Only Forest Officers and Admins can sign statutory dispatches. Caller role: {role}."
        )

    now_iso = datetime.now(timezone.utc).isoformat()
    conn = auth_service._open_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT dispatch_id, observation_id, target_zone, proposed_action, officer_id, admin_id, dispatch_mode FROM statutory_dispatch_ledger WHERE dispatch_id = ?",
        (req.dispatch_id,)
    )
    row = cur.fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail=f"Dispatch '{req.dispatch_id}' not found.")

    disp_id, obs_id, zone, action, off_id, adm_id, mode = row[0], row[1], row[2], row[3], row[4], row[5], row[6]

    if role == "ADMIN":
        adm_id = user.get("id")
    elif role == "FOREST_OFFICER":
        off_id = user.get("id")

    # Evaluate quorum
    res = dispatch_adapter.execute_statutory_dispatch(
        dispatch_id=disp_id,
        observation_id=obs_id,
        target_zone=zone,
        latitude=19.1288,
        longitude=72.9421,
        proposed_action=action,
        officer_id=off_id,
        admin_id=adm_id,
        dispatch_mode=mode,
    )

    flight_json = json.dumps(res.get("flight_plan")) if res.get("flight_plan") else None
    cur.execute("""
        UPDATE statutory_dispatch_ledger SET
            officer_id = ?, admin_id = ?, quorum_met = ?, status = ?,
            flight_plan_json = ?, receipt_sha256 = ?, dispatched_at = ?
        WHERE dispatch_id = ?
    """, (
        off_id, adm_id, 1 if res["quorum_met"] else 0, res["status"],
        flight_json, res["receipt_sha256"], now_iso, disp_id
    ))
    conn.commit()
    conn.close()
    return res


@app.get("/api/dispatch/ledger")
def get_dispatch_ledger(authorization: Optional[str] = Header(None)):
    """
    Returns the complete statutory dispatch ledger.
    """
    get_authenticated_user(authorization)
    try:
        conn = auth_service._open_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT dispatch_id, observation_id, proposed_action, officer_id, admin_id,
                   quorum_met, dispatch_mode, status, receipt_sha256, dispatched_at
            FROM statutory_dispatch_ledger ORDER BY dispatched_at DESC
        """)
        rows = cur.fetchall()
        conn.close()
        return {
            "count": len(rows),
            "dispatches": [
                {
                    "dispatch_id": r[0],
                    "observation_id": r[1],
                    "proposed_action": r[2],
                    "officer_id": r[3],
                    "admin_id": r[4],
                    "quorum_met": bool(r[5]),
                    "dispatch_mode": r[6],
                    "status": r[7],
                    "receipt_sha256": r[8],
                    "dispatched_at": r[9],
                }
                for r in rows
            ],
        }
    except Exception as exc:
        return {"count": 0, "dispatches": [], "note": str(exc)}


# -----------------------------------------------------------------------------
# PHASE 4 CLOUD DATABASE MIGRATION & POSTGIS HARDENING
# -----------------------------------------------------------------------------

@app.get("/api/database/migration/plan")
def get_database_migration_plan(
    target_url: Optional[str] = "postgresql://vana:vana_sec@localhost:5432/vana_prod",
    authorization: Optional[str] = Header(None)
):
    """
    Returns the cloud database migration plan (SQLite -> PostgreSQL + PostGIS).
    Restricted to Platform Administrators.
    """
    user = get_authenticated_user(authorization)
    if user.get("role") != "ADMIN":
        raise HTTPException(
            status_code=403,
            detail=f"Only Platform Administrators can view database migration plans. Caller role: {user.get('role')}."
        )
    return migration_manager.generate_migration_plan(target_url=target_url)




@app.post("/vana/execute")
def vana_execute(payload: Dict[str, Any], authorization: Optional[str] = Header(None)):
    user = get_authenticated_user(authorization)

    # Strict RBAC enforcement
    role = user.get("role", "").upper()
    perms = user.get("permissions", [])
    if role != "ADMIN" and "EXECUTE_WORKFLOW" not in perms:
        raise HTTPException(
            status_code=403,
            detail=f"Execution dispatch requires ADMIN privileges. User role: {role}.",
        )

    ts_ms = int(time.time() * 1000)
    event_id = f"evt_{ts_ms}_{uuid.uuid4().hex[:3]}"
    execution_id = f"exec_{ts_ms}_{uuid.uuid4().hex[:3]}"
    abstention_record_id = f"ABS-{uuid.uuid4().hex[:12].upper()}"
    now_iso = datetime.now(timezone.utc).isoformat()

    caller_ruling = str(payload.get("ruling", "ABSTAIN")).strip().upper()
    context_id = payload.get("context_id")
    raw_obs_id = payload.get("observation_id")
    if not isinstance(raw_obs_id, str) or not raw_obs_id.strip():
        raise HTTPException(
            status_code=400,
            detail="Explicit 'observation_id' is required for /vana/execute (silent fallback is disabled).",
        )
    obs_id = raw_obs_id.strip()
    canonical_id = payload.get("canonical_record_id")

    # Optional automated context resolution via Pravah
    if context_id is None and payload.get("resolve_context"):
        ctx_res = pravah_service.resolve_pravah_context(
            observation_id=obs_id,
            allow_standin=payload.get("allow_standin", True)
        )
        if ctx_res.get("status") == "VERIFIED":
            context_id = ctx_res.get("context_id")

    # -------------------------------------------------------------------------
    # Server-side validation of observation & calibration against MasterDB
    # -------------------------------------------------------------------------
    obs_verified = False
    calibrated = False
    conn = None
    try:
        try:
            import api.db as master_db
            conn = master_db.get_connection()
        except Exception:
            conn = auth_service._open_connection()

        cur = conn.cursor()
        cur.execute(
            "SELECT observation_id, canonical_record_id, quality_status FROM observation WHERE observation_id = ? OR canonical_record_id = ?",
            (obs_id, canonical_id or obs_id),
        )
        obs_row = cur.fetchone_dict() if hasattr(cur, "fetchone_dict") else None
        if not obs_row:
            row_tuple = cur.fetchone()
            if row_tuple:
                obs_row = {"observation_id": row_tuple[0], "canonical_record_id": row_tuple[1], "quality_status": row_tuple[2]}
        
        if obs_row:
            if not canonical_id:
                canonical_id = obs_row.get("canonical_record_id")
            obs_verified = obs_row.get("quality_status") == "VALIDATED"
            
            try:
                cur.execute(
                    "SELECT device_id, calibration_status FROM field_observation_meta WHERE observation_id = ?",
                    (obs_row["observation_id"],),
                )
                meta_tuple = cur.fetchone()
                if meta_tuple:
                    device_id = meta_tuple[0]
                    cal_status = meta_tuple[1]
                    if cal_status == "CALIBRATED":
                        calibrated = True
                    elif device_id:
                        cur.execute(
                            "SELECT status, expires_at FROM sensor_calibration_registry WHERE device_id = ? OR device_id = ?",
                            (device_id, obs_row["observation_id"]),
                        )
                        reg_tuple = cur.fetchone()
                        if reg_tuple and reg_tuple[0] == "VERIFIED" and (not reg_tuple[1] or reg_tuple[1] > now_iso):
                            calibrated = True
                        else:
                            calibrated = False
                    else:
                        calibrated = False
                else:
                    parts = str(obs_row["observation_id"]).split("-")
                    sensor_key = parts[3] if len(parts) >= 4 else None
                    if sensor_key:
                        cur.execute(
                            "SELECT status, expires_at FROM sensor_calibration_registry WHERE device_id = ? OR sensor_type = ?",
                            (sensor_key, sensor_key),
                        )
                        reg_tuple = cur.fetchone()
                        if reg_tuple and reg_tuple[0] == "VERIFIED" and (not reg_tuple[1] or reg_tuple[1] > now_iso):
                            calibrated = True
                        else:
                            calibrated = False
                    else:
                        calibrated = False
            except Exception:
                calibrated = False
        else:
            obs_verified = False
            calibrated = False
    except Exception as err:
        obs_verified = False
        calibrated = False
    finally:
        if conn is not None:
            conn.close()

    # -------------------------------------------------------------------------
    # Fail-closed SANSKAR governance gate:
    # Overrides caller_ruling to ABSTAIN if context is missing or unverified
    # -------------------------------------------------------------------------
    if caller_ruling != "ABSTAIN" and (not context_id or not obs_verified or not calibrated):
        effective_ruling = "ABSTAIN"
        decision_reason = "Server-side governance gate: Sensor calibration or context unverified. Strict fail-closed override to ABSTAIN."
    elif caller_ruling == "ALLOW" and context_id and obs_verified and calibrated:
        effective_ruling = "ALLOW"
        decision_reason = "Authoritative context and calibration verified. Governed execution dispatch authorized."
    else:
        effective_ruling = "ABSTAIN"
        decision_reason = "Authoritative evidence threshold not met (Context not verified). Failing closed to ABSTAIN."

    statutory_flight_plan = None
    if effective_ruling == "ABSTAIN":
        status_val = "governed_abstention"
        action_val = "noop"
    else:
        status_val = "action_request_generated"
        action_val = "dispatch"
        two_man = payload.get("two_man_signatures") or {}
        officer_sig = two_man.get("officer_id")
        admin_sig = two_man.get("admin_id") or user.get("id")
        dispatch_mode = payload.get("dispatch_mode", "DRY_RUN")

        statutory_res = dispatch_adapter.execute_statutory_dispatch(
            dispatch_id=execution_id,
            observation_id=obs_id,
            target_zone=payload.get("target_zone", "Z03"),
            latitude=19.1288,
            longitude=72.9421,
            proposed_action=payload.get("proposed_action", "DISPATCH_RANGER_SURVEILLANCE"),
            officer_id=officer_sig,
            admin_id=admin_sig,
            dispatch_mode=dispatch_mode,
        )
        statutory_flight_plan = statutory_res.get("flight_plan")

    # -------------------------------------------------------------------------
    # Persist execution/abstention audit receipt into MasterDB
    # -------------------------------------------------------------------------
    try:
        conn = auth_service._open_connection()
        cur = conn.cursor()
        audit_id = f"aud_{ts_ms}_{uuid.uuid4().hex[:4]}"
        cur.execute("""
            INSERT INTO governance_execution_audit (
                audit_id, event_id, execution_id, abstention_record_id, observation_id,
                canonical_record_id, caller_ruling, effective_ruling, action_taken,
                operator_id, operator_role, decision_reason, payload_json, recorded_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            audit_id, event_id,
            execution_id if effective_ruling != "ABSTAIN" else None,
            abstention_record_id if effective_ruling == "ABSTAIN" else None,
            obs_id, canonical_id,
            caller_ruling, effective_ruling, action_val,
            user.get("id"), user.get("role"),
            decision_reason, json.dumps(payload), now_iso
        ))
        conn.commit()
    except Exception as e:
        print(f"[Governance Audit] Persistence note: {e}")
    finally:
        if conn is not None:
            conn.close()

    return {
        "status": status_val,
        "ruling": effective_ruling,
        "event_id": event_id,
        "execution_id": execution_id if effective_ruling != "ABSTAIN" else None,
        "abstention_record_id": abstention_record_id if effective_ruling == "ABSTAIN" else None,
        "recorded_at": now_iso,
        "decision_reason": decision_reason,
        "evidence": {
            "status": status_val,
            "ruling": effective_ruling,
            "decision_action": action_val,
            "abstention_record_id": abstention_record_id if effective_ruling == "ABSTAIN" else None,
            "event_id": event_id,
            "execution_id": execution_id if effective_ruling != "ABSTAIN" else None,
            "governance_allowed": effective_ruling != "ABSTAIN",
            "context_id": context_id,
            "observation_id": obs_id,
            "canonical_record_id": canonical_id,
            "recorded_at": now_iso,
        },
    }


# -----------------------------------------------------------------------------
# VAANI SOVEREIGN VOICE PLATFORM (VANNI-TTS) INTEGRATION (READ-ONLY)
# -----------------------------------------------------------------------------

class VoiceSynthesizeRequest(BaseModel):
    text: str
    language: Optional[str] = None
    voice_profile: Optional[str] = None


@app.get("/api/voice/health")
def get_voice_health():
    """
    Returns live reachability, engine readiness, and supported languages from Vanni-TTS.
    Read-only health probe; auto-recovers embedded Vanni-TTS during live server execution.
    """
    health = voice_adapter.check_voice_health()
    if not health.get("available") and getattr(app.state, "vaani_runtime_started", False):
        if _ensure_local_vaani_started(force_check=True):
            health = voice_adapter.check_voice_health()
    return health


@app.get("/api/voice/voices")
def get_voice_catalog(authorization: Optional[str] = Header(None)):
    """
    Lists available Vanni-TTS voice profiles for authenticated VANA users.
    """
    auth_arg = authorization if isinstance(authorization, str) else None
    get_authenticated_user(auth_arg)
    try:
        return voice_adapter.list_voices()
    except voice_adapter.VoiceSynthesisError as exc:
        if (
            exc.code == "VAANI_UNREACHABLE"
            and getattr(app.state, "vaani_runtime_started", False)
            and _ensure_local_vaani_started(force_check=True)
        ):
            try:
                return voice_adapter.list_voices()
            except voice_adapter.VoiceSynthesisError as retry_exc:
                exc = retry_exc
        raise HTTPException(
            status_code=exc.status_code,
            detail={
                "error": exc.code,
                "message": exc.detail,
                "fallback_recommended": exc.fallback_recommended,
            },
        )


@app.post("/api/voice/synthesize")
def synthesize_voice_audio(
    req: VoiceSynthesizeRequest,
    authorization: Optional[str] = Header(None),
    accept_language: Optional[str] = Header(None),
    traceparent: Optional[str] = Header(None),
):
    """
    Synthesizes speech audio (WAV) via Vanni-TTS for VANA UI guidance and alerts.
    Strictly read-only presentation helper; requires authenticated VANA session.
    """
    auth_arg = authorization if isinstance(authorization, str) else None
    get_authenticated_user(auth_arg)

    raw_lang = req.language if isinstance(req.language, str) and req.language.strip() else (
        accept_language if isinstance(accept_language, str) else "en"
    )
    resolved_lang = voice_adapter.normalize_voice_language(raw_lang)
    trace_hdr = traceparent if isinstance(traceparent, str) else None

    if resolved_lang == "gu":
        health = voice_adapter.get_voice_health()
        if not health.get("gujarati_tts_supported"):
            return JSONResponse(
                status_code=501,
                content={
                    "error": "GUJARATI_TTS_NOT_SUPPORTED",
                    "status": "NOT_IMPLEMENTED",
                    "language": "gu",
                    "detail": "Gujarati offline TTS voice weights are not installed on the active voice engine.",
                    "fallback_recommended": False,
                },
            )

    try:
        audio_bytes, meta_headers = voice_adapter.synthesize_speech(
            text=req.text,
            language=resolved_lang,
            voice_profile=req.voice_profile,
            traceparent=trace_hdr,
        )
        return Response(
            content=audio_bytes,
            media_type="audio/wav",
            headers=meta_headers,
        )
    except voice_adapter.VoiceSynthesisError as exc:
        if (
            exc.code == "VAANI_UNREACHABLE"
            and getattr(app.state, "vaani_runtime_started", False)
            and _ensure_local_vaani_started(force_check=True)
        ):
            try:
                audio_bytes, meta_headers = voice_adapter.synthesize_speech(
                    text=req.text,
                    language=resolved_lang,
                    voice_profile=req.voice_profile,
                    traceparent=trace_hdr,
                )
                return Response(
                    content=audio_bytes,
                    media_type="audio/wav",
                    headers=meta_headers,
                )
            except voice_adapter.VoiceSynthesisError as retry_exc:
                exc = retry_exc
        raise HTTPException(
            status_code=exc.status_code,
            detail={
                "error": exc.code,
                "message": exc.detail,
                "language": resolved_lang,
                "fallback_recommended": exc.fallback_recommended,
            },
        )


@app.get("/api/gujarat/manifest")
def get_gujarat_pilot_manifest():
    """Returns Gujarat Pilot Dataset & Study-Area Manifest enriched with live MasterDB counts."""
    conn = None
    try:
        conn = auth_service._open_connection()
    except Exception:
        conn = None
    try:
        return intelligence_contracts.load_live_gujarat_manifest(conn)
    finally:
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass


# =============================================================================
# VANA Gujarat Live Activation — Phase 3 (H2-H3 BUILD) Intelligence Endpoints
# =============================================================================
import base64
import intelligence_services
from voice_adapter import VoiceSynthesisError, sanitize_speech_text, synthesize_speech as _va_synthesize


def _phase3_trace_id(prefix: str) -> str:
    return f"{prefix}-{uuid.uuid4().hex[:12]}"


def _phase3_masterdb_conn():
    """Open the shared MasterDB connection used for official baseline queries."""
    try:
        return auth_service._open_connection()
    except Exception:
        return None


def _close_conn(conn) -> None:
    if conn is not None:
        try:
            conn.close()
        except Exception:
            pass


def _enforce_intelligence_roles(user: dict, allowed_roles) -> None:
    role = str(user.get("role") or "").strip().upper()
    if role not in allowed_roles:
        raise HTTPException(
            status_code=403,
            detail=(
                f"Forbidden: role '{role}' is not authorized for intelligence workflow execution. "
                f"Required roles: {list(allowed_roles)}."
            ),
        )


def _intelligence_error_response(status_code: int, trace_id: str, errors) -> JSONResponse:
    """Uniform intelligence error contract: trace_id + status + errors list."""
    if isinstance(errors, str):
        errors = [errors]
    return JSONResponse(
        status_code=status_code,
        content={
            "trace_id": trace_id,
            "status": "REJECTED" if status_code == 400 else "UNAVAILABLE",
            "errors": list(errors),
        },
    )


@app.get("/api/gujarat/gis/layers")
def get_gujarat_gis_layer_catalog():
    """Phase 3: per-study-area Gujarat GIS layer catalog with honest UNAVAILABLE layer statuses."""
    conn = _phase3_masterdb_conn()
    try:
        return intelligence_services.get_gujarat_gis_layer_catalog(conn)
    finally:
        _close_conn(conn)


@app.get("/api/intelligence/carbon-mangrove/readiness")
def get_carbon_mangrove_readiness(study_area_id: Optional[str] = None):
    """Phase 3 (T08): carbon/mangrove baseline readiness view separating STATE-LEVEL official
    benchmark values from STUDY-AREA-LEVEL measurement stages (which remain UNAVAILABLE)."""
    conn = _phase3_masterdb_conn()
    try:
        payload = intelligence_services.get_carbon_mangrove_readiness(conn, study_area_id)
    finally:
        _close_conn(conn)
    if "error" in payload:
        raise HTTPException(status_code=400, detail=payload["error"])
    return payload


@app.post("/api/intelligence/ttg/simulate")
def run_intelligence_ttg_simulation(payload: dict, authorization: Optional[str] = Header(None)):
    """Phase 3 (T06): parameterised TTG intervention simulation anchored to the official
    Gujarat STATE-LEVEL mangrove baseline. Output is always labelled SIMULATED and is
    never presented as an observed result."""
    trace_id = _phase3_trace_id("GJ-P3-TTG")
    user = get_authenticated_user(authorization)
    _enforce_intelligence_roles(user, intelligence_services.TTG_ALLOWED_ROLES)

    errors = intelligence_services.validate_ttg_simulation_request(payload if isinstance(payload, dict) else None)
    if errors:
        return _intelligence_error_response(400, trace_id, errors)

    conn = _phase3_masterdb_conn()
    try:
        result = intelligence_services.run_ttg_mangrove_restoration_simulation(conn, payload)
    finally:
        _close_conn(conn)

    result["trace_id"] = trace_id
    result["authorized_role"] = str(user.get("role") or "").upper()
    if result.get("evidence_class") == "UNAVAILABLE":
        result["status"] = "UNAVAILABLE"
        return JSONResponse(status_code=503, content=result)
    result["status"] = "COMPLETED"
    return result


# =============================================================================
# VANA Gujarat Phase 4 (H3-H4) — Ask VANA Conversational & Service Status
# =============================================================================
@app.get("/api/voice/language-status")
def get_voice_language_status_route(authorization: Optional[str] = Header(None)):
    """Phase 4 objective 2: honest STT/TTS language capability view (gu NOT IMPLEMENTED, STT 501)."""
    get_authenticated_user(authorization)
    return intelligence_services.get_voice_language_status(health_probe=voice_adapter.check_voice_health)


@app.get("/api/intelligence/ttv/status")
def get_ttv_status_route():
    """Phase 4 objective 5: TTV availability disclosure. BLOCKED — no genuine service exists."""
    return intelligence_services.get_ttv_status()


@app.post("/api/ask-vana")
def ask_vana(payload: dict, authorization: Optional[str] = Header(None), accept_language: Optional[str] = Header(None)):
    """Phase 4: Ask VANA conversational interface over authenticated, permitted MasterDB data."""
    trace_id = _phase3_trace_id("GJ-P4-ASK")
    user = get_authenticated_user(authorization)
    role = str(user.get("role") or "").strip().upper()
    if role not in intelligence_services.ASKVANA_ALLOWED_ROLES:
        return JSONResponse(
            status_code=403,
            content={"trace_id": trace_id, "status": "FORBIDDEN", "errors": [f"Role '{role}' is not permitted to use Ask VANA."]},
        )

    body = payload if isinstance(payload, dict) else {}
    question = str(body.get("question") or "").strip()
    if not question:
        return _intelligence_error_response(400, trace_id, "'question' must be a non-empty string.")

    lang_value = body.get("lang") or accept_language
    speak_requested = bool(body.get("speak", False))

    request_payload = {
        "question": question,
        "lang": lang_value,
        "speak": speak_requested,
        "ttg_parameters": body.get("ttg_parameters"),
        "_trace_id": trace_id,
    }

    conn = _phase3_masterdb_conn()
    try:
        result = intelligence_services.ask_vana(
            request_payload,
            user,
            conn=conn,
            orchestrator_interact=agent_orchestrator.interact,
            health_probe=voice_adapter.check_voice_health,
        )
    finally:
        _close_conn(conn)

    result["trace_id"] = trace_id

    primary_lang = (result.get("user_context") or {}).get("language_primary") or "en"
    speak_block = result.setdefault("speak", {"requested": speak_requested, "status": "NOT_REQUESTED", "language": primary_lang})
    if speak_requested:
        if primary_lang not in intelligence_services.TTS_VERIFIED_LANGUAGES:
            speak_block.update({
                "status": "NOT IMPLEMENTED",
                "blocker": intelligence_services.VOICE_GUJARATI_BLOCKER,
                "note": (
                    f"Speech synthesis for '{primary_lang}' is not implemented; no audio was generated and no English "
                    "fallback was silently substituted (see /api/voice/language-status)."
                ),
            })
        else:
            try:
                audio_bytes, _meta = _va_synthesize(
                    text=sanitize_speech_text((result.get("answer") or {}).get("text") or question),
                    language=primary_lang,
                )
                speak_block.update({
                    "status": "SYNTHESIZED",
                    "language": primary_lang,
                    "media_type": "audio/wav",
                    "audio_b64": base64.b64encode(audio_bytes).decode("ascii"),
                    "audio_bytes": len(audio_bytes),
                })
            except VoiceSynthesisError as exc:
                speak_block.update({
                    "status": "UNAVAILABLE",
                    "language": primary_lang,
                    "error_code": exc.code,
                    "error_detail": exc.detail,
                })
            except Exception as exc:
                speak_block.update({
                    "status": "UNAVAILABLE",
                    "language": primary_lang,
                    "error_code": "TTS_RUNTIME_ERROR",
                    "error_detail": str(exc),
                })

    http_status = int(result.pop("http_status", 200) or 200)
    if http_status != 200:
        return JSONResponse(status_code=http_status, content=result)
    return result


# -----------------------------------------------------------------------------
# AMAN PAL: INTELLIGENCE, PREDICTION, CONVERSATIONAL AI (en/hi/mr/gu),
# STT/TTS, TTG/TTV, SERVICE CONTRACTS, PROVENANCE & BIQOS CONTRACT ADAPTER
# -----------------------------------------------------------------------------

class IntelligencePredictRequest(BaseModel):
    prediction_type: str
    inputs: Dict[str, Any]
    study_area_id: Optional[str] = None
    horizon_days: Optional[int] = None
    data_window: Optional[str] = None


class IntelligenceSimulateRequest(BaseModel):
    scenario_type: str
    baseline: Dict[str, Any]
    intervention: Dict[str, Any]
    study_area_id: Optional[str] = None


class IntelligenceChatRequest(BaseModel):
    query: str
    language: Optional[str] = None
    study_area_id: Optional[str] = None


class IntelligenceVoiceQueryRequest(BaseModel):
    query: Optional[str] = None
    language: Optional[str] = None
    study_area_id: Optional[str] = None
    include_audio: bool = False


class IntelligenceTTVRequest(BaseModel):
    prompt: str
    study_area_id: Optional[str] = None
    scenario_run_id: Optional[str] = None
    duration_seconds: int = 10


class STTTranscribeRequest(BaseModel):
    audio_base64: Optional[str] = None
    language: Optional[str] = None
    content_type: str = "audio/wav"


class BiqosAlignmentRequest(BaseModel):
    provider_meta: Dict[str, Any]
    consumer_meta: Dict[str, Any]


@app.get("/api/intelligence/inventory")
def get_intelligence_inventory():
    """Honest capability & module status inventory across Task 2 & Gujarat sprint."""
    return intelligence_service.get_capability_inventory()


@app.get("/api/intelligence/contracts")
def get_intelligence_contracts():
    """Combined machine-readable API, event, routing, safety & provenance contracts."""
    service_contracts = dict(intelligence_service.get_service_contracts())
    gujarat_catalog = intelligence_contracts.get_intelligence_contracts_catalog()
    merged = dict(gujarat_catalog)
    merged.update(service_contracts)
    return merged


@app.get("/api/intelligence/models")
def get_intelligence_models():
    """Model manifest registry with assumptions, uncertainty & validation status."""
    return intelligence_service.get_model_manifest()


@app.get("/api/intelligence/study-areas")
def get_intelligence_study_areas(state: Optional[str] = None):
    """4 Gujarat pilot study areas + 3 Maharashtra reference zones."""
    return intelligence_service.get_study_areas(state=state)


@app.get("/api/intelligence/datasets")
def get_intelligence_datasets(data_class: Optional[str] = None):
    """Dataset manifest & source register recording publisher, licence, CRS & provenance."""
    return intelligence_service.get_dataset_manifest(data_class=data_class)


@app.get("/api/intelligence/carbon-mangrove")
def get_intelligence_carbon_mangrove(study_area_id: Optional[str] = None):
    """Carbon stock vs sequestration & mangrove workflow baseline readiness."""
    try:
        return intelligence_service.get_carbon_mangrove_readiness(study_area_id=study_area_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/intelligence/predict")
def run_intelligence_prediction(
    payload: Dict[str, Any] = Body(default={}),
    authorization: Optional[str] = Header(None),
):
    """Unified predictive endpoint supporting both Aman Pal's IntelligencePredictRequest
    and the Gujarat Phase 3 state-level mangrove trend contract."""
    auth_arg = authorization if isinstance(authorization, str) else None
    user = get_authenticated_user(auth_arg)

    if isinstance(payload, IntelligencePredictRequest) or (
        isinstance(payload, dict) and "prediction_type" in payload
    ):
        req = payload if isinstance(payload, IntelligencePredictRequest) else IntelligencePredictRequest(**payload)
        try:
            return intelligence_service.run_prediction(
                prediction_type=req.prediction_type,
                inputs=req.inputs,
                study_area_id=req.study_area_id,
                horizon_days=req.horizon_days,
                user_role=user.get("role", "FIELD_AGENT"),
                data_window=req.data_window,
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc))

    trace_id = _phase3_trace_id("GJ-P3-PRED")
    _enforce_intelligence_roles(user, intelligence_services.PREDICT_ALLOWED_ROLES)

    errors = intelligence_services.validate_prediction_request(payload if isinstance(payload, dict) else None)
    if errors:
        return _intelligence_error_response(400, trace_id, errors)

    conn = _phase3_masterdb_conn()
    try:
        result = intelligence_services.run_gujarat_mangrove_trend_prediction(
            conn, target_year=int(payload.get("target_year") or 2025)
        )
    finally:
        _close_conn(conn)

    result["trace_id"] = trace_id
    result["authorized_role"] = str(user.get("role") or "").upper()
    if result.get("error_code") == "INVALID_TARGET_YEAR":
        return _intelligence_error_response(400, trace_id, result.get("reason"))
    if result.get("evidence_class") == "UNAVAILABLE":
        result["status"] = "UNAVAILABLE"
        return JSONResponse(status_code=503, content=result)
    result["status"] = "COMPLETED"
    return result


@app.post("/api/intelligence/simulate")
def run_intelligence_simulation(
    req: IntelligenceSimulateRequest,
    authorization: Optional[str] = Header(None),
):
    """Authenticated TTG baseline-vs-scenario simulation."""
    auth_arg = authorization if isinstance(authorization, str) else None
    user = get_authenticated_user(auth_arg)
    try:
        return intelligence_service.run_ttg_simulation(
            scenario_type=req.scenario_type,
            baseline=req.baseline,
            intervention=req.intervention,
            study_area_id=req.study_area_id,
            user_role=user.get("role", "FOREST_OFFICER"),
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/intelligence/chat")
def run_intelligence_chat(
    req: IntelligenceChatRequest,
    authorization: Optional[str] = Header(None),
    accept_language: Optional[str] = Header(None),
):
    """Authenticated grounded Ask VANA conversational AI (en / hi / mr / gu)."""
    auth_arg = authorization if isinstance(authorization, str) else None
    user = get_authenticated_user(auth_arg)
    raw_lang = req.language if isinstance(req.language, str) and req.language.strip() else (
        accept_language if isinstance(accept_language, str) else "en"
    )
    try:
        return intelligence_service.handle_conversation(
            query=req.query,
            user=user,
            language=raw_lang,
            study_area_id=req.study_area_id,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/intelligence/voice-query")
def run_intelligence_voice_query(
    req: IntelligenceVoiceQueryRequest,
    authorization: Optional[str] = Header(None),
    accept_language: Optional[str] = Header(None),
    traceparent: Optional[str] = Header(None),
):
    """
    Conversational voice query trace (STT status -> Grounded Query -> Optional TTS).
    Never fabricates audio transcription or Gujarati audio when engines are absent.
    """
    auth_arg = authorization if isinstance(authorization, str) else None
    user = get_authenticated_user(auth_arg)
    raw_lang = req.language if isinstance(req.language, str) and req.language.strip() else (
        accept_language if isinstance(accept_language, str) else "en"
    )
    resolved_lang = intelligence_service.normalize_intelligence_language(raw_lang)
    stt_status = voice_adapter.check_stt_health()

    if not req.query or not req.query.strip():
        raise HTTPException(
            status_code=501,
            detail={
                "error": "STT_NOT_IMPLEMENTED",
                "message": "Provide text 'query' until an ASR/STT engine is deployed.",
                "stt": stt_status,
            },
        )

    chat_res = intelligence_service.handle_conversation(
        query=req.query,
        user=user,
        language=resolved_lang,
        study_area_id=req.study_area_id,
    )

    tts_trace: Dict[str, Any] = {"requested": bool(req.include_audio), "status": "SKIPPED"}
    if req.include_audio:
        try:
            audio_bytes, meta = voice_adapter.synthesize_speech(
                text=chat_res["answer"],
                language=resolved_lang,
                traceparent=traceparent if isinstance(traceparent, str) else None,
            )
            tts_trace = {
                "requested": True,
                "status": "SYNTHESIZED",
                "byte_length": len(audio_bytes),
                "meta": meta,
            }
        except voice_adapter.VoiceSynthesisError as exc:
            tts_trace = {
                "requested": True,
                "status": "UNAVAILABLE",
                "error_code": exc.code,
                "http_status": exc.status_code,
                "detail": exc.detail,
            }

    return {
        "trace_id": chat_res["trace_id"],
        "language": resolved_lang,
        "stt_trace": stt_status,
        "conversation": chat_res,
        "tts_trace": tts_trace,
    }


@app.post("/api/intelligence/ttv/generate")
def generate_intelligence_ttv(
    req: IntelligenceTTVRequest,
    authorization: Optional[str] = Header(None),
):
    """TTV visual/video generation contract (returns honest 503 BLOCKED when unconfigured)."""
    auth_arg = authorization if isinstance(authorization, str) else None
    get_authenticated_user(auth_arg)
    res = intelligence_service.request_ttv_generation(
        prompt=req.prompt,
        study_area_id=req.study_area_id,
        scenario_run_id=req.scenario_run_id,
        duration_seconds=req.duration_seconds,
    )
    if not res.get("available"):
        raise HTTPException(status_code=res.get("http_status", 503), detail=res)
    return res


@app.get("/api/voice/stt/health")
def get_voice_stt_health():
    """Honest Speech-to-Text (STT) readiness probe."""
    return voice_adapter.check_stt_health()


@app.post("/api/voice/stt/transcribe")
def transcribe_voice_audio(
    req: STTTranscribeRequest,
    authorization: Optional[str] = Header(None),
    accept_language: Optional[str] = Header(None),
    traceparent: Optional[str] = Header(None),
):
    """Authenticated STT transcription endpoint (honest 501 until ASR engine deployed)."""
    auth_arg = authorization if isinstance(authorization, str) else None
    get_authenticated_user(auth_arg)
    raw_lang = req.language if isinstance(req.language, str) and req.language.strip() else (
        accept_language if isinstance(accept_language, str) else "en"
    )
    try:
        audio_bytes = base64.b64decode(req.audio_base64) if req.audio_base64 else b""
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Invalid base64 audio payload: {exc}")

    try:
        return voice_adapter.transcribe_speech(
            audio_bytes=audio_bytes,
            language=raw_lang,
            content_type=req.content_type,
            traceparent=traceparent if isinstance(traceparent, str) else None,
        )
    except voice_adapter.VoiceSynthesisError as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail={
                "error": exc.code,
                "message": exc.detail,
                "language": voice_adapter.normalize_voice_language(raw_lang),
                "fallback_recommended": exc.fallback_recommended,
            },
        )


@app.get("/api/biqos/manifest")
def get_biqos_manifest():
    """BIQOS capability discovery manifest for VANA."""
    return biqos_adapter.get_biqos_capability_manifest()


@app.post("/api/biqos/validate")
def validate_biqos_mdu_envelope(payload: Dict[str, Any]):
    """Validates MDU schema, semantics, data-class honesty and safety invariants."""
    return biqos_adapter.validate_mdu_envelope(payload)


@app.post("/api/biqos/alignment/check")
def check_biqos_alignment(req: BiqosAlignmentRequest):
    """Checks CRS, temporal overlap, licence & provenance for cross-product exchange."""
    return biqos_adapter.validate_cross_product_alignment(
        provider_meta=req.provider_meta,
        consumer_meta=req.consumer_meta,
    )


@app.get("/api/biqos/consumer-output/{area_id}")
def get_biqos_consumer_output(
    area_id: str,
    consumer_id: str = "bharatmala-nicai",
    authorization: Optional[str] = Header(None),
):
    """Versioned ecological output export for BharatMala / NICAI consumers."""
    auth_arg = authorization if isinstance(authorization, str) else None
    user = get_authenticated_user(auth_arg)
    try:
        return biqos_adapter.export_consumer_environmental_output(
            area_id=area_id,
            consumer_id=consumer_id,
            user_role=user.get("role", "APPROVED_CONSUMER"),
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@app.get("/api/biqos/hydrology-context-contract")
def get_biqos_hydrology_context_contract():
    """Versioned inbound contract for river/waterway/coastal/infra context."""
    return biqos_adapter.get_hydrology_context_contract()
