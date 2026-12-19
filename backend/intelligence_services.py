"""
VANA Gujarat Live Activation — Phase 3 (H2-H3 BUILD) Intelligence Services
============================================================================
Implements the three data-backed Phase 3 capabilities on top of the existing
MasterDB + Gujarat FSI ISFR 2023 integration:

  1. Gujarat GIS layer catalog (per study area) — honest layer statuses with
     explicit UNAVAILABLE markers for authoritative study-area boundaries,
     weather and hydrology context layers. No boundary geometry is ever
     fabricated here.
  2. Carbon / mangrove baseline readiness views (T08) — separates official
     STATE-LEVEL benchmark measurements from STUDY-AREA-LEVEL readiness stages;
     carbon stock estimates are never invented and mangrove presence is never
     assumed at study-area level.
  3. Data-backed predictive workflow (T04) — a fully documented, reproducible
     linear-trend extrapolation of Gujarat STATE-LEVEL mangrove cover using only
     officially ingested ISFR assessment points, with model manifest, inputs
     provenance, uncertainty and limitations. Output is evidence_class PREDICTED
     and advisory-only.
  4. Parameterised TTG intervention simulation (T06) — transparent arithmetic
     scenario engine over the official STATE-LEVEL mangrove baseline with
     validated operator parameters. Output is evidence_class SIMULATED and is
     never presented as an observed result.

Zero-fabrication invariants enforced by every function in this module:
  - OBSERVED != PREDICTED != SIMULATED != AI_GENERATED != UNAVAILABLE.
  - carbon_stock != carbon_sequestration; mangrove presence never assumed.
  - Missing official baselines degrade to explicit UNAVAILABLE payloads with the
    governing blocker IDs; no stand-in numbers are substituted.
"""

import json
import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

BACKEND_DIR = Path(__file__).resolve().parent
MASTERDB_DIR = BACKEND_DIR / "group1-masterdb"
GUJARAT_MANIFEST_PATH = MASTERDB_DIR / "data" / "gujarat_pilot_manifest.json"
GUJARAT_MANGROVE_SERIES_PATH = MASTERDB_DIR / "data" / "fsi" / "isfr_gujarat_mangrove_series.json"

PHASE3_LABEL = "H2-H3 BUILD"

# Study-area zone codes and survey prefixes follow the Phase 2 MasterDB registry
# (backend/group1-masterdb/api/main.py AUTHORITATIVE_REGION_ORDER /
# SURVEY_PREFIX_TO_REGION). Reference coordinates are the pilot reference
# centroids already published in the frontend geospatial reference registry; they
# are reference points ONLY and never imply confirmed boundaries.
STUDY_AREA_REFERENCE_POINTS = {
    "GJ-GIR": {"zone_id": "GIR-Z01", "lat": 21.1243, "lon": 70.8242, "prefixes": ["GIR"]},
    "GJ-PBR": {"zone_id": "PBR-Z01", "lat": 21.6417, "lon": 69.6293, "prefixes": ["PBR"]},
    "GJ-KUT": {"zone_id": "KUT-Z01", "lat": 23.7337, "lon": 69.8597, "prefixes": ["KUT", "KCH"]},
    "GJ-VAD": {"zone_id": "VAD-Z01", "lat": 22.3072, "lon": 73.1812, "prefixes": ["VAD", "BRD"]},
}

PREDICT_MODEL_ID = "GJ-MANGROVE-TREND-LINEAR-V1"
TTG_MODEL_ID = "GJ-TTG-MANGROVE-RESTORE-ARITHMETIC-V1"
PREDICT_ALLOWED_ROLES = ("ADMIN", "FOREST_OFFICER", "FIELD_AGENT")
TTG_ALLOWED_ROLES = ("ADMIN", "FOREST_OFFICER", "FIELD_AGENT")

STATE_OFFICIAL_DATASET_ID = "DS-FSI-ISFR-2023-FOREST-COVER"
STATE_OFFICIAL_SOURCE_URL = "http://fsi.nic.in/uploads/isfr2023/isfr_book_eng-vol-1_2023.pdf"
STATE_OFFICIAL_OBSERVATION_PERIOD = "ISFR 2023 (assessment year 2023)"
STATE_OFFICIAL_CRS = "N/A — statutory state aggregate area tables (km2), no geospatial CRS applies"
REFERENCE_POINT_CRS = "EPSG:4326 (reference point only; no authoritative boundary geometry)"


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _load_manifest() -> Optional[Dict[str, Any]]:
    try:
        return json.loads(GUJARAT_MANIFEST_PATH.read_text(encoding="utf-8"))
    except Exception:
        return None


def _load_mangrove_series() -> Optional[List[Dict[str, Any]]]:
    try:
        data = json.loads(GUJARAT_MANGROVE_SERIES_PATH.read_text(encoding="utf-8"))
        records = data.get("records", [])
        series = []
        for rec in records:
            year = rec.get("assessment_year")
            value = rec.get("value_km2")
            if isinstance(year, int) and isinstance(value, (int, float)):
                series.append({
                    "assessment_year": year,
                    "value_km2": float(value),
                    "value_basis": rec.get("value_basis"),
                    "quality_status": rec.get("quality_status", "EXTRACTED"),
                })
        series.sort(key=lambda p: p["assessment_year"])
        return series if len(series) >= 2 else None
    except Exception:
        return None


def _query_gujarat_state_record(conn: Any) -> Optional[Dict[str, Any]]:
    """Read the latest persisted official Gujarat STATE-level forest-cover record.

    Returns None (never a stand-in value) when the table or record is absent.
    """
    if conn is None:
        return None
    try:
        cur = conn.cursor()
        try:
            cur.execute(
                """
                SELECT record_id, dataset_id, assessment_year, forest_cover_area,
                       forest_cover_percentage, very_dense_forest_area,
                       moderately_dense_forest_area, open_forest_area, mangrove_area,
                       unit, quality_status, provenance_reference, boundary_reference
                FROM official_forest_cover_record
                WHERE state = 'Gujarat' AND geography_level = 'STATE'
                ORDER BY assessment_year DESC, record_id ASC
                """
            )
        except Exception:
            return None
        row = cur.fetchone()
        if not row:
            return None
        return {
            "record_id": row[0],
            "dataset_id": row[1],
            "assessment_year": int(row[2]) if row[2] is not None else None,
            "forest_cover_area_km2": float(row[3]) if row[3] is not None else None,
            "forest_cover_percentage": float(row[4]) if row[4] is not None else None,
            "very_dense_forest_km2": float(row[5]) if row[5] is not None else None,
            "moderately_dense_forest_km2": float(row[6]) if row[6] is not None else None,
            "open_forest_km2": float(row[7]) if row[7] is not None else None,
            "mangrove_area_km2": float(row[8]) if row[8] is not None else None,
            "unit": row[9],
            "quality_status": row[10],
            "provenance_reference": row[11],
            "boundary_reference": row[12],
        }
    except Exception:
        return None


def _query_area_observation_counts(conn: Any) -> Dict[str, int]:
    counts = {sa_id: 0 for sa_id in STUDY_AREA_REFERENCE_POINTS}
    if conn is None:
        return counts
    prefix_map: Dict[str, str] = {}
    for sa_id, meta in STUDY_AREA_REFERENCE_POINTS.items():
        for prefix in meta["prefixes"]:
            prefix_map[prefix] = sa_id
    try:
        cur = conn.cursor()
        try:
            cur.execute("SELECT observation_id FROM observation")
        except Exception:
            return counts
        for (obs_id,) in cur.fetchall():
            prefix = str(obs_id or "").split("-")[0].upper()
            sa_id = prefix_map.get(prefix)
            if sa_id:
                counts[sa_id] += 1
    except Exception:
        return counts
    return counts


def _state_official_baseline_payload(record: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    if record is None:
        return {
            "status": "UNAVAILABLE",
            "dataset_id": STATE_OFFICIAL_DATASET_ID,
            "source": "Forest Survey of India — ISFR 2023 (record not seeded in MasterDB)",
            "observation_period": STATE_OFFICIAL_OBSERVATION_PERIOD,
            "crs": STATE_OFFICIAL_CRS,
            "quality_status": "UNAVAILABLE",
            "blocker": "GJ-BLK-01/GJ-BLK-02 companion: official state record must be seeded via seed_official_forest_cover.py before baseline views resolve values.",
            "values": None,
        }
    return {
        "status": "AVAILABLE",
        "data_scope": "STATE_LEVEL_OFFICIAL",
        "dataset_id": record["dataset_id"] or STATE_OFFICIAL_DATASET_ID,
        "source": "Forest Survey of India — India State of Forest Report 2023, Vol I, Tables 2.4 & 3.3 (Gujarat)",
        "source_url": STATE_OFFICIAL_SOURCE_URL,
        "observation_period": STATE_OFFICIAL_OBSERVATION_PERIOD,
        "crs": STATE_OFFICIAL_CRS,
        "record_id": record["record_id"],
        "assessment_year": record["assessment_year"],
        "quality_status": record["quality_status"],
        "provenance_reference": record["provenance_reference"],
        "boundary_reference": record["boundary_reference"],
        "values": {
            "forest_cover_area_km2": record["forest_cover_area_km2"],
            "forest_cover_percentage": record["forest_cover_percentage"],
            "very_dense_forest_km2": record["very_dense_forest_km2"],
            "moderately_dense_forest_km2": record["moderately_dense_forest_km2"],
            "open_forest_km2": record["open_forest_km2"],
            "mangrove_area_km2": record["mangrove_area_km2"],
            "unit": record["unit"] or "km2",
        },
    }


# ---------------------------------------------------------------------------
# 1. Gujarat GIS layer catalog
# ---------------------------------------------------------------------------

def get_gujarat_gis_layer_catalog(conn: Any = None) -> Dict[str, Any]:
    """Per-study-area GIS layer catalog with honest statuses (no fabricated geometry)."""
    manifest = _load_manifest()
    record = _query_gujarat_state_record(conn)
    baseline = _state_official_baseline_payload(record)
    obs_counts = _query_area_observation_counts(conn)

    areas_payload: List[Dict[str, Any]] = []
    for area in (manifest or {}).get("pilot_study_areas", []):
        sa_id = area.get("study_area_id")
        ref = STUDY_AREA_REFERENCE_POINTS.get(sa_id)
        if sa_id is None or ref is None:
            continue
        obs_count = obs_counts.get(sa_id, 0)
        layers = [
            {
                "layer_id": "study_area_boundary",
                "layer_type": "authoritative_boundary",
                "status": "UNAVAILABLE",
                "geometry": None,
                "geometry_note": "No authoritative boundary geometry is emitted: study-area shapefiles are not yet supplied.",
                "expected_crs": "EPSG:4326 (pending authoritative boundary confirmation)",
                "expected_source": "Gujarat Forest Department / Forest Survey of India",
                "observation_period": "UNAVAILABLE",
                "quality_status": "UNAVAILABLE",
                "blocker": "GJ-BLK-01",
            },
            {
                "layer_id": "official_state_forest_cover_baseline",
                "layer_type": "state_level_statutory_baseline",
                "status": baseline["status"],
                "data_scope": "STATE_LEVEL_OFFICIAL",
                "source": baseline["source"],
                "source_url": baseline.get("source_url"),
                "observation_period": baseline["observation_period"],
                "crs": baseline["crs"],
                "quality_status": baseline["quality_status"],
                "values_km2": (baseline.get("values") or None),
                "blocker": None if baseline["status"] == "AVAILABLE" else baseline.get("blocker"),
            },
            {
                "layer_id": "official_state_mangrove_baseline",
                "layer_type": "state_level_statutory_baseline",
                "status": baseline["status"],
                "data_scope": "STATE_LEVEL_OFFICIAL",
                "source": baseline["source"],
                "source_url": baseline.get("source_url"),
                "observation_period": baseline["observation_period"],
                "crs": baseline["crs"],
                "quality_status": baseline["quality_status"],
                "values_km2": (
                    {"mangrove_area_km2": baseline["values"]["mangrove_area_km2"], "unit": baseline["values"]["unit"]}
                    if baseline.get("values") else None
                ),
                "study_area_mangrove_extent_status": "UNAVAILABLE",
                "study_area_mangrove_extent_blocker": "GJ-BLK-01",
                "blocker": None if baseline["status"] == "AVAILABLE" else baseline.get("blocker"),
            },
            {
                "layer_id": "weather_context_layer",
                "layer_type": "environmental_context",
                "status": "UNAVAILABLE",
                "geometry": None,
                "expected_crs": "EPSG:4326 (pending verification)",
                "expected_source": "IMD / ISRO-Bhuvan authorised services",
                "observation_period": "UNAVAILABLE",
                "quality_status": "UNAVAILABLE",
                "blocker": "GJ-BLK-02",
            },
            {
                "layer_id": "hydrology_context_layer",
                "layer_type": "environmental_context",
                "status": "UNAVAILABLE",
                "geometry": None,
                "expected_crs": "EPSG:4326 (pending verification)",
                "expected_source": "India-WRIS authorised services",
                "observation_period": "UNAVAILABLE",
                "quality_status": "UNAVAILABLE",
                "blocker": "GJ-BLK-02",
            },
            {
                "layer_id": "field_observation_records",
                "layer_type": "masterdb_field_observations",
                "status": "AVAILABLE" if obs_count > 0 else "UNAVAILABLE",
                "record_count": obs_count,
                "source": "VANA Group 1 MasterDB observation ledger (ingested field records)",
                "observation_period": "live MasterDB query at request time",
                "crs": "EPSG:4326 (per-observation geo_location lat/lon points only)",
                "quality_status": "LIVE_LEDGER",
                "blocker": None if obs_count > 0 else "No Gujarat field observations persisted for this study area yet (zero-fabrication standby).",
            },
        ]
        areas_payload.append({
            "study_area_id": sa_id,
            "name": area.get("name"),
            "display_name": area.get("display_name") or area.get("name"),
            "state": area.get("state"),
            "zone_ids": [ref["zone_id"]],
            "survey_prefixes": ref["prefixes"],
            "reference_point": {
                "status": "REFERENCE_LOCATION_ONLY",
                "lat": ref["lat"],
                "lon": ref["lon"],
                "crs": REFERENCE_POINT_CRS,
                "note": "Pilot reference centroid; not an authoritative boundary and not a monitoring station.",
            },
            "authoritative_boundary_confirmed": False,
            "mangrove_expected": area.get("mangrove_expected", False),
            "field_observation_count": obs_count,
            "layers": layers,
        })

    catalog = {
        "phase": PHASE3_LABEL,
        "catalog_version": "gujarat-gis-layers-v1.0",
        "timestamp": _utc_now(),
        "zero_fabrication_policy": {
            "no_fabricated_boundaries": True,
            "boundary_geometry_emitted": False,
            "unavailable_layers_marked": True,
        },
        "state_official_baseline": baseline,
        "study_areas": areas_payload,
        "unavailable_dependencies": [
            {"dependency": "study-area boundary shapefiles (Gir–Junagadh, Porbandar–coastal belt, Kutch, Vadodara / central Gujarat)", "status": "UNAVAILABLE", "blocker": "GJ-BLK-01"},
            {"dependency": "weather context layer (IMD / ISRO-Bhuvan)", "status": "UNAVAILABLE", "blocker": "GJ-BLK-02"},
            {"dependency": "hydrology context layer (India-WRIS)", "status": "UNAVAILABLE", "blocker": "GJ-BLK-02"},
        ],
    }
    if manifest is None:
        catalog["manifest_status"] = "UNAVAILABLE"
        catalog["manifest_error"] = "gujarat_pilot_manifest.json could not be read"
    return catalog


# ---------------------------------------------------------------------------
# 2. Carbon / mangrove baseline readiness (T08)
# ---------------------------------------------------------------------------

def _readiness_stages(area: Dict[str, Any], baseline: Dict[str, Any]) -> Dict[str, Any]:
    mangrove_expected = area.get("mangrove_expected", False)
    state_values = baseline.get("values") or {}
    return {
        "stage_geographic_baseline": (
            "STATE_LEVEL_OFFICIAL_AVAILABLE__STUDY_AREA_BOUNDARY_UNAVAILABLE"
            if baseline["status"] == "AVAILABLE"
            else "UNAVAILABLE"
        ),
        "stage_species_inventory": "UNAVAILABLE",
        "stage_restoration_evidence": "UNAVAILABLE",
        "stage_biomass_method": "UNAVAILABLE",
        "stage_biomass_method_blocker": "GJ-BLK-02: repeated MRV biomass time-series and authorised biomass method inputs are not yet supplied.",
        "stage_carbon_stock_estimate": None,
        "stage_carbon_stock_estimate_note": "No carbon stock number is produced: study-area biomass series and carbon-fraction method inputs are UNAVAILABLE (carbon stock != carbon sequestration).",
        "stage_sequestration_mrv_verified": False,
        "stage_sequestration_note": "No MRV-verified sequestration series exists; sequestration claims are not supported by current data.",
        "mangrove_assumed_present": False,
        "mangrove_expectation_flag": mangrove_expected,
        "mangrove_state_reference_km2": state_values.get("mangrove_area_km2"),
        "mangrove_state_reference_scope": "STATE_LEVEL_OFFICIAL_ONLY",
        "mangrove_study_area_extent_status": "UNAVAILABLE",
        "mangrove_study_area_extent_blocker": "GJ-BLK-01",
    }


def get_carbon_mangrove_readiness(conn: Any = None, study_area_id: Optional[str] = None) -> Dict[str, Any]:
    """T08 readiness view: official state benchmark vs study-area readiness stages."""
    manifest = _load_manifest()
    record = _query_gujarat_state_record(conn)
    baseline = _state_official_baseline_payload(record)

    areas_payload: List[Dict[str, Any]] = []
    for area in (manifest or {}).get("pilot_study_areas", []):
        sa_id = area.get("study_area_id")
        if sa_id is None:
            continue
        if study_area_id and study_area_id.strip().upper() != str(sa_id).upper():
            continue
        areas_payload.append({
            "study_area_id": sa_id,
            "name": area.get("name"),
            "display_name": area.get("display_name") or area.get("name"),
            "boundary_confirmed": False,
            "boundary_blocker": "GJ-BLK-01",
            "stages": _readiness_stages(area, baseline),
        })

    overall_status = (
        "PARTIALLY VERIFIED"
        if baseline["status"] == "AVAILABLE"
        else "NOT IMPLEMENTED"
    )

    payload = {
        "phase": PHASE3_LABEL,
        "view_version": "gujarat-carbon-mangrove-readiness-v1.0",
        "timestamp": _utc_now(),
        "status": overall_status,
        "status_note": (
            "Official Gujarat STATE-LEVEL ISFR 2023 forest & mangrove cover benchmark verified in MasterDB; "
            "all STUDY-AREA-LEVEL measurement stages remain explicitly UNAVAILABLE (no fabricated regional observations)."
            if baseline["status"] == "AVAILABLE"
            else "Official Gujarat STATE-LEVEL baseline record is not seeded; no readiness numbers are shown."
        ),
        "data_scope_separation": {
            "state_level_benchmark": "Official FSI ISFR 2023 statutory aggregate (km2) — OBSERVED source class.",
            "study_area_level_measurements": "Field/biomass/carbon measurements — UNAVAILABLE until authoritative inputs arrive.",
        },
        "state_official_benchmark": baseline,
        "study_areas": areas_payload,
        "invariants": {
            "carbon_stock_ne_sequestration": True,
            "mangrove_assumed_present": False,
            "no_fabricated_regional_observations": True,
        },
    }
    if study_area_id and not areas_payload:
        payload["error"] = f"Unknown study_area_id '{study_area_id}'. Valid ids: GJ-GIR, GJ-PBR, GJ-KUT, GJ-VAD."
    return payload


# ---------------------------------------------------------------------------
# 3. Data-backed predictive workflow (T04)
# ---------------------------------------------------------------------------

def _prediction_inputs_payload(series: List[Dict[str, Any]], record: Dict[str, Any]) -> List[Dict[str, Any]]:
    inputs = []
    for point in series:
        inputs.append({
            "input_id": f"ISFR-MANGROVE-GJ-{point['assessment_year']}",
            "indicator": "state_mangrove_cover",
            "assessment_year": point["assessment_year"],
            "value_km2": point["value_km2"],
            "value_basis": point.get("value_basis"),
            "source": "Forest Survey of India — ISFR 2023 Vol I Table 3.3 (Gujarat)",
            "source_url": STATE_OFFICIAL_SOURCE_URL,
            "observation_period": f"ISFR assessment year {point['assessment_year']}",
            "geography_level": "STATE",
            "quality_status": point.get("quality_status", "EXTRACTED"),
        })
    inputs.append({
        "input_id": f"MASTERDB-FC-RECORD-{record.get('record_id')}",
        "indicator": "state_mangrove_cover_crosscheck",
        "value_km2": record.get("mangrove_area_km2"),
        "source": "VANA Group 1 MasterDB official_forest_cover_record (seeded official dataset)",
        "observation_period": STATE_OFFICIAL_OBSERVATION_PERIOD,
        "geography_level": "STATE",
        "quality_status": record.get("quality_status"),
    })
    return inputs


def run_gujarat_mangrove_trend_prediction(conn: Any = None, target_year: Optional[int] = None) -> Dict[str, Any]:
    """Linear-trend extrapolation of Gujarat STATE-LEVEL mangrove cover (advisory only).

    Fail-closed behaviour: returns an UNAVAILABLE contract (never a stand-in
    number) when the official MasterDB baseline or the official series inputs
    are missing or mutually inconsistent.
    """
    target_year = 2025 if target_year is None else target_year

    record = _query_gujarat_state_record(conn)
    series = _load_mangrove_series()

    unavailable = {
        "phase": PHASE3_LABEL,
        "evidence_class": "UNAVAILABLE",
        "indicator": "state_mangrove_cover",
        "geography_level": "STATE",
        "target_year": target_year,
        "value_km2": None,
        "unit": "km2",
        "advisory_only": True,
        "requires_officer_approval": True,
        "timestamp": _utc_now(),
    }

    if record is None or record.get("mangrove_area_km2") is None:
        unavailable["reason"] = "Official Gujarat STATE-level baseline record is not available in MasterDB; no prediction inputs exist (zero-fabrication fail-closed)."
        unavailable["blocker"] = "GJ-BLK-01 companion: seed official state baseline before forecasting."
        return unavailable
    if series is None:
        unavailable["reason"] = "Official ISFR mangrove assessment series inputs are unavailable; a data-backed forecast cannot be produced."
        unavailable["blocker"] = "GJ-BLK-05: fewer than two official assessment points available."
        return unavailable

    latest_year = series[-1]["assessment_year"]
    latest_value = series[-1]["value_km2"]
    db_value = record["mangrove_area_km2"]
    if latest_year != record.get("assessment_year") or abs(latest_value - db_value) > 0.01:
        unavailable["reason"] = "Official series latest point does not match the persisted MasterDB official record; provenance cross-check failed."
        unavailable["blocker"] = "GJ-BLK-05: prediction inputs failed provenance cross-check."
        return unavailable
    if not isinstance(target_year, int) or target_year <= latest_year or target_year > latest_year + 6:
        unavailable["reason"] = f"target_year must be an integer between {latest_year + 1} and {latest_year + 6} (next ISFR assessment cycles)."
        unavailable["error_code"] = "INVALID_TARGET_YEAR"
        return unavailable

    first_year = series[0]["assessment_year"]
    first_value = series[0]["value_km2"]
    years_span = latest_year - first_year
    slope_per_year = (latest_value - first_value) / years_span
    horizon_years = target_year - latest_year
    predicted = latest_value + slope_per_year * horizon_years
    biennial_change = abs(latest_value - first_value)
    uncertainty_km2 = round(biennial_change * (horizon_years / years_span), 4)
    predicted = round(predicted, 4)

    manifest = {
        "model_id": PREDICT_MODEL_ID,
        "version": "1.0.0",
        "owner": "VANA Product & Department Workflow (Gujarat pilot)",
        "model_family": "deterministic linear trend extrapolation over official assessment points",
        "inputs": [i["input_id"] for i in _prediction_inputs_payload(series, record)],
        "data_window": f"ISFR Gujarat state mangrove assessment points {first_year}–{latest_year}",
        "prediction_horizon": f"assessment year {target_year} ({horizon_years} year(s) beyond latest official point)",
        "assumptions": [
            "Both input points are official FSI ISFR state-level mangrove assessments sharing one methodology (ISFR 2023 Table 3.3, revised comparative 2021 column).",
            "The observed two-point trend is assumed to persist linearly over the forecast horizon.",
            "No restoration intervention, cyclone loss, or policy shock is modelled.",
        ],
        "uncertainty": (
            f"±{uncertainty_km2} km2 — symmetric band derived from the magnitude of the observed "
            f"{first_year}→{latest_year} change ({biennial_change} km2) scaled to the forecast horizon; "
            "two-point extrapolation carries high structural uncertainty."
        ),
        "uncertainty_km2": uncertainty_km2,
        "validation_evidence": (
            "tests/test_gujarat_phase3_build.py reproduces the prediction from the seeded official record and series file; "
            "provenance cross-check enforces series/MasterDB agreement; endpoint returns PREDICTED evidence class only."
        ),
        "limitations": [
            "Only two official assessment points are available; the trend is structurally weak and advisory only.",
            "Forecast is STATE-LEVEL aggregate only; no study-area (Gir–Junagadh, Porbandar, Kutch, Vadodara) mangrove forecast is supported.",
            "Input quality_status is EXTRACTED (primary ISFR PDF page audit sign-off pending).",
            "2021 input uses the ISFR 2023 revised comparative figure, not the originally published ISFR 2021 value.",
        ],
        "status": "VERIFIED",
        "timestamp": _utc_now(),
    }

    return {
        "phase": PHASE3_LABEL,
        "evidence_class": "PREDICTED",
        "label": "PREDICTED (ADVISORY ONLY — NOT AN OBSERVED RESULT)",
        "indicator": "state_mangrove_cover",
        "indicator_scope": "Gujarat STATE-LEVEL aggregate (official ISFR assessment series)",
        "geography_level": "STATE",
        "target_year": target_year,
        "value_km2": predicted,
        "unit": "km2",
        "interval_km2": {"lower": round(predicted - uncertainty_km2, 4), "upper": round(predicted + uncertainty_km2, 4)},
        "baseline": {
            "latest_official_year": latest_year,
            "latest_official_value_km2": latest_value,
            "prior_official_year": first_year,
            "prior_official_value_km2": first_value,
            "observed_annual_trend_km2_per_year": round(slope_per_year, 4),
        },
        "inputs": _prediction_inputs_payload(series, record),
        "model_manifest": manifest,
        "advisory_only": True,
        "requires_officer_approval": True,
        "timestamp": _utc_now(),
    }


def validate_prediction_request(payload: Dict[str, Any]) -> List[str]:
    errors: List[str] = []
    if not isinstance(payload, dict):
        return ["Prediction request body must be a JSON object."]
    indicator = str(payload.get("indicator", "") or "").strip().lower()
    if indicator not in ("state_mangrove_cover", "gujarat_state_mangrove_cover"):
        errors.append(
            "indicator must be 'state_mangrove_cover': the only indicator with valid official data and model support "
            "(study-area indicators remain UNAVAILABLE — see /api/intelligence/contracts)."
        )
    geography = str(payload.get("geography", "") or "GJ-STATE").strip().upper()
    if geography not in ("GJ-STATE", "GUJARAT-STATE", "STATE"):
        errors.append(
            "geography must be 'GJ-STATE': predictions are supported only for the Gujarat STATE-LEVEL official aggregate; "
            "study-area-level prediction inputs are UNAVAILABLE (GJ-BLK-01/GJ-BLK-02)."
        )
    target_year = payload.get("target_year", 2025)
    if isinstance(target_year, bool) or not isinstance(target_year, int):
        errors.append("target_year must be an integer assessment year (e.g. 2025).")
    return errors


# ---------------------------------------------------------------------------
# 4. Parameterised TTG intervention simulation (T06)
# ---------------------------------------------------------------------------

TTG_SUPPORTED_INTERVENTIONS = {
    "mangrove_restoration_area_addition": {
        "label": "Mangrove restoration area addition (state-level arithmetic scenario)",
        "parameters": {
            "restoration_area_km2": {"type": "float", "min": 0.0, "max": 1000.0, "exclusive_min": True},
            "survival_rate": {"type": "float", "min": 0.0, "max": 1.0, "exclusive_min": True},
            "assessment_cycles": {"type": "int", "min": 1, "max": 3},
        },
    },
}


def validate_ttg_simulation_request(payload: Dict[str, Any]) -> List[str]:
    errors: List[str] = []
    if not isinstance(payload, dict):
        return ["TTG simulation request body must be a JSON object."]
    intervention = str(payload.get("intervention_type", "") or "").strip()
    if intervention not in TTG_SUPPORTED_INTERVENTIONS:
        errors.append(
            "intervention_type must be 'mangrove_restoration_area_addition': the only intervention with a defined "
            "parameterised model; other TTG interventions remain NOT IMPLEMENTED (GJ-BLK-06 companion)."
        )
        return errors
    params = payload.get("input_parameters")
    if not isinstance(params, dict):
        errors.append("input_parameters must be a JSON object with restoration_area_km2, survival_rate and assessment_cycles.")
        return errors
    spec = TTG_SUPPORTED_INTERVENTIONS[intervention]["parameters"]

    area = params.get("restoration_area_km2")
    if isinstance(area, bool) or not isinstance(area, (int, float)) or not math.isfinite(float(area)):
        errors.append("restoration_area_km2 must be a finite number.")
    elif not (0.0 < float(area) <= spec["restoration_area_km2"]["max"]):
        errors.append("restoration_area_km2 must be greater than 0 and at most 1000 km2.")

    survival = params.get("survival_rate")
    if isinstance(survival, bool) or not isinstance(survival, (int, float)) or not math.isfinite(float(survival)):
        errors.append("survival_rate must be a finite number between 0 (exclusive) and 1 (inclusive).")
    elif not (0.0 < float(survival) <= 1.0):
        errors.append("survival_rate must be greater than 0 and at most 1.")

    cycles = params.get("assessment_cycles")
    if isinstance(cycles, bool) or not isinstance(cycles, int):
        errors.append("assessment_cycles must be an integer between 1 and 3.")
    elif not (1 <= cycles <= 3):
        errors.append("assessment_cycles must be between 1 and 3.")
    return errors


def run_ttg_mangrove_restoration_simulation(conn: Any = None, payload: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Parameterised TTG intervention simulation over the official STATE-LEVEL mangrove baseline.

    The model is transparent arithmetic: effective_restored =
    restoration_area_km2 * survival_rate ** assessment_cycles, applied additively
    to the official state baseline. The output is always labelled SIMULATED and
    is never presented as an observed result.
    """
    payload = payload or {}
    intervention = str(payload.get("intervention_type", "") or "").strip()
    params = payload.get("input_parameters") or {}

    record = _query_gujarat_state_record(conn)
    unavailable = {
        "phase": PHASE3_LABEL,
        "evidence_class": "UNAVAILABLE",
        "intervention_type": intervention or None,
        "input_parameters": params,
        "baseline_value": None,
        "simulated_value": None,
        "delta_value": None,
        "unit": "km2",
        "timestamp": _utc_now(),
    }
    if record is None or record.get("mangrove_area_km2") is None:
        unavailable["reason"] = "Official Gujarat STATE-level mangrove baseline is not available in MasterDB; the simulation cannot be anchored to an official baseline."
        unavailable["blocker"] = "GJ-BLK-01 companion: seed official state baseline before running TTG simulations."
        return unavailable

    baseline = record["mangrove_area_km2"]
    area = float(params.get("restoration_area_km2", 0.0) or 0.0)
    survival = float(params.get("survival_rate", 0.0) or 0.0)
    cycles = int(params.get("assessment_cycles", 0) or 0)

    effective_restored = area * (survival ** cycles)
    simulated = baseline + effective_restored

    model_manifest = {
        "model_id": TTG_MODEL_ID,
        "version": "1.0.0",
        "owner": "VANA Product & Department Workflow (Gujarat pilot)",
        "model_family": "parameterised deterministic arithmetic scenario engine",
        "inputs": [
            "MASTERDB official_forest_cover_record (Gujarat STATE mangrove baseline, ISFR 2023)",
            "operator-supplied intervention parameters (restoration_area_km2, survival_rate, assessment_cycles)",
        ],
        "data_window": STATE_OFFICIAL_OBSERVATION_PERIOD,
        "prediction_horizon": f"{cycles} assessment cycle(s) beyond the ISFR 2023 baseline",
        "formula": "simulated_value = baseline + restoration_area_km2 * (survival_rate ** assessment_cycles)",
        "assumptions": [
            "Restored area adds linearly to the official STATE-LEVEL aggregate; no spatial redistribution is modelled.",
            "Only the operator-supplied survival factor reduces the restored area; no other mortality or regeneration dynamics are modelled.",
            "Natural change in the existing baseline over the scenario horizon is assumed to be zero.",
            "Parameters are scenario inputs, not calibrated ecological coefficients.",
        ],
        "uncertainty": (
            "Scenario arithmetic only: no calibrated ecological growth/mortality model exists; survival_rate and "
            "restoration_area_km2 are operator assumptions, so the output carries no statistical confidence interval."
        ),
        "validation_evidence": (
            "tests/test_gujarat_phase3_build.py verifies parameter validation, baseline anchoring to the seeded official "
            "record, exact formula reproduction, and SIMULATED evidence-class labelling."
        ),
        "limitations": [
            "SIMULATED scenario output — never an observed or measured result.",
            "STATE-LEVEL aggregate arithmetic; no study-area geometry or boundary is modelled (GJ-BLK-01).",
            "Weather, hydrology and MRV biomass dependencies remain UNAVAILABLE (GJ-BLK-02), so no ecological feedback is included.",
        ],
        "status": "VERIFIED",
        "timestamp": _utc_now(),
    }

    return {
        "phase": PHASE3_LABEL,
        "evidence_class": "SIMULATED",
        "label": "SIMULATED (SCENARIO OUTPUT — NOT AN OBSERVED RESULT)",
        "study_area_scope": "GJ-STATE (official state-level baseline anchor)",
        "intervention_type": intervention,
        "intervention_label": TTG_SUPPORTED_INTERVENTIONS[intervention]["label"] if intervention in TTG_SUPPORTED_INTERVENTIONS else None,
        "input_parameters": {
            "restoration_area_km2": area,
            "survival_rate": survival,
            "assessment_cycles": cycles,
        },
        "baseline_value": baseline,
        "baseline_source": {
            "dataset_id": record["dataset_id"] or STATE_OFFICIAL_DATASET_ID,
            "source": "Forest Survey of India — ISFR 2023 Vol I Table 3.3 (Gujarat state mangrove cover)",
            "source_url": STATE_OFFICIAL_SOURCE_URL,
            "observation_period": STATE_OFFICIAL_OBSERVATION_PERIOD,
            "quality_status": record["quality_status"],
            "record_id": record["record_id"],
        },
        "simulated_value": round(simulated, 4),
        "delta_value": round(effective_restored, 4),
        "unit": "km2",
        "assumptions": model_manifest["assumptions"],
        "uncertainty": model_manifest["uncertainty"],
        "model_manifest": model_manifest,
        "timestamp": _utc_now(),
    }


# ---------------------------------------------------------------------------
# Phase 4 (H3-H4): Ask VANA conversational integration over permitted data
# ---------------------------------------------------------------------------

PHASE4_LABEL = "H3-H4 INTEGRATION"
ASKVANA_ALLOWED_ROLES = ("ADMIN", "FOREST_OFFICER", "FIELD_AGENT", "FOREST_DWELLER")
TTS_VERIFIED_LANGUAGES = ("en", "hi", "mr")
STT_STATUS = "NOT IMPLEMENTED"
TTV_STATUS = "BLOCKED"
VOICE_GUJARATI_BLOCKER = "GJ-BLK-04"
TTV_BLOCKER = "GJ-BLK-07"


def _primary_language(lang: Optional[str]) -> str:
    raw = str(lang or "").strip().lower()
    if not raw:
        return "en"
    primary = raw.split(",")[0].split(";")[0].strip().replace("_", "-").split("-")[0]
    return primary or "en"


def get_voice_language_status(health_probe=None) -> Dict[str, Any]:
    """Honest STT/TTS language capability view (Phase 4 objective 2).

    Verified TTS languages come from the sentinel's advertised voice/language
    routes plus the voice integration test evidence; Gujarati remains NOT
    IMPLEMENTED (GJ-BLK-04) and STT remains NOT IMPLEMENTED (501 route).
    A live health probe result is included when the callable is supplied and
    reachable; otherwise the live probe field is explicitly UNAVAILABLE.
    """
    live = None
    if callable(health_probe):
        try:
            live = health_probe()
        except Exception:
            live = None

    languages = []
    for code in ("en", "hi", "mr"):
        languages.append({
            "language": code,
            "tts_status": "VERIFIED",
            "tts_evidence": (
                "backend/vanni_tts/sentinel/main.py advertises en/hi/mr voices; "
                "tests/test_voice_integration.py verifies synthesis for these languages."
            ),
            "stt_status": STT_STATUS,
        })
    languages.append({
        "language": "gu",
        "tts_status": "NOT IMPLEMENTED",
        "tts_blocker": VOICE_GUJARATI_BLOCKER,
        "tts_note": (
            "Gujarati (gu) synthesis is not implemented: the sentinel voice/language routes do not include 'gu' and "
            "backend/voice_adapter.py normalize_voice_language() falls back to 'en' for unrecognized codes, so a "
            "'gu' request must be reported as NOT IMPLEMENTED instead of silently synthesising English."
        ),
        "stt_status": STT_STATUS,
    })

    return {
        "phase": PHASE4_LABEL,
        "view_version": "vana-voice-language-status-v1.0",
        "timestamp": _utc_now(),
        "tts": {
            "service": "Vanni-TTS Sentinel (backend/vanni_tts/sentinel/main.py)",
            "verified_languages": list(TTS_VERIFIED_LANGUAGES),
            "gujarati_status": "NOT IMPLEMENTED",
            "gujarati_blocker": VOICE_GUJARATI_BLOCKER,
            "language_fallback_policy": "Unrecognized/non-verified language codes resolve to 'en' for synthesis, but callers must treat 'gu' requests as NOT IMPLEMENTED.",
        },
        "stt": {
            "service": "Vaani Sentinel /v1/stt/transcribe",
            "status": STT_STATUS,
            "evidence": "backend/vanni_tts/sentinel/main.py returns HTTP 501 with an explicit not-implemented payload.",
        },
        "ttv": {
            "service": None,
            "status": TTV_STATUS,
            "blocker": TTV_BLOCKER,
            "evidence": "No TTV generation service, runtime or API key exists anywhere under backend/ (only contract references in backend/intelligence_contracts.py).",
        },
        "live_health_probe": (
            live if isinstance(live, dict) else {"status": "UNAVAILABLE", "note": "Vanni-TTS health probe unreachable/disabled at request time."}
        ),
        "languages": languages,
    }


def get_ttv_status() -> Dict[str, Any]:
    """Phase 4 objective 5: TTV availability check. No genuine TTV service exists."""
    return {
        "phase": PHASE4_LABEL,
        "evidence_class": "UNAVAILABLE",
        "status": TTV_STATUS,
        "blocker": TTV_BLOCKER,
        "reason": (
            "No TTV (text-to-video) generation service, runtime or credentials exist in the repository; "
            "integration is deliberately withheld rather than mocked."
        ),
        "label": "BLOCKED (NO GENUINE SERVICE)",
        "is_field_evidence": False,
        "timestamp": _utc_now(),
    }


def _intent_from_question(question: str) -> str:
    q = str(question or "").strip().lower()
    if not q:
        return "guide"
    if any(k in q for k in ("predict", "forecast", "trend", "projection")):
        return "predict"
    if any(k in q for k in ("simulat", "restoration scenario", "ttg", "intervention")):
        return "ttg_simulate"
    if any(k in q for k in ("readiness", "carbon", "mangrove baseline", "sequestration")):
        return "readiness"
    if any(k in q for k in ("gis", "layer", "boundary", "shapefile")):
        return "gis_layers"
    if any(k in q for k in ("voice", "language", "tts", "stt", "speak", "gujarati", "listen")):
        return "voice_languages"
    if any(k in q for k in ("ttv", "video generation", "text-to-video")):
        return "ttv"
    if any(k in q for k in ("masterdb", "observation", "dataset", "record", "status", "latest", "ingested")):
        return "masterdb_status"
    return "guide"


def _query_masterdb_status_snapshot(conn: Any, include_observation_details: bool) -> Dict[str, Any]:
    """Permitted MasterDB snapshot for Ask VANA answers (never fabricated)."""
    snapshot: Dict[str, Any] = {
        "total_observations": 0,
        "gujarat_field_observation_counts": _query_area_observation_counts(conn),
        "latest_observation": None,
        "official_state_records": [],
    }
    if conn is None:
        snapshot["ledger_status"] = "UNAVAILABLE"
        return snapshot
    snapshot["ledger_status"] = "AVAILABLE"
    try:
        cur = conn.cursor()
        try:
            row = cur.execute("SELECT COUNT(*) FROM observation").fetchone()
            snapshot["total_observations"] = int(row[0]) if row else 0
        except Exception:
            snapshot["ledger_status"] = "UNAVAILABLE"
            return snapshot
        if include_observation_details:
            try:
                lat_lon_expr = "ST_Y(g.geom), ST_X(g.geom)" if getattr(conn, "is_postgres", False) else "g.lat, g.lon"
                obs = cur.execute(f"""
                    SELECT o.observation_id, o.quality_status, o.observed_at, o.observation_type,
                           g.place_name, {lat_lon_expr}
                    FROM observation o
                    LEFT JOIN geo_location g ON o.geo_id = g.geo_id
                    ORDER BY o.observed_at DESC LIMIT 1
                """).fetchone()
                if obs:
                    snapshot["latest_observation"] = {
                        "observation_id": obs[0],
                        "quality_state": obs[1],
                        "observed_at": str(obs[2]) if obs[2] is not None else None,
                        "observation_type": obs[3],
                        "location_name": obs[4],
                        "latitude": float(obs[5]) if obs[5] is not None else None,
                        "longitude": float(obs[6]) if obs[6] is not None else None,
                    }
            except Exception:
                snapshot["latest_observation"] = None
        try:
            rows = cur.execute(
                """
                SELECT state, assessment_year, forest_cover_area, mangrove_area, quality_status
                FROM official_forest_cover_record
                WHERE geography_level = 'STATE'
                ORDER BY state ASC, assessment_year DESC
                """
            ).fetchall()
            for r in rows:
                snapshot["official_state_records"].append({
                    "state": r[0],
                    "assessment_year": int(r[1]) if r[1] is not None else None,
                    "forest_cover_area_km2": float(r[2]) if r[2] is not None else None,
                    "mangrove_area_km2": float(r[3]) if r[3] is not None else None,
                    "quality_status": r[4],
                })
        except Exception:
            snapshot["official_state_records"] = []
    except Exception:
        snapshot["ledger_status"] = "UNAVAILABLE"
    return snapshot


def ask_vana(
    payload: Dict[str, Any],
    user: Dict[str, Any],
    conn: Any = None,
    orchestrator_interact=None,
    health_probe=None,
) -> Dict[str, Any]:
    """Compose the Ask VANA conversational answer over permitted data and services.

    Deterministic intent routing; every executed service is recorded with its
    data-source reference, status, latency and evidence class. Unsupported
    capabilities (Gujarati TTS, STT, TTV) are reported as NOT IMPLEMENTED /
    BLOCKED instead of being emulated.
    """
    started = datetime.now(timezone.utc)
    question = str(payload.get("question") or "").strip()
    requested_lang_raw = payload.get("lang")
    speak_requested = bool(payload.get("speak", False))
    ttg_params = payload.get("ttg_parameters")

    role = str(user.get("role") or "").strip().upper()
    primary_lang = _primary_language(requested_lang_raw)
    intent = _intent_from_question(question)

    executions: List[Dict[str, Any]] = []

    def _exec(service: str, reference: str, status: str, latency_ms: float, **extra) -> None:
        entry = {
            "service": service,
            "data_source_reference": reference,
            "status": status,
            "latency_ms": round(latency_ms, 2),
        }
        entry.update(extra)
        executions.append(entry)

    contract: Dict[str, Any] = {
        "phase": PHASE4_LABEL,
        "trace_id": payload.get("_trace_id"),
        "timestamp": _utc_now(),
        "user_context": {
            "role": role,
            "language_requested": requested_lang_raw or None,
            "language_primary": primary_lang,
            "intent": intent,
        },
        "service_executions": executions,
        "speak": {
            "requested": speak_requested,
            "status": "NOT_REQUESTED",
            "language": primary_lang,
        },
        "payload": None,
    }

    def _finish(answer_text: str, evidence_class: str, sources: List[str], status: str = "COMPLETED", http_status: int = 200, **extra_answer) -> Dict[str, Any]:
        contract["status"] = status
        contract["http_status"] = http_status
        answer = {"text": answer_text, "evidence_class": evidence_class, "sources": sources}
        answer.update(extra_answer)
        contract["answer"] = answer
        contract["elapsed_ms"] = round((datetime.now(timezone.utc) - started).total_seconds() * 1000, 2)
        return contract

    if intent in ("predict", "ttg_simulate") and role not in PREDICT_ALLOWED_ROLES:
        _exec("rbac_gate", "backend/intelligence_services.py ASKVANA role policy", "DENIED", 0.0, detail=f"Role {role} may not execute {intent} workflows.")
        contract["payload"] = {"intent": intent, "rbac_denied": True}
        return _finish(
            f"Your role ({role}) is not authorized to run {'predictive' if intent == 'predict' else 'TTG simulation'} workflows. Ask a Forest Officer, Field Agent or Admin to run it.",
            "UNAVAILABLE",
            ["backend/unified_auth_runtime.py RBAC enforcement"],
            status="FORBIDDEN",
            http_status=403,
        )

    record = _query_gujarat_state_record(conn)

    if intent == "predict":
        t0 = datetime.now(timezone.utc)
        result = run_gujarat_mangrove_trend_prediction(conn, target_year=2025)
        _exec(
            "predictive_workflow",
            "backend/intelligence_services.py run_gujarat_mangrove_trend_prediction (inputs: ISFR 2023 Table 3.3 series + MasterDB official record)",
            result.get("status", "VERIFIED"),
            (datetime.now(timezone.utc) - t0).total_seconds() * 1000,
            evidence_class=result.get("evidence_class"),
            model_id=result.get("model_manifest", {}).get("model_id"),
        )
        if result.get("evidence_class") == "UNAVAILABLE":
            contract["payload"] = result
            return _finish(
                "A data-backed prediction cannot be produced right now because the official state-level baseline inputs are unavailable. No estimate is being shown (zero-fabrication policy).",
                "UNAVAILABLE",
                [result.get("blocker") or "GJ-BLK-05"],
                status="UNAVAILABLE",
                http_status=503,
            )
        value = result["value_km2"]
        interval = result.get("interval_km2", {})
        contract["payload"] = result
        return _finish(
            (
                f"PREDICTED (advisory only): Gujarat state-level mangrove cover is projected at {value} km2 for assessment year {result['target_year']} "
                f"(interval {interval.get('lower')}–{interval.get('upper')} km2), extrapolated from official ISFR assessment points "
                f"{result['baseline']['prior_official_year']} ({result['baseline']['prior_official_value_km2']} km2) and {result['baseline']['latest_official_year']} ({result['baseline']['latest_official_value_km2']} km2). "
                "This is a PREDICTED result, not an observation, and requires officer approval before any operational use."
            ),
            "PREDICTED",
            [
                "FSI ISFR 2023 Vol I Table 3.3 (Gujarat state mangrove series)",
                "VANA Group 1 MasterDB official_forest_cover_record (seeded official dataset)",
            ],
            advisory_only=True,
            requires_officer_approval=True,
            model_id=result["model_manifest"]["model_id"],
            model_version=result["model_manifest"]["version"],
        )

    if intent == "ttg_simulate":
        sim_payload = {
            "intervention_type": "mangrove_restoration_area_addition",
            "input_parameters": ttg_params
            if isinstance(ttg_params, dict)
            else {"restoration_area_km2": 10, "survival_rate": 0.8, "assessment_cycles": 2},
        }
        errors = validate_ttg_simulation_request(sim_payload)
        if errors:
            contract["errors"] = errors
            return _finish(
                "The simulation parameters were rejected: " + " ".join(errors),
                "UNAVAILABLE",
                ["backend/intelligence_services.py validate_ttg_simulation_request"],
                status="REJECTED",
                http_status=400,
            )
        t0 = datetime.now(timezone.utc)
        result = run_ttg_mangrove_restoration_simulation(conn, sim_payload)
        _exec(
            "ttg_simulation",
            "backend/intelligence_services.py run_ttg_mangrove_restoration_simulation (baseline: MasterDB official Gujarat state mangrove record)",
            result.get("status", "VERIFIED"),
            (datetime.now(timezone.utc) - t0).total_seconds() * 1000,
            evidence_class=result.get("evidence_class"),
            model_id=result.get("model_manifest", {}).get("model_id"),
        )
        if result.get("evidence_class") == "UNAVAILABLE":
            contract["payload"] = result
            return _finish(
                "The intervention simulation cannot run because the official state-level mangrove baseline is unavailable in MasterDB. No simulated number is shown.",
                "UNAVAILABLE",
                [result.get("blocker") or "GJ-BLK-01 companion"],
                status="UNAVAILABLE",
                http_status=503,
            )
        contract["payload"] = result
        return _finish(
            (
                f"SIMULATED scenario (not an observed result): adding {sim_payload['input_parameters']['restoration_area_km2']} km2 of mangrove restoration at "
                f"{sim_payload['input_parameters']['survival_rate']} survival over {sim_payload['input_parameters']['assessment_cycles']} assessment cycle(s) moves the official state baseline of "
                f"{result['baseline_value']} km2 to a simulated {result['simulated_value']} km2 (delta {result['delta_value']} km2). "
                "This is a SIMULATED scenario output for planning discussion only."
            ),
            "SIMULATED",
            [
                "VANA Group 1 MasterDB official_forest_cover_record (ISFR 2023 Gujarat state mangrove baseline)",
                "Operator-supplied scenario parameters",
            ],
            simulated_not_observed=True,
            model_id=result["model_manifest"]["model_id"],
            model_version=result["model_manifest"]["version"],
        )

    if intent == "readiness":
        t0 = datetime.now(timezone.utc)
        readiness = get_carbon_mangrove_readiness(conn)
        _exec(
            "carbon_mangrove_readiness",
            "backend/intelligence_services.py get_carbon_mangrove_readiness (STATE-LEVEL official benchmark + STUDY-AREA stage statuses)",
            readiness.get("status", "PARTIALLY VERIFIED"),
            (datetime.now(timezone.utc) - t0).total_seconds() * 1000,
        )
        bench = readiness.get("state_official_benchmark", {})
        contract["payload"] = readiness
        if bench.get("status") != "AVAILABLE":
            return _finish(
                "Carbon/mangrove readiness view is UNAVAILABLE because the official state-level benchmark record is not seeded. No readiness numbers are shown.",
                "UNAVAILABLE",
                [bench.get("blocker") or "GJ-BLK-01 companion"],
                status="UNAVAILABLE",
                http_status=503,
            )
        vals = bench.get("values", {})
        return _finish(
            (
                f"Carbon/mangrove readiness (T08): the official STATE-LEVEL benchmark is available (Gujarat forest cover {vals.get('forest_cover_area_km2')} km2, "
                f"mangrove cover {vals.get('mangrove_area_km2')} km2, period {bench.get('observation_period')}, quality {bench.get('quality_status')}). "
                "All STUDY-AREA-LEVEL stages (species inventory, restoration evidence, biomass method, carbon stock estimate, sequestration MRV) remain UNAVAILABLE; "
                "no carbon stock or sequestration number is produced, and mangrove presence is never assumed at study-area level."
            ),
            "OBSERVED",
            [
                "FSI ISFR 2023 Vol I Tables 2.4 & 3.3 (Gujarat state aggregates)",
                "VANA Group 1 MasterDB official_forest_cover_record",
            ],
            data_scope="STATE_LEVEL_OFFICIAL_ONLY",
        )

    if intent == "gis_layers":
        t0 = datetime.now(timezone.utc)
        catalog = get_gujarat_gis_layer_catalog(conn)
        _exec(
            "gujarat_gis_layer_catalog",
            "backend/intelligence_services.py get_gujarat_gis_layer_catalog (per-study-area layer statuses + live MasterDB observation counts)",
            "PARTIALLY VERIFIED",
            (datetime.now(timezone.utc) - t0).total_seconds() * 1000,
        )
        contract["payload"] = catalog
        counts = {a["study_area_id"]: a["field_observation_count"] for a in catalog.get("study_areas", [])}
        return _finish(
            (
                "Gujarat GIS layer status: authoritative study-area boundary layers are UNAVAILABLE (GJ-BLK-01), and weather/hydrology context layers are UNAVAILABLE (GJ-BLK-02). "
                f"The official STATE-LEVEL ISFR 2023 baseline layer is available. Field observation records per study area: {counts}. "
                "No boundary geometry exists in the repository, so none is drawn or implied."
            ),
            "OBSERVED",
            [
                "VANA Group 1 MasterDB observation ledger (live counts)",
                "backend/group1-masterdb/data/gujarat_pilot_manifest.json dataset register",
            ],
            boundary_geometry_emitted=False,
        )

    if intent == "voice_languages":
        t0 = datetime.now(timezone.utc)
        status_view = get_voice_language_status(health_probe)
        _exec(
            "voice_language_status",
            "backend/intelligence_services.py get_voice_language_status (sentinel routes + tests/test_voice_integration.py evidence)",
            "COMPLETED",
            (datetime.now(timezone.utc) - t0).total_seconds() * 1000,
        )
        contract["payload"] = status_view
        return _finish(
            (
                "Voice capability status: text-to-speech is verified for English, Hindi and Marathi. Gujarati (gu) speech synthesis is NOT IMPLEMENTED (GJ-BLK-04) — "
                "requests for Gujarati are reported as unavailable rather than silently answered in English. Speech-to-text transcription is NOT IMPLEMENTED "
                "(the sentinel /v1/stt/transcribe route returns HTTP 501). Text-to-video generation is BLOCKED (GJ-BLK-07): no genuine TTV service exists."
            ),
            "OBSERVED",
            [
                "backend/vanni_tts/sentinel/main.py voice/language/STT routes",
                "backend/voice_adapter.py language normalization policy",
                "tests/test_voice_integration.py",
            ],
        )

    if intent == "ttv":
        ttv_view = get_ttv_status()
        _exec("ttv_availability_check", "backend/ directory scan + backend/intelligence_services.py get_ttv_status", "BLOCKED", 0.0, blocker=TTV_BLOCKER)
        contract["payload"] = ttv_view
        return _finish(
            "Text-to-video generation is BLOCKED (GJ-BLK-07): no genuine TTV service, runtime or credentials exist in this repository, so nothing was generated or mocked.",
            "UNAVAILABLE",
            ["backend/ repository service inventory"],
        )

    # masterdb_status and guide intents
    include_details = role in ("ADMIN", "FOREST_OFFICER", "FIELD_AGENT")
    t0 = datetime.now(timezone.utc)
    snapshot = _query_masterdb_status_snapshot(conn, include_observation_details=include_details)
    _exec(
        "masterdb_permitted_snapshot",
        "VANA Group 1 MasterDB observation ledger + official_forest_cover_record (read-only, role-filtered)",
        snapshot.get("ledger_status", "AVAILABLE"),
        (datetime.now(timezone.utc) - t0).total_seconds() * 1000,
        permitted_data_retrieved=True,
        role_filtered=not include_details,
    )
    if record is not None:
        _exec(
            "official_state_baseline_lookup",
            "VANA Group 1 MasterDB official_forest_cover_record (Gujarat STATE record, ISFR 2023)",
            "COMPLETED",
            0.0,
        )
    contract["payload"] = snapshot

    counts = snapshot.get("gujarat_field_observation_counts", {})
    total_gj = sum(counts.values()) if isinstance(counts, dict) else 0
    official = snapshot.get("official_state_records", [])
    gj_official = next((r for r in official if str(r.get("state")).lower() == "gujarat"), None)
    latest = snapshot.get("latest_observation")

    answer_text = (
        f"MasterDB status: {snapshot.get('total_observations', 0)} observation(s) persisted in the canonical ledger; "
        f"{total_gj} of them belong to Gujarat pilot study areas ({counts}). "
    )
    if gj_official:
        answer_text += (
            f"The official Gujarat STATE-LEVEL ISFR 2023 benchmark is seeded (forest cover {gj_official.get('forest_cover_area_km2')} km2, "
            f"mangrove cover {gj_official.get('mangrove_area_km2')} km2, quality {gj_official.get('quality_status')}). "
        )
    else:
        answer_text += "The official Gujarat STATE-LEVEL benchmark record is not currently available in MasterDB. "
    if latest:
        answer_text += (
            f"Latest permitted observation: {latest['observation_id']} ({latest.get('observation_type')}, quality {latest.get('quality_state')}, "
            f"observed {latest.get('observed_at')}). "
        )
    else:
        answer_text += (
            "No observation detail is included for your role; aggregate counts and the official state benchmark are the permitted view. "
            if not include_details else "No observation records are currently persisted. "
        )

    # Compose guidance fallback through the existing governed agent guide (no duplication).
    guide_result = None
    if callable(orchestrator_interact):
        g0 = datetime.now(timezone.utc)
        guide_result = orchestrator_interact(
            agent_id="AGT-UI-GUIDE-01",
            user_prompt=question or "status",
            context=None,
            user_role=role,
            session_id=f"ask-vana-{payload.get('_trace_id')}",
            lang=primary_lang,
        )
        _exec(
            "agent_guide_interaction",
            "backend/agent_orchestrator.py AgentSupervisor.interact (AGT-UI-GUIDE-01, governed & rate-limited)",
            str((guide_result or {}).get("status", "UNKNOWN")),
            (datetime.now(timezone.utc) - g0).total_seconds() * 1000,
        )
    if isinstance(guide_result, dict) and guide_result.get("response"):
        answer_text += f"Guidance: {guide_result['response']}"

    sources = [
        "VANA Group 1 MasterDB observation ledger (live read-only query)",
        "VANA Group 1 MasterDB official_forest_cover_record",
        "backend/agent_orchestrator.py governed guide agent",
    ]
    return _finish(
        answer_text.strip(),
        "OBSERVED",
        sources,
        permitted_data_retrieved=True,
        guide_status=(guide_result or {}).get("status"),
    )
