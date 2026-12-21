#!/usr/bin/env python3
"""
VANA / FIN Unified Regression & E2E Real Data Test Runner
=========================================================
Task ID: FIN-VANA-FT-01
Assignee: Ganesh (External Tester)
Executes all unit, contract, integration, and E2E real data suites.
"""

import sys
import json
import time
from pathlib import Path
import pytest

FINALVANA_DIR = Path(__file__).resolve().parent
TESTS_DIR = FINALVANA_DIR / "tests"
MASTERDB_TESTS_DIR = FINALVANA_DIR / "backend" / "group1-masterdb" / "tests"

test_modules = [
    str(TESTS_DIR / "test_e2e_real_data_pipeline.py"),
    str(TESTS_DIR / "test_phase1_external_bridging.py"),
    str(TESTS_DIR / "test_phase1_nagarpranali_alignment.py"),
    str(TESTS_DIR / "test_phase1_product_workflows.py"),
    str(TESTS_DIR / "test_phase2_agent_ecosystem.py"),
    str(TESTS_DIR / "test_phase2_bucket_integration.py"),
    str(TESTS_DIR / "test_phase2_multi_zone.py"),
    str(TESTS_DIR / "test_phase2_nagarpranali_build.py"),
    str(TESTS_DIR / "test_phase3_nagarpranali_integration.py"),
    str(TESTS_DIR / "test_phase3_statutory_actuation.py"),
    str(TESTS_DIR / "test_phase4_nagarpranali_ux.py"),
    str(TESTS_DIR / "test_phase4_cloud_db_hardening.py"),
    str(TESTS_DIR / "audit_phase2.py"),
    str(MASTERDB_TESTS_DIR / "test_official_forest_cover.py"),
]

def main():
    print("=" * 75)
    print("VANA / FIN COMPREHENSIVE REGRESSION & REAL-DATA VERIFICATION RUNNER")
    print("Assignee: Ganesh (External Tester)")
    print(f"Executing {len(test_modules)} authoritative test modules...")
    print("=" * 75)

    t0 = time.time()
    exit_code = pytest.main(["-q", "--no-header"] + test_modules)
    elapsed = round(time.time() - t0, 3)

    summary = {
        "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "exit_code": int(exit_code),
        "success": exit_code == 0,
        "elapsed_seconds": elapsed,
        "modules_tested_count": len(test_modules),
        "test_modules": test_modules,
        "operator": "Ganesh (External Tester)"
    }

    report_path = FINALVANA_DIR / "phase4_verification_report.json"
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print("\n" + "=" * 75)
    print(f"VERIFICATION VERDICT: {'ALL PASS (100%)' if exit_code == 0 else 'DEFECTS DETECTED'}")
    print(f"Elapsed: {elapsed}s | Exit Code: {exit_code}")
    print(f"Saved machine-readable report to: {report_path.name}")
    print("=" * 75)

    return exit_code

if __name__ == "__main__":
    sys.exit(main())
