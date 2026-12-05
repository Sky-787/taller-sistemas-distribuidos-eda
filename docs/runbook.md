# Runbook Operacional — Coworking Platform

## 1. Despliegue Local con Observabilidad (LAB 17)
```bash
docker compose -f docker-compose-observability.yml up --build -d
```

### Interfaces y Puertos
| Servicio | URL / Puerto | Credenciales / Notas |
|---|---|---|
| `orders-service` (Swagger) | `http://localhost:8002/docs` | API FastAPI v5.1.0 |
| `orders-service` (Prometheus) | `http://localhost:8002/metrics` | Endpoint pull `/metrics` |
| Jaeger UI (Trazas OTel) | `http://localhost:16686` | Sin autenticación |
| Prometheus UI & Alertas | `http://localhost:9090` | Targets y `/alerts` |
| Grafana Dashboards | `http://localhost:3000` | `admin` / `admin` |
| PostgreSQL | `localhost:5432` | DB `coworking`, user `postgres` |
| Postgres Exporter | `http://localhost:9187/metrics` | Métricas de PostgreSQL |

## 2. Diagnóstico Rápido de Incidentes
1. **Prometheus Target `DOWN`:** Verificar estado del contenedor (`docker compose -f docker-compose-observability.yml ps`) y conectividad interna (`orders-service:8002/metrics`, `postgres-exporter:9187/metrics`).
2. **Latencia alta en `/orders`:** Abrir Jaeger (`http://localhost:16686`), filtrar servicio `orders-service` y revisar duración por span (FastAPI vs SQLAlchemy vs HTTPX hacia `catalog-service`).
3. **Circuit Breaker en estado `OPEN` (`circuit_breaker_state == 2`):**
   - Consultar estado: `GET http://localhost:8002/resilience/circuit-breaker`
   - Verificar que `POST /orders` siga respondiendo vía `EVENT_CACHE_FALLBACK`.
   - Restaurar `catalog-service` y restablecer manualmente si aplica: `POST http://localhost:8002/resilience/circuit-breaker/reset`.
4. **Mensajes fallidos en SQS:** Revisar `catalog-events-dlq` (Dead Letter Queue tras 3 reintentos) y logs de `consumer-lambda` en CloudWatch.

## 3. Game Day (Chaos Engineering)
- **Simulación segura (AWS):** `bash chaos/experiments/game-day.sh` (`DRY_RUN=true` por defecto).
- **Ejecución real en laboratorio AWS:** `DRY_RUN=false CHAOS_APPROVED=YES QUEUE_URL=... API_URL=... bash chaos/experiments/game-day.sh`
- **Validación local en Docker (Windows):** `powershell -ExecutionPolicy Bypass -File chaos/experiments/game-day-local.ps1`
