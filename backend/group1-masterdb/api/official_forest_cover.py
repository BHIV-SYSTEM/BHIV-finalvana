import hashlib
import json
from datetime import datetime, timezone
from typing import Any

from api.db import get_connection


def _fingerprint(payload: dict[str, Any]) -> str:
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _record_id(payload: dict[str, Any]) -> str:
    record = payload.get("source_record_id") or ""
    dataset = payload["dataset"]["dataset_id"]
    geography = "|".join(
        [dataset, payload["geography_level"], payload["state"], payload.get("district") or "", record]
    )
    return "FC-" + hashlib.sha256(geography.encode("utf-8")).hexdigest()[:32]


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _normalize_utc_timestamp(value: Any) -> str:
    """Normalize a datetime or ISO-8601 timestamp string to UTC ISO-8601 format."""
    if value is None:
        return ""
    if isinstance(value, datetime):
        dt = value if value.tzinfo is not None else value.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc).isoformat()
    raw = str(value).strip()
    if raw.endswith("Z"):
        raw = raw[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(raw)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc).isoformat()
    except ValueError:
        return str(value)


_TEST_MARKER_TOKENS = ("test-", "test_", "probe-", "probe_", "mock-", "mock_", "dummy-", "fake-")


def _is_test_or_probe_record(record_dict: dict[str, Any]) -> bool:
    """Return True when identifiers explicitly mark a record as a test, probe, mock, or dummy fixture."""
    candidates = [
        record_dict.get("source_record_id"),
        record_dict.get("dataset_id") or (record_dict.get("dataset") or {}).get("dataset_id"),
        record_dict.get("idempotency_key"),
    ]
    for raw in candidates:
        val = str(raw or "").strip().lower()
        if any(tok in val for tok in _TEST_MARKER_TOKENS):
            return True
    return False


def compute_forest_cover_arithmetic(record: dict[str, Any]) -> dict[str, Any]:
    """Compute canopy-class component sum and reconcile against reported forest_cover_area."""
    vdf = record.get("very_dense_forest_area")
    mdf = record.get("moderately_dense_forest_area")
    of = record.get("open_forest_area")
    total = record.get("forest_cover_area")
    has_all_components = all(isinstance(x, (int, float)) for x in (vdf, mdf, of))
    component_sum = round(float(vdf) + float(mdf) + float(of), 2) if has_all_components else None
    delta = (
        round(float(total) - component_sum, 2)
        if (component_sum is not None and isinstance(total, (int, float)))
        else None
    )
    if component_sum is None or total is None:
        status = "INCOMPLETE_COMPONENTS"
    elif abs(delta) <= 0.05:
        status = "EXACT_MATCH"
    elif delta > 0:
        status = "TOTAL_INCLUDES_OUTSIDE_RFA_OR_OTHER"
    else:
        status = "COMPONENT_SUM_EXCEEDS_TOTAL"
    return {
        "component_sum_vdf_mdf_of_km2": component_sum,
        "reported_total_km2": float(total) if isinstance(total, (int, float)) else None,
        "difference_km2": delta,
        "unit": record.get("unit") or "km2",
        "reconciliation_status": status,
        "arithmetic_valid": status != "COMPONENT_SUM_EXCEEDS_TOTAL",
    }


def validate_official_record(payload: dict[str, Any]) -> list[str]:
    errors = []
    if payload.get("source", {}).get("source_type", "GOVERNMENT_DATASET") != "GOVERNMENT_DATASET":
        errors.append("source.source_type must be GOVERNMENT_DATASET")
    if not 1000 <= payload.get("assessment_year", 0) <= 9999:
        errors.append("assessment_year must be a four-digit year")
    level = payload.get("geography_level")
    if level not in ("STATE", "DISTRICT"):
        errors.append("geography_level must be STATE or DISTRICT")
    if not str(payload.get("state", "")).strip():
        errors.append("state is required")
    if level == "DISTRICT" and not str(payload.get("district", "")).strip():
        errors.append("district is required for DISTRICT records")
    if level == "STATE" and payload.get("district") is not None:
        errors.append("district must be null for STATE records")
    if not str(payload.get("provenance_reference", "")).strip():
        errors.append("provenance_reference is required")
    if payload.get("quality_status") not in ("UNVERIFIED", "EXTRACTED", "VALIDATED", "REJECTED"):
        errors.append("quality_status is invalid")
    for field in ("forest_cover_area", "very_dense_forest_area", "moderately_dense_forest_area", "open_forest_area", "mangrove_area"):
        value = payload.get(field)
        if value is not None and value < 0:
            errors.append(f"{field} must be non-negative")
    percentage = payload.get("forest_cover_percentage")
    if percentage is not None and not 0 <= percentage <= 100:
        errors.append("forest_cover_percentage must be between 0 and 100")
    arith = compute_forest_cover_arithmetic(payload)
    if not arith["arithmetic_valid"]:
        errors.append(
            f"component sum (VDF+MDF+OF={arith['component_sum_vdf_mdf_of_km2']}) exceeds reported forest_cover_area ({arith['reported_total_km2']})"
        )
    return errors


def persist_official_forest_cover(payload: dict[str, Any], idempotency_key: str | None = None) -> dict[str, Any]:
    conn = get_connection()
    try:
        key = idempotency_key or payload.get("idempotency_key")
        body = dict(payload)
        body.pop("idempotency_key", None)
        fingerprint = _fingerprint(body)
        record_id = _record_id(payload)

        if key:
            existing_key = conn.execute(
                "SELECT record_id, request_fingerprint FROM official_forest_cover_record WHERE idempotency_key = ?",
                (key,),
            ).fetchone()
            if existing_key:
                if existing_key[1] != fingerprint:
                    conn.rollback()
                    return {"status": "CONFLICT", "record_id": existing_key[0], "http_status": 409}
                conn.commit()
                return {"status": "REPLAY", "record_id": existing_key[0], "http_status": 200}

        existing = conn.execute(
            "SELECT request_fingerprint FROM official_forest_cover_record WHERE record_id = ?",
            (record_id,),
        ).fetchone()
        if existing:
            if existing[0] != fingerprint:
                conn.rollback()
                return {"status": "CONFLICT", "record_id": record_id, "http_status": 409}
            conn.commit()
            return {"status": "REPLAY", "record_id": record_id, "http_status": 200}

        source = payload["source"]
        dataset = payload["dataset"]
        existing_source = conn.execute(
            "SELECT source_type, title, publisher, url, retrieved_at FROM source WHERE source_id = ?",
            (source["source_id"],),
        ).fetchone()
        if existing_source and (
            tuple(existing_source[:4]) != ("GOVERNMENT_DATASET", source["source_name"], source["publisher"], source["source_url"])
            or _normalize_utc_timestamp(existing_source[4]) != _normalize_utc_timestamp(source["retrieved_at"])
        ):
            conn.rollback()
            return {"status": "CONFLICT", "record_id": record_id, "http_status": 409}
        conn.execute(
            """
            INSERT INTO source (source_id, source_type, title, publisher, url, citation, retrieved_at, is_synthetic, notes)
            VALUES (?, 'GOVERNMENT_DATASET', ?, ?, ?, ?, ?, FALSE, ?)
            ON CONFLICT (source_id) DO NOTHING
            """,
            (source["source_id"], source["source_name"], source["publisher"], source["source_url"], source.get("citation"), source["retrieved_at"], "Official government dataset"),
        )
        existing_dataset = conn.execute(
            "SELECT dataset_name, source_id, methodology FROM dataset WHERE dataset_id = ?",
            (dataset["dataset_id"],),
        ).fetchone()
        if existing_dataset and existing_dataset != (dataset["dataset_name"], source["source_id"], dataset.get("methodology")):
            conn.rollback()
            return {"status": "CONFLICT", "record_id": record_id, "http_status": 409}
        conn.execute(
            """
            INSERT INTO dataset (dataset_id, dataset_name, source_id, methodology, schema_version, created_at, status)
            VALUES (?, ?, ?, ?, '0.9.4', CURRENT_TIMESTAMP, 'REGISTERED')
            ON CONFLICT (dataset_id) DO NOTHING
            """,
            (dataset["dataset_id"], dataset["dataset_name"], source["source_id"], dataset.get("methodology")),
        )
        run_id = "RUN-" + hashlib.sha256((dataset["dataset_id"] + fingerprint).encode("utf-8")).hexdigest()[:32]
        conn.execute(
            """
            INSERT INTO processing_run (run_id, source_id, dataset_id, pipeline_stage, status, input_ref, output_ref, started_at, finished_at, actor)
            VALUES (?, ?, ?, 'OFFICIAL_DATASET_INGESTION', 'DONE', ?, ?, ?, ?, 'official-forest-cover-api')
            ON CONFLICT (run_id) DO NOTHING
            """,
            (run_id, source["source_id"], dataset["dataset_id"], source["source_url"], record_id, _utc_now(), _utc_now()),
        )
        conn.execute(
            """
            INSERT INTO official_forest_cover_record (
                record_id, dataset_id, source_record_id, assessment_year, geography_level, state, district,
                boundary_reference, forest_cover_area, forest_cover_percentage, very_dense_forest_area,
                moderately_dense_forest_area, open_forest_area, mangrove_area, unit, methodology,
                quality_status, provenance_reference, request_fingerprint, idempotency_key, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            """,
            (record_id, dataset["dataset_id"], payload.get("source_record_id"), payload["assessment_year"], payload["geography_level"], payload["state"], payload.get("district"), payload.get("boundary_reference"), payload.get("forest_cover_area"), payload.get("forest_cover_percentage"), payload.get("very_dense_forest_area"), payload.get("moderately_dense_forest_area"), payload.get("open_forest_area"), payload.get("mangrove_area"), payload.get("unit"), payload.get("methodology"), payload.get("quality_status", "UNVERIFIED"), payload["provenance_reference"], fingerprint, key),
        )
        conn.commit()
        return {"status": "ACCEPTED", "record_id": record_id, "http_status": 201}
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def _table_exists(conn, table_name: str) -> bool:
    if conn.is_postgres:
        row = conn.execute(
            "SELECT count(*) FROM information_schema.tables WHERE table_name = ?",
            (table_name,),
        ).fetchone()
    else:
        row = conn.execute(
            "SELECT count(*) FROM sqlite_master WHERE type='table' AND name = ?",
            (table_name,),
        ).fetchone()
    return bool(row and row[0] > 0)


def retrieve_official_forest_cover(record_id: str):
    conn = get_connection()
    try:
        if not _table_exists(conn, "official_forest_cover_record"):
            return None
        row = conn.execute(
            """
            SELECT r.record_id, r.dataset_id, d.dataset_name, s.source_id, s.title, s.publisher, s.url,
                   s.retrieved_at, r.source_record_id, r.assessment_year, r.geography_level, r.state,
                   r.district, r.boundary_reference, r.forest_cover_area, r.forest_cover_percentage,
                   r.very_dense_forest_area, r.moderately_dense_forest_area, r.open_forest_area,
                   r.mangrove_area, r.unit, r.methodology, r.quality_status, r.provenance_reference
            FROM official_forest_cover_record r
            JOIN dataset d ON d.dataset_id = r.dataset_id
            JOIN source s ON s.source_id = d.source_id
            WHERE r.record_id = ?
            """,
            (record_id,),
        ).fetchone()
        if not row:
            return None
        return _row_to_dict(row)
    finally:
        conn.close()


def _is_test_or_probe_official_row(row_dict: dict[str, Any]) -> bool:
    """Return True when an official record is UNVERIFIED/REJECTED or a test/probe fixture."""
    qstatus = str(row_dict.get("quality_status") or "").strip().upper()
    if qstatus in ("UNVERIFIED", "REJECTED"):
        return True
    return _is_test_or_probe_record(row_dict)


def list_official_forest_cover(
    dataset_id: str | None = None,
    include_test: bool = False,
    include_unverified: bool = False,
):
    conn = get_connection()
    try:
        if not _table_exists(conn, "official_forest_cover_record"):
            return []
        if dataset_id:
            rows = conn.execute(
                """
                SELECT r.record_id, r.dataset_id, d.dataset_name, s.source_id, s.title, s.publisher, s.url,
                    s.retrieved_at, r.source_record_id, r.assessment_year, r.geography_level, r.state,
                    r.district, r.boundary_reference, r.forest_cover_area, r.forest_cover_percentage,
                    r.very_dense_forest_area, r.moderately_dense_forest_area, r.open_forest_area,
                    r.mangrove_area, r.unit, r.methodology, r.quality_status, r.provenance_reference
                FROM official_forest_cover_record r
                JOIN dataset d ON d.dataset_id = r.dataset_id
                JOIN source s ON s.source_id = d.source_id
                WHERE r.dataset_id = ? ORDER BY r.geography_level, r.state, r.district
                """,
                (dataset_id,),
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT r.record_id, r.dataset_id, d.dataset_name, s.source_id, s.title, s.publisher, s.url,
                    s.retrieved_at, r.source_record_id, r.assessment_year, r.geography_level, r.state,
                    r.district, r.boundary_reference, r.forest_cover_area, r.forest_cover_percentage,
                    r.very_dense_forest_area, r.moderately_dense_forest_area, r.open_forest_area,
                    r.mangrove_area, r.unit, r.methodology, r.quality_status, r.provenance_reference
                FROM official_forest_cover_record r
                JOIN dataset d ON d.dataset_id = r.dataset_id
                JOIN source s ON s.source_id = d.source_id
                ORDER BY r.assessment_year DESC, r.geography_level, r.state, r.district
                """
            ).fetchall()
        records = [_row_to_dict(row) for row in rows]
        if not include_test:
            records = [r for r in records if not r.get("is_test_or_probe")]
        if not include_unverified:
            records = [r for r in records if str(r.get("quality_status") or "").upper() not in ("UNVERIFIED", "REJECTED")]
        return records
    finally:
        conn.close()


def _reconcile_forest_cover_components(
    forest_cover_area: float | None,
    vdf: float | None,
    mdf: float | None,
    of: float | None,
) -> dict[str, Any]:
    """Reconcile total forest cover against canopy-density components (VDF + MDF + OF)."""
    if vdf is not None and mdf is not None and of is not None:
        component_sum = round(float(vdf) + float(mdf) + float(of), 2)
    else:
        component_sum = None

    if forest_cover_area is not None and component_sum is not None:
        delta = round(float(forest_cover_area) - component_sum, 2)
        if delta < -0.05:
            status = "COMPONENT_EXCEEDS_TOTAL"
        elif abs(delta) <= 0.05:
            status = "RECONCILED"
        else:
            status = "PARTIAL_COMPONENTS_OUTSIDE_RFA"
    else:
        delta = None
        status = "UNAVAILABLE"

    return {
        "component_sum_km2": component_sum,
        "reconciliation_delta_km2": delta,
        "reconciliation_status": status,
    }


def _row_to_dict(row):
    reconciliation = _reconcile_forest_cover_components(row[14], row[16], row[17], row[18])
    record = {
        "record_id": row[0], "dataset_id": row[1], "dataset_name": row[2],
        "source": {"source_id": row[3], "source_name": row[4], "publisher": row[5], "source_url": row[6], "retrieved_at": row[7]},
        "source_record_id": row[8], "assessment_year": row[9], "geography_level": row[10],
        "state": row[11], "district": row[12], "boundary_reference": row[13],
        "forest_cover_area": row[14], "forest_cover_percentage": row[15],
        "very_dense_forest_area": row[16], "moderately_dense_forest_area": row[17],
        "open_forest_area": row[18], "mangrove_area": row[19], "unit": row[20],
        "methodology": row[21], "quality_status": row[22], "provenance_reference": row[23],
        **reconciliation,
    }
    record["is_test_or_probe"] = _is_test_or_probe_record(record)
    record["arithmetic"] = compute_forest_cover_arithmetic(record)
    return record
