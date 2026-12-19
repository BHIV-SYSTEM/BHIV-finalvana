"""
VANA Intelligence, Prediction, Conversational AI, TTG/TTV & Provenance Service
==============================================================================
Owner: Aman Pal (VANA Intelligence & Integration Lead)

Implements Aman Pal's deliverables across:
  - VANA / FIN Revised 3-Day Delivery Task (17 Dec 2026)
  - VANA Gujarat Live Activation 6-Hour Sprint (14 Dec 2026)

Strict Ground-Truth, Safety & Governance Rules:
  - Observed != Predicted != Simulated != AI-generated != Unavailable.
  - Carbon stock is NOT sequestration; do not claim verified sequestration
    without repeated measurements and MRV evidence.
  - Wildlife occurrence is NOT population abundance.
  - Fire detection is NOT a verified incident.
  - Prediction is NOT a confirmed event; simulation is NOT proof of future outcome.
  - Generated media (TTV) is NEVER field evidence.
  - Zero fabricated statistics: Gujarat study areas without ingested datasets are
    explicitly marked UNAVAILABLE.
  - Officer retains decision & approval authority; AI never mutates MasterDB
    or triggers physical dispatch autonomously.
  - Sensitive species locations and enforcement details are masked for
    non-privileged roles (e.g. FOREST_DWELLER).
"""

from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

BACKEND_DIR = Path(__file__).resolve().parent
REPO_ROOT = BACKEND_DIR.parent
MASTERDB_PATHS = [
    BACKEND_DIR / "group1-masterdb" / "vana_api.db",
    REPO_ROOT / "vana_api.db",
]
FSI_MH_SOURCE_JSON = (
    BACKEND_DIR / "group1-masterdb" / "data" / "fsi" / "isfr_2023_maharashtra.json"
)

INTELLIGENCE_VERSION = "1.0.0"
PROVENANCE_CONTRACT_VERSION = "1.0.0"
SUPPORTED_CONVERSATION_LANGUAGES = ("en", "hi", "mr", "gu")
PRIVILEGED_SENSITIVE_ROLES = {"ADMIN", "FOREST_OFFICER", "PLATFORM_ADMIN", "AUDITOR", "GOVERNANCE_STEWARD"}
WRITE_INTENT_KEYWORDS = (
    "dispatch",
    "execute",
    "approve",
    "delete",
    "remove",
    "override",
    "register calibration",
    "sign dispatch",
    "send drone",
    "deploy team",
    "update record",
    "modify",
)


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _new_trace_id(prefix: str = "VANA-INT") -> str:
    return f"{prefix}-{uuid.uuid4().hex[:12].upper()}"


def _new_run_id(prefix: str = "RUN") -> str:
    return f"{prefix}-{uuid.uuid4().hex[:12].upper()}"


def _fingerprint(obj: Any) -> str:
    canonical = json.dumps(obj, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def normalize_intelligence_language(lang: Optional[str]) -> str:
    """Normalize explicit language or Accept-Language header to en / hi / mr / gu."""
    if not isinstance(lang, str):
        return "en"
    raw = lang.strip().lower()
    if not raw:
        return "en"
    for part in raw.split(","):
        primary = part.split(";")[0].strip().replace("_", "-").split("-")[0]
        if primary in SUPPORTED_CONVERSATION_LANGUAGES:
            return primary
    return "en"


def _find_masterdb_path() -> Optional[Path]:
    env_url = os.environ.get("VANA_DATABASE_URL", "").strip()
    if env_url.startswith("sqlite:///"):
        p = Path(env_url.replace("sqlite:///", "", 1))
        if p.exists():
            return p
    for p in MASTERDB_PATHS:
        if p.exists():
            return p
    return None


def _query_masterdb_summary() -> Dict[str, Any]:
    """Read-only lookup of current MasterDB counts & statutory records."""
    db_path = _find_masterdb_path()
    result: Dict[str, Any] = {
        "db_available": False,
        "db_path": str(db_path) if db_path else None,
        "observation_count": 0,
        "official_record_count": 0,
        "calibrated_sensor_count": 0,
        "official_records": [],
        "observations": [],
        "fsi_source_file_present": FSI_MH_SOURCE_JSON.is_file(),
    }
    if not db_path:
        return result
    try:
        conn = sqlite3.connect(str(db_path))
        cur = conn.cursor()
        tables = {r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
        result["db_available"] = True
        if "observation" in tables:
            result["observation_count"] = int(cur.execute("SELECT COUNT(*) FROM observation").fetchone()[0])
            rows = cur.execute(
                "SELECT observation_id, observation_type, quality_status, synthetic_state, observed_at "
                "FROM observation ORDER BY observed_at DESC LIMIT 5"
            ).fetchall()
            result["observations"] = [
                {
                    "observation_id": r[0],
                    "observation_type": r[1],
                    "quality_status": r[2],
                    "synthetic_state": r[3],
                    "observed_at": r[4],
                }
                for r in rows
            ]
        if "official_forest_cover_record" in tables:
            result["official_record_count"] = int(
                cur.execute("SELECT COUNT(*) FROM official_forest_cover_record").fetchone()[0]
            )
            rows = cur.execute(
                "SELECT record_id, state, assessment_year, forest_cover_area, mangrove_area, unit, quality_status, provenance_reference "
                "FROM official_forest_cover_record "
                "WHERE quality_status IN ('EXTRACTED', 'VALIDATED') "
                "ORDER BY assessment_year DESC LIMIT 5"
            ).fetchall()
            result["official_records"] = [
                {
                    "record_id": r[0],
                    "state": r[1],
                    "assessment_year": r[2],
                    "forest_cover_area": r[3],
                    "mangrove_area": r[4],
                    "unit": r[5],
                    "quality_status": r[6],
                    "provenance_reference": r[7],
                }
                for r in rows
            ]
        if "sensor_calibration_registry" in tables:
            result["calibrated_sensor_count"] = int(
                cur.execute(
                    "SELECT COUNT(*) FROM sensor_calibration_registry WHERE status IN ('VERIFIED', 'VALID', 'CALIBRATED')"
                ).fetchone()[0]
            )
        conn.close()
    except Exception as exc:
        result["query_error"] = str(exc)
    return result


def _load_fsi_mh_reference() -> Optional[Dict[str, Any]]:
    if not FSI_MH_SOURCE_JSON.is_file():
        return None
    try:
        with open(FSI_MH_SOURCE_JSON, "r", encoding="utf-8") as f:
            payload = json.load(f)
        records = payload.get("records") or []
        if not records:
            return None
        rec = records[0]
        return {
            "state": rec.get("state"),
            "assessment_year": rec.get("assessment_year"),
            "forest_cover_area_km2": rec.get("forest_cover_area"),
            "forest_cover_percentage": rec.get("forest_cover_percentage"),
            "mangrove_area_km2": rec.get("mangrove_area"),
            "unit": rec.get("unit", "km2"),
            "quality_status": rec.get("quality_status", "EXTRACTED"),
            "provenance_reference": rec.get("provenance_reference"),
            "source_url": (rec.get("source") or {}).get("source_url"),
            "verification_note": (payload.get("_extraction_metadata") or {}).get("verification_note"),
        }
    except Exception:
        return None


# =============================================================================
# 1. STUDY AREAS (4 GUJARAT PILOT AREAS + 3 MAHARASHTRA REFERENCE ZONES)
# =============================================================================

STUDY_AREAS: Dict[str, Dict[str, Any]] = {
    "GJ-GIR-JUNAGADH": {
        "study_area_id": "GJ-GIR-JUNAGADH",
        "name": "Gir-Junagadh",
        "state": "Gujarat",
        "pilot_program": "VANA Gujarat Live Activation",
        "crs": "EPSG:4326",
        "boundary_status": "UNVERIFIED_PILOT_FOCUS",
        "data_class": "UNAVAILABLE",
        "ingested_record_count": 0,
        "intelligence_focus": [
            "Forest cover & condition",
            "Habitat/biodiversity context",
            "Wildlife observations",
            "Plantation/restoration",
            "Protection & fire-risk indicators",
        ],
        "sensitivity": "HIGH_PROTECTED_SPECIES",
        "mangrove_presence_assumed": False,
        "notes": "Authoritative boundary polygon, field access rights, and Gujarat Forest Department / FSI dataset ingestion pending.",
    },
    "GJ-PORBANDAR-COAST": {
        "study_area_id": "GJ-PORBANDAR-COAST",
        "name": "Porbandar-coastal belt",
        "state": "Gujarat",
        "pilot_program": "VANA Gujarat Live Activation",
        "crs": "EPSG:4326",
        "boundary_status": "UNVERIFIED_PILOT_FOCUS",
        "data_class": "UNAVAILABLE",
        "ingested_record_count": 0,
        "intelligence_focus": [
            "Coastal ecosystem mapping",
            "Mangrove extent where authoritatively verified",
            "Restoration records & degradation",
            "Blue-carbon baseline readiness",
        ],
        "sensitivity": "MEDIUM_COASTAL_ECOSYSTEM",
        "mangrove_presence_assumed": False,
        "notes": "Do NOT assume mangroves exist at every coastal pilot location. Authoritative extent map required prior to blue-carbon claims.",
    },
    "GJ-KUTCH": {
        "study_area_id": "GJ-KUTCH",
        "name": "Kutch",
        "state": "Gujarat",
        "pilot_program": "VANA Gujarat Live Activation",
        "crs": "EPSG:4326",
        "boundary_status": "UNVERIFIED_PILOT_FOCUS",
        "data_class": "UNAVAILABLE",
        "ingested_record_count": 0,
        "intelligence_focus": [
            "Dryland ecosystems",
            "Vegetation condition",
            "Degraded land",
            "Water stress & restoration planning",
        ],
        "sensitivity": "MEDIUM_DRYLAND_ECOSYSTEM",
        "mangrove_presence_assumed": False,
        "notes": "Authoritative boundary polygon and IMD/India-WRIS/ISRO-Bhuvan dryland series ingestion pending.",
    },
    "GJ-VADODARA-CENTRAL": {
        "study_area_id": "GJ-VADODARA-CENTRAL",
        "name": "Vadodara / central Gujarat",
        "state": "Gujarat",
        "pilot_program": "VANA Gujarat Live Activation",
        "crs": "EPSG:4326",
        "boundary_status": "UNVERIFIED_PILOT_FOCUS",
        "data_class": "UNAVAILABLE",
        "ingested_record_count": 0,
        "intelligence_focus": [
            "Agriculture",
            "Watershed & water-resource overlays",
            "Plantation & land-use overlays",
        ],
        "sensitivity": "STANDARD",
        "mangrove_presence_assumed": False,
        "notes": "Authoritative watershed and state agriculture/land-use overlays not yet ingested.",
    },
    "TC-Z03-F02": {
        "study_area_id": "TC-Z03-F02",
        "name": "Thane Creek Mangrove Reserve",
        "state": "Maharashtra",
        "pilot_program": "VANA Reference Baseline",
        "crs": "EPSG:4326",
        "bbox": {"min_lat": 19.00, "max_lat": 19.35, "min_lon": 72.85, "max_lon": 73.10},
        "boundary_status": "REFERENCE_ENVELOPE",
        "data_class": "HISTORICAL",
        "ingested_record_count": 0,
        "intelligence_focus": ["Mangrove canopy density", "Coastal flood barrier", "Blue-carbon baseline"],
        "sensitivity": "HIGH_ECO_SENSITIVE",
        "mangrove_presence_assumed": True,
        "notes": "Reference envelope in nagarpranali_adapter.py; state-level Maharashtra FSI ISFR 2023 mangrove figure is 315.09 km2 (EXTRACTED).",
    },
    "MV-Z01-F01": {
        "study_area_id": "MV-Z01-F01",
        "name": "Maval Western Ghats Catchment",
        "state": "Maharashtra",
        "pilot_program": "VANA Reference Baseline",
        "crs": "EPSG:4326",
        "bbox": {"min_lat": 18.65, "max_lat": 18.85, "min_lon": 73.30, "max_lon": 73.60},
        "boundary_status": "REFERENCE_ENVELOPE",
        "data_class": "HISTORICAL",
        "ingested_record_count": 0,
        "intelligence_focus": ["Watershed hydrology", "Fire weather risk", "Slope & canopy condition"],
        "sensitivity": "MEDIUM_ESA",
        "mangrove_presence_assumed": False,
        "notes": "Reference envelope mapped in nagarpranali_adapter.py.",
    },
    "SMR-Z01-F01": {
        "study_area_id": "SMR-Z01-F01",
        "name": "Samachar Coastal Estuary",
        "state": "Maharashtra",
        "pilot_program": "VANA Reference Baseline",
        "crs": "EPSG:4326",
        "bbox": {"min_lat": 18.80, "max_lat": 19.05, "min_lon": 72.75, "max_lon": 72.95},
        "boundary_status": "REFERENCE_ENVELOPE",
        "data_class": "HISTORICAL",
        "ingested_record_count": 0,
        "intelligence_focus": ["Coastal estuary turbidity", "Shoreline drift", "Mangrove buffer"],
        "sensitivity": "MEDIUM_CRZ",
        "mangrove_presence_assumed": False,
        "notes": "Reference envelope mapped in nagarpranali_adapter.py.",
    },
}


def get_study_areas(state: Optional[str] = None) -> Dict[str, Any]:
    areas = list(STUDY_AREAS.values())
    if state and state.strip():
        target = state.strip().lower()
        areas = [a for a in areas if a["state"].lower() == target]
    return {
        "contract_version": PROVENANCE_CONTRACT_VERSION,
        "count": len(areas),
        "gujarat_pilot_count": sum(1 for a in areas if a["state"] == "Gujarat"),
        "study_areas": areas,
        "note": "Gujarat study areas are declared pilot targets with data_class=UNAVAILABLE until authoritative datasets are ingested.",
        "timestamp": _utc_now(),
    }


# =============================================================================
# 2. DATASET REGISTER & MANIFEST (PDF 1 Sec 7 + PDF 2 Sec 5)
# =============================================================================

DATASET_MANIFEST: List[Dict[str, Any]] = [
    {
        "dataset_id": "DS-FSI-ISFR-2023-FOREST-COVER",
        "name": "India State of Forest Report 2023 — Maharashtra Forest & Mangrove Cover",
        "publisher": "Forest Survey of India (MoEFCC, Government of India)",
        "source_url": "http://fsi.nic.in/uploads/isfr2023/isfr_book_eng-vol-1_2023.pdf",
        "licence": "Government Open Publication (cite ISBN 978-81-950073-9-4)",
        "coverage": "Maharashtra (STATE level; Table 2.4 & Table 3.3)",
        "crs": "Tabular administrative boundary (RFA / state)",
        "resolution": "LISS-III 23.5m / 1:50,000 source report aggregation",
        "vintage": "2023 (18th Edition)",
        "freshness": "BIENNIAL_HISTORICAL",
        "quality": "EXTRACTED (requires manual PDF cross-check before VALIDATED)",
        "permitted_use": "Decision support, statutory benchmark reference with citation",
        "sensitivity": "PUBLIC",
        "provenance": "backend/group1-masterdb/data/fsi/isfr_2023_maharashtra.json",
        "data_class": "REAL",
        "ingestion_status": "SOURCE_FILE_PRESENT_EXTRACTED",
        "notes": "VDF(9538.99)+MDF(15827.39)+OF(10744.55)=36110.93 km2 inside RFA; total forest cover including outside-RFA reference is 50858.53 km2 (see F04).",
    },
    {
        "dataset_id": "DS-GJ-FOREST-DEPT-PENDING",
        "name": "Gujarat Forest Department Administrative Boundaries & Pilot Records",
        "publisher": "Gujarat Forest Department",
        "source_url": "https://forests.gujarat.gov.in/",
        "licence": "REQUIRES_VERIFICATION",
        "coverage": "Gujarat (Gir-Junagadh, Porbandar, Kutch, Vadodara)",
        "crs": "TBD (expected EPSG:4326 / UTM Zone 42N-43N)",
        "resolution": "TBD",
        "vintage": "UNAVAILABLE",
        "freshness": "UNAVAILABLE",
        "quality": "UNAVAILABLE",
        "permitted_use": "PENDING_AUTHORITY_APPROVAL",
        "sensitivity": "HIGH (protected species / enforcement data must be masked)",
        "provenance": "NOT_INGESTED",
        "data_class": "UNAVAILABLE",
        "ingestion_status": "BLOCKED_NOT_INGESTED",
        "notes": "Required for Gujarat Live Activation T02/T08.",
    },
    {
        "dataset_id": "DS-FSI-ISFR-2023-GUJARAT-PENDING",
        "name": "FSI ISFR 2023 — Gujarat State & District Forest/Mangrove Cover",
        "publisher": "Forest Survey of India (MoEFCC)",
        "source_url": "http://fsi.nic.in/uploads/isfr2023/isfr_book_eng-vol-1_2023.pdf",
        "licence": "Government Open Publication (citation required)",
        "coverage": "Gujarat (State & Districts)",
        "crs": "Tabular administrative boundary",
        "resolution": "State/District aggregation (LISS-III 23.5m source)",
        "vintage": "2023",
        "freshness": "BIENNIAL_HISTORICAL",
        "quality": "UNAVAILABLE",
        "permitted_use": "Decision support with citation",
        "sensitivity": "PUBLIC",
        "provenance": "NOT_EXTRACTED",
        "data_class": "UNAVAILABLE",
        "ingestion_status": "NOT_INGESTED",
        "notes": "Not yet extracted into backend/group1-masterdb/data/fsi/.",
    },
    {
        "dataset_id": "DS-CAND-SENTINEL-2",
        "name": "Copernicus Sentinel-2 Multispectral Surface Reflectance",
        "publisher": "ESA / Copernicus Data Space Ecosystem",
        "source_url": "https://dataspace.copernicus.eu/",
        "licence": "Copernicus Open Access (attribution required)",
        "coverage": "Global (incl. India / Gujarat / Maharashtra)",
        "crs": "UTM / EPSG:4326",
        "resolution": "10m-20m optical, ~5 day revisit",
        "vintage": "Continuous",
        "freshness": "NEAR_REAL_TIME_CANDIDATE",
        "quality": "Cloud-masked L2A required",
        "permitted_use": "Verify terms prior to automated redistribution",
        "sensitivity": "PUBLIC",
        "provenance": "NOT_CONNECTED",
        "data_class": "UNAVAILABLE",
        "ingestion_status": "CANDIDATE_NOT_INGESTED",
        "notes": "Candidate source per PDF 1 Section 7 for vegetation/NDVI & mangrove mapping.",
    },
    {
        "dataset_id": "DS-CAND-NASA-FIRMS",
        "name": "NASA FIRMS Active Fire Detections (MODIS / VIIRS)",
        "publisher": "NASA LANCE / FIRMS",
        "source_url": "https://firms.modaps.eosdis.nasa.gov/api/",
        "licence": "NASA Earthdata Open Data (API MAP_KEY required)",
        "coverage": "Global",
        "crs": "EPSG:4326",
        "resolution": "375m (VIIRS) / 1km (MODIS)",
        "vintage": "Near real-time",
        "freshness": "UNAVAILABLE",
        "quality": "Thermal anomaly only; NOT a verified fire incident",
        "permitted_use": "Alert triage only (human verification required)",
        "sensitivity": "PUBLIC",
        "provenance": "NOT_CONNECTED",
        "data_class": "UNAVAILABLE",
        "ingestion_status": "CANDIDATE_NOT_INGESTED",
        "notes": "Fire detection != verified incident.",
    },
    {
        "dataset_id": "DS-CAND-GMW",
        "name": "Global Mangrove Watch (GMW)",
        "publisher": "Global Mangrove Alliance / Aberystwyth Univ. / JAXA",
        "source_url": "https://www.globalmangrovewatch.org/",
        "licence": "CC BY 4.0 (verify version terms)",
        "coverage": "Global coastal tropics/subtropics",
        "crs": "EPSG:4326",
        "resolution": "~25m",
        "vintage": "1996-2020 (check latest release)",
        "freshness": "HISTORICAL",
        "quality": "Global baseline; verify locally before blue-carbon claims",
        "permitted_use": "Baseline screening; not statutory certification",
        "sensitivity": "PUBLIC",
        "provenance": "NOT_CONNECTED",
        "data_class": "UNAVAILABLE",
        "ingestion_status": "CANDIDATE_NOT_INGESTED",
        "notes": "Candidate baseline for Porbandar-coastal belt verification.",
    },
    {
        "dataset_id": "DS-CAND-GBIF",
        "name": "Global Biodiversity Information Facility (GBIF)",
        "publisher": "GBIF Secretariat",
        "source_url": "https://api.gbif.org/v1/",
        "licence": "Dataset-specific (CC0 / CC BY / CC BY-NC — verify per record)",
        "coverage": "Global",
        "crs": "EPSG:4326",
        "resolution": "Point occurrence",
        "vintage": "Continuous",
        "freshness": "UNAVAILABLE",
        "quality": "Occurrence != population abundance; bias-prone",
        "permitted_use": "Restrict sensitive species coordinates",
        "sensitivity": "HIGH_PROTECTED_SPECIES",
        "provenance": "NOT_CONNECTED",
        "data_class": "UNAVAILABLE",
        "ingestion_status": "CANDIDATE_NOT_INGESTED",
        "notes": "Mandatory rule: wildlife occurrence is NOT population abundance.",
    },
    {
        "dataset_id": "DS-CAND-HYDRO-WEATHER",
        "name": "HydroSHEDS / NASA GPM / ERA5 / NASA POWER / IMD / India-WRIS",
        "publisher": "WWF HydroSHEDS, NASA, ECMWF, IMD, MoJS India-WRIS",
        "source_url": "https://www.hydrosheds.org/ | https://power.larc.nasa.gov/ | https://indiawris.gov.in/",
        "licence": "Provider-specific (verify commercial/redistribution terms)",
        "coverage": "Global / India",
        "crs": "EPSG:4326",
        "resolution": "Varies (90m-0.25 deg)",
        "vintage": "UNAVAILABLE",
        "freshness": "UNAVAILABLE",
        "quality": "Pending ingestion & temporal alignment checks",
        "permitted_use": "Hydrology, rainfall, fire-weather & drought baselines",
        "sensitivity": "PUBLIC",
        "provenance": "NOT_CONNECTED",
        "data_class": "UNAVAILABLE",
        "ingestion_status": "CANDIDATE_NOT_INGESTED",
        "notes": "Verify licence, terms, coverage and refresh prior to ingestion.",
    },
    {
        "dataset_id": "DS-CAND-LANDSAT-MODIS-GEDI-GFW-DEM-SOIL",
        "name": "Landsat / MODIS / GEDI / GFW-GLAD / NOAA / SRTM / Copernicus DEM / SoilGrids / ISRO-Bhuvan",
        "publisher": "USGS, NASA, UMD, NOAA, ESA, ISRIC, ISRO/NRSC",
        "source_url": "https://bhuvan.nrsc.gov.in/ | https://glad.earthengine.app/ | https://soilgrids.org/",
        "licence": "Provider-specific (must be verified per product)",
        "coverage": "Global / India",
        "crs": "EPSG:4326 / UTM",
        "resolution": "30m-1km",
        "vintage": "UNAVAILABLE",
        "freshness": "UNAVAILABLE",
        "quality": "NOT_INGESTED",
        "permitted_use": "Pending verification",
        "sensitivity": "PUBLIC",
        "provenance": "NOT_CONNECTED",
        "data_class": "UNAVAILABLE",
        "ingestion_status": "CANDIDATE_NOT_INGESTED",
        "notes": "Registered in catalogue as candidate sources only (zero fake ingestion).",
    },
]


def get_dataset_manifest(data_class: Optional[str] = None) -> Dict[str, Any]:
    items = list(DATASET_MANIFEST)
    if data_class and data_class.strip():
        target = data_class.strip().upper()
        items = [d for d in items if d["data_class"] == target]
    return {
        "contract_version": PROVENANCE_CONTRACT_VERSION,
        "count": len(items),
        "real_ingested_count": sum(1 for d in items if d["data_class"] == "REAL"),
        "unavailable_count": sum(1 for d in items if d["data_class"] == "UNAVAILABLE"),
        "required_fields": [
            "publisher",
            "source_url",
            "licence",
            "coverage",
            "crs",
            "resolution",
            "vintage",
            "freshness",
            "quality",
            "permitted_use",
            "sensitivity",
            "provenance",
        ],
        "datasets": items,
        "timestamp": _utc_now(),
    }


# =============================================================================
# 3. MODEL MANIFEST, CAPABILITY INVENTORY & ROUTING MAP
# =============================================================================

MODEL_MANIFEST: List[Dict[str, Any]] = [
    {
        "model_id": "vana-fire-risk-baseline",
        "version": "1.0.0",
        "owner": "Aman Pal",
        "capability": "predictive_intelligence",
        "domain": "wildfire_risk",
        "method": "Deterministic meteorological fire-weather heuristic (temperature, RH, wind, dry days)",
        "status": "PARTIALLY_VERIFIED",
        "data_class": "PREDICTED",
        "inputs": ["temperature_c", "relative_humidity_pct", "wind_speed_kmh", "dry_days"],
        "data_window": "Caller-supplied observation window",
        "prediction_horizon_days": "1-14 (default 7)",
        "assumptions": ["Static fuel load proxy; no live NASA FIRMS thermal feed connected."],
        "outputs": ["risk_score_0_100", "risk_class", "uncertainty_band"],
        "uncertainty_method": "Symmetric sensitivity band (+/- 12 score points) due to missing local fuel-moisture calibration.",
        "validation_evidence": "Unit-tested deterministic monotonicity; NOT field-calibrated against historical Indian Forest fires.",
        "limitations": ["Heuristic baseline only", "Not a verified fire incident", "Requires IMD/ERA5 & FIRMS integration for operational reliance"],
        "runtime_endpoint": "POST /api/intelligence/predict",
    },
    {
        "model_id": "vana-water-stress-baseline",
        "version": "1.0.0",
        "owner": "Aman Pal",
        "capability": "predictive_intelligence",
        "domain": "water_watersheds",
        "method": "Water-balance deficit indicator (rainfall vs ET0 + soil moisture)",
        "status": "PARTIALLY_VERIFIED",
        "data_class": "PREDICTED",
        "inputs": ["rainfall_mm", "et0_mm", "soil_moisture_index"],
        "data_window": "Caller-supplied period",
        "prediction_horizon_days": "7-30 (default 14)",
        "assumptions": ["Uniform soil texture proxy; catchment routing not yet integrated."],
        "outputs": ["stress_index_0_100", "stress_class", "water_balance_mm"],
        "uncertainty_method": "+/- 10 index points (uncalibrated soil-depth factor).",
        "validation_evidence": "Unit-tested invariants; awaiting HydroSHEDS/India-WRIS calibration.",
        "limitations": ["Advisory screening indicator only", "Not a hydrological runoff model"],
        "runtime_endpoint": "POST /api/intelligence/predict",
    },
    {
        "model_id": "vana-plantation-survival-baseline",
        "version": "1.0.0",
        "owner": "Aman Pal",
        "capability": "predictive_intelligence",
        "domain": "nursery_plantation",
        "method": "Additive drought/suitability survival probability estimator",
        "status": "PARTIALLY_VERIFIED",
        "data_class": "PREDICTED",
        "inputs": ["rainfall_mm", "dry_days", "soil_moisture_index", "species_suitability_score"],
        "data_window": "Post-planting seasonal window",
        "prediction_horizon_days": "30-365 (default 90)",
        "assumptions": ["Excludes grazing, pests, wildfire and maintenance mortality unless supplied."],
        "outputs": ["estimated_survival_pct", "survival_range_low_high"],
        "uncertainty_method": "Wide interval (+/- 15 percentage points).",
        "validation_evidence": "Unit-tested bounds; awaiting plantation plot survival ground truth.",
        "limitations": ["Not a species-specific empirical survival model"],
        "runtime_endpoint": "POST /api/intelligence/predict",
    },
    {
        "model_id": "vana-vegetation-change-indicator",
        "version": "1.0.0",
        "owner": "Aman Pal",
        "capability": "predictive_intelligence",
        "domain": "forest_cover_condition",
        "method": "NDVI delta & annualized change rate",
        "status": "PARTIALLY_VERIFIED",
        "data_class": "PREDICTED",
        "inputs": ["baseline_ndvi", "recent_ndvi", "observation_interval_days"],
        "data_window": "Two explicit NDVI observations",
        "prediction_horizon_days": "30-180 (default 90)",
        "assumptions": ["Linear continuation of recent delta; ignores seasonality unless matched dates supplied."],
        "outputs": ["ndvi_delta", "annualized_delta", "projected_ndvi", "trend_class"],
        "uncertainty_method": "+/- 0.08 NDVI seasonal phenology band.",
        "validation_evidence": "Unit-tested math; Sentinel-2 ingestion pending.",
        "limitations": ["Phenology/cloud contamination can mimic change"],
        "runtime_endpoint": "POST /api/intelligence/predict",
    },
    {
        "model_id": "vana-wildlife-conflict-indicator",
        "version": "1.0.0",
        "owner": "Aman Pal",
        "capability": "predictive_intelligence",
        "domain": "wildlife_biodiversity",
        "method": "Proximity/frequency pressure screening indicator (masks sensitive locations for non-privileged roles)",
        "status": "PARTIALLY_VERIFIED",
        "data_class": "PREDICTED",
        "inputs": ["sightings_count", "corridor_distance_km", "crop_season_factor"],
        "data_window": "Recent reporting window",
        "prediction_horizon_days": "1-30 (default 7)",
        "assumptions": ["Reporting effort assumed constant; wildlife occurrence is NOT population abundance."],
        "outputs": ["conflict_risk_score_0_100", "risk_class", "location_masked"],
        "uncertainty_method": "+/- 15 score points (reporting bias uncertainty).",
        "validation_evidence": "Unit-tested RBAC masking & bounds.",
        "limitations": ["Does NOT estimate animal population abundance", "Not an automated alert dispatch trigger"],
        "runtime_endpoint": "POST /api/intelligence/predict",
    },
    {
        "model_id": "vana-mangrove-change-indicator",
        "version": "1.0.0",
        "owner": "Aman Pal",
        "capability": "predictive_intelligence",
        "domain": "mangroves",
        "method": "Observed area-change rate screening (requires verified mangrove_presence_confirmed)",
        "status": "PARTIALLY_VERIFIED",
        "data_class": "PREDICTED",
        "inputs": ["baseline_area_ha", "current_area_ha", "interval_years", "mangrove_presence_confirmed"],
        "data_window": "Two verified area measurements",
        "prediction_horizon_days": "365",
        "assumptions": ["Requires authoritative extent map; Porbandar does not assume mangroves."],
        "outputs": ["area_delta_ha", "annual_change_pct", "projected_area_ha_1yr"],
        "uncertainty_method": "+/- 8% mapping boundary uncertainty.",
        "validation_evidence": "Unit-tested guard against unverified mangrove presence.",
        "limitations": ["Screening only; does not constitute blue-carbon MRV"],
        "runtime_endpoint": "POST /api/intelligence/predict",
    },
    {
        "model_id": "vana-carbon-stock-estimator",
        "version": "1.0.0",
        "owner": "Aman Pal",
        "capability": "predictive_intelligence",
        "domain": "carbon",
        "method": "IPCC Tier-1 style biomass-to-carbon-stock conversion (CF=0.47, CO2e=44/12)",
        "status": "PARTIALLY_VERIFIED",
        "data_class": "ESTIMATED",
        "inputs": ["biomass_tonnes_per_ha", "area_ha"],
        "data_window": "Single-date stock snapshot",
        "prediction_horizon_days": "0 (stock snapshot, NOT sequestration forecast)",
        "assumptions": ["Default carbon fraction 0.47; species/soil/deadwood pools excluded."],
        "outputs": ["total_biomass_tonnes", "carbon_stock_tC", "co2e_stock_equivalent_tCO2e"],
        "uncertainty_method": "+/- 25% Tier-1 default factor uncertainty.",
        "validation_evidence": "Unit-tested IPCC conversion constants; ZERO sequestration claim.",
        "limitations": ["Carbon stock != sequestration", "Not certified for carbon credits or MRV without repeated plots & audit"],
        "runtime_endpoint": "POST /api/intelligence/predict",
    },
    {
        "model_id": "vana-ttg-scenario-sim",
        "version": "1.0.0",
        "owner": "Aman Pal",
        "capability": "ttg_simulation",
        "domain": "watershed | plantation_restoration | fire_intervention | mangrove_intervention",
        "method": "Deterministic parameterised baseline-vs-intervention scenario calculator",
        "status": "VERIFIED",
        "data_class": "SIMULATED",
        "inputs": ["scenario_type", "study_area_id", "baseline", "intervention"],
        "data_window": "Scenario-defined",
        "prediction_horizon_days": "Scenario-defined (1-10 years)",
        "assumptions": ["Simplified first-order ecological response functions (no spatial raster solver)."],
        "outputs": ["baseline_metrics", "simulated_metrics", "delta", "uncertainty_band"],
        "uncertainty_method": "Explicit low/mid/high scenario envelope.",
        "validation_evidence": "Automated regression tests verifying baseline vs intervention deltas & provenance fields.",
        "limitations": ["Simulation is NOT proof of a future outcome", "Decision support only"],
        "runtime_endpoint": "POST /api/intelligence/simulate",
    },
    {
        "model_id": "vana-ask-conversational-v1",
        "version": "1.0.0",
        "owner": "Aman Pal",
        "capability": "conversational_ai",
        "domain": "multilingual_decision_support (en, hi, mr, gu)",
        "method": "Deterministic intent-routed grounded assistant querying permitted MasterDB/registry/intelligence state",
        "status": "VERIFIED",
        "data_class": "OBSERVED_AND_DERIVED",
        "inputs": ["query", "language", "study_area_id", "authenticated_user_context"],
        "data_window": "Live local DB snapshot at query time",
        "prediction_horizon_days": "0",
        "assumptions": ["No external LLM API key configured; strictly grounded deterministic routing prevents hallucination."],
        "outputs": ["answer", "citations", "intent", "requires_confirmation", "action_executed"],
        "uncertainty_method": "N/A (cites exact DB record or explicit UNAVAILABLE status).",
        "validation_evidence": "Automated tests for en/hi/mr/gu, RBAC masking, and write-action confirmation gate.",
        "limitations": ["Rule/intent grounded rather than open-ended LLM synthesis"],
        "runtime_endpoint": "POST /api/intelligence/chat",
    },
    {
        "model_id": "vaani-vanni-tts-bridge",
        "version": "1.0.0",
        "owner": "Aman Pal (adapter) / Rhugved (integration)",
        "capability": "tts",
        "domain": "voice_synthesis (en, hi, mr; gu pending offline voice)",
        "method": "Tiered offline TTS (XTTS v2 / Kokoro / Meta MMS-TTS / pyttsx3 / Windows SAPI / eSpeak)",
        "status": "PARTIALLY_VERIFIED",
        "data_class": "AI_GENERATED",
        "inputs": ["text", "language", "voice_profile"],
        "data_window": "Per request",
        "prediction_horizon_days": "0",
        "assumptions": ["Local Vanni-TTS Sentinel (:8016) must be running; Gujarati offline voice weights not bundled."],
        "outputs": ["audio/wav", "X-TTS-Engine", "X-TTS-Duration-Seconds"],
        "uncertainty_method": "N/A",
        "validation_evidence": "Unit tests in tests/test_voice_integration.py passing; live Gujarati audio blocked (no voice weights).",
        "limitations": ["Gujarati (gu) TTS voice unavailable in local offline bundle", "Requires live runtime check"],
        "runtime_endpoint": "POST /api/voice/synthesize",
    },
    {
        "model_id": "vaani-stt-transcribe",
        "version": "0.1.0",
        "owner": "Aman Pal",
        "capability": "stt",
        "domain": "speech_to_text (en, hi, mr, gu target)",
        "method": "Drafted contract only — Whisper/ASR engine NOT implemented in Vanni-TTS V1",
        "status": "NOT_IMPLEMENTED",
        "data_class": "UNAVAILABLE",
        "inputs": ["audio_bytes", "language"],
        "data_window": "Per request",
        "prediction_horizon_days": "0",
        "assumptions": ["Fails closed with HTTP 501 until real ASR engine/endpoint is deployed."],
        "outputs": ["transcript", "confidence", "language_detected"],
        "uncertainty_method": "N/A",
        "validation_evidence": "backend/vanni_tts/sentinel/main.py returns 501 NOT IMPLEMENTED.",
        "limitations": ["No STT engine installed in repo/environment"],
        "runtime_endpoint": "POST /api/voice/stt/transcribe",
    },
    {
        "model_id": "vana-ttv-generator",
        "version": "0.1.0",
        "owner": "Aman Pal",
        "capability": "ttv",
        "domain": "explanatory_video_generation",
        "method": "Contract only — no external video generation provider or GPU model configured",
        "status": "BLOCKED",
        "data_class": "AI_GENERATED",
        "inputs": ["prompt", "scenario_run_id", "study_area_id", "duration_seconds"],
        "data_window": "Per request",
        "prediction_horizon_days": "0",
        "assumptions": ["Never presents generated media as field evidence or forecast."],
        "outputs": ["media_url", "generated_label", "watermark_status"],
        "uncertainty_method": "N/A",
        "validation_evidence": "No TTV_PROVIDER_URL / TTV_API_KEY configured; fails closed with HTTP 503 BLOCKED.",
        "limitations": ["Requires approved TTV service/API credentials & compute"],
        "runtime_endpoint": "POST /api/intelligence/ttv/generate",
    },
]


def get_model_manifest() -> Dict[str, Any]:
    return {
        "contract_version": PROVENANCE_CONTRACT_VERSION,
        "owner": "Aman Pal",
        "count": len(MODEL_MANIFEST),
        "models": MODEL_MANIFEST,
        "timestamp": _utc_now(),
    }


def get_capability_inventory() -> Dict[str, Any]:
    """Honest module status matrix covering Task 2 domains & Sprint intelligence layer."""
    modules = [
        {"module": "Forest cover & condition", "status": "PARTIALLY_VERIFIED", "owner": "Pritesh / Aman", "source": "FSI ISFR 2023 MH (EXTRACTED); NDVI baseline model", "notes": "Gujarat not ingested; F04 arithmetic reconciliation pending on Pritesh."},
        {"module": "Wildlife & biodiversity", "status": "PARTIALLY_VERIFIED", "owner": "Aman / Kaushal", "source": "Screening indicator (occurrence != abundance)", "notes": "GBIF/wildlife dataset not ingested; sensitive location masking implemented."},
        {"module": "Anti-poaching & protection", "status": "NOT_IMPLEMENTED", "owner": "Aman / Kaushal", "source": "AGT-ECO-POACH-12 (PLANNED)", "notes": "No acoustic/thermal edge feed connected."},
        {"module": "Wildfire detection, risk & response", "status": "PARTIALLY_VERIFIED", "owner": "Aman", "source": "Meteorological fire-weather heuristic; NASA FIRMS not connected", "notes": "Prediction != confirmed fire incident."},
        {"module": "Nursery & plantation", "status": "PARTIALLY_VERIFIED", "owner": "Aman / Kaushal", "source": "Baseline survival estimator", "notes": "Plot-level plantation survival dataset pending."},
        {"module": "Tribal / MFP economy", "status": "NOT_IMPLEMENTED", "owner": "Kaushal / Aman", "source": "No authoritative scheme/MFP feed ingested", "notes": "CD-01: unverified claims must be restricted/labelled."},
        {"module": "Mangroves & coastal monitoring", "status": "PARTIALLY_VERIFIED", "owner": "Aman / Pritesh", "source": "FSI ISFR 2023 MH mangrove 315.09 km2 (EXTRACTED); change indicator", "notes": "Porbandar mangrove presence NOT assumed; GMW not ingested."},
        {"module": "Water & watersheds", "status": "PARTIALLY_VERIFIED", "owner": "Aman", "source": "Water-balance deficit indicator & watershed TTG scenario", "notes": "HydroSHEDS/India-WRIS/GPM not ingested."},
        {"module": "Carbon & blue-carbon integrity", "status": "PARTIALLY_VERIFIED", "owner": "Aman", "source": "IPCC Tier-1 stock estimator (stock != sequestration)", "notes": "Verified sequestration UNAVAILABLE (no repeated MRV measurements)."},
        {"module": "Restoration planning", "status": "PARTIALLY_VERIFIED", "owner": "Aman", "source": "TTG plantation_restoration & mangrove_intervention simulator", "notes": "Simulated outputs only; not proof of future outcome."},
        {"module": "Field operations", "status": "PARTIALLY_VERIFIED", "owner": "Pritesh / Rhugved", "source": "MasterDB intake & calibration registry", "notes": "F06 device evidence verification; offline browser sync E2E pending."},
        {"module": "Predictive intelligence", "status": "PARTIALLY_VERIFIED", "owner": "Aman Pal", "source": "7 baseline models via POST /api/intelligence/predict", "notes": "Full provenance envelope; uncalibrated heuristics transparently flagged."},
        {"module": "Conversational AI (Ask VANA)", "status": "VERIFIED", "owner": "Aman Pal", "source": "Grounded en/hi/mr/gu assistant via POST /api/intelligence/chat", "notes": "Auth required, RBAC masking, write confirmation gate, citations."},
        {"module": "Text-to-Speech (TTS / Vanni-TTS)", "status": "PARTIALLY_VERIFIED", "owner": "Aman Pal / Rhugved", "source": "POST /api/voice/synthesize -> Vanni-TTS (:8016)", "notes": "en/hi/mr supported in adapter; Gujarati (gu) offline voice weights missing."},
        {"module": "Speech-to-Text (STT)", "status": "NOT_IMPLEMENTED", "owner": "Aman Pal", "source": "POST /api/voice/stt/transcribe (501)", "notes": "Vanni-TTS V1 stub returns 501; no ASR/Whisper engine deployed."},
        {"module": "TTG scenario simulation", "status": "VERIFIED", "owner": "Aman Pal", "source": "POST /api/intelligence/simulate", "notes": "Baseline vs simulated output, run_id, assumptions, uncertainty."},
        {"module": "TTV visual/video generation", "status": "BLOCKED", "owner": "Aman Pal", "source": "POST /api/intelligence/ttv/generate (503)", "notes": "No TTV provider/API credentials/GPU service configured."},
        {"module": "BIQOS contract & provenance adapter", "status": "PARTIALLY_VERIFIED", "owner": "Aman Pal", "source": "backend/biqos_adapter.py & /api/biqos/*", "notes": "Local schema/semantic/alignment checks working; live external BIQOS endpoints upstream-blocked."},
    ]
    counts: Dict[str, int] = {}
    for m in modules:
        counts[m["status"]] = counts.get(m["status"], 0) + 1
    return {
        "contract_version": PROVENANCE_CONTRACT_VERSION,
        "owner": "Aman Pal",
        "doctrine": "Zero-Fabrication & Strict Evidence-Led Status",
        "summary_counts": counts,
        "total_modules": len(modules),
        "modules": modules,
        "timestamp": _utc_now(),
    }


def get_service_contracts() -> Dict[str, Any]:
    """Machine-readable API, event, routing, provenance and safety contracts."""
    return {
        "contract_name": "VANA_INTELLIGENCE_AND_PROVENANCE_CONTRACTS",
        "version": PROVENANCE_CONTRACT_VERSION,
        "owner": "Aman Pal",
        "provenance_envelope_required_fields": [
            "trace_id",
            "run_id",
            "data_class",
            "model_id",
            "model_version",
            "owner",
            "inputs",
            "data_window",
            "horizon_days",
            "assumptions",
            "output",
            "uncertainty",
            "validation_evidence",
            "limitations",
            "source_provenance",
            "timestamp",
        ],
        "allowed_data_classes": [
            "OBSERVED",
            "PREDICTED",
            "SIMULATED",
            "ESTIMATED",
            "AI_GENERATED",
            "HISTORICAL",
            "SYNTHETIC",
            "UNAVAILABLE",
        ],
        "non_interchangeability_rules": [
            "Observed != Predicted != Simulated != AI-generated",
            "Carbon stock is NOT sequestration",
            "Wildlife occurrence is NOT population abundance",
            "Fire detection is NOT a verified incident",
            "Prediction is NOT a confirmed event",
            "Simulation is NOT proof of a future outcome",
            "Generated video/media is NOT field evidence",
        ],
        "api_routes": {
            "GET /api/intelligence/inventory": {"auth": False, "purpose": "Honest capability/service status matrix"},
            "GET /api/intelligence/contracts": {"auth": False, "purpose": "API, event, routing & provenance contracts"},
            "GET /api/intelligence/models": {"auth": False, "purpose": "Model manifest registry"},
            "GET /api/intelligence/study-areas": {"auth": False, "purpose": "4 Gujarat pilot areas + 3 Maharashtra zones"},
            "GET /api/intelligence/datasets": {"auth": False, "purpose": "Dataset manifest & source register"},
            "GET /api/intelligence/carbon-mangrove": {"auth": False, "purpose": "Carbon & mangrove integrity readiness"},
            "POST /api/intelligence/predict": {"auth": True, "purpose": "Run baseline predictive model with full provenance"},
            "POST /api/intelligence/simulate": {"auth": True, "purpose": "Run TTG baseline-vs-scenario simulation"},
            "POST /api/intelligence/chat": {"auth": True, "purpose": "Authenticated Ask VANA conversational AI (en/hi/mr/gu)"},
            "POST /api/intelligence/voice-query": {"auth": True, "purpose": "End-to-end voice query trace (STT->Data->TTS)"},
            "POST /api/intelligence/ttv/generate": {"auth": True, "purpose": "TTV generation contract (BLOCKED when no provider)"},
            "GET /api/voice/stt/health": {"auth": False, "purpose": "STT readiness probe"},
            "POST /api/voice/stt/transcribe": {"auth": True, "purpose": "STT transcription (501 NOT_IMPLEMENTED until ASR live)"},
            "GET /api/biqos/manifest": {"auth": False, "purpose": "BIQOS capability discovery manifest"},
            "POST /api/biqos/validate": {"auth": False, "purpose": "MDU schema/semantics/provenance validation"},
            "POST /api/biqos/alignment/check": {"auth": False, "purpose": "Cross-product CRS/time/licence/provenance check"},
            "GET /api/biqos/consumer-output/{area_id}": {"auth": True, "purpose": "Versioned ecological export for BharatMala/NICAI"},
            "GET /api/biqos/hydrology-context-contract": {"auth": False, "purpose": "Inbound hydrology/coastal context contract"},
        },
        "event_contracts": [
            {
                "event_type": "intelligence.prediction.generated",
                "version": "1.0.0",
                "payload_fields": ["trace_id", "run_id", "model_id", "model_version", "data_class", "study_area_id", "timestamp", "input_sha256"],
            },
            {
                "event_type": "intelligence.simulation.completed",
                "version": "1.0.0",
                "payload_fields": ["trace_id", "run_id", "scenario_type", "study_area_id", "data_class", "timestamp", "input_sha256"],
            },
            {
                "event_type": "intelligence.conversation.answered",
                "version": "1.0.0",
                "payload_fields": ["trace_id", "conversation_id", "language", "intent", "user_role", "requires_confirmation", "action_executed", "timestamp"],
            },
            {
                "event_type": "intelligence.ttv.blocked",
                "version": "1.0.0",
                "payload_fields": ["trace_id", "status", "blocker_reason", "timestamp"],
            },
        ],
        "routing_table": {
            "predictive": {"service": "backend/intelligence_service.py:run_prediction", "mode": "LOCAL_BASELINE_HEURISTIC", "failover": "FAIL_CLOSED_400_ON_MISSING_INPUT"},
            "ttg_simulation": {"service": "backend/intelligence_service.py:run_ttg_simulation", "mode": "LOCAL_DETERMINISTIC_SIMULATOR", "failover": "FAIL_CLOSED_400_ON_INVALID_SCENARIO"},
            "conversational": {"service": "backend/intelligence_service.py:handle_conversation", "mode": "GROUNDED_INTENT_ROUTER", "failover": "CITE_UNAVAILABLE_NEVER_HALLUCINATE"},
            "tts": {"service": "backend/voice_adapter.py -> Vanni-TTS :8016", "mode": "EXTERNAL_LOCAL_SIDECAR", "failover": "503_OR_422_BROWSER_FALLBACK"},
            "stt": {"service": "backend/voice_adapter.py -> Vanni-TTS /v1/stt/transcribe", "mode": "NOT_IMPLEMENTED", "failover": "501_EXPLICIT_NOT_IMPLEMENTED"},
            "ttv": {"service": "TTV_PROVIDER_URL (unset)", "mode": "BLOCKED", "failover": "503_EXPLICIT_BLOCKED"},
            "biqos_contract": {"service": "backend/biqos_adapter.py", "mode": "LOCAL_VALIDATOR_AND_EXPORT", "failover": "FAIL_CLOSED_400_403_409_503"},
        },
        "timestamp": _utc_now(),
    }


# =============================================================================
# 4. CARBON & MANGROVE INTEGRITY WORKFLOW READINESS (PDF 2 Sec 7)
# =============================================================================

def get_carbon_mangrove_readiness(study_area_id: Optional[str] = None) -> Dict[str, Any]:
    area_id = (study_area_id or "GJ-PORBANDAR-COAST").strip()
    area = STUDY_AREAS.get(area_id)
    if not area:
        raise ValueError(f"Unknown study_area_id '{area_id}'. Valid IDs: {sorted(STUDY_AREAS.keys())}")

    fsi_mh = _load_fsi_mh_reference()
    is_mh = area["state"] == "Maharashtra"
    is_tc = area_id == "TC-Z03-F02"

    measured: Dict[str, Any] = {}
    estimated: Dict[str, Any] = {}
    simulated: Dict[str, Any] = {}
    unavailable: List[str] = [
        "verified_carbon_sequestration_rate_tCO2e_per_yr (requires repeated multi-year measurements & MRV)",
        "soil_organic_carbon_plot_measurements",
        "species_level_growth_curves",
    ]

    if is_mh and fsi_mh:
        measured["fsi_isfr_2023_state_forest_cover_km2"] = {
            "value": fsi_mh["forest_cover_area_km2"],
            "unit": fsi_mh["unit"],
            "quality_status": fsi_mh["quality_status"],
            "geography_level": "STATE (Maharashtra, not zone-specific)",
            "provenance": fsi_mh["provenance_reference"],
        }
        measured["fsi_isfr_2023_state_mangrove_cover_km2"] = {
            "value": fsi_mh["mangrove_area_km2"],
            "unit": fsi_mh["unit"],
            "quality_status": fsi_mh["quality_status"],
            "geography_level": "STATE (Maharashtra, not zone-specific)",
            "provenance": fsi_mh["provenance_reference"],
        }
    else:
        unavailable.append("authoritative_forest_cover_baseline")
        unavailable.append("authoritative_mangrove_extent_map")

    if is_tc:
        estimated["reference_canopy_density"] = {
            "value": 0.65,
            "source": "nagarpranali_adapter.py reference envelope",
            "status": "STATIC_ENVELOPE_ESTIMATE",
        }

    simulated["note"] = "Run POST /api/intelligence/simulate with scenario_type='mangrove_intervention' for simulated outputs."

    return {
        "trace_id": _new_trace_id("VANA-CM"),
        "study_area_id": area_id,
        "study_area_name": area["name"],
        "state": area["state"],
        "mangrove_presence_assumed": area["mangrove_presence_assumed"],
        "carbon_stock_is_not_sequestration": True,
        "verified_sequestration_claimed": False,
        "carbon_workflow": [
            {"stage": 1, "name": "geographic_baseline", "status": "PARTIAL" if is_mh else "UNAVAILABLE"},
            {"stage": 2, "name": "ecosystem_species_inventory", "status": "UNAVAILABLE"},
            {"stage": 3, "name": "restoration_growth_evidence", "status": "UNAVAILABLE"},
            {"stage": 4, "name": "biomass_method", "status": "METHOD_READY_TIER1_ONLY"},
            {"stage": 5, "name": "carbon_stock_estimate", "status": "READY_ON_EXPLICIT_INPUT"},
            {"stage": 6, "name": "time_series_comparison", "status": "UNAVAILABLE"},
            {"stage": 7, "name": "mrv_evidence", "status": "UNAVAILABLE"},
        ],
        "mangrove_workflow": [
            {"stage": 1, "name": "authoritative_extent_map", "status": "STATE_LEVEL_EXTRACTED" if is_mh else "UNAVAILABLE"},
            {"stage": 2, "name": "restoration_locations", "status": "UNAVAILABLE"},
            {"stage": 3, "name": "species_survival_observations", "status": "UNAVAILABLE"},
            {"stage": 4, "name": "degradation_encroachment", "status": "UNAVAILABLE"},
            {"stage": 5, "name": "environmental_context", "status": "PARTIAL_ENVELOPE_ONLY" if is_mh else "UNAVAILABLE"},
            {"stage": 6, "name": "blue_carbon_baseline_readiness", "status": "NOT_READY_MISSING_EXTENT_AND_SOC"},
            {"stage": 7, "name": "historical_evidence", "status": "STATE_LEVEL_ONLY" if is_mh else "UNAVAILABLE"},
        ],
        "values": {
            "measured": measured,
            "estimated": estimated,
            "simulated": simulated,
            "unavailable": unavailable,
        },
        "disclaimer": (
            "Carbon stock is NOT sequestration. Do not assume mangroves exist at every coastal pilot location. "
            "No verified sequestration claim is made without repeated field measurements and MRV evidence."
        ),
        "timestamp": _utc_now(),
    }


# =============================================================================
# 5. PREDICTIVE INTELLIGENCE WORKFLOW (T04)
# =============================================================================

def _clamp(val: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, val))


def _require_number(inputs: Dict[str, Any], key: str, lo: float, hi: float) -> float:
    if key not in inputs or inputs[key] is None:
        raise ValueError(f"Missing required numeric input '{key}'.")
    try:
        val = float(inputs[key])
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Input '{key}' must be numeric.") from exc
    if not (lo <= val <= hi):
        raise ValueError(f"Input '{key}'={val} out of valid range [{lo}, {hi}].")
    return val


def run_prediction(
    prediction_type: str,
    inputs: Dict[str, Any],
    study_area_id: Optional[str] = None,
    horizon_days: Optional[int] = None,
    user_role: str = "FIELD_AGENT",
    data_window: Optional[str] = None,
) -> Dict[str, Any]:
    """Execute a transparent, input-validated baseline prediction with full provenance."""
    ptype = (prediction_type or "").strip().lower()
    if study_area_id and study_area_id not in STUDY_AREAS:
        raise ValueError(f"Unknown study_area_id '{study_area_id}'.")
    area_id = study_area_id or "UNSPECIFIED"
    role_upper = (user_role or "FIELD_AGENT").strip().upper()
    is_privileged = role_upper in PRIVILEGED_SENSITIVE_ROLES

    trace_id = _new_trace_id("VANA-PRED")
    run_id = _new_run_id("PRED")
    now_iso = _utc_now()
    sanitized_inputs = dict(inputs or {})

    if ptype == "fire_risk":
        temp = _require_number(sanitized_inputs, "temperature_c", -10.0, 60.0)
        rh = _require_number(sanitized_inputs, "relative_humidity_pct", 0.0, 100.0)
        wind = _require_number(sanitized_inputs, "wind_speed_kmh", 0.0, 150.0)
        dry_days = _require_number(sanitized_inputs, "dry_days", 0.0, 365.0)
        score = _clamp(
            0.35 * _clamp((temp - 15.0) / 30.0, 0, 1) * 100
            + 0.30 * _clamp((100.0 - rh) / 100.0, 0, 1) * 100
            + 0.20 * _clamp(wind / 50.0, 0, 1) * 100
            + 0.15 * _clamp(dry_days / 30.0, 0, 1) * 100,
            0.0,
            100.0,
        )
        risk_class = "CRITICAL" if score >= 75 else ("HIGH" if score >= 55 else ("MODERATE" if score >= 35 else "LOW"))
        model_id = "vana-fire-risk-baseline"
        horizon = int(horizon_days or 7)
        output = {
            "risk_score_0_100": round(score, 2),
            "risk_class": risk_class,
            "prediction_is_confirmed_event": False,
            "fire_detection_is_verified_incident": False,
        }
        uncertainty = {"lower": round(_clamp(score - 12, 0, 100), 2), "upper": round(_clamp(score + 12, 0, 100), 2), "half_width": 12.0, "unit": "score_points"}
        assumptions = ["Meteorological proxy only; fuel load & ignition probability excluded.", "No live NASA FIRMS thermal anomaly feed connected."]
        limitations = ["Uncalibrated heuristic baseline", "Requires field verification before operational dispatch"]
        data_class = "PREDICTED"

    elif ptype == "water_stress":
        rainfall = _require_number(sanitized_inputs, "rainfall_mm", 0.0, 2000.0)
        et0 = _require_number(sanitized_inputs, "et0_mm", 0.0, 500.0)
        sm = _require_number(sanitized_inputs, "soil_moisture_index", 0.0, 1.0)
        balance = rainfall - et0
        deficit_norm = _clamp((et0 - rainfall) / max(et0, 1.0), 0.0, 1.0)
        stress = _clamp(60.0 * deficit_norm + 40.0 * (1.0 - sm), 0.0, 100.0)
        stress_class = "SEVERE" if stress >= 70 else ("HIGH" if stress >= 50 else ("MODERATE" if stress >= 25 else "LOW"))
        model_id = "vana-water-stress-baseline"
        horizon = int(horizon_days or 14)
        output = {
            "stress_index_0_100": round(stress, 2),
            "stress_class": stress_class,
            "water_balance_mm": round(balance, 2),
        }
        uncertainty = {"lower": round(_clamp(stress - 10, 0, 100), 2), "upper": round(_clamp(stress + 10, 0, 100), 2), "half_width": 10.0, "unit": "index_points"}
        assumptions = ["Uniform soil depth proxy; runoff & groundwater recharge excluded."]
        limitations = ["Screening indicator only; not a calibrated catchment hydrology model"]
        data_class = "PREDICTED"

    elif ptype == "plantation_survival":
        rainfall = _require_number(sanitized_inputs, "rainfall_mm", 0.0, 3000.0)
        dry_days = _require_number(sanitized_inputs, "dry_days", 0.0, 365.0)
        sm = _require_number(sanitized_inputs, "soil_moisture_index", 0.0, 1.0)
        suitability = _require_number(sanitized_inputs, "species_suitability_score", 0.0, 1.0)
        survival = _clamp(
            15.0
            + 30.0 * suitability
            + 25.0 * sm
            + 20.0 * _clamp(rainfall / 600.0, 0, 1)
            - 25.0 * _clamp(dry_days / 60.0, 0, 1),
            5.0,
            95.0,
        )
        model_id = "vana-plantation-survival-baseline"
        horizon = int(horizon_days or 90)
        output = {
            "estimated_survival_pct": round(survival, 1),
            "survival_band": "HIGH" if survival >= 75 else ("MODERATE" if survival >= 50 else "LOW"),
        }
        uncertainty = {"lower": round(_clamp(survival - 15, 0, 100), 1), "upper": round(_clamp(survival + 15, 0, 100), 1), "half_width": 15.0, "unit": "percent"}
        assumptions = ["Assumes standard watering/protection; excludes pest, grazing, and fire loss."]
        limitations = ["Not calibrated on Gujarat/Maharashtra plot-level survival surveys"]
        data_class = "PREDICTED"

    elif ptype == "vegetation_change":
        b_ndvi = _require_number(sanitized_inputs, "baseline_ndvi", -1.0, 1.0)
        r_ndvi = _require_number(sanitized_inputs, "recent_ndvi", -1.0, 1.0)
        days = _require_number(sanitized_inputs, "observation_interval_days", 1.0, 3650.0)
        delta = r_ndvi - b_ndvi
        annualized = delta * (365.0 / days)
        horizon = int(horizon_days or 90)
        projected = _clamp(r_ndvi + annualized * (horizon / 365.0), -1.0, 1.0)
        trend_class = "GAIN_INDICATED" if delta > 0.05 else ("DECLINE_INDICATED" if delta < -0.05 else "STABLE_WITHIN_NOISE")
        model_id = "vana-vegetation-change-indicator"
        output = {
            "ndvi_delta": round(delta, 4),
            "annualized_delta": round(annualized, 4),
            "projected_ndvi": round(projected, 4),
            "trend_class": trend_class,
        }
        uncertainty = {"lower": round(_clamp(projected - 0.08, -1, 1), 4), "upper": round(_clamp(projected + 0.08, -1, 1), 4), "half_width": 0.08, "unit": "ndvi"}
        assumptions = ["Linear projection; seasonal phenology effects not removed."]
        limitations = ["Cloud/shadow artifacts can distort NDVI; Sentinel-2 feed not yet connected"]
        data_class = "PREDICTED"

    elif ptype == "wildlife_conflict_risk":
        sightings = _require_number(sanitized_inputs, "sightings_count", 0.0, 10000.0)
        distance_km = _require_number(sanitized_inputs, "corridor_distance_km", 0.0, 500.0)
        crop_factor = _require_number(sanitized_inputs, "crop_season_factor", 0.0, 1.0)
        score = _clamp(
            45.0 * _clamp(sightings / 10.0, 0, 1)
            + 35.0 * _clamp(1.0 - (distance_km / 20.0), 0, 1)
            + 20.0 * crop_factor,
            0.0,
            100.0,
        )
        risk_class = "HIGH" if score >= 65 else ("MODERATE" if score >= 35 else "LOW")
        location_masked = False
        if not is_privileged and any(k in sanitized_inputs for k in ("latitude", "longitude", "lat", "lon")):
            for k in ("latitude", "longitude", "lat", "lon"):
                if k in sanitized_inputs:
                    sanitized_inputs[k] = "MASKED_SENSITIVE_SPECIES_LOCATION"
            location_masked = True
        model_id = "vana-wildlife-conflict-indicator"
        horizon = int(horizon_days or 7)
        output = {
            "conflict_risk_score_0_100": round(score, 2),
            "risk_class": risk_class,
            "occurrence_is_not_abundance": True,
            "location_masked": location_masked,
        }
        uncertainty = {"lower": round(_clamp(score - 15, 0, 100), 2), "upper": round(_clamp(score + 15, 0, 100), 2), "half_width": 15.0, "unit": "score_points"}
        assumptions = ["Reporting effort assumed constant; sightings != population abundance."]
        limitations = ["Sensitive species coordinates masked for non-privileged roles", "Advisory only; human officer retains response authority"]
        data_class = "PREDICTED"

    elif ptype == "mangrove_change":
        confirmed = bool(sanitized_inputs.get("mangrove_presence_confirmed", False))
        if area_id == "GJ-PORBANDAR-COAST" and not confirmed:
            raise ValueError(
                "Mangrove presence is not assumed at Porbandar-coastal belt. "
                "Provide authoritative verification (mangrove_presence_confirmed=true) or use carbon-mangrove readiness endpoint."
            )
        base_ha = _require_number(sanitized_inputs, "baseline_area_ha", 0.0, 10_000_000.0)
        curr_ha = _require_number(sanitized_inputs, "current_area_ha", 0.0, 10_000_000.0)
        years = _require_number(sanitized_inputs, "interval_years", 0.1, 100.0)
        delta_ha = curr_ha - base_ha
        annual_pct = ((delta_ha / base_ha) / years * 100.0) if base_ha > 0 else 0.0
        projected_1yr = max(0.0, curr_ha + (delta_ha / years))
        model_id = "vana-mangrove-change-indicator"
        horizon = int(horizon_days or 365)
        output = {
            "area_delta_ha": round(delta_ha, 2),
            "annual_change_pct": round(annual_pct, 3),
            "projected_area_ha_1yr": round(projected_1yr, 2),
            "mangrove_presence_confirmed": confirmed,
        }
        margin = round(abs(projected_1yr) * 0.08, 2)
        uncertainty = {"lower": round(max(0.0, projected_1yr - margin), 2), "upper": round(projected_1yr + margin, 2), "half_width": margin, "unit": "ha"}
        assumptions = ["Linear annual change continuation from two explicit measurements."]
        limitations = ["Not a blue-carbon MRV estimate", "Requires authoritative satellite/field extent validation"]
        data_class = "PREDICTED"

    elif ptype == "carbon_scenario":
        biomass_t_ha = _require_number(sanitized_inputs, "biomass_tonnes_per_ha", 0.0, 2000.0)
        area_ha = _require_number(sanitized_inputs, "area_ha", 0.0, 10_000_000.0)
        total_biomass = biomass_t_ha * area_ha
        carbon_stock_tc = total_biomass * 0.47
        co2e_stock = carbon_stock_tc * (44.0 / 12.0)
        model_id = "vana-carbon-stock-estimator"
        horizon = 0
        output = {
            "total_biomass_tonnes": round(total_biomass, 2),
            "carbon_stock_tC": round(carbon_stock_tc, 2),
            "co2e_stock_equivalent_tCO2e": round(co2e_stock, 2),
            "carbon_stock_is_not_sequestration": True,
            "verified_sequestration_claimed": False,
        }
        margin = round(co2e_stock * 0.25, 2)
        uncertainty = {"lower": round(max(0.0, co2e_stock - margin), 2), "upper": round(co2e_stock + margin, 2), "half_width": margin, "unit": "tCO2e_stock"}
        assumptions = ["IPCC Tier-1 default carbon fraction = 0.47; CO2/C ratio = 44/12.", "Excludes soil organic carbon & deadwood pools unless modeled separately."]
        limitations = ["Single-date carbon stock estimate ONLY — NOT sequestration", "Not certified for carbon credits/MRV"]
        data_class = "ESTIMATED"

    else:
        raise ValueError(
            f"Unsupported prediction_type '{prediction_type}'. "
            "Valid types: fire_risk, water_stress, plantation_survival, vegetation_change, "
            "wildlife_conflict_risk, mangrove_change, carbon_scenario."
        )

    return {
        "prediction_id": f"PRED-{uuid.uuid4().hex[:10].upper()}",
        "trace_id": trace_id,
        "run_id": run_id,
        "prediction_type": ptype,
        "study_area_id": area_id,
        "data_class": data_class,
        "is_confirmed_event": False,
        "decision_support_only": True,
        "officer_retains_authority": True,
        "model_id": model_id,
        "model_version": INTELLIGENCE_VERSION,
        "owner": "Aman Pal",
        "data_window": data_window or "caller_supplied_inputs",
        "horizon_days": horizon,
        "inputs": sanitized_inputs,
        "input_sha256": _fingerprint(sanitized_inputs),
        "assumptions": assumptions,
        "output": output,
        "uncertainty": uncertainty,
        "validation_evidence": "UNVALIDATED_BASELINE_HEURISTIC (deterministic math unit-tested; field calibration pending)",
        "limitations": limitations,
        "source_provenance": {
            "source_type": "USER_SUPPLIED_PARAMETERS",
            "live_telemetry_connected": False,
            "requested_by_role": role_upper,
        },
        "timestamp": now_iso,
    }


# =============================================================================
# 6. TTG BASELINE-VS-SCENARIO SIMULATION ENGINE (T06 + PDF 1 Day 3)
# =============================================================================

_SIMULATION_HISTORY: List[Dict[str, Any]] = []


def run_ttg_simulation(
    scenario_type: str,
    baseline: Dict[str, Any],
    intervention: Dict[str, Any],
    study_area_id: Optional[str] = None,
    user_role: str = "FOREST_OFFICER",
) -> Dict[str, Any]:
    """Execute a parameterised baseline-vs-scenario TTG simulation with full provenance."""
    stype = (scenario_type or "").strip().lower()
    if study_area_id and study_area_id not in STUDY_AREAS:
        raise ValueError(f"Unknown study_area_id '{study_area_id}'.")
    area_id = study_area_id or "GJ-KUTCH"

    base = dict(baseline or {})
    interv = dict(intervention or {})
    trace_id = _new_trace_id("VANA-TTG")
    run_id = _new_run_id("TTG")
    now_iso = _utc_now()

    if stype == "watershed":
        rain = _require_number(base, "rainfall_mm", 50.0, 4000.0)
        area_ha = _require_number(base, "catchment_area_ha", 1.0, 1_000_000.0)
        base_runoff_coeff = _require_number(base, "runoff_coefficient", 0.05, 0.95)
        check_dams = _require_number(interv, "check_dam_count", 0.0, 5000.0)
        veg_gain_pct = _require_number(interv, "vegetation_cover_gain_pct", 0.0, 60.0)

        sim_runoff_coeff = _clamp(base_runoff_coeff - (0.004 * check_dams) - (0.003 * veg_gain_pct), 0.05, base_runoff_coeff)
        # 1 mm rain over 1 ha = 10 m3 water
        base_runoff_m3 = rain * area_ha * 10.0 * base_runoff_coeff
        sim_runoff_m3 = rain * area_ha * 10.0 * sim_runoff_coeff
        recharge_gain_m3 = base_runoff_m3 - sim_runoff_m3
        baseline_metrics = {"runoff_coefficient": round(base_runoff_coeff, 3), "surface_runoff_m3": round(base_runoff_m3, 1)}
        simulated_metrics = {"runoff_coefficient": round(sim_runoff_coeff, 3), "surface_runoff_m3": round(sim_runoff_m3, 1), "estimated_infiltration_gain_m3": round(recharge_gain_m3, 1)}
        delta = {"surface_runoff_m3_delta": round(sim_runoff_m3 - base_runoff_m3, 1), "infiltration_gain_m3": round(recharge_gain_m3, 1)}
        assumptions = ["First-order rational runoff reduction proxy.", "Assumes maintained structures without siltation."]
        uncertainty_pct = 20.0

    elif stype == "plantation_restoration":
        area_ha = _require_number(base, "area_ha", 1.0, 500_000.0)
        base_survival = _require_number(base, "baseline_survival_pct", 5.0, 95.0)
        trees_per_ha = _require_number(base, "trees_per_ha", 10.0, 5000.0)
        irrigation_boost = _require_number(interv, "soil_moisture_support_pct", 0.0, 30.0)
        protection_boost = _require_number(interv, "protection_fencing_boost_pct", 0.0, 20.0)

        sim_survival = _clamp(base_survival + irrigation_boost + protection_boost, base_survival, 95.0)
        base_survivors = area_ha * trees_per_ha * (base_survival / 100.0)
        sim_survivors = area_ha * trees_per_ha * (sim_survival / 100.0)
        baseline_metrics = {"survival_pct": round(base_survival, 1), "estimated_surviving_trees": round(base_survivors)}
        simulated_metrics = {"survival_pct": round(sim_survival, 1), "estimated_surviving_trees": round(sim_survivors)}
        delta = {"survival_pct_delta": round(sim_survival - base_survival, 1), "additional_surviving_trees": round(sim_survivors - base_survivors)}
        assumptions = ["Additive survival uplift proxy; excludes extreme drought/fire shocks."]
        uncertainty_pct = 18.0

    elif stype == "fire_intervention":
        base_risk = _require_number(base, "baseline_fire_risk_score", 0.0, 100.0)
        fireline_km = _require_number(interv, "fireline_clearance_km", 0.0, 5000.0)
        patrol_teams = _require_number(interv, "patrol_team_count", 0.0, 500.0)
        fuel_reduction_pct = _require_number(interv, "fuel_load_reduction_pct", 0.0, 80.0)

        reduction = _clamp(0.45 * fuel_reduction_pct + 0.25 * min(fireline_km, 100.0) + 0.6 * min(patrol_teams, 30.0), 0.0, 65.0)
        sim_risk = _clamp(base_risk * (1.0 - reduction / 100.0), 0.0, 100.0)
        baseline_metrics = {"fire_risk_score": round(base_risk, 2)}
        simulated_metrics = {"fire_risk_score": round(sim_risk, 2), "relative_risk_reduction_pct": round(reduction, 1)}
        delta = {"fire_risk_score_delta": round(sim_risk - base_risk, 2)}
        assumptions = ["Relative risk reduction proxy; does not simulate spatial fire spread fronts."]
        uncertainty_pct = 22.0

    elif stype == "mangrove_intervention":
        base_ha = _require_number(base, "baseline_mangrove_ha", 0.0, 500_000.0)
        restore_ha = _require_number(interv, "restoration_area_ha", 0.0, 100_000.0)
        survival_pct = _require_number(interv, "expected_survival_pct", 5.0, 95.0)
        biomass_t_ha = _require_number(base, "assumed_biomass_t_ha", 0.0, 600.0)

        added_ha = restore_ha * (survival_pct / 100.0)
        sim_ha = base_ha + added_ha
        base_stock_tco2e = base_ha * biomass_t_ha * 0.47 * (44.0 / 12.0)
        sim_stock_tco2e = sim_ha * biomass_t_ha * 0.47 * (44.0 / 12.0)
        baseline_metrics = {"mangrove_area_ha": round(base_ha, 2), "potential_stock_tCO2e": round(base_stock_tco2e, 1)}
        simulated_metrics = {"mangrove_area_ha": round(sim_ha, 2), "potential_stock_tCO2e": round(sim_stock_tco2e, 1)}
        delta = {"added_effective_area_ha": round(added_ha, 2), "potential_stock_delta_tCO2e": round(sim_stock_tco2e - base_stock_tco2e, 1)}
        assumptions = [
            "Simulated mature-stand potential stock only — NOT verified sequestration or carbon credits.",
            "Requires authoritative coastal extent verification (not assumed at every Porbandar site).",
        ]
        uncertainty_pct = 30.0

    else:
        raise ValueError(
            f"Unsupported scenario_type '{scenario_type}'. "
            "Valid types: watershed, plantation_restoration, fire_intervention, mangrove_intervention."
        )

    record = {
        "run_id": run_id,
        "trace_id": trace_id,
        "model_id": "vana-ttg-scenario-sim",
        "model_version": INTELLIGENCE_VERSION,
        "owner": "Aman Pal",
        "scenario_type": stype,
        "study_area_id": area_id,
        "data_class": "SIMULATED",
        "is_proof_of_future_outcome": False,
        "decision_support_only": True,
        "officer_retains_authority": True,
        "inputs": {"baseline": base, "intervention": interv},
        "input_sha256": _fingerprint({"scenario_type": stype, "study_area_id": area_id, "baseline": base, "intervention": interv}),
        "baseline_output": baseline_metrics,
        "simulated_output": simulated_metrics,
        "delta": delta,
        "uncertainty": {
            "relative_band_pct": uncertainty_pct,
            "note": f"Indicative scenario envelope (+/- {uncertainty_pct:.0f}%). Simulation is NOT proof of a future outcome.",
        },
        "assumptions": assumptions,
        "limitations": [
            "Simplified parametric model (not a spatially explicit raster/CFD simulation)",
            "Simulated results must never be presented as observed or verified field outcomes",
        ],
        "requested_by_role": (user_role or "FOREST_OFFICER").upper(),
        "timestamp": now_iso,
    }
    _SIMULATION_HISTORY.append(record)
    if len(_SIMULATION_HISTORY) > 50:
        del _SIMULATION_HISTORY[0]
    return record


# =============================================================================
# 7. TTV VISUAL/VIDEO GENERATION — HONEST BLOCKER CONTRACT (T07)
# =============================================================================

def request_ttv_generation(
    prompt: str,
    study_area_id: Optional[str] = None,
    scenario_run_id: Optional[str] = None,
    duration_seconds: int = 10,
) -> Dict[str, Any]:
    """
    Fail-closed TTV service bridge. Returns honest BLOCKED status when no real
    video generation provider/credentials are configured (zero mock videos).
    """
    provider_url = (os.getenv("TTV_PROVIDER_URL") or "").strip()
    api_key = (os.getenv("TTV_API_KEY") or "").strip()
    trace_id = _new_trace_id("VANA-TTV")

    if not provider_url or not api_key:
        return {
            "available": False,
            "status": "BLOCKED",
            "http_status": 503,
            "trace_id": trace_id,
            "data_class": "AI_GENERATED",
            "is_field_evidence": False,
            "is_forecast": False,
            "study_area_id": study_area_id,
            "scenario_run_id": scenario_run_id,
            "blocker_reason": (
                "No real Text-to-Video (TTV) generation service or credentials are configured "
                "(missing TTV_PROVIDER_URL and/or TTV_API_KEY). Per Zero-Fabrication rules, "
                "placeholder or mock videos are not emitted."
            ),
            "required_env_vars": ["TTV_PROVIDER_URL", "TTV_API_KEY"],
            "timestamp": _utc_now(),
        }

    return {
        "available": False,
        "status": "NOT_IMPLEMENTED",
        "http_status": 501,
        "trace_id": trace_id,
        "data_class": "AI_GENERATED",
        "is_field_evidence": False,
        "is_forecast": False,
        "study_area_id": study_area_id,
        "scenario_run_id": scenario_run_id,
        "blocker_reason": "TTV provider adapter invocation is pending verified external API contract.",
        "timestamp": _utc_now(),
    }


# =============================================================================
# 8. CONVERSATIONAL AI ("ASK VANA") — MULTILINGUAL en/hi/mr/gu (T05)
# =============================================================================

def _detect_intent(query: str) -> str:
    q = (query or "").strip().lower()
    if any(k in q for k in WRITE_INTENT_KEYWORDS):
        return "write_action_confirmation_required"
    if any(k in q for k in ("carbon", "mangrove", "blue carbon", "sequestration", "कार्बन", "मैंग्रोव", "खारफुटी", "કાર્બન", "મેંગ્રોવ")):
        return "carbon_mangrove_status"
    if any(k in q for k in ("fire", "wildfire", "risk", "forecast", "predict", "आग", "अग्नि", "વનાગ્નિ", "આગાહી")):
        return "prediction_status"
    if any(k in q for k in ("simulat", "ttg", "scenario", "watershed", "परिदृश्य", "અનુકરણ")):
        return "ttg_simulation_info"
    if any(k in q for k in ("video", "ttv", "visual", "वीडियो", "व्हिडिओ", "વિડિયો")):
        return "ttv_status"
    if any(k in q for k in ("voice", "stt", "tts", "speak", "audio", "आवाज", "आवाज़", "અવાજ")):
        return "voice_status"
    if any(k in q for k in ("gir", "porbandar", "kutch", "vadodara", "gujarat", "गुजरात", "ગુજરાત", "ગીર", "કચ્છ", "પોરબંદર", "વડોદરા")):
        return "gujarat_study_area_status"
    if any(k in q for k in ("observation", "record", "masterdb", "forest cover", "अवलोकन", "निरीक्षण", "અવલોકન")):
        return "data_summary"
    return "general_overview"


def handle_conversation(
    query: str,
    user: Dict[str, Any],
    language: Optional[str] = None,
    study_area_id: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Authenticated, role-scoped, grounded Ask VANA conversational handler.
    Supports en / hi / mr / gu. Never hallucinates live Gujarat data or executes
    consequential writes without explicit officer confirmation.
    """
    clean_q = (query or "").strip()
    if not clean_q:
        raise ValueError("Query text cannot be empty.")

    lang = normalize_intelligence_language(language)
    role = str((user or {}).get("role") or "FIELD_AGENT").upper()
    is_privileged = role in PRIVILEGED_SENSITIVE_ROLES
    intent = _detect_intent(clean_q)
    trace_id = _new_trace_id("VANA-CHAT")
    conv_id = f"CHAT-{uuid.uuid4().hex[:10].upper()}"
    db_summary = _query_masterdb_summary()
    fsi_mh = _load_fsi_mh_reference()
    area = STUDY_AREAS.get(study_area_id) if study_area_id else None

    citations: List[Dict[str, Any]] = []
    requires_confirmation = False
    data_class = "OBSERVED_AND_DERIVED"
    freshness_note = "Grounded against local MasterDB & declared manifests at query time."

    if intent == "write_action_confirmation_required":
        requires_confirmation = True
        msg = {
            "en": (
                f"Confirmation required: Conversational AI is read-only and cannot execute write/dispatch actions "
                f"automatically (caller role: {role}). An authorised officer must review evidence and confirm via the governed endpoint."
            ),
            "hi": (
                f"पुष्टि आवश्यक: संवादात्मक AI केवल-पठन है और स्वतः प्रेषण/परिवर्तन नहीं कर सकता (भूमिका: {role})। "
                f"अधिकृत अधिकारी को साक्ष्य देखकर पुष्टि करनी होगी।"
            ),
            "mr": (
                f"पुष्टी आवश्यक: संवादात्मक AI केवळ-वाचन असून स्वयंचलित कार्यवाही करू शकत नाही (भूमिका: {role}). "
                f"अधिकृत अधिकाऱ्याने पुरावे तपासून पुष्टी करणे आवश्यक आहे."
            ),
            "gu": (
                f"પુષ્ટિ જરૂરી: સંવાદાત્મક AI માત્ર વાંચન માટે છે અને આપમેળે કોઈ કાર્ય/ડિસ્પેચ કરી શકતું નથી (ભૂમિકા: {role}). "
                f"અધિકૃત અધિકારીએ પુરાવા તપાસીને પુષ્ટિ કરવી પડશે."
            ),
        }[lang]
        citations.append({"source": "VANA Voice & AI Security Policy", "rule": "confirmation_for_consequential_write_actions"})

    elif intent == "carbon_mangrove_status":
        mh_mangrove = fsi_mh["mangrove_area_km2"] if fsi_mh else "UNAVAILABLE"
        msg = {
            "en": (
                f"Maharashtra FSI ISFR 2023 extracted mangrove cover: {mh_mangrove} km2 (STATE-level, EXTRACTED). "
                f"Gujarat coastal sites (e.g., Porbandar) do NOT assume mangrove presence without an authoritative extent map. "
                f"Carbon stock is NOT sequestration; verified sequestration is UNAVAILABLE."
            ),
            "hi": (
                f"महाराष्ट्र FSI ISFR 2023 मैंग्रोव आवरण (निष्कर्षित): {mh_mangrove} वर्ग किमी। "
                f"पोरबंदर सहित गुजरात तटीय क्षेत्रों में प्रामाणिक मानचित्र के बिना मैंग्रोव की उपस्थिति मानकर नहीं चला जाता। "
                f"कार्बन स्टॉक, सेक्वेस्ट्रेशन नहीं है; सत्यापित सेक्वेस्ट्रेशन उपलब्ध नहीं है।"
            ),
            "mr": (
                f"महाराष्ट्र FSI ISFR 2023 खारफुटी क्षेत्र (निष्कर्षित): {mh_mangrove} चौ.किमी. "
                f"पोरबंदरसारख्या गुजरात किनारी भागात अधिकृत नकाशाशिवाय खारफुटी गृहीत धरली जात नाही. "
                f"कार्बन साठा म्हणजे सेक्वेस्ट्रेशन नाही; प्रमाणित सेक्वेस्ट्रेशन उपलब्ध नाही."
            ),
            "gu": (
                f"મહારાષ્ટ્ર FSI ISFR 2023 મેંગ્રોવ વિસ્તાર (EXTRACTED): {mh_mangrove} ચો.કિમી. "
                f"પોરબંદર જેવા ગુજરાતના દરિયાકાંઠાના સ્થળોએ અધિકૃત નકશા વિના મેંગ્રોવ હોવાનું માનવામાં આવતું નથી. "
                f"કાર્બન સ્ટોક એ સિક્વેસ્ટ્રેશન નથી; ચકાસાયેલ સિક્વેસ્ટ્રેશન ઉપલબ્ધ નથી."
            ),
        }[lang]
        if fsi_mh:
            citations.append({"source": "FSI ISFR 2023", "ref": fsi_mh["provenance_reference"], "status": fsi_mh["quality_status"]})
        data_class = "HISTORICAL"

    elif intent == "gujarat_study_area_status":
        target_name = area["name"] if area else "Gir-Junagadh, Porbandar-coastal belt, Kutch, Vadodara / central Gujarat"
        msg = {
            "en": (
                f"Gujarat pilot study areas ({target_name}) are registered in the capability catalogue, "
                f"but authoritative Gujarat datasets are currently UNAVAILABLE (not yet ingested). "
                f"Baseline predictions and TTG scenario simulations can run on explicit caller-supplied inputs."
            ),
            "hi": (
                f"गुजरात पायलट अध्ययन क्षेत्र ({target_name}) सूचीबद्ध हैं, लेकिन प्रामाणिक गुजरात डेटासेट अभी अनुपलब्ध (UNAVAILABLE) हैं। "
                f"आप स्पष्ट इनपुट देकर बेसलाइन पूर्वानुमान और TTG सिमुलेशन चला सकते हैं।"
            ),
            "mr": (
                f"गुजरात पायलट अभ्यास क्षेत्रे ({target_name}) नोंदवलेली आहेत, परंतु अधिकृत गुजरात डेटासेट सध्या अनुपलब्ध (UNAVAILABLE) आहेत. "
                f"दिलेल्या इनपुटवर बेसलाइन अंदाज आणि TTG सिम्युलेशन चालवता येतात."
            ),
            "gu": (
                f"ગુજરાતના પાયલોટ અભ્યાસ વિસ્તારો ({target_name}) સૂચિબદ્ધ છે, પરંતુ અધિકૃત ગુજરાત ડેટાસેટ હાલમાં અનુપલબ્ધ (UNAVAILABLE) છે. "
                f"સ્પષ્ટ ઇનપુટ આપીને બેઝલાઇન આગાહી અને TTG સિમ્યુલેશન ચલાવી શકાય છે."
            ),
        }[lang]
        citations.append({"source": "STUDY_AREAS registry", "data_class": "UNAVAILABLE", "state": "Gujarat"})
        data_class = "UNAVAILABLE"

    elif intent == "ttv_status":
        msg = {
            "en": "TTV (video generation) is currently BLOCKED: no TTV_PROVIDER_URL or TTV_API_KEY is configured. Generated media is never field evidence.",
            "hi": "TTV (वीडियो निर्माण) वर्तमान में अवरुद्ध (BLOCKED) है: कोई TTV सेवा/API कुंजी कॉन्फ़िगर नहीं है। जेनरेटेड मीडिया फ़ील्ड साक्ष्य नहीं है।",
            "mr": "TTV (व्हिडिओ निर्मिती) सध्या अवरुद्ध (BLOCKED) आहे: कोणतीही TTV सेवा/API की कॉन्फिगर केलेली नाही. तयार केलेला व्हिडिओ क्षेत्रीय पुरावा नाही.",
            "gu": "TTV (વિડિયો જનરેશન) હાલમાં અવરોધિત (BLOCKED) છે: કોઈ TTV સેવા/API કી ગોઠવેલ નથી. જનરેટેડ મીડિયા ફિલ્ડ પુરાવો નથી.",
        }[lang]
        citations.append({"source": "POST /api/intelligence/ttv/generate", "status": "BLOCKED"})
        data_class = "UNAVAILABLE"

    elif intent == "voice_status":
        msg = {
            "en": "TTS synthesis is integrated via Vanni-TTS (en, hi, mr). Gujarati (gu) offline TTS voice weights are not bundled yet. STT transcription is NOT IMPLEMENTED (HTTP 501).",
            "hi": "TTS संश्लेषण Vanni-TTS (en, hi, mr) से जुड़ा है। गुजराती (gu) ऑफ़लाइन आवाज़ अभी उपलब्ध नहीं है। STT अभी लागू नहीं है (HTTP 501)।",
            "mr": "TTS संश्लेषण Vanni-TTS (en, hi, mr) शी जोडलेले आहे. गुजराती (gu) ऑफलाइन आवाज सध्या उपलब्ध नाही. STT अद्याप लागू नाही (HTTP 501).",
            "gu": "TTS સંશ્લેષણ Vanni-TTS (en, hi, mr) સાથે જોડાયેલ છે. ગુજરાતી (gu) ઓફલાઇન અવાજ હજુ ઉપલબ્ધ નથી. STT હજુ અમલમાં નથી (HTTP 501).",
        }[lang]
        citations.append({"source": "voice_adapter.py / Vanni-TTS Sentinel", "tts_languages": ["en", "hi", "mr"], "stt_status": "NOT_IMPLEMENTED"})

    elif intent == "prediction_status":
        msg = {
            "en": (
                "7 baseline predictive indicators are available via POST /api/intelligence/predict "
                "(fire_risk, water_stress, plantation_survival, vegetation_change, wildlife_conflict_risk, mangrove_change, carbon_scenario). "
                "Predictions are NOT confirmed events and carry explicit uncertainty bands."
            ),
            "hi": (
                "POST /api/intelligence/predict के माध्यम से 7 बेसलाइन पूर्वानुमान संकेतक उपलब्ध हैं। "
                "पूर्वानुमान पुष्ट घटनाएँ नहीं हैं और अनिश्चितता सीमा के साथ आते हैं।"
            ),
            "mr": (
                "POST /api/intelligence/predict द्वारे 7 बेसलाइन अंदाज निर्देशक उपलब्ध आहेत. "
                "अंदाज म्हणजे निश्चित घटना नव्हे आणि त्यांसह अनिश्चितता मर्यादा दिली जाते."
            ),
            "gu": (
                "POST /api/intelligence/predict દ્વારા 7 બેઝલાઇન આગાહી સૂચકાંકો ઉપલબ્ધ છે. "
                "આગાહી એ પુષ્ટિ થયેલ ઘટના નથી અને તે અનિશ્ચિતતા મર્યાદા સાથે આવે છે."
            ),
        }[lang]
        citations.append({"source": "MODEL_MANIFEST", "endpoint": "POST /api/intelligence/predict"})
        data_class = "PREDICTED"

    elif intent == "ttg_simulation_info":
        msg = {
            "en": (
                "TTG baseline-vs-scenario simulations are executable via POST /api/intelligence/simulate "
                "(watershed, plantation_restoration, fire_intervention, mangrove_intervention). "
                "All outputs are labelled SIMULATED and are not proof of a future outcome."
            ),
            "hi": (
                "TTG बेसलाइन बनाम परिदृश्य सिमुलेशन POST /api/intelligence/simulate पर उपलब्ध हैं। "
                "सभी परिणाम SIMULATED लेबल के साथ आते हैं और भविष्य के परिणाम का प्रमाण नहीं हैं।"
            ),
            "mr": (
                "TTG बेसलाइन विरुद्ध परिदृश्य सिम्युलेशन POST /api/intelligence/simulate वर उपलब्ध आहेत. "
                "सर्व आउटपुट SIMULATED लेबलसह असतात आणि भविष्यातील निकालाचा पुरावा नाहीत."
            ),
            "gu": (
                "TTG બેઝલાઇન વિરુદ્ધ પરિસ્થિતિ સિમ્યુલેશન POST /api/intelligence/simulate પર ઉપલબ્ધ છે. "
                "બધા આઉટપુટ SIMULATED લેબલ સાથે આવે છે અને ભવિષ્યના પરિણામનો પુરાવો નથી."
            ),
        }[lang]
        citations.append({"source": "vana-ttg-scenario-sim", "endpoint": "POST /api/intelligence/simulate"})
        data_class = "SIMULATED"

    else:
        obs_cnt = db_summary["observation_count"]
        fc_cnt = db_summary["official_record_count"]
        cal_cnt = db_summary["calibrated_sensor_count"]
        scope_note = "full role scope" if is_privileged else "public/non-sensitive scope (enforcement & sensitive species coordinates masked)"
        msg = {
            "en": (
                f"VANA Ask Assistant ({role}, {scope_note}): Local MasterDB currently holds {obs_cnt} observation(s), "
                f"{fc_cnt} official forest-cover record(s), and {cal_cnt} verified calibrated sensor(s). "
                f"Ask about fire risk, water stress, Gujarat study areas, carbon/mangroves, TTG simulations, or voice/TTV status."
            ),
            "hi": (
                f"VANA सहायक ({role}): स्थानीय MasterDB में {obs_cnt} अवलोकन, {fc_cnt} आधिकारिक वन रिकॉर्ड, और {cal_cnt} सत्यापित सेंसर हैं। "
                f"आप आग जोखिम, जल तनाव, गुजरात क्षेत्र, कार्बन/मैंग्रोव, TTG सिमुलेशन या आवाज़/TTV स्थिति पूछ सकते हैं।"
            ),
            "mr": (
                f"VANA सहाय्यक ({role}): स्थानिक MasterDB मध्ये {obs_cnt} निरीक्षणे, {fc_cnt} अधिकृत वन नोंदी, आणि {cal_cnt} प्रमाणित सेन्सर आहेत. "
                f"तुम्ही आग धोका, जल ताण, गुजरात क्षेत्र, कार्बन/खारफुटी, TTG सिम्युलेशन किंवा आवाज/TTV स्थिती विचारू शकता."
            ),
            "gu": (
                f"VANA સહાયક ({role}): સ્થાનિક MasterDB માં {obs_cnt} અવલોકન, {fc_cnt} અધિકૃત વન નોંધો, અને {cal_cnt} પ્રમાણિત સેન્સર છે. "
                f"તમે આગનું જોખમ, પાણીની તંગી, ગુજરાત વિસ્તારો, કાર્બન/મેંગ્રોવ, TTG સિમ્યુલેશન અથવા અવાજ/TTV સ્થિતિ પૂછી શકો છો."
            ),
        }[lang]
        citations.append({"source": "MasterDB read-only snapshot", "db_available": db_summary["db_available"], "observation_count": obs_cnt, "official_record_count": fc_cnt})

    return {
        "conversation_id": conv_id,
        "trace_id": trace_id,
        "language": lang,
        "intent": intent,
        "query": clean_q,
        "answer": msg,
        "citations": citations,
        "data_class": data_class,
        "freshness_note": freshness_note,
        "user_role": role,
        "sensitive_data_masked": not is_privileged,
        "requires_confirmation": requires_confirmation,
        "action_executed": False,
        "decision_support_only": True,
        "officer_retains_authority": True,
        "timestamp": _utc_now(),
    }
