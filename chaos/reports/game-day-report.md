# Reporte de Ejecución — Game Day (Observabilidad & Resiliencia)

- **Proyecto:** Coworking Platform (`taller-sistemas-distribuidos-eda`)
- **Script:** `chaos/experiments/game-day.sh` (AWS controlado) / `chaos/experiments/game-day-local.ps1` (Docker local)
- **Mecanismos de seguridad:** `DRY_RUN=true` por defecto, validación de binarios (`aws`, `curl`) y confirmación explícita `CHAOS_APPROVED=YES`.

## Checklist de Verificación
1. **OpenTelemetry + Jaeger (`http://localhost:16686`):**
   - Trazas del servicio `orders-service` exportadas vía OTLP gRPC (`jaeger:4317`).
   - Spans HTTP (`FastAPIInstrumentor`), consultas SQL (`SQLAlchemyInstrumentor`) y llamadas salientes (`HTTPXClientInstrumentor`).
2. **Prometheus (`http://localhost:9090`):**
   - Targets `orders-service` (`orders-service:8002/metrics`) y `postgres` (`postgres-exporter:9187/metrics`) en estado **UP**.
   - Reglas de alerta cargadas desde `observability/alerts.yml`.
3. **Grafana (`http://localhost:3000`):**
   - Datasources **Prometheus** y **Jaeger** aprovisionados automáticamente.
   - Dashboard *Coworking Platform - Observabilidad Orders & PostgreSQL* operativo.
4. **Circuit Breaker y Fallback EDA:**
   - Ante 5 fallos consecutivos de `catalog-service`, `circuit_breaker_state` cambia a `2` (`OPEN`) y dispara la alerta `CircuitBreakerOpen`.
   - `POST /orders` continúa creando reservas usando `EVENT_CACHE_FALLBACK`.
