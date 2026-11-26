"""OrderFlow FastAPI microservice with observability, health probes, and security headers."""

from contextlib import asynccontextmanager
import random
import time
from typing import Literal
import uuid

from fastapi import FastAPI, HTTPException, Query, Request, Response, status
from fastapi.responses import JSONResponse
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, Histogram, generate_latest
from pydantic import BaseModel, Field

from app.config import Settings, get_settings
from app.logging_utils import configure_logging
from app.storage import OrderStore

HTTP_REQUESTS_TOTAL = Counter(
    "orderflow_http_requests_total",
    "Total HTTP requests processed by OrderFlow",
    ["method", "endpoint", "status", "track"],
)
HTTP_REQUEST_DURATION_SECONDS = Histogram(
    "orderflow_http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["method", "endpoint", "track"],
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5),
)
ORDERS_CREATED_TOTAL = Counter(
    "orderflow_orders_created_total",
    "Total orders created by status and deployment track",
    ["status", "track"],
)
ACTIVE_ORDERS_GAUGE = Gauge(
    "orderflow_active_orders_gauge",
    "Current count of persisted orders in the store",
)


class CreateOrderRequest(BaseModel):
    customer_id: str = Field(..., min_length=2, max_length=64)
    item_sku: str = Field(..., min_length=2, max_length=64)
    quantity: int = Field(..., ge=1, le=10000)
    unit_price: float = Field(..., gt=0.0, le=1000000.0)


class UpdateOrderStatusRequest(BaseModel):
    status: Literal["pending", "confirmed", "shipped", "cancelled"]


def create_app(settings: Settings | None = None) -> FastAPI:
    """Application factory supporting isolated test and deployment configurations."""
    cfg = settings or get_settings()
    logger = configure_logging(cfg)
    store = OrderStore(cfg.db_path)

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        ACTIVE_ORDERS_GAUGE.set(store.count_orders())
        logger.info("OrderFlow service started")
        yield
        store.close()
        logger.info("OrderFlow service stopped")

    application = FastAPI(
        title="OrderFlow DevOps Capstone API",
        version=cfg.app_version,
        description="Cloud-native order processing service for end-to-end DevOps automation.",
        lifespan=lifespan,
    )
    application.state.settings = cfg
    application.state.store = store
    application.state.logger = logger

    @application.middleware("http")
    async def observability_and_security_middleware(request: Request, call_next):
        request_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex[:12]
        start = time.perf_counter()

        if (
            cfg.simulate_error_rate > 0
            and request.url.path.startswith("/api/")
            and random.random() < cfg.simulate_error_rate
        ):
            response = JSONResponse(
                status_code=500,
                content={"detail": "Injected canary fault for rollback verification"},
            )
        else:
            response = await call_next(request)

        elapsed_s = time.perf_counter() - start
        latency_ms = round(elapsed_s * 1000, 3)

        route = request.scope.get("route")
        endpoint = getattr(route, "path", request.url.path)

        HTTP_REQUESTS_TOTAL.labels(
            method=request.method,
            endpoint=endpoint,
            status=str(response.status_code),
            track=cfg.deployment_track,
        ).inc()
        HTTP_REQUEST_DURATION_SECONDS.labels(
            method=request.method,
            endpoint=endpoint,
            track=cfg.deployment_track,
        ).observe(elapsed_s)

        response.headers["X-Request-ID"] = request_id
        response.headers["X-Deployment-Track"] = cfg.deployment_track
        response.headers["X-App-Version"] = cfg.app_version
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Cache-Control"] = "no-store"

        logger.info(
            "http_request",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "latency_ms": latency_ms,
                "client_ip": request.client.host if request.client else "unknown",
            },
        )
        return response

    @application.get("/", tags=["meta"])
    def root() -> dict[str, str]:
        return {
            "service": cfg.app_name,
            "version": cfg.app_version,
            "track": cfg.deployment_track,
            "environment": cfg.environment,
            "status": "running",
        }

    @application.get("/healthz", tags=["probes"])
    def liveness() -> dict[str, str]:
        return {"status": "alive", "version": cfg.app_version, "track": cfg.deployment_track}

    @application.get("/readyz", tags=["probes"])
    def readiness() -> JSONResponse:
        if not store.ping():
            return JSONResponse(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                content={"status": "not_ready", "database": "unreachable"},
            )
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"status": "ready", "database": "connected", "track": cfg.deployment_track},
        )

    @application.get("/metrics", tags=["observability"])
    def metrics() -> Response:
        ACTIVE_ORDERS_GAUGE.set(store.count_orders())
        return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)

    @application.post(
        "/api/v1/orders",
        status_code=status.HTTP_201_CREATED,
        tags=["orders"],
    )
    def create_order(payload: CreateOrderRequest) -> dict:
        order = store.create_order(
            customer_id=payload.customer_id,
            item_sku=payload.item_sku,
            quantity=payload.quantity,
            unit_price=payload.unit_price,
        )
        ORDERS_CREATED_TOTAL.labels(
            status=order["status"],
            track=cfg.deployment_track,
        ).inc()
        ACTIVE_ORDERS_GAUGE.set(store.count_orders())
        logger.info("order_created", extra={"order_id": order["id"]})
        return order

    @application.get("/api/v1/orders", tags=["orders"])
    def list_orders(
        order_status: Literal["pending", "confirmed", "shipped", "cancelled"] | None = Query(
            default=None, alias="status"
        ),
    ) -> dict:
        orders = store.list_orders(status=order_status)
        return {"count": len(orders), "items": orders}

    @application.get("/api/v1/orders/{order_id}", tags=["orders"])
    def get_order(order_id: str) -> dict:
        order = store.get_order(order_id)
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")
        return order

    @application.patch("/api/v1/orders/{order_id}/status", tags=["orders"])
    def update_order_status(order_id: str, payload: UpdateOrderStatusRequest) -> dict:
        updated = store.update_status(order_id, payload.status)
        if not updated:
            raise HTTPException(status_code=404, detail="Order not found")
        logger.info("order_status_updated", extra={"order_id": order_id})
        return updated

    @application.delete("/api/v1/orders/{order_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["orders"])
    def delete_order(order_id: str) -> Response:
        if not store.delete_order(order_id):
            raise HTTPException(status_code=404, detail="Order not found")
        ACTIVE_ORDERS_GAUGE.set(store.count_orders())
        logger.info("order_deleted", extra={"order_id": order_id})
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    return application


app = create_app()
