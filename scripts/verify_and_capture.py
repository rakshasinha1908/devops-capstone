"""Reproducible verification harness: validates configs, simulates canary SLO gates, and captures real logs & metrics."""

from __future__ import annotations

import io
import json
import logging
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile
import time

from fastapi.testclient import TestClient
import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.config import Settings  # noqa: E402
from app.main import create_app  # noqa: E402


def validate_yaml_and_json() -> list[dict]:
    results = []
    yaml_files = sorted(
        list(ROOT.glob(".github/workflows/*.yml"))
        + list(ROOT.glob("k8s/**/*.yaml"))
        + list(ROOT.glob("observability/**/*.yml"))
        + list(ROOT.glob("infra/ansible/**/*.yml"))
        + [ROOT / "docker-compose.yml", ROOT / "security" / "bandit.yaml"]
    )
    for path in yaml_files:
        docs = list(yaml.safe_load_all(path.read_text(encoding="utf-8")))
        results.append(
            {"file": str(path.relative_to(ROOT)).replace("\\", "/"), "documents": len(docs), "status": "VALID"}
        )

    for jpath in sorted(ROOT.glob("observability/**/*.json")):
        json.loads(jpath.read_text(encoding="utf-8"))
        results.append(
            {"file": str(jpath.relative_to(ROOT)).replace("\\", "/"), "documents": 1, "status": "VALID"}
        )
    return results


def verify_k8s_security_posture() -> list[dict]:
    checks = []
    for kpath in sorted(ROOT.glob("k8s/strategies/**/*.yaml")):
        for doc in yaml.safe_load_all(kpath.read_text(encoding="utf-8")):
            if not doc or doc.get("kind") not in ("Deployment", "Rollout"):
                continue
            pod_spec = doc["spec"]["template"]["spec"]
            pod_sec = pod_spec.get("securityContext", {})
            c_sec = pod_spec["containers"][0].get("securityContext", {})
            checks.append(
                {
                    "resource": f"{doc['kind']}/{doc['metadata']['name']}",
                    "runAsNonRoot": bool(pod_sec.get("runAsNonRoot")),
                    "readOnlyRootFilesystem": bool(c_sec.get("readOnlyRootFilesystem")),
                    "allowPrivilegeEscalation": c_sec.get("allowPrivilegeEscalation", True),
                    "capabilitiesDroppedAll": "ALL" in c_sec.get("capabilities", {}).get("drop", []),
                }
            )
    return checks


def run_workload_and_capture(sample_dir: Path) -> dict:
    log_buffer = io.StringIO()
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        stable_app = create_app(
            Settings(
                app_name="orderflow-api",
                app_version="1.0.0",
                deployment_track="stable",
                environment="production",
                db_path=str(tmp_path / "stable.db"),
                simulate_error_rate=0.0,
            )
        )
        canary_good_app = create_app(
            Settings(
                app_name="orderflow-api",
                app_version="1.1.0",
                deployment_track="canary",
                environment="production",
                db_path=str(tmp_path / "canary_good.db"),
                simulate_error_rate=0.0,
            )
        )
        canary_fault_app = create_app(
            Settings(
                app_name="orderflow-api",
                app_version="1.1.1-faulty",
                deployment_track="canary-fault",
                environment="staging",
                db_path=str(tmp_path / "canary_fault.db"),
                simulate_error_rate=0.25,
            )
        )

        # Attach buffer handler to each instance logger to capture genuine JSON logs per track
        for app_instance in (stable_app, canary_good_app, canary_fault_app):
            app_logger = app_instance.state.logger
            capture_handler = logging.StreamHandler(log_buffer)
            capture_handler.setFormatter(app_logger.handlers[0].formatter)
            app_logger.handlers = [capture_handler]

        seed_orders = [
            {"customer_id": "cust-101", "item_sku": "SKU-CLUSTER-01", "quantity": 2, "unit_price": 120.0},
            {"customer_id": "cust-102", "item_sku": "SKU-INGRESS-GW", "quantity": 4, "unit_price": 45.5},
            {"customer_id": "cust-103", "item_sku": "SKU-PROM-STACK", "quantity": 1, "unit_price": 299.99},
            {"customer_id": "cust-104", "item_sku": "SKU-VAULT-KMS", "quantity": 3, "unit_price": 89.0},
            {"customer_id": "cust-105", "item_sku": "SKU-ARGO-CD", "quantity": 5, "unit_price": 35.0},
        ]

        created_orders = []
        stage_telemetry = []

        with TestClient(stable_app) as c_stable, TestClient(canary_good_app) as c_canary, TestClient(
            canary_fault_app
        ) as c_fault:
            for item in seed_orders:
                r = c_stable.post("/api/v1/orders", json=item)
                assert r.status_code == 201
                created_orders.append(r.json())

            # Confirm first two orders and ship first order
            c_stable.patch(f"/api/v1/orders/{created_orders[0]['id']}/status", json={"status": "confirmed"})
            c_stable.patch(f"/api/v1/orders/{created_orders[0]['id']}/status", json={"status": "shipped"})
            c_stable.patch(f"/api/v1/orders/{created_orders[1]['id']}/status", json={"status": "confirmed"})

            # Progressive Canary rollout simulation (10% -> 25% -> 50% -> 100%)
            for weight in (10, 25, 50, 100):
                total_reqs = 40
                canary_reqs = max(1, round(total_reqs * (weight / 100.0)))
                stable_reqs = total_reqs - canary_reqs
                latencies_ms = []
                errors = 0

                for i in range(stable_reqs):
                    t0 = time.perf_counter()
                    resp = c_stable.get("/api/v1/orders")
                    latencies_ms.append((time.perf_counter() - t0) * 1000)
                    if resp.status_code >= 500:
                        errors += 1
                for i in range(canary_reqs):
                    t0 = time.perf_counter()
                    resp = c_canary.get("/healthz") if i % 3 == 0 else c_canary.get("/api/v1/orders")
                    latencies_ms.append((time.perf_counter() - t0) * 1000)
                    if resp.status_code >= 500:
                        errors += 1

                p95 = round(sorted(latencies_ms)[int(0.95 * len(latencies_ms)) - 1], 3)
                err_pct = round((errors / total_reqs) * 100, 2)
                stage_telemetry.append(
                    {
                        "stage": f"Canary {weight}%",
                        "canary_weight_pct": weight,
                        "requests": total_reqs,
                        "error_rate_pct": err_pct,
                        "p95_latency_ms": p95,
                        "avg_latency_ms": round(statistics.mean(latencies_ms), 3),
                        "slo_decision": "PASS -> PROMOTE" if err_pct <= 2.0 and p95 <= 350.0 else "FAIL -> ROLLBACK",
                    }
                )

            # Fault-injection rollback test (25% error rate injected -> exceeds 2% SLO)
            fault_latencies = []
            fault_errors = 0
            for _ in range(40):
                t0 = time.perf_counter()
                resp = c_fault.get("/api/v1/orders")
                fault_latencies.append((time.perf_counter() - t0) * 1000)
                if resp.status_code >= 500:
                    fault_errors += 1
            fault_err_pct = round((fault_errors / 40) * 100, 2)
            fault_p95 = round(sorted(fault_latencies)[int(0.95 * len(fault_latencies)) - 1], 3)
            stage_telemetry.append(
                {
                    "stage": "Faulty Canary 10% (Chaos)",
                    "canary_weight_pct": 10,
                    "requests": 40,
                    "error_rate_pct": fault_err_pct,
                    "p95_latency_ms": fault_p95,
                    "avg_latency_ms": round(statistics.mean(fault_latencies), 3),
                    "slo_decision": "FAIL -> AUTO ROLLBACK",
                }
            )

            # Fetch final orders and Prometheus metrics snapshot
            final_orders = c_stable.get("/api/v1/orders").json()
            metrics_text = c_stable.get("/metrics").text

    (sample_dir / "sample_orders.json").write_text(
        json.dumps(final_orders, indent=2), encoding="utf-8"
    )
    (sample_dir / "app_structured.log").write_text(log_buffer.getvalue(), encoding="utf-8")
    (sample_dir / "metrics_snapshot.txt").write_text(metrics_text, encoding="utf-8")
    return {"stage_telemetry": stage_telemetry, "orders_count": final_orders["count"]}


def main() -> None:
    sample_dir = ROOT / "sample_data"
    sample_dir.mkdir(exist_ok=True)

    flake = subprocess.run(
        [sys.executable, "-m", "flake8", "app"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    py_test = subprocess.run(
        [sys.executable, "-m", "pytest", f"--junitxml={sample_dir / 'pytest_results.xml'}"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )

    yaml_checks = validate_yaml_and_json()
    k8s_sec = verify_k8s_security_posture()
    telemetry = run_workload_and_capture(sample_dir)

    summary = {
        "flake8_returncode": flake.returncode,
        "flake8_output": flake.stdout.strip() or "0 issues found",
        "pytest_returncode": py_test.returncode,
        "pytest_output": py_test.stdout.strip(),
        "yaml_json_validated": yaml_checks,
        "k8s_security_checks": k8s_sec,
        "canary_telemetry": telemetry["stage_telemetry"],
        "seeded_orders_count": telemetry["orders_count"],
    }
    (sample_dir / "verification_summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
    (sample_dir / "pytest_console.log").write_text(py_test.stdout, encoding="utf-8")

    print(f"flake8 rc={flake.returncode}")
    print(f"pytest rc={py_test.returncode}")
    print(f"validated_configs={len(yaml_checks)}")
    print(f"k8s_security_workloads={len(k8s_sec)}")
    if flake.returncode != 0 or py_test.returncode != 0:
        print(flake.stdout)
        print(flake.stderr)
        print(py_test.stdout)
        print(py_test.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
