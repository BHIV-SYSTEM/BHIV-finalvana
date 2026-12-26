import os
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = ROOT.parents[1] if len(ROOT.parents) > 1 else ROOT

_DEFAULT_SQLITE_PATH = (
    (ROOT / "vana_api.db")
    if (ROOT / "vana_api.db").exists()
    else (REPO_ROOT / "vana_api.db")
).resolve().as_posix()

DB_URL = os.environ.get(
    "VANA_DATABASE_URL",
    f"sqlite:///{_DEFAULT_SQLITE_PATH}",
)


class VANACursor:
    def __init__(self, raw_cursor, is_postgres: bool):
        self._cursor = raw_cursor
        self.is_postgres = is_postgres

    def execute(self, sql: str, params=None):
        if self.is_postgres:
            sql = sql.replace("?", "%s")
        if params:
            self._cursor.execute(sql, params)
        else:
            self._cursor.execute(sql)
        return self

    def fetchone(self):
        return self._cursor.fetchone()

    def fetchall(self):
        return self._cursor.fetchall()


class VANAConn:
    def __init__(self, raw_conn, is_postgres: bool):
        self.raw_conn = raw_conn
        self.is_postgres = is_postgres

    def cursor(self):
        return VANACursor(self.raw_conn.cursor(), self.is_postgres)

    def execute(self, sql: str, params=None):
        cur = self.cursor()
        cur.execute(sql, params)
        return cur

    def commit(self):
        self.raw_conn.commit()

    def rollback(self):
        self.raw_conn.rollback()

    def close(self):
        self.raw_conn.close()


def get_connection() -> VANAConn:
    """
    Open the configured VANA database wrapper.

    SQLite is used for local deterministic API/persistence tests.
    PostgreSQL is the deployment/VM target.
    """
    if DB_URL.startswith("sqlite:///"):
        path = DB_URL.replace("sqlite:///", "", 1)
        if not os.path.isabs(path):
            candidate = ROOT / path
            if candidate.exists():
                path = str(candidate)
            elif (REPO_ROOT / path).exists():
                path = str(REPO_ROOT / path)
            elif (REPO_ROOT / "vana_api.db").exists():
                path = str(REPO_ROOT / "vana_api.db")
            elif (ROOT / "vana_api.db").exists():
                path = str(ROOT / "vana_api.db")
        conn = sqlite3.connect(
            path,
            check_same_thread=False,
        )
        conn.execute("PRAGMA foreign_keys = ON")
        return VANAConn(conn, is_postgres=False)

    if DB_URL.startswith("postgresql://") or DB_URL.startswith("postgres://"):
        try:
            import psycopg2
        except ImportError as exc:
            raise RuntimeError(
                "PostgreSQL backend requires psycopg2-binary."
            ) from exc

        conn = psycopg2.connect(DB_URL)
        return VANAConn(conn, is_postgres=True)

    raise RuntimeError(
        f"Unsupported VANA_DATABASE_URL: {DB_URL}"
    )


def initialize_database() -> None:
    """
    Initialize the locked VANA v0.4 schema.
    """
    if DB_URL.startswith("sqlite:///"):
        migration_path = ROOT / "migrations" / "0001_init_sqlite.sql"
    else:
        migration_path = ROOT / "migrations" / "0001_init.sql"

    sql = migration_path.read_text(encoding="utf-8").lstrip("\ufeff")
    conn = get_connection()

    try:
        if DB_URL.startswith("sqlite:///"):
            conn.raw_conn.executescript(sql)
            official_migration = ROOT / "migrations" / "0008_official_forest_cover_sqlite.sql"
            conn.raw_conn.executescript(official_migration.read_text(encoding="utf-8"))
            gov_migration = ROOT / "migrations" / "0009_governance_decision_records_sqlite.sql"
            conn.raw_conn.executescript(gov_migration.read_text(encoding="utf-8"))
            for alter_stmt in (
                "ALTER TABLE observation ADD COLUMN canonical_record_id TEXT;",
                "ALTER TABLE observation ADD COLUMN is_synthetic INTEGER NOT NULL DEFAULT 0;",
                "ALTER TABLE observation ADD COLUMN synthetic_state TEXT NOT NULL DEFAULT 'UNKNOWN';",
                "ALTER TABLE observation ADD COLUMN provenance_reference TEXT;",
                "ALTER TABLE observation ADD COLUMN contract_version TEXT DEFAULT '2.2';",
                "ALTER TABLE observation ADD COLUMN source_timestamp TEXT;",
                "ALTER TABLE idempotency_record ADD COLUMN canonical_record_id TEXT;",
            ):
                try:
                    conn.execute(alter_stmt)
                except Exception:
                    pass
            conn.execute("""
                CREATE TABLE IF NOT EXISTS sensor_calibration_registry (
                    device_id TEXT PRIMARY KEY,
                    sensor_type TEXT NOT NULL,
                    calibration_cert_sha256 TEXT NOT NULL,
                    calibrated_at TEXT NOT NULL,
                    expires_at TEXT NOT NULL,
                    status TEXT NOT NULL,
                    registered_at TEXT NOT NULL
                );
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS statutory_dispatch_ledger (
                    dispatch_id TEXT PRIMARY KEY,
                    observation_id TEXT NOT NULL REFERENCES observation(observation_id),
                    mission_id TEXT,
                    target_zone TEXT,
                    proposed_action TEXT NOT NULL,
                    officer_id TEXT,
                    admin_id TEXT,
                    quorum_met INTEGER NOT NULL DEFAULT 0,
                    dispatch_mode TEXT NOT NULL,
                    status TEXT NOT NULL,
                    flight_plan_json TEXT,
                    receipt_sha256 TEXT NOT NULL,
                    dispatched_at TEXT NOT NULL
                );
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS _migrations_log (
                    filename TEXT PRIMARY KEY,
                    applied_at TEXT NOT NULL
                );
            """)
            conn.commit()
        else:
            pg_migrations = [
                f for f in sorted((ROOT / "migrations").glob("[0-9]*.sql"))
                if not f.name.endswith("_sqlite.sql")
            ]
            with conn.raw_conn.cursor() as cursor:
                for mf in pg_migrations:
                    cursor.execute(mf.read_text(encoding="utf-8").lstrip("\ufeff"))
            conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

