"""
metrics.py - Métricas Prometheus para orders-service (LAB 16)
orders-service/metrics.py

Expone contadores, histogramas y gauges con prometheus_client para
recolección mediante modelo pull en el endpoint GET /metrics.
"""

import time
import logging
from fastapi import Request, Response
from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST

logger = logging.getLogger("orders-service.metrics")

# ─── Métricas requeridas por LAB 16 ──────────────────────────────────
orders_requests_total = Counter(
    "orders_requests_total",
    "Total de solicitudes HTTP recibidas por orders-service",
    ["method", "endpoint", "status_code"],
)

orders_request_duration_seconds = Histogram(
    "orders_request_duration_seconds",
    "Duración de las solicitudes HTTP en orders-service (segundos)",
    ["method", "endpoint"],
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0),
)

orders_created_total = Counter(
    "orders_created_total",
    "Total de órdenes de reserva creadas en orders-service",
    ["fulfillment_source"],
)

orders_active = Gauge(
    "orders_active",
    "Número actual de órdenes activas (CONFIRMED) registradas en el servicio",
)

catalog_api_calls_total = Counter(
    "catalog_api_calls_total",
    "Total de llamadas realizadas hacia catalog-service",
    ["outcome"],
)

circuit_breaker_state = Gauge(
    "circuit_breaker_state",
    "Estado actual del Circuit Breaker hacia catalog-service (0=closed, 1=half_open, 2=open)",
)


def update_circuit_breaker_metric(state: str) -> None:
    """Actualiza el Gauge de estado del Circuit Breaker."""
    mapping = {"closed": 0, "half_open": 1, "open": 2}
    circuit_breaker_state.set(mapping.get(str(state).lower(), 0))


def _resolve_route_path(request: Request) -> str:
    """Obtiene la plantilla de ruta FastAPI para evitar explosión de cardinalidad."""
    route = request.scope.get("route")
    if route is not None and getattr(route, "path", None):
        return route.path
    return request.url.path


async def metrics_middleware(request: Request, call_next):
    """
    Middleware HTTP que mide latencia y cuenta solicitudes por método, ruta y código HTTP.
    Excluye /metrics para evitar ruido de autorrecolección.
    """
    if request.url.path == "/metrics":
        return await call_next(request)

    start_time = time.perf_counter()
    status_code = "500"
    try:
        response = await call_next(request)
        status_code = str(response.status_code)
        return response
    finally:
        duration = time.perf_counter() - start_time
        endpoint = _resolve_route_path(request)
        method = request.method
        orders_requests_total.labels(
            method=method,
            endpoint=endpoint,
            status_code=status_code,
        ).inc()
        orders_request_duration_seconds.labels(
            method=method,
            endpoint=endpoint,
        ).observe(duration)


def metrics_response() -> Response:
    """Genera la respuesta HTTP compatible con Prometheus (/metrics)."""
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)
