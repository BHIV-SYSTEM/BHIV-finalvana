#!/usr/bin/env python3
"""
VANA Local Orchestrator — Start all local VANA microservices & UI gateway.
==========================================================================
FOR LOCAL DEVELOPMENT ONLY (production VM deployment uses Docker / Nginx / systemd).

Reads optional overrides from root `.env` (without overriding existing OS env vars):
  - VANA_G1_PORT       (default: 8013)
  - VANA_AUTH_PORT     (default: 8000)
  - VANA_FRONTEND_PORT (default: 8080)
  - VANA_DATABASE_URL  (default: sqlite:///vana.db)
  - VANA_G2_URL        (default: https://niyantran.blackholeinfiverse.com)
"""

import os
import sys
import time
import signal
import subprocess
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PYTHON_EXE = sys.executable


def load_dotenv_if_present():
    env_file = ROOT / ".env"
    if not env_file.is_file():
        return
    try:
        for raw_line in env_file.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            if key:
                os.environ.setdefault(key, val)
    except Exception:
        pass


def check_port_ready(url, timeout=15):
    start = time.time()
    while time.time() - start < timeout:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "VANA-Healthcheck"})
            with urllib.request.urlopen(req, timeout=1) as resp:
                if resp.status in (200, 204):
                    return True
        except Exception:
            time.sleep(0.5)
    return False


def main():
    load_dotenv_if_present()

    g1_port = os.environ.get("VANA_G1_PORT", "8013")
    auth_port = os.environ.get("VANA_AUTH_PORT", "8000")
    vaani_port = os.environ.get("VAANI_TTS_PORT", "8016")
    fe_port = os.environ.get("VANA_FRONTEND_PORT", "8080")
    g2_url = os.environ.get("VANA_G2_URL", "https://niyantran.blackholeinfiverse.com")
    voice_enabled = os.environ.get("VAANI_VOICE_ENABLED", "true").strip().lower() in ("1", "true", "yes", "on")

    # Authoritative shared database URL across Group 1 MasterDB and Unified Auth
    shared_db_url = os.environ.get("VANA_DATABASE_URL", "").strip() or (
        f"sqlite:///{(ROOT / 'vana_api.db').resolve().as_posix()}"
    )

    print("=" * 65)
    print("  Starting VANA Local Development Environment")
    print("=" * 65)

    processes = []

    # 0. Safe idempotent database initialization & baseline seeding
    g1_dir = ROOT / "backend" / "group1-masterdb"
    env_g1 = os.environ.copy()
    env_g1.setdefault("VANA_ENV", "development")
    env_g1["VANA_DATABASE_URL"] = shared_db_url
    env_g1["PYTHONPATH"] = str(g1_dir)

    print(f"\n[0/4] Initializing authoritative VANA database ({shared_db_url}) ...")
    init_code = (
        "import sys; from pathlib import Path; "
        "root = Path(r'" + str(ROOT) + "'); "
        "sys.path.insert(0, str(root / 'backend')); "
        "sys.path.insert(0, str(root / 'backend' / 'group1-masterdb')); "
        "from api.db import initialize_database; initialize_database(); "
        "import auth_service; auth_service.init_users_table(); "
        "import unified_auth_runtime; unified_auth_runtime.init_governance_audit_table(); "
        "import seed; "
        "print('[DB Bootstrap] MasterDB & Auth schema ready.')"
    )
    subprocess.run(
        [PYTHON_EXE, "-c", init_code],
        cwd=str(g1_dir),
        env=env_g1,
        check=True,
    )

    # 1. Start Group 1 MasterDB
    print(f"\n[1/4] Starting Group 1 MasterDB API on http://127.0.0.1:{g1_port} ...")
    p_g1 = subprocess.Popen(
        [PYTHON_EXE, "-m", "uvicorn", "api.main:app", "--host", "127.0.0.1", "--port", g1_port, "--log-level", "warning"],
        cwd=str(g1_dir),
        env=env_g1,
    )
    processes.append(("Group 1 MasterDB", p_g1))

    # 2. Start Vaani Sovereign Voice Platform (Vanni-TTS Sentinel) before Unified Auth
    vaani_dir = ROOT / "backend" / "vanni_tts"
    if voice_enabled and vaani_dir.is_dir():
        env_vaani = os.environ.copy()
        env_vaani["PYTHONPATH"] = str(vaani_dir)
        env_vaani.setdefault("PORT", vaani_port)
        print(f"[2/4] Starting Vanni-TTS Sentinel on http://127.0.0.1:{vaani_port} ...")
        p_vaani = subprocess.Popen(
            [PYTHON_EXE, "-m", "uvicorn", "sentinel.main:app", "--host", "127.0.0.1", "--port", vaani_port, "--log-level", "warning"],
            cwd=str(vaani_dir),
            env=env_vaani,
        )
        processes.append(("Vanni-TTS Sentinel", p_vaani))
        check_port_ready(f"http://127.0.0.1:{vaani_port}/health", timeout=6)

    # 3. Start Unified Auth & SANSKAR Runtime
    env_auth = os.environ.copy()
    env_auth.setdefault("VANA_ENV", "development")
    env_auth["VANA_DATABASE_URL"] = shared_db_url
    env_auth.setdefault("VAANI_TTS_URL", f"http://127.0.0.1:{vaani_port}")
    env_auth["PYTHONPATH"] = str(ROOT)
    print(f"[3/4] Starting Unified Auth & SANSKAR Runtime on http://127.0.0.1:{auth_port} ...")
    p_auth = subprocess.Popen(
        [PYTHON_EXE, "-m", "uvicorn", "backend.unified_auth_runtime:app", "--host", "127.0.0.1", "--port", auth_port, "--log-level", "warning"],
        cwd=str(ROOT),
        env=env_auth,
    )
    processes.append(("Unified Auth & SANSKAR", p_auth))

    # 4. Start Frontend Control Center Gateway
    frontend_dir = ROOT / "frontend" / "group5-lineage-dashboard" / "vana-control-center"
    env_fe = os.environ.copy()
    env_fe.setdefault("VANA_FRONTEND_PORT", fe_port)
    env_fe.setdefault("VANA_G1_URL", f"http://127.0.0.1:{g1_port}")
    env_fe.setdefault("VANA_BACKEND_URL", f"http://127.0.0.1:{auth_port}")
    env_fe.setdefault("VANA_G4_URL", f"http://127.0.0.1:{auth_port}")
    print(f"[4/4] Starting VANA Control Center Gateway on http://localhost:{fe_port} ...")
    p_fe = subprocess.Popen(
        [PYTHON_EXE, "server.py"],
        cwd=str(frontend_dir),
        env=env_fe,
    )
    processes.append(("VANA Control Center", p_fe))

    print("\nWaiting for services to become healthy...")
    g1_ok = check_port_ready(f"http://127.0.0.1:{g1_port}/health")
    auth_ok = check_port_ready(f"http://127.0.0.1:{auth_port}/health")
    vaani_ok = check_port_ready(f"http://127.0.0.1:{vaani_port}/health") if voice_enabled else False
    fe_ok = check_port_ready(f"http://localhost:{fe_port}/")

    print("\n" + "=" * 65)
    print("  ALL VANA SERVICES OPERATIONAL")
    print("=" * 65)
    print(f"  - Frontend Control Center:   http://localhost:{fe_port}/       ({'READY' if fe_ok else 'INITIALIZING'})")
    print(f"  - Admin Control Plane:       http://localhost:{fe_port}/admin")
    print(f"  - Group 1 MasterDB API:      http://127.0.0.1:{g1_port}/docs   ({'READY' if g1_ok else 'INITIALIZING'})")
    print(f"  - Unified Auth & Runtime:    http://127.0.0.1:{auth_port}/docs   ({'READY' if auth_ok else 'INITIALIZING'})")
    if voice_enabled:
        print(f"  - Vanni-TTS Voice Gateway:   http://127.0.0.1:{vaani_port}/docs   ({'READY' if vaani_ok else 'INITIALIZING'})")
    print(f"  - Group 2 Science API:       {g2_url}")
    print("=" * 65)
    print("  Accounts are seeded via VANA_*_EMAIL / VANA_*_PASSWORD env vars.")
    print("Press Ctrl+C to terminate all services.\n")

    def shutdown(signum=None, frame=None):
        print("\nStopping all services...")
        for name, p in processes:
            try:
                p.terminate()
            except Exception:
                pass
        time.sleep(1)
        for name, p in processes:
            try:
                p.kill()
            except Exception:
                pass
        print("Shutdown complete.")
        sys.exit(0)

    signal.signal(signal.SIGINT, shutdown)
    signal.signal(signal.SIGTERM, shutdown)

    try:
        while True:
            for name, p in processes:
                if p.poll() is not None:
                    print(f"[WARNING] {name} exited unexpectedly with code {p.returncode}")
            time.sleep(2)
    except KeyboardInterrupt:
        shutdown()


if __name__ == "__main__":
    main()
