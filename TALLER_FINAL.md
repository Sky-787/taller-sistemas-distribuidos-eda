# Taller Final — Observabilidad, Arquitectura Final y Chaos Engineering Avanzado

## 1. Objetivo General
Completar la plataforma de reservas de coworking (`coworking-platform`) incorporando **observabilidad integral** (trazas distribuidas, métricas e interfaces visuales), **infraestructura como código en Terraform**, **documentación operacional/OpenAPI/costos**, **colección Postman** y un **Game Day** seguro de **Chaos Engineering Avanzado**.

---

## 2. Laboratorios Implementados

### LAB 15: OpenTelemetry (`orders-service/telemetry.py`)
- Configura `TracerProvider` con `Resource(service.name="orders-service")` y `BatchSpanProcessor`.
- Exporta trazas vía `OTLPSpanExporter(endpoint=OTEL_ENDPOINT, insecure=True)` hacia Jaeger / OpenTelemetry Collector (puerto gRPC `4317`).
- Instrumentación automática para:
  - **FastAPI** (`FastAPIInstrumentor`, excluyendo `/metrics`).
  - **SQLAlchemy** (`SQLAlchemyInstrumentor`).
  - **HTTPX** (`HTTPXClientInstrumentor`).
- Incluye `inject_trace_context()` para propagación W3C TraceContext (`traceparent`) hacia servicios descendentes, SQS o EventBridge.

### LAB 16: Prometheus Metrics (`orders-service/metrics.py` + `observability/prometheus.yml`)
- Expone `GET /metrics` (exento de Rate Limiting en `orders-service/middleware.py` para evitar bloqueos 429 durante el *scraping*).
- Métricas instrumentadas con `prometheus_client`:
  - `orders_requests_total` (`Counter` por `method`, `endpoint`, `status_code`).
  - `orders_request_duration_seconds` (`Histogram` por `method`, `endpoint`).
  - `orders_created_total` (`Counter` por `fulfillment_source`).
  - `orders_active` (`Gauge`).
  - `catalog_api_calls_total` (`Counter` por `outcome`: `success`, `not_found`, `error`, `circuit_open`).
  - `circuit_breaker_state` (`Gauge`: `0=closed`, `1=half_open`, `2=open`).
- `observability/prometheus.yml` configura scraping cada `15s` hacia `orders-service:8002` y `postgres-exporter:9187`, además de reglas de alerta en `observability/alerts.yml`.

### LAB 17: Docker Compose con Observabilidad (`docker-compose-observability.yml`)
Stack local completo de 6 contenedores en la red `coworking-observability-net`:
1. `jaeger` (`jaegertracing/all-in-one:latest`, puertos `16686` UI / `4317` OTLP).
2. `prometheus` (`prom/prometheus:latest`, puerto `9090`).
3. `grafana` (`grafana/grafana:latest`, puerto `3000`, `admin/admin`, datasources **Prometheus** y **Jaeger** + dashboard `Coworking Platform` aprovisionados automáticamente).
4. `postgres` (`postgres:15`, puerto `5432`, con `healthcheck` `pg_isready`).
5. `postgres-exporter` (`prometheuscommunity/postgres-exporter`, puerto `9187`).
6. `orders-service` (`./orders-service`, puerto `8002`, `depends_on` con `condition: service_healthy` sobre `postgres`).

---

## 3. Chaos Engineering Avanzado (`chaos/experiments/game-day.sh`)
- Script con guardas de seguridad obligatorias: `set -Eeuo pipefail`, `DRY_RUN=true` por defecto y autorización explícita `CHAOS_APPROVED=YES` para ejecución real.
- Cubre los 5 escenarios de desastre:
  1. Reinicio de RDS (`aws rds reboot-db-instance`) + verificación HTTP con `Content-Type: application/json` si `API_URL` está definida.
  2. Restricción de concurrencia Lambda (`aws lambda put-function-concurrency --reserved-concurrent-executions 1`).
  3. Cambio incompatible de contrato API (`BreakingChange=true` delegado a pipeline SAM de laboratorio).
  4. Ráfaga controlada de mensajes a SQS (`QUEUE_URL` y `MESSAGES`).
  5. Fallo de autenticación OpenAI simulado en entorno aislado.
- Complementado con `chaos/experiments/game-day-local.ps1` para validación local en Docker/Windows, `chaos/runbooks/game-day-runbook.md` y `chaos/reports/game-day-report.md`.

---

## 4. Entregables del Proyecto Final
- **Terraform (`terraform/`):** `main.tf`, `lambda.tf`, `rds.tf`, `eventbridge.tf`, `outputs.tf`.
- **Observabilidad (`observability/`):** `prometheus.yml`, `alerts.yml`, `grafana-dashboards/`.
- **Documentación (`docs/`):** `api-spec.yaml` (OpenAPI exportado), `runbook.md`, `cost-analysis.md`.
- **Postman (`postman/`):** `coworking.postman_collection.json`.
- **Pruebas (`test_taller_final_observability.py`):** Verificación automatizada de OpenTelemetry, Prometheus, Docker Compose, Game Day y entregables.
