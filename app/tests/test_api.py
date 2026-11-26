"""Unit and integration tests for OrderFlow API, observability, and security headers."""

import json
import logging
from pathlib import Path

from fastapi.testclient import TestClient
import pytest

from app.config import Settings
from app.main import create_app


@pytest.fixture()
def client(tmp_path: Path):
    db_file = tmp_path / "test_orders.db"
    settings = Settings(
        app_name="orderflow-api",
        app_version="1.2.0",
        deployment_track="canary",
        environment="test",
        log_level="INFO",
        db_path=str(db_file),
        simulate_error_rate=0.0,
    )
    app = create_app(settings)
    with TestClient(app) as test_client:
        yield test_client


def test_root_and_probes(client: TestClient) -> None:
    root = client.get("/")
    assert root.status_code == 200
    body = root.json()
    assert body["service"] == "orderflow-api"
    assert body["version"] == "1.2.0"
    assert body["track"] == "canary"

    healthz = client.get("/healthz")
    assert healthz.status_code == 200
    assert healthz.json()["status"] == "alive"

    readyz = client.get("/readyz")
    assert readyz.status_code == 200
    assert readyz.json()["database"] == "connected"


def test_security_and_deployment_headers(client: TestClient) -> None:
    resp = client.get("/healthz")
    assert resp.headers["X-Deployment-Track"] == "canary"
    assert resp.headers["X-App-Version"] == "1.2.0"
    assert resp.headers["X-Content-Type-Options"] == "nosniff"
    assert resp.headers["X-Frame-Options"] == "DENY"
    assert resp.headers["Referrer-Policy"] == "no-referrer"
    assert "X-Request-ID" in resp.headers


def test_order_crud_lifecycle(client: TestClient) -> None:
    create_resp = client.post(
        "/api/v1/orders",
        json={
            "customer_id": "cust-1001",
            "item_sku": "SKU-K8S-NODE",
            "quantity": 3,
            "unit_price": 49.5,
        },
    )
    assert create_resp.status_code == 201
    order = create_resp.json()
    order_id = order["id"]
    assert order["total_amount"] == 148.5
    assert order["status"] == "pending"

    list_resp = client.get("/api/v1/orders")
    assert list_resp.status_code == 200
    assert list_resp.json()["count"] == 1

    get_resp = client.get(f"/api/v1/orders/{order_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["item_sku"] == "SKU-K8S-NODE"

    patch_resp = client.patch(
        f"/api/v1/orders/{order_id}/status",
        json={"status": "confirmed"},
    )
    assert patch_resp.status_code == 200
    assert patch_resp.json()["status"] == "confirmed"

    filtered = client.get("/api/v1/orders?status=confirmed")
    assert filtered.status_code == 200
    assert filtered.json()["count"] == 1

    delete_resp = client.delete(f"/api/v1/orders/{order_id}")
    assert delete_resp.status_code == 204

    missing = client.get(f"/api/v1/orders/{order_id}")
    assert missing.status_code == 404


def test_validation_rejects_invalid_order(client: TestClient) -> None:
    bad_resp = client.post(
        "/api/v1/orders",
        json={
            "customer_id": "x",
            "item_sku": "SKU-1",
            "quantity": 0,
            "unit_price": -5.0,
        },
    )
    assert bad_resp.status_code == 422


def test_prometheus_metrics_exposed(client: TestClient) -> None:
    client.post(
        "/api/v1/orders",
        json={
            "customer_id": "cust-2002",
            "item_sku": "SKU-OBS-AGENT",
            "quantity": 2,
            "unit_price": 25.0,
        },
    )
    metrics_resp = client.get("/metrics")
    assert metrics_resp.status_code == 200
    text = metrics_resp.text
    assert "orderflow_http_requests_total" in text
    assert "orderflow_http_request_duration_seconds" in text
    assert "orderflow_orders_created_total" in text
    assert "orderflow_active_orders_gauge" in text


def test_structured_json_logging_format(tmp_path: Path, capsys) -> None:
    settings = Settings(
        app_name="orderflow-api",
        app_version="1.2.0",
        deployment_track="blue",
        environment="test",
        db_path=str(tmp_path / "log_test.db"),
    )
    app = create_app(settings)
    with TestClient(app) as tc:
        tc.get("/healthz")

    captured = capsys.readouterr()
    lines = [line for line in captured.out.strip().splitlines() if line.strip()]
    assert lines, "Expected JSON log lines on stdout"
    parsed = json.loads(lines[-1])
    assert parsed["service"] == "orderflow-api"
    assert parsed["track"] == "blue"
    assert "timestamp" in parsed
    assert logging.getLevelName(parsed["level"]) is not None
