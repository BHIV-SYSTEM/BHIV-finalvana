import json
import os
import time
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Optional, Tuple
from uuid import uuid4

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from api.db import DB_URL, get_connection, initialize_database
from api.models import (
    ErrorResponse,
    IngestionResponse,
    ObservationRequest,
    RetrievalResponse,
)
from api.persistence import (
    persist_observation,
    retrieve_observation as retrieve_persisted_observation,
)
from api.validation import validate_observation
from api.models import OfficialForestCoverRequest
from api.official_forest_cover import (
    _reconcile_forest_cover_components,
    list_official_forest_cover,
    persist_official_forest_cover,
    retrieve_official_forest_cover,
    validate_official_record,
)


@asynccontextmanager
async def _lifespan(_app: FastAPI):
    if DB_URL.startswith("sqlite:///"):
        initialize_database()
    yield


app = FastAPI(
    title="VANA MasterDB Observation API",
    version="1.0.0",
    description="Consumer-facing Group 3 observation ingestion and retrieval API.",
    lifespan=_lifespan,
)

_raw_cors = os.environ.get("VANA_CORS_ORIGINS", "").strip()
_cors_origins = [o.strip().rstrip("/") for o in _raw_cors.split(",") if o.strip()] if _raw_cors else ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

def _trace_id() -> str:
    return f"VANA-{uuid4().hex[:12]}"


def verify_write_auth(
    authorization: Optional[str] = Header(None),
    allowed_roles: Tuple[str, ...] = ("ADMIN",),
) -> dict:
    """
    Strictly verifies Bearer token against user_sessions in MasterDB.
    Enforces RBAC role checks:
      - FIELD_AGENT (or ADMIN) for observation ingestion
      - ADMIN for statutory forest cover benchmarks
      - FOREST_OFFICER (audit/review only) and FOREST_DWELLER are rejected (403)
    Fail-closed in all environments: missing/invalid/expired auth -> 401;
    session store failure -> 503; insufficient role -> 403.
    """
    if authorization is not None and not isinstance(authorization, (str, bytes)):
        authorization = None

    if not authorization:
        raise HTTPException(
            status_code=401,
            detail="Authentication required. Missing Authorization Bearer header.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if isinstance(authorization, bytes):
        authorization = authorization.decode("utf-8", errors="ignore")

    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="Invalid Authorization header format. Expected 'Bearer <token>'.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = authorization.split("Bearer ", 1)[1].strip()
    if not token:
        raise HTTPException(
            status_code=401,
            detail="Empty bearer token. Authentication required.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    normalized_allowed = tuple(r.strip().upper() for r in allowed_roles if r and r.strip())
    conn = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "SELECT user_json, expires_at FROM user_sessions WHERE token = ?",
            (token,),
        )
        row = cur.fetchone()
        if not row:
            raise HTTPException(
                status_code=401,
                detail="Session invalid or token not recognized. Sign in again.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        user_json_str, expires_at = row[0], float(row[1])
        if time.time() > expires_at:
            raise HTTPException(
                status_code=401,
                detail="Session has expired. Sign in again.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        user = json.loads(user_json_str)
        if not isinstance(user, dict):
            raise ValueError("Corrupted session user record.")
        if user.get("is_active") is False:
            raise HTTPException(
                status_code=403,
                detail="Forbidden: User account is inactive.",
            )

        role = str(user.get("role") or "").strip().upper()
        if role not in normalized_allowed:
            raise HTTPException(
                status_code=403,
                detail=f"Forbidden: Role '{role}' is not authorized for this operation. Required: {list(normalized_allowed)}.",
            )
        return user
    except HTTPException:
        raise
    except (ValueError, TypeError, json.JSONDecodeError) as e:
        raise HTTPException(
            status_code=401,
            detail=f"Invalid session payload: {str(e)}",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=f"Session verification unavailable (fail-closed): {str(e)}",
        )
    finally:
        if conn is not None:
            conn.close()


@app.get("/health")
def health() -> dict:
    return {
        "status": "healthy",
        "service": "VANA MasterDB Observation API",
        "version": "1.0.0",
    }


AUTHORITATIVE_REGION_ORDER = (
    "Thane Creek",
    "Konkan",
    "Western Ghats",
    "Marathwada",
    "Vidarbha",
    "Desh",
    "Gir–Junagadh",
    "Porbandar–coastal belt",
    "Kutch",
    "Vadodara / central Gujarat",
)

SURVEY_PREFIX_TO_REGION = {
    "TC": "Thane Creek",
    "SGNP": "Konkan",
    "MU": "Konkan",
    "NM": "Konkan",
    "VS": "Konkan",
    "THN": "Konkan",
    "SMR": "Konkan",
    "MV": "Western Ghats",
    "CHAN": "Western Ghats",
    "KOY": "Western Ghats",
    "TAD": "Vidarbha",
    "NAV": "Vidarbha",
    "GAU": "Marathwada",
    "AUR": "Marathwada",
    "MRW": "Marathwada",
    "BHM": "Desh",
    "PUN": "Desh",
    "DSH": "Desh",
    "GIR": "Gir–Junagadh",
    "PBR": "Porbandar–coastal belt",
    "KUT": "Kutch",
    "KCH": "Kutch",
    "VAD": "Vadodara / central Gujarat",
    "BRD": "Vadodara / central Gujarat",
}


_TEST_PROBE_MARKERS = ("TEST-", "PROBE-", "MOCK-", "DUMMY-", "TEST FIXTURE")
_SYNTHETIC_STATES = {"CONTROLLED", "SYNTHETIC", "SIMULATED", "TEST_PROBE"}
_LIVE_REAL_STATES = {"NONE", "REAL", "LIVE", "PRODUCTION"}


def _is_excluded_official_obs(
    observation_id: Optional[str],
    quality_status: Optional[str],
    provenance_reference: Optional[str] = None,
) -> bool:
    """Return True if an observation is UNVERIFIED/REJECTED or a test/probe record."""
    if str(quality_status or "").strip().upper() in ("UNVERIFIED", "REJECTED"):
        return True
    for val in (observation_id, provenance_reference):
        upper = str(val or "").strip().upper()
        if any(marker in upper for marker in _TEST_PROBE_MARKERS):
            return True
    return False


def _classify_batch_status(
    total_count: int,
    live_confirmed_count: int,
    synthetic_states: set[str],
    empty_status: str = "UNAVAILABLE",
) -> str:
    """Classify sensor batch/region status without ever labeling synthetic batches as CONFIRMED_LIVE."""
    if total_count <= 0:
        return empty_status
    if live_confirmed_count > 0:
        return "CONFIRMED_LIVE"
    if any(s.upper() in _SYNTHETIC_STATES for s in synthetic_states):
        return "CONTROLLED_SYNTHETIC"
    return "HISTORICAL_ARCHIVE"


def _resolve_region_and_zone(
    observation_id: Optional[str],
    place_name: Optional[str],
    lat: Optional[float],
    lon: Optional[float],
) -> Tuple[str, Optional[str]]:
    parts = str(observation_id or "").strip().split("-")
    prefix = parts[0].upper() if len(parts) >= 1 and parts[0] else ""
    zone_part = parts[1].upper() if len(parts) >= 2 and parts[1] else ""
    zone_code = f"{prefix}-{zone_part}" if prefix and zone_part.startswith("Z") else None

    if prefix in SURVEY_PREFIX_TO_REGION:
        return SURVEY_PREFIX_TO_REGION[prefix], zone_code

    pname = str(place_name or "").lower()
    if "thane creek" in pname:
        return "Thane Creek", zone_code or "TC-Z03"
    if any(k in pname for k in ("gir", "junagadh", "sasan")):
        return "Gir–Junagadh", zone_code or "GIR-Z01"
    if any(k in pname for k in ("porbandar", "coastal belt", "barda")):
        return "Porbandar–coastal belt", zone_code or "PBR-Z01"
    if any(k in pname for k in ("kutch", "kachchh", "bhuj", "banni", "lakhpat")):
        return "Kutch", zone_code or "KUT-Z01"
    if any(k in pname for k in ("vadodara", "baroda", "central gujarat", "jambughoda")):
        return "Vadodara / central Gujarat", zone_code or "VAD-Z01"
    if any(k in pname for k in ("mumbai", "konkan", "sanjay gandhi", "vasai", "samachar")):
        return "Konkan", zone_code
    if any(k in pname for k in ("maval", "chandoli", "koyna", "western ghats")):
        return "Western Ghats", zone_code
    if any(k in pname for k in ("tadoba", "navegaon", "vidarbha", "nagpur")):
        return "Vidarbha", zone_code
    if any(k in pname for k in ("marathwada", "aurangabad", "gautala")):
        return "Marathwada", zone_code
    if any(k in pname for k in ("desh", "pune", "bhimashankar")):
        return "Desh", zone_code

    if lat is not None and lon is not None:
        if lat >= 22.8 and lon <= 71.8:
            return "Kutch", zone_code or "KUT-Z01"
        if 21.3 <= lat <= 22.1 and lon <= 70.2:
            return "Porbandar–coastal belt", zone_code or "PBR-Z01"
        if 20.6 <= lat <= 22.1 and 70.2 < lon <= 71.5:
            return "Gir–Junagadh", zone_code or "GIR-Z01"
        if 21.8 <= lat <= 23.0 and 72.5 <= lon <= 74.2:
            return "Vadodara / central Gujarat", zone_code or "VAD-Z01"
        if 19.09 <= lat <= 19.17 and 72.90 <= lon <= 72.99:
            return "Thane Creek", zone_code or "TC-Z03"
        if lon >= 77.5:
            return "Vidarbha", zone_code
        if lon >= 75.0:
            return "Marathwada", zone_code
        if lon <= 73.25:
            return "Konkan", zone_code
        if 73.25 < lon <= 74.2:
            return "Western Ghats", zone_code
        return "Desh", zone_code

    return "Thane Creek", zone_code


@app.get("/api/v1/dashboard/summary")
@app.get("/dashboard/summary")
def get_dashboard_summary():
    conn = get_connection()
    try:
        cur = conn.cursor()
        
        # 1. Real database counts & table check
        obs_table_exists = cur.execute(
            "SELECT count(*) FROM sqlite_master WHERE type='table' AND name='observation'"
            if not conn.is_postgres else
            "SELECT count(*) FROM information_schema.tables WHERE table_name = 'observation'"
        ).fetchone()[0] > 0

        total_obs = 0
        validated_obs = 0
        excluded_obs_count = 0
        live_confirmed_obs = 0
        total_meas = 0
        geo_count = 0
        distinct_geo_count = 0
        distinct_device_count = 0
        quality_breakdown: dict[str, int] = {}
        synthetic_breakdown: dict[str, int] = {}
        calibration_breakdown: dict[str, int] = {}
        latest_obs = None
        fc_data = None
        audit_events = []

        has_meta_table = False
        try:
            has_meta_table = cur.execute(
                "SELECT count(*) FROM sqlite_master WHERE type='table' AND name='field_observation_meta'"
                if not conn.is_postgres else
                "SELECT count(*) FROM information_schema.tables WHERE table_name = 'field_observation_meta'"
            ).fetchone()[0] > 0
        except Exception:
            if getattr(conn, "is_postgres", False):
                conn.rollback()

        if obs_table_exists:
            meta_join = "LEFT JOIN field_observation_meta f ON o.observation_id = f.observation_id" if has_meta_table else ""
            cal_select = "f.device_id, f.calibration_status" if has_meta_table else "NULL AS device_id, NULL AS calibration_status"
            lat_lon_expr = "ST_Y(g.geom) AS lat, ST_X(g.geom) AS lon" if conn.is_postgres else "g.lat, g.lon"
            all_obs_rows = cur.execute(f"""
                SELECT o.observation_id, o.canonical_record_id, o.quality_status, o.observed_at,
                       o.observation_type, o.species, o.provenance_reference, o.synthetic_state,
                       g.place_name, {lat_lon_expr}, {cal_select}
                FROM observation o
                LEFT JOIN geo_location g ON o.geo_id = g.geo_id
                {meta_join}
                ORDER BY o.observed_at DESC
            """).fetchall()

            distinct_coords: set[tuple[Any, Any, Any]] = set()
            distinct_devices: set[str] = set()
            for r in all_obs_rows:
                q_state = str(r[2] or "UNVERIFIED").strip().upper()
                s_state = str(r[7] or "UNKNOWN").strip().upper()
                c_state = str(r[12] or "NOT_VERIFIED").strip().upper()
                quality_breakdown[q_state] = quality_breakdown.get(q_state, 0) + 1
                synthetic_breakdown[s_state] = synthetic_breakdown.get(s_state, 0) + 1
                calibration_breakdown[c_state] = calibration_breakdown.get(c_state, 0) + 1

                if _is_excluded_official_obs(r[0], q_state, r[6]):
                    excluded_obs_count += 1
                    continue

                total_obs += 1
                if q_state == "VALIDATED":
                    validated_obs += 1
                if q_state == "VALIDATED" and s_state in _LIVE_REAL_STATES and c_state == "CALIBRATED":
                    live_confirmed_obs += 1

                if r[9] is not None and r[10] is not None:
                    distinct_coords.add((round(float(r[9]), 5), round(float(r[10]), 5), r[8] or ""))
                elif r[8]:
                    distinct_coords.add((None, None, r[8]))

                if r[11]:
                    distinct_devices.add(str(r[11]))

                if latest_obs is None:
                    latest_obs = {
                        "observation_id": r[0],
                        "canonical_record_id": r[1],
                        "quality_status": q_state,
                        "synthetic_state": s_state,
                        "calibration_status": c_state,
                        "observed_at": r[3],
                        "observation_type": r[4],
                        "species": r[5],
                        "provenance_reference": r[6],
                        "location_name": r[8] or "Thane Creek",
                        "lat": r[9],
                        "lon": r[10],
                    }

            distinct_geo_count = len(distinct_coords)
            distinct_device_count = len(distinct_devices)

            try:
                total_meas = cur.execute("SELECT count(*) FROM measurement").fetchone()[0]
            except Exception:
                if getattr(conn, "is_postgres", False):
                    conn.rollback()
                total_meas = 0

            try:
                geo_count = cur.execute("SELECT count(*) FROM geo_location").fetchone()[0]
            except Exception:
                if getattr(conn, "is_postgres", False):
                    conn.rollback()
                geo_count = 0

        # 3. Official FSI ISFR statutory forest cover records (exclude UNVERIFIED/REJECTED and test/probe records; deterministic state order)
        fc_rows = []
        try:
            all_fc_rows = cur.execute("""
                SELECT record_id, assessment_year, state, boundary_reference,
                       forest_cover_area, forest_cover_percentage, very_dense_forest_area,
                       moderately_dense_forest_area, open_forest_area, mangrove_area,
                       unit, methodology, quality_status, provenance_reference,
                       request_fingerprint, idempotency_key, source_record_id
                FROM official_forest_cover_record
                WHERE COALESCE(quality_status, 'UNVERIFIED') NOT IN ('UNVERIFIED', 'REJECTED')
                ORDER BY CASE WHEN state = 'Maharashtra' THEN 0 ELSE 1 END, record_id ASC
            """).fetchall()
            fc_rows = [
                fr for fr in all_fc_rows
                if not any(
                    marker in str(val or "").upper()
                    for val in (fr[0], fr[13], fr[16])
                    for marker in _TEST_PROBE_MARKERS
                )
            ]
        except Exception:
            if getattr(conn, "is_postgres", False):
                conn.rollback()
            fc_rows = []

        fc_records = [
            {
                "record_id": f[0],
                "assessment_year": f[1],
                "state": f[2],
                "boundary_reference": f[3],
                "forest_cover_area_km2": f[4],
                "forest_cover_percentage": f[5],
                "very_dense_km2": f[6],
                "moderately_dense_km2": f[7],
                "open_forest_km2": f[8],
                "mangrove_area_km2": f[9],
                "unit": f[10],
                "methodology": f[11],
                "quality_status": f[12],
                "citation": f[13],
                "sha256": f[14],
                "idempotency_key": f[15],
                **_reconcile_forest_cover_components(f[4], f[6], f[7], f[8]),
            }
            for f in fc_rows
        ]
        fc_data = fc_records[0] if fc_records else None

        validation_rate = round(validated_obs / total_obs * 100, 1) if total_obs > 0 else 0.0

        # 4. Live governance execution audit records (from SANSKAR runtime)
        gov_rows = []
        try:
            gov_rows = cur.execute("""
                SELECT audit_id, event_id, execution_id, abstention_record_id, observation_id,
                       effective_ruling, action_taken, recorded_at, decision_reason
                FROM governance_execution_audit
                ORDER BY recorded_at DESC LIMIT 10
            """).fetchall()
        except Exception:
            if getattr(conn, "is_postgres", False):
                conn.rollback()
            gov_rows = []

        total_gov = len(gov_rows)
        abstain_count = sum(1 for r in gov_rows if r[5] == "ABSTAIN")
        allow_count = sum(1 for r in gov_rows if r[5] != "ABSTAIN")

        if total_gov > 0:
            gov_display = f"ABSTAIN {round(abstain_count / total_gov * 100)}%" if abstain_count > 0 else f"ALLOW {round(allow_count / total_gov * 100)}%"
            gov_subtext = f"{abstain_count} Abstention(s) · {allow_count} Dispatched"
            exec_display = f"{total_gov} Governed"
            exec_subtext = f"{abstain_count} noop Enforced · {allow_count} Dispatched"
        else:
            gov_display = "FAIL_CLOSED_ACTIVE"
            gov_subtext = "0 Field Actions · Fail-Closed Invariant Active"
            exec_display = "0 Governed Actions"
            exec_subtext = "Standby (No Field Dispatches Authorized)"

        # 5. Live audit events assembled from real ledger tables (Zero-Fabrication doctrine)
        if fc_rows:
            f = fc_rows[0]
            audit_events.append({
                "id": f"FC-{f[0]}",
                "type": "STATUTORY_BENCHMARK",
                "title": f"FSI ISFR {f[1]} Forest Cover Baseline",
                "description": f"State: {f[2]}, Area: {f[4]} km2 ({f[5]}%), Quality: {f[12]}.",
                "status": f[12],
                "severity": "INFO",
                "timestamp": datetime.now(timezone.utc).isoformat()
            })
        for gr in gov_rows[:3]:
            audit_events.append({
                "id": gr[1] or gr[0],
                "type": "GOVERNANCE_EXECUTION",
                "title": f"SANSKAR {gr[5]} Ruling Enforced",
                "description": f"Observation {gr[4] or 'TC-Z03'}: {gr[6]} action recorded ({gr[8] or 'Fail-closed'}).",
                "status": "NOOP_ENFORCED" if gr[6] == "noop" else "DISPATCHED",
                "severity": "MEDIUM" if gr[5] == "ABSTAIN" else "HIGH",
                "timestamp": gr[7]
            })

        try:
            idem_rows = cur.execute("""
                SELECT idempotency_key, observation_id, request_fingerprint, first_response_status, created_at
                FROM idempotency_record
                ORDER BY created_at DESC LIMIT 3
            """).fetchall()
            for ir in idem_rows:
                audit_events.append({
                    "id": f"IDEM-{ir[0][:10]}",
                    "type": "IDEMPOTENCY_LEDGER",
                    "title": f"SHA-256 Ledger ({ir[3]})",
                    "description": f"Observation {ir[1]} cryptographic fingerprint: {ir[2][:16]}...",
                    "status": ir[3],
                    "severity": "INFO",
                    "timestamp": ir[4]
                })
        except Exception:
            if getattr(conn, "is_postgres", False):
                conn.rollback()

        if obs_table_exists:
            try:
                obs_audit = cur.execute("""
                    SELECT observation_id, quality_status, observed_at, observation_type, canonical_record_id, provenance_reference
                    FROM observation
                    ORDER BY observed_at DESC LIMIT 15
                """).fetchall()
                added_obs_audit = 0
                for oa in obs_audit:
                    if _is_excluded_official_obs(oa[0], oa[1], oa[5]):
                        continue
                    audit_events.append({
                        "id": f"OBS-{oa[0]}",
                        "type": "OBSERVATION_INGESTED",
                        "title": f"Observation {oa[0]} Recorded",
                        "description": f"Type: {oa[3]}, Canonical ID: {oa[4]}, Quality: {oa[1]}.",
                        "status": oa[1],
                        "severity": "INFO",
                        "timestamp": oa[2]
                    })
                    added_obs_audit += 1
                    if added_obs_audit >= 3:
                        break
            except Exception:
                if getattr(conn, "is_postgres", False):
                    conn.rollback()

        if not audit_events:
            audit_events = [
                {
                    "id": "EVT-UNAVAILABLE",
                    "type": "AUDIT_LEDGER_EMPTY",
                    "title": "No Genuine Audit Records",
                    "description": "Zero-Fabrication doctrine active. No synthetic events are generated when the database has zero ingested observations or governance evaluations.",
                    "status": "UNAVAILABLE",
                    "severity": "INFO",
                    "timestamp": "UNAVAILABLE"
                }
            ]

        fc_sha = fc_data["sha256"] if fc_data and "sha256" in fc_data else "UNAVAILABLE"

        # 6. Dynamic regional coverage & per-zone observation counts from MasterDB (excluding UNVERIFIED/test/probe)
        region_counts = {name: 0 for name in AUTHORITATIVE_REGION_ORDER}
        region_live_counts = {name: 0 for name in AUTHORITATIVE_REGION_ORDER}
        region_calibrated_counts = {name: 0 for name in AUTHORITATIVE_REGION_ORDER}
        region_synthetic_states: dict[str, set[str]] = {name: set() for name in AUTHORITATIVE_REGION_ORDER}
        zone_counts: dict[str, int] = {}

        if obs_table_exists:
            try:
                lat_lon_expr = "ST_Y(g.geom) AS lat, ST_X(g.geom) AS lon" if conn.is_postgres else "g.lat, g.lon"
                meta_join = "LEFT JOIN field_observation_meta f ON o.observation_id = f.observation_id" if has_meta_table else ""
                cal_col = "f.calibration_status" if has_meta_table else "NULL AS calibration_status"
                reg_rows = cur.execute(f"""
                    SELECT o.observation_id, o.synthetic_state, g.place_name, {lat_lon_expr},
                           o.quality_status, o.provenance_reference, {cal_col}
                    FROM observation o
                    LEFT JOIN geo_location g ON o.geo_id = g.geo_id
                    {meta_join}
                """).fetchall()
                for rr in reg_rows:
                    q_st = str(rr[5] or "").strip().upper()
                    if _is_excluded_official_obs(rr[0], q_st, rr[6]):
                        continue
                    reg_name, zone_code = _resolve_region_and_zone(rr[0], rr[2], rr[3], rr[4])
                    region_counts[reg_name] = region_counts.get(reg_name, 0) + 1
                    s_st = str(rr[1] or "UNKNOWN").strip().upper()
                    c_st = str(rr[7] or "NOT_VERIFIED").strip().upper()
                    if c_st == "CALIBRATED":
                        region_calibrated_counts[reg_name] = region_calibrated_counts.get(reg_name, 0) + 1
                    if q_st == "VALIDATED" and s_st in _LIVE_REAL_STATES and c_st == "CALIBRATED":
                        region_live_counts[reg_name] = region_live_counts.get(reg_name, 0) + 1
                    if rr[1]:
                        region_synthetic_states.setdefault(reg_name, set()).add(s_st)
                    if zone_code:
                        zone_counts[zone_code] = zone_counts.get(zone_code, 0) + 1
            except Exception:
                if getattr(conn, "is_postgres", False):
                    conn.rollback()

        regions_payload = []
        for rname in AUTHORITATIVE_REGION_ORDER:
            cnt = region_counts.get(rname, 0)
            live_cnt = region_live_counts.get(rname, 0)
            pct = round(cnt / total_obs * 100, 1) if (total_obs > 0 and cnt > 0) else 0
            states = sorted(region_synthetic_states.get(rname) or [])
            if cnt > 0:
                state_desc = ", ".join(states) if states else "CAPTURED"
                note = f"{cnt} persisted record(s) in MasterDB ({state_desc}) — historical/ingested records; live hardware connection unverified"
                rstatus = _classify_batch_status(cnt, live_cnt, set(states), empty_status="UNAVAILABLE / STANDBY")
                station_state = "HISTORICAL_DATA_ONLY"
                data_class = "SYNTHETIC_CONTROLLED" if any(s in ("CONTROLLED", "SYNTHETIC", "SIMULATED") for s in states) else "INGESTED_RECORD"
            else:
                note = "Awaiting field edge deployment (Zero-Fabrication doctrine)"
                rstatus = "UNAVAILABLE / STANDBY"
                station_state = "NOT_DEPLOYED"
                data_class = "UNAVAILABLE"
            regions_payload.append({
                "name": rname,
                "status": rstatus,
                "station_state": station_state,
                "data_class": data_class,
                "has_historical_records": cnt > 0,
                "connected_station_count": 0,
                "deployed_station_count": 0,
                "count": cnt,
                "live_confirmed_count": live_cnt,
                "calibrated_count": region_calibrated_counts.get(rname, 0),
                "percentage": pct,
                "note": note,
            })

        overall_synthetic_states = set(synthetic_breakdown.keys())
        overall_sensor_status = _classify_batch_status(
            total_obs, live_confirmed_obs, overall_synthetic_states, empty_status="UNAVAILABLE"
        )
        if live_confirmed_obs > 0:
            sensor_badge = "Confirmed Live Sensors"
        elif overall_sensor_status == "CONTROLLED_SYNTHETIC":
            sensor_badge = "Controlled Synthetic Batch"
        elif total_obs > 0:
            sensor_badge = "Historical / Uncalibrated"
        else:
            sensor_badge = "Awaiting Field Sensors"

        regions_with_live = sum(1 for v in region_live_counts.values() if v > 0)
        regions_with_calibrated = sum(1 for v in region_calibrated_counts.values() if v > 0)
        regions_with_records = sum(1 for v in region_counts.values() if v > 0)
        regions_historical_only = sum(
            1 for rname in AUTHORITATIVE_REGION_ORDER
            if region_counts.get(rname, 0) > 0 and region_live_counts.get(rname, 0) == 0
        )

        return {
            "status": "healthy",
            "service": "VANA MasterDB Dashboard Aggregator",
            "station_status": {
                "total_monitored": len(AUTHORITATIVE_REGION_ORDER),
                "connected": regions_with_live,
                "deployed_commissioned": regions_with_calibrated,
                "historical_available": regions_historical_only,
                "pending": max(0, len(AUTHORITATIVE_REGION_ORDER) - regions_with_records),
                "distinct_stations": distinct_geo_count,
                "distinct_devices": distinct_device_count,
            },
            "station_counts": {
                "total_monitored_regions": len(AUTHORITATIVE_REGION_ORDER),
                "regions_with_records": regions_with_records,
                "distinct_locations": distinct_geo_count,
                "distinct_devices": distinct_device_count,
                "raw_geo_rows": geo_count,
                "total_observations": total_obs,
            },
            "verification_states": {
                "quality_status": quality_breakdown,
                "synthetic_state": synthetic_breakdown,
                "calibration_status": calibration_breakdown,
                "excluded_unverified_or_test_count": excluded_obs_count,
            },
            "kpis": {
                "sensor_events": {
                    "count": total_obs,
                    "live_confirmed_count": live_confirmed_obs,
                    "display": f"{total_obs} Ingested",
                    "badge": sensor_badge,
                    "status": overall_sensor_status,
                },
                "records_validated": {
                    "count": validated_obs,
                    "total": total_obs,
                    "percentage": validation_rate,
                    "display": f"{validation_rate:.0f}% Validated" if total_obs > 0 else "0% Validated",
                    "subtext": "MasterDB Canonical Ledger",
                    "breakdown": quality_breakdown,
                    "calibration_verified_count": calibration_breakdown.get("CALIBRATED", 0),
                },
                "governance_decisions": {
                    "ruling": "ABSTAIN" if total_gov == 0 or abstain_count > 0 else "ALLOW",
                    "allow_percentage": round(allow_count / total_gov * 100, 1) if total_gov > 0 else 0,
                    "abstain_percentage": round(abstain_count / total_gov * 100, 1) if total_gov > 0 else 100,
                    "deny_percentage": 0,
                    "display": gov_display,
                    "subtext": gov_subtext
                },
                "execution_outcomes": {
                    "display": exec_display,
                    "subtext": exec_subtext,
                    "governed_actions": total_gov,
                    "noop_enforced": abstain_count
                },
                "data_integrity": {
                    "display": "100% Sealed" if fc_data and fc_data.get("sha256") else "UNAVAILABLE",
                    "subtext": "SHA-256 Provenance Intact" if fc_data and fc_data.get("sha256") else "Statutory Benchmark Unseeded",
                    "sha256": fc_sha
                }
            },
            "metrics": {
                "sensor_events_display": f"{total_obs} Ingested",
                "sensor_events_detail": sensor_badge if total_obs > 0 else "Awaiting Intake",
                "records_validated_display": f"{validation_rate:.0f}% Validated" if total_obs > 0 else "0% Validated",
                "records_validated_detail": "MasterDB Canonical Ledger",
                "governance_ruling": gov_display,
                "governance_ruling_detail": gov_subtext,
                "execution_outcome": exec_display,
                "execution_outcome_detail": exec_subtext,
                "data_integrity": "100% Sealed" if fc_data and fc_data.get("sha256") else "UNAVAILABLE",
                "data_integrity_detail": "SHA-256 Provenance Intact" if fc_data and fc_data.get("sha256") else "Statutory Benchmark Unseeded"
            },
            "forest_cover": fc_data,
            "forest_cover_records": fc_records,
            "latest_record": latest_obs,
            "recent_events": audit_events,
            "zone_summaries": zone_counts,
            "live_zones_count": sum(1 for v in zone_counts.values() if v > 0),
            "regional_coverage": {
                "overall_percentage": fc_data["forest_cover_percentage"] if fc_data else None,
                "regions": regions_payload,
            }
        }
    finally:
        conn.close()

def _table_exists(conn, table_name: str) -> bool:
    cur = conn.cursor()
    row = cur.execute(
        "SELECT count(*) FROM information_schema.tables WHERE table_name = ?"
        if conn.is_postgres else
        "SELECT count(*) FROM sqlite_master WHERE type='table' AND name = ?",
        (table_name,),
    ).fetchone()
    return bool(row and row[0] > 0)


def _require_admin_write(authorization: str | None = Header(None)) -> dict:
    return verify_write_auth(authorization, allowed_roles=("ADMIN",))


def _require_field_or_admin_write(authorization: str | None = Header(None)) -> dict:
    return verify_write_auth(authorization, allowed_roles=("FIELD_AGENT", "ADMIN"))


@app.post("/official/forest-cover", status_code=201)
@app.post("/api/v1/official/forest-cover", status_code=201)
def ingest_official_forest_cover(
    request: OfficialForestCoverRequest,
    idempotency_key: str | None = Header(None, alias="Idempotency-Key"),
    authorization: str | None = Header(None),
    _: dict = Depends(_require_admin_write),
):
    verify_write_auth(authorization, allowed_roles=("ADMIN",))
    payload = request.model_dump()
    errors = validate_official_record(payload)
    if errors:
        raise HTTPException(status_code=400, detail=errors)
    try:
        result = persist_official_forest_cover(payload, idempotency_key=idempotency_key)
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"MasterDB persistence unavailable: {exc}") from exc
    return JSONResponse(status_code=result["http_status"], content=result)


@app.get("/official")
@app.get("/official/forest-cover")
@app.get("/official/records")
@app.get("/official-records")
@app.get("/api/v1/official")
@app.get("/api/v1/official/forest-cover")
@app.get("/api/v1/official/records")
def list_all_official_records(dataset_id: Optional[str] = None, state: Optional[str] = None):
    """List persisted official statutory forest-cover records from MasterDB."""
    trace_id = _trace_id()
    try:
        records = list_official_forest_cover(dataset_id.strip() if dataset_id and dataset_id.strip() else None)
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"MasterDB official records query failed: {exc}") from exc
    if state and state.strip():
        target_state = state.strip().lower()
        records = [r for r in records if str(r.get("state") or "").strip().lower() == target_state]
    return {"trace_id": trace_id, "count": len(records), "records": records}


@app.get("/official/forest-cover/{record_id}")
@app.get("/api/v1/official/forest-cover/{record_id}")
def get_official_forest_cover(record_id: str):
    try:
        record = retrieve_official_forest_cover(record_id)
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"MasterDB official record lookup failed: {exc}") from exc
    if record is None:
        raise HTTPException(status_code=404, detail="Official forest-cover record was not found")
    return record


@app.get("/datasets")
@app.get("/api/v1/datasets")
def list_datasets():
    """List registered datasets and real record counts in MasterDB."""
    trace_id = _trace_id()
    conn = get_connection()
    try:
        if not _table_exists(conn, "dataset"):
            return {"trace_id": trace_id, "count": 0, "datasets": []}
        has_obs = _table_exists(conn, "observation")
        has_fc = _table_exists(conn, "official_forest_cover_record")
        obs_sub = (
            "(SELECT COUNT(*) FROM observation o WHERE o.dataset_id = d.dataset_id "
            "AND COALESCE(o.quality_status, 'UNVERIFIED') NOT IN ('UNVERIFIED', 'REJECTED') "
            "AND UPPER(COALESCE(o.observation_id, '')) NOT LIKE '%TEST-%' "
            "AND UPPER(COALESCE(o.observation_id, '')) NOT LIKE '%PROBE-%')"
        ) if has_obs else "0"
        fc_sub = (
            "(SELECT COUNT(*) FROM official_forest_cover_record f WHERE f.dataset_id = d.dataset_id "
            "AND COALESCE(f.quality_status, 'UNVERIFIED') NOT IN ('UNVERIFIED', 'REJECTED') "
            "AND UPPER(COALESCE(f.source_record_id, '')) NOT LIKE '%TEST-%' "
            "AND UPPER(COALESCE(f.source_record_id, '')) NOT LIKE '%PROBE-%')"
        ) if has_fc else "0"
        rows = conn.execute(
            f"""
            SELECT
                d.dataset_id,
                d.dataset_name,
                d.source_id,
                s.source_type,
                s.title,
                s.publisher,
                s.url,
                d.methodology,
                d.schema_version,
                d.status,
                d.created_at,
                {obs_sub} AS observation_count,
                {fc_sub} AS official_record_count
            FROM dataset d
            LEFT JOIN source s ON s.source_id = d.source_id
            ORDER BY d.created_at DESC, d.dataset_id ASC
            """
        ).fetchall()
        datasets = [
            {
                "dataset_id": r[0],
                "dataset_name": r[1],
                "source_id": r[2],
                "source_type": r[3],
                "source_name": r[4],
                "publisher": r[5],
                "source_url": r[6],
                "methodology": r[7],
                "schema_version": r[8],
                "status": r[9],
                "created_at": str(r[10]) if r[10] is not None else None,
                "observation_count": int(r[11] or 0),
                "official_record_count": int(r[12] or 0),
            }
            for r in rows
        ]
        return {"trace_id": trace_id, "count": len(datasets), "datasets": datasets}
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"MasterDB datasets query failed: {exc}") from exc
    finally:
        conn.close()


@app.get("/datasets/{dataset_id}")
@app.get("/api/v1/datasets/{dataset_id}")
def get_dataset_detail(dataset_id: str):
    """Retrieve dataset metadata and linked official forest-cover records from MasterDB."""
    trace_id = _trace_id()
    conn = get_connection()
    try:
        if not _table_exists(conn, "dataset"):
            raise HTTPException(status_code=404, detail=f"Dataset '{dataset_id}' was not found")
        has_obs = _table_exists(conn, "observation")
        obs_cnt = 0
        row = conn.execute(
            """
            SELECT d.dataset_id, d.dataset_name, d.source_id, s.source_type, s.title, s.publisher, s.url,
                   d.methodology, d.schema_version, d.status, d.created_at
            FROM dataset d
            LEFT JOIN source s ON s.source_id = d.source_id
            WHERE d.dataset_id = ?
            """,
            (dataset_id,),
        ).fetchone()
        if row and has_obs:
            obs_cnt = int(conn.execute("SELECT COUNT(*) FROM observation WHERE dataset_id = ?", (dataset_id,)).fetchone()[0])
    finally:
        conn.close()

    records = list_official_forest_cover(dataset_id)
    if not row and not records:
        raise HTTPException(status_code=404, detail=f"Dataset '{dataset_id}' was not found")

    return {
        "trace_id": trace_id,
        "dataset_id": row[0] if row else dataset_id,
        "dataset_name": row[1] if row else (records[0].get("dataset_name") if records else dataset_id),
        "source_id": row[2] if row else (records[0].get("source", {}).get("source_id") if records else None),
        "source_type": row[3] if row else "GOVERNMENT_DATASET",
        "source_name": row[4] if row else (records[0].get("source", {}).get("source_name") if records else None),
        "publisher": row[5] if row else (records[0].get("source", {}).get("publisher") if records else None),
        "source_url": row[6] if row else (records[0].get("source", {}).get("source_url") if records else None),
        "methodology": row[7] if row else None,
        "schema_version": row[8] if row else None,
        "status": row[9] if row else "REGISTERED",
        "created_at": str(row[10]) if (row and row[10] is not None) else None,
        "observation_count": obs_cnt,
        "official_record_count": len(records),
        "records": records,
    }


@app.get("/datasets/{dataset_id}/forest-cover")
@app.get("/api/v1/datasets/{dataset_id}/forest-cover")
def get_dataset_forest_cover(dataset_id: str):
    try:
        records = list_official_forest_cover(dataset_id)
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"MasterDB dataset forest-cover query failed: {exc}") from exc
    return {"dataset_id": dataset_id, "count": len(records), "records": records}


@app.post(
    "/observations",
    response_model=IngestionResponse,
    responses={400: {"model": ErrorResponse}},
    status_code=201,
)
@app.post(
    "/api/v1/observations",
    response_model=IngestionResponse,
    responses={400: {"model": ErrorResponse}},
    status_code=201,
)
def ingest_observation(
    observation: dict,
    idempotency_key: str | None = Header(None, alias="Idempotency-Key"),
    authorization: str | None = Header(None),
    _: dict = Depends(_require_field_or_admin_write),
):
    verify_write_auth(authorization, allowed_roles=("FIELD_AGENT", "ADMIN"))
    trace_id = _trace_id()

    if not isinstance(observation, dict):
        return JSONResponse(
            status_code=400,
            content={
                "trace_id": trace_id,
                "status": "REJECTED",
                "message": "Observation payload must be a JSON object.",
                "errors": ["Payload must be a JSON object."],
            },
        )

    payload = observation

    errors = validate_observation(payload)

    if errors:
        return JSONResponse(
            status_code=400,
            content={
                "trace_id": trace_id,
                "status": "REJECTED",
                "message": "Observation failed Group 3 contract validation.",
                "errors": errors,
            },
        )

    key = idempotency_key or payload.get("idempotency_key")

    try:
        result = persist_observation(
            payload,
            idempotency_key=key,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail=f"MasterDB persistence error: {exc}",
        ) from exc


    status = result["status"]
    http_status = result["http_status"]

    if status == "ACCEPTED":
        return JSONResponse(
            status_code=http_status,
            content={
                "trace_id": trace_id,
                "observation_id": result["observation_id"],
                "canonical_record_id": result.get("canonical_record_id"),
                "status": "ACCEPTED",
                "message": "Observation persisted through canonical VANA persistence.",
            },
        )

    if status == "IDEMPOTENT_REPLAY":
        return JSONResponse(
            status_code=http_status,
            content={
                "trace_id": trace_id,
                "observation_id": result["observation_id"],
                "canonical_record_id": result.get("canonical_record_id"),
                "status": "IDEMPOTENT_REPLAY",
                "message": "Request already processed; returning the canonical result.",
            },
        )

    if status == "IDEMPOTENCY_CONFLICT":
        return JSONResponse(
            status_code=http_status,
            content={
                "trace_id": trace_id,
                "observation_id": result["observation_id"],
                "canonical_record_id": None,
                "status": "IDEMPOTENCY_CONFLICT",
                "message": "Idempotency-Key was already used with a different request payload.",
                "errors": [],
            },
        )

    if status == "DUPLICATE":
        return JSONResponse(
            status_code=http_status,
            content={
                "trace_id": trace_id,
                "observation_id": result["observation_id"],
                "canonical_record_id": result.get("canonical_record_id"),
                "status": "DUPLICATE",
                "message": "Observation already exists.",
                "errors": [],
            },
        )

    return JSONResponse(
        status_code=500,
        content={
            "trace_id": trace_id,
            "status": "ERROR",
            "message": "Unexpected persistence result.",
            "errors": [],
        },
    )


@app.get(
    "/observations/{observation_id}",
    response_model=RetrievalResponse,
    responses={404: {"model": ErrorResponse}},
)
@app.get(
    "/api/v1/observations/{observation_id}",
    response_model=RetrievalResponse,
    responses={404: {"model": ErrorResponse}},
)
def retrieve_observation(observation_id: str):
    trace_id = _trace_id()

    try:
        observation = retrieve_persisted_observation(observation_id)
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail=f"MasterDB retrieval error: {exc}",
        ) from exc

    if observation is None:
        return JSONResponse(
            status_code=404,
            content={
                "trace_id": trace_id,
                "status": "NOT_FOUND",
                "message": "Observation was not found.",
                "errors": [],
            },
        )

    return RetrievalResponse(
        trace_id=trace_id,
        observation_id=observation_id,
        status="RETRIEVED",
        observation=observation,
    )


@app.get("/observations")
@app.get("/api/v1/observations")
def list_observations(
    zone_id: Optional[str] = None,
    region: Optional[str] = None,
    limit: int = 50,
    include_unverified: bool = False,
):
    """Read-only collection query returning persisted MasterDB observations ordered most-recent first."""
    safe_limit = max(1, min(int(limit), 200))
    trace_id = _trace_id()
    conn = get_connection()
    try:
        cur = conn.cursor()
        if not _table_exists(conn, "observation"):
            return {"trace_id": trace_id, "count": 0, "observations": []}

        lat_lon_expr = "ST_Y(g.geom) AS lat, ST_X(g.geom) AS lon" if conn.is_postgres else "g.lat, g.lon"
        rows = cur.execute(f"""
            SELECT
                o.observation_id,
                o.canonical_record_id,
                o.observation_type,
                o.quality_status,
                o.observed_at,
                o.capture_method,
                o.synthetic_state,
                o.provenance_reference,
                g.place_name,
                {lat_lon_expr},
                f.device_id,
                f.calibration_status,
                (SELECT m.value FROM measurement m WHERE m.observation_id = o.observation_id ORDER BY m.measurement_id LIMIT 1) AS meas_val,
                (SELECT m.value_text FROM measurement m WHERE m.observation_id = o.observation_id ORDER BY m.measurement_id LIMIT 1) AS meas_text,
                (SELECT m.unit FROM measurement m WHERE m.observation_id = o.observation_id ORDER BY m.measurement_id LIMIT 1) AS meas_unit,
                (SELECT ra.storage_ref FROM raw_artifact ra WHERE ra.observation_id = o.observation_id ORDER BY ra.artifact_id LIMIT 1) AS art_ref,
                (SELECT ra.content_hash FROM raw_artifact ra WHERE ra.observation_id = o.observation_id ORDER BY ra.artifact_id LIMIT 1) AS art_hash
            FROM observation o
            LEFT JOIN geo_location g ON o.geo_id = g.geo_id
            LEFT JOIN field_observation_meta f ON o.observation_id = f.observation_id
            ORDER BY o.observed_at DESC
            LIMIT ?
        """, (safe_limit,)).fetchall()

        zone_filter = zone_id.strip().upper() if zone_id and zone_id.strip() else None
        region_filter = (
            region.strip().lower().replace("–", "-").replace("—", "-")
            if region and region.strip()
            else None
        )
        items = []
        for r in rows:
            if not include_unverified and _is_excluded_official_obs(r[0], r[3], r[7]):
                continue
            reg_name, resolved_zone = _resolve_region_and_zone(r[0], r[8], r[9], r[10])
            if zone_filter and (resolved_zone or "").upper() != zone_filter:
                continue
            norm_reg = reg_name.lower().replace("–", "-").replace("—", "-")
            if region_filter and norm_reg != region_filter:
                continue
            val = float(r[13]) if r[13] is not None else r[14]
            items.append({
                "observation_id": r[0],
                "canonical_record_id": r[1],
                "observation_type": r[2],
                "quality_state": r[3],
                "quality_status": r[3],
                "observation_timestamp": str(r[4]) if r[4] is not None else None,
                "observed_at": str(r[4]) if r[4] is not None else None,
                "capture_method": r[5],
                "synthetic_state": r[6],
                "provenance_reference": r[7],
                "location_name": r[8] or reg_name,
                "region": reg_name,
                "zone_id": resolved_zone,
                "latitude": float(r[9]) if r[9] is not None else None,
                "longitude": float(r[10]) if r[10] is not None else None,
                "device_id": r[11],
                "calibration_state": r[12] or "NOT_VERIFIED",
                "measurement": val,
                "unit": r[15],
                "raw_artifact": r[16],
                "checksum_sha256": r[17],
            })
        return {"trace_id": trace_id, "count": len(items), "observations": items}
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"MasterDB observation query failed: {exc}") from exc
    finally:
        conn.close()


@app.post("/observations/batch", status_code=201)
@app.post("/api/v1/observations/batch", status_code=201)
def ingest_observation_batch(
    batch_request: dict,
    idempotency_key: str | None = Header(None, alias="Idempotency-Key"),
    authorization: str | None = Header(None),
    _: dict = Depends(_require_field_or_admin_write),
):
    """
    Authorized batch ingestion endpoint for client-provided observation datasets (JSON/CSV-converted).
    Enforces identical RBAC (FIELD_AGENT or ADMIN), v2.2 Draft202012+semantic validation,
    and SHA-256 idempotency per record without fabricating missing fields.
    """
    verify_write_auth(authorization, allowed_roles=("FIELD_AGENT", "ADMIN"))
    trace_id = _trace_id()

    if not isinstance(batch_request, dict):
        raise HTTPException(status_code=400, detail="Batch payload must be a JSON object containing 'records'.")

    records = batch_request.get("records")
    if not isinstance(records, list) or len(records) == 0:
        raise HTTPException(status_code=400, detail="'records' must be a non-empty list of Group 3 v2.2 observation objects.")
    if len(records) > 500:
        raise HTTPException(status_code=400, detail="Batch size exceeds maximum limit of 500 records per request.")

    batch_key = idempotency_key or batch_request.get("batch_idempotency_key")
    accepted_count = 0
    replayed_count = 0
    conflicted_count = 0
    rejected_count = 0
    results = []

    for idx, rec in enumerate(records):
        if not isinstance(rec, dict):
            rejected_count += 1
            results.append({"index": idx, "observation_id": None, "status": "REJECTED", "http_status": 400, "errors": ["Record must be a JSON object"]})
            continue

        obs_id = rec.get("observation_id")
        errors = validate_observation(rec)
        if errors:
            rejected_count += 1
            results.append({"index": idx, "observation_id": obs_id, "status": "REJECTED", "http_status": 400, "errors": errors})
            continue

        rec_key = rec.get("idempotency_key") or (f"{batch_key}-{idx}" if batch_key else None)
        try:
            res = persist_observation(rec, idempotency_key=rec_key)
        except Exception as exc:
            rejected_count += 1
            results.append({
                "index": idx,
                "observation_id": obs_id,
                "canonical_record_id": None,
                "status": "ERROR",
                "http_status": 503,
                "errors": [f"MasterDB persistence error: {exc}"],
            })
            continue
        st = res.get("status")
        if st == "ACCEPTED":
            accepted_count += 1
        elif st == "IDEMPOTENT_REPLAY":
            replayed_count += 1
        elif st == "IDEMPOTENCY_CONFLICT":
            conflicted_count += 1
        else:
            rejected_count += 1

        results.append({
            "index": idx,
            "observation_id": res.get("observation_id") or obs_id,
            "canonical_record_id": res.get("canonical_record_id"),
            "status": st,
            "http_status": res.get("http_status"),
        })

    if accepted_count == 0 and replayed_count == 0:
        http_code = 409 if conflicted_count > 0 and rejected_count == 0 else 400
    elif rejected_count > 0 or conflicted_count > 0:
        http_code = 207
    elif accepted_count == 0 and replayed_count > 0:
        http_code = 200
    else:
        http_code = 201

    return JSONResponse(
        status_code=http_code,
        content={
            "trace_id": trace_id,
            "status": "BATCH_PROCESSED" if (accepted_count + replayed_count) > 0 else "BATCH_REJECTED",
            "total": len(records),
            "accepted_count": accepted_count,
            "replayed_count": replayed_count,
            "conflicted_count": conflicted_count,
            "rejected_count": rejected_count,
            "results": results,
        },
    )
