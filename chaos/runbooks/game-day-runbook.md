# Runbook de Game Day — Chaos Engineering Avanzado

## 1. Objetivo
Validar en un entorno controlado que la plataforma **Coworking** mantiene disponibilidad parcial, activa el patrón **Circuit Breaker**, conserva mensajes en **SQS/DLQ** y expone trazas, métricas y alertas observables durante incidentes simulados.

## 2. Guardas de Seguridad Obligatorias
Antes de ejecutar `chaos/experiments/game-day.sh`:
1. Confirmar que el entorno NO sea producción (`RDS_ID` y `LAMBDA_NAME` de laboratorio).
2. Ejecutar primero en modo simulación (`DRY_RUN=true`, valor por defecto).
3. Solo para laboratorio autorizado, exportar `DRY_RUN=false` y `CHAOS_APPROVED=YES`.
4. Tener abiertas las consolas de observabilidad:
   - Grafana: `http://localhost:3000`
   - Prometheus Alerts: `http://localhost:9090/alerts`
   - Jaeger UI: `http://localhost:16686`

## 3. Matriz de Escenarios y Criterios de Éxito

| # | Escenario | Impacto Esperado | Comportamiento Resiliente Esperado | Evidencia de Observabilidad |
|---|---|---|---|---|
| 1 | Reinicio/Caída de RDS (`aws rds reboot-db-instance`) | Errores temporales de DB | La API no colapsa; health pasa a `degraded` y se recupera al volver RDS; Circuit Breaker evita saturar dependencias. | Métrica `pg_up == 0`, alerta `PostgresExporterDown`, trazas de error en Jaeger. |
| 2 | Concurrencia Lambda = 1 | Throttling / latencia en catálogo | `orders-service` conmuta a `SPACES_CACHE` (EDA fallback) tras abrir el Circuit Breaker (`5` fallos / `5s` timeout). | `circuit_breaker_state == 2`, alerta `CircuitBreakerOpen`, `orders_created_total{fulfillment_source="EVENT_CACHE_FALLBACK"}`. |
| 3 | Breaking Change en contrato API | Cambio de `price_per_hour` a `hourly_rate` | **Tolerant Reader** en `orders-service` mantiene compatibilidad; sin regresiones 500. | Tasa 5xx estable en `orders_requests_total`. |
| 4 | Acumulación en SQS | Ráfaga de eventos `SpaceChanged` | `consumer-fn` procesa en lotes (`BatchSize=10`) y los fallos repetidos (>3) van a `catalog-events-dlq`. | Métricas de cola SQS y logs en CloudWatch. |
| 5 | Fallo de autenticación OpenAI | Clave inválida en `ai-service` (lab aislado) | `ai-service` responde error controlado sin tumbar `orders-service` ni `catalog-service`. | Logs aislados y código HTTP controlado. |

## 4. Procedimiento de Rollback Inmediato
- **Lambda concurrency:** `aws lambda delete-function-concurrency --function-name "$LAMBDA_NAME"`
- **Circuit Breaker local:** `curl -X POST http://localhost:8002/resilience/circuit-breaker/reset`
- **Contenedores locales:** `docker compose -f docker-compose-observability.yml restart orders-service postgres`
