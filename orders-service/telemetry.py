"""
telemetry.py - Trazabilidad Distribuida con OpenTelemetry (LAB 15)
orders-service/telemetry.py

Configura TracerProvider, BatchSpanProcessor y OTLPSpanExporter hacia
Jaeger / OpenTelemetry Collector (gRPC puerto 4317 por defecto), además de
instrumentación automática para FastAPI, SQLAlchemy y HTTPX.
"""

import os
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger("orders-service.telemetry")

_OTEL_INITIALIZED = False


def setup_telemetry(app, engine=None) -> bool:
    """
    Inicializa OpenTelemetry para orders-service.
    - Lee OTEL_ENDPOINT (default: http://localhost:4317; en Docker Compose: http://jaeger:4317).
    - Puede desactivarse en pruebas unitarias con OTEL_ENABLED=false.
    - Retorna True si la instrumentación quedó activa, False si se omitió o falló.
    """
    global _OTEL_INITIALIZED
    if _OTEL_INITIALIZED:
        return True

    if os.getenv("OTEL_ENABLED", "true").lower() in ("false", "0", "no"):
        logger.info("OpenTelemetry deshabilitado vía OTEL_ENABLED=false")
        return False

    try:
        from opentelemetry import trace
        from opentelemetry.sdk.resources import Resource
        from opentelemetry.sdk.trace import TracerProvider
        from opentelemetry.sdk.trace.export import BatchSpanProcessor
        from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
        from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
        from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor
        from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor

        service_name = os.getenv("OTEL_SERVICE_NAME", "orders-service")
        otel_endpoint = os.getenv("OTEL_ENDPOINT", "http://localhost:4317")

        resource = Resource.create({
            "service.name": service_name,
            "service.version": "5.0.0",
            "deployment.environment": os.getenv("ENVIRONMENT", "local"),
        })

        provider = TracerProvider(resource=resource)
        exporter = OTLPSpanExporter(endpoint=otel_endpoint, insecure=True)
        span_processor = BatchSpanProcessor(exporter)
        provider.add_span_processor(span_processor)
        trace.set_tracer_provider(provider)

        FastAPIInstrumentor.instrument_app(app, excluded_urls="metrics")
        if engine is not None:
            try:
                SQLAlchemyInstrumentor().instrument(engine=engine, enable_commenter=True)
            except Exception as sql_exc:
                logger.warning(f"SQLAlchemyInstrumentor omitido: {sql_exc}")
        try:
            HTTPXClientInstrumentor().instrument()
        except Exception as httpx_exc:
            logger.warning(f"HTTPXClientInstrumentor omitido: {httpx_exc}")

        _OTEL_INITIALIZED = True
        logger.info(f"OpenTelemetry inicializado (service={service_name}, endpoint={otel_endpoint})")
        return True
    except Exception as exc:
        logger.warning(f"No se pudo inicializar OpenTelemetry completamente: {exc}")
        return False


def get_tracer(name: str = "orders-service"):
    """Retorna un tracer de OpenTelemetry o un objeto no-op si OTel no está disponible."""
    try:
        from opentelemetry import trace
        return trace.get_tracer(name)
    except Exception:
        return None


def inject_trace_context(carrier: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Inyecta los encabezados W3C TraceContext (traceparent/tracestate) en un diccionario
    para propagar trazas hacia SQS, EventBridge o llamadas salientes.
    """
    target: Dict[str, Any] = dict(carrier or {})
    try:
        from opentelemetry.propagate import inject
        inject(target)
    except Exception as exc:
        logger.debug(f"No se pudo inyectar contexto de traza: {exc}")
    return target
