# VANA Rollback & Recovery Runbook

## 1. Authoritative Database & Schema Verification
- **SQLite local database:** `finalvana/vana_api.db` (configured via `VANA_DATABASE_URL`, default in `start_local.py`) and `finalvana/backend/group1-masterdb/vana_api.db` (19 tables including `_migrations_log`).
- **Verify 19-table schema:**
  ```powershell
  python -c "import sqlite3; c=sqlite3.connect(r'finalvana\vana_api.db'); t=[r[1] for r in c.execute('PRAGMA table_list').fetchall() if r[0]=='main' and not r[1].startswith('sqlite_')]; print(len(t), '_migrations_log' in t)"
  ```
- **Re-initialize schema safely (idempotent):**
  ```powershell
  python -c "import sys; sys.path.insert(0, r'finalvana\backend\group1-masterdb'); from api.db import initialize_database; initialize_database()"
  ```

## 2. Pre-Deployment Backup (SQLite)
Before applying migrations or seeding new data, create a consistent backup:
```powershell
Copy-Item "finalvana\vana_api.db" "finalvana\vana_api.db.bak.$(Get-Date -Format 'yyyyMMdd_HHmmss')"
```

## 3. Service Startup & Port Conflict Recovery
`python finalvana\start_local.py` starts:
- Group 1 MasterDB API: `127.0.0.1:8013`
- Vanni-TTS Sentinel: `127.0.0.1:8016`
- Unified Auth & SANSKAR Runtime: `127.0.0.1:8000` (override with `VANA_AUTH_PORT`)
- Control Center Gateway: `localhost:8080`

If port `8000` fails with `Errno 10048`:
1. Identify the process holding port `8000`:
   ```powershell
   Get-NetTCPConnection -LocalPort 8000 -State Listen | Select-Object LocalPort,OwningProcess
   ```
2. Stop the conflicting process (`Stop-Process -Id <PID>`) or set `$env:VANA_AUTH_PORT = "8001"` before running `python finalvana\start_local.py`.

## 4. Code & Database Rollback
- **Application rollback:** Revert to the last verified commit on `main` (`git -C finalvana checkout <verified_commit>` or `git -C finalvana revert <commit>`), then restart `start_local.py`.
- **Database rollback:** Stop running VANA processes, restore the pre-deployment backup (`Copy-Item "finalvana\vana_api.db.bak.<timestamp>" "finalvana\vana_api.db" -Force`), and re-run health & regression checks.

## 5. Post-Recovery Verification
```powershell
pytest finalvana\tests\test_p0_defects.py finalvana\tests\test_rbac_and_official_reports.py finalvana\backend\group1-masterdb\tests -v
```
