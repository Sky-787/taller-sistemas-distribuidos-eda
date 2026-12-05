# Taller: Sistemas Distribuidos y Arquitectura de Software (UTP - TDS)
## Microservicios, Chaos Engineering y Migración Serverless Event-Driven (EDA)

Proyecto práctico completo que abarca desde la orquestación de microservicios síncronos con FastAPI y Docker Compose hasta la migración hacia una arquitectura desacoplada y resiliente basada en eventos y Serverless (AWS Lambda, EventBridge, SQS).

---

## 🏗️ Arquitectura del Sistema

```
┌─────────────────┐       ┌─────────────────┐       ┌─────────────────┐
│   API Gateway   │ ────> │     Lambda      │ ────> │   EventBridge   │
│    /spaces      │       │   catalog-fn    │       │  SpaceChanged   │
└─────────────────┘       └─────────────────┘       └─────────────────┘
                                                             │
                                                             ▼
┌─────────────────┐       ┌─────────────────┐       ┌─────────────────┐
│ orders-service  │ <──── │     Lambda      │ <──── │    SQS Queue    │
│  (FastAPI/ECS)  │       │   consumer-fn   │       │ catalog-events  │
└─────────────────┘       └─────────────────┘       └─────────────────┘
```

---

## 📋 Estructura de Laboratorios

### Taller 1: Microservicios y Chaos Engineering
- **LAB 1**: Microservicio `catalog-service` con FastAPI (puerto 8001).
- **LAB 2**: Microservicio `orders-service` dependiente de catálogo (puerto 8002).
- **LAB 3**: Orquestación de contenedores con Docker Compose y red compartida.
- **LAB 4**: Chaos Engineering: simulación de caída de servicio dependiente.
- **LAB 5**: Chaos Engineering: ruptura de contrato API sin versionar.

### Taller 2: Serverless y Event-Driven Architecture (EDA)
- **LAB 6**: Función Serverless `catalog-service` con API Gateway y publicación de eventos `SpaceChanged` en Amazon EventBridge.
- **LAB 7**: Función Serverless Consumidora suscrita a Amazon SQS, desacoplamiento con `orders-service` mediante el patrón **Event-Carried State Transfer**, plantilla AWS SAM (`template.yaml`), suite de pruebas y despliegue.

### Taller 4: Backend Avanzado FastAPI
- **LAB 10 (Auth & Resiliencia)**: Autenticación JWT (`HS256`, 60 min) y autorización con **Control de Acceso Basado en Roles (RBAC)** (`user: 1 < admin: 2 < superadmin: 3`).
- **Persistencia PostgreSQL**: Modelo `UserModel` en AWS RDS gestionado mediante migraciones Alembic.
- **Seguridad**: Hashes `bcrypt`, timestamps UTC con zona horaria, protección de contraseñas (exclusión de `hashed_password` en respuestas).
- **Patrones de Resiliencia**: **Circuit Breaker** con fast-fail hacia caché EDA y **Rate Limiting** mediante middleware con ventana deslizante.
- **Suite de Pruebas**: 12/12 pruebas unitarias y de integración en `test_taller4_auth.py`.

### Taller Final: Observabilidad, Infraestructura y Chaos Engineering Avanzado
- **LAB 15 (OpenTelemetry)**: Trazabilidad distribuida en `orders-service/telemetry.py` (`FastAPI`, `SQLAlchemy`, `HTTPX` -> OTLP gRPC `4317`) y propagación W3C TraceContext.
- **LAB 16 (Prometheus Metrics)**: Métricas HTTP y de negocio en `orders-service/metrics.py` (`orders_requests_total`, `orders_request_duration_seconds`, `orders_created_total`, `orders_active`, `catalog_api_calls_total`, `circuit_breaker_state`) expuestas en `GET /metrics`.
- **LAB 17 (Stack de Observabilidad Docker)**: `docker-compose-observability.yml` con 6 servicios (`jaeger`, `prometheus`, `grafana`, `orders-service`, `postgres`, `postgres-exporter`), alertas en `observability/alerts.yml` y dashboard aprovisionado automáticamente en Grafana.
- **Chaos Engineering Avanzado**: `chaos/experiments/game-day.sh` (modo seguro `DRY_RUN=true` + `CHAOS_APPROVED=YES`) y `chaos/experiments/game-day-local.ps1`.
- **Entregables Finales**: `terraform/` (AWS IaC), `docs/` (`api-spec.yaml`, `runbook.md`, `cost-analysis.md`) y `postman/coworking.postman_collection.json`.

---

## 🚀 Despliegue en Render (1-Click Blueprint)

El repositorio incluye [`render.yaml`](render.yaml) configurado para desplegar automáticamente los servicios en Render:

1. Ve a tu panel en [Render Dashboard](https://dashboard.render.com).
2. Selecciona **New +** > **Blueprint**.
3. Conecta este repositorio de GitHub.
4. Render desplegará automáticamente:
   - `orders-service-coworking` (con webhook de eventos y caché local).
   - `catalog-service-coworking` (API REST de espacios).

---

## ☁️ Despliegue en AWS (Serverless Application Model - SAM)

Para desplegar la arquitectura Serverless en AWS:

```bash
# 1. Compilar artefactos
sam build

# 2. Desplegar en AWS
sam deploy --guided
```

---

## 🧪 Pruebas Locales (Docker y Python)

### 1. Ejecutar con Docker Compose
```bash
docker-compose up --build -d
```
- Catálogo: `http://localhost:8001/spaces`
- Órdenes: `http://localhost:8002/orders`

### 2. Ejecutar la Suite de Pruebas Automatizadas
```bash
python test_serverless_pipeline.py
```
*(Valida el 100% de los 5 casos de prueba de la arquitectura Serverless)*

### 3. Simulación Interactiva en Consola
```bash
python scripts/simulate_event_flow.py
```

### 4. Stack de Observabilidad (Taller Final - LAB 17)
```bash
docker compose -f docker-compose-observability.yml up --build -d
python -m unittest test_taller_final_observability.py
```
- **Jaeger UI:** `http://localhost:16686`
- **Prometheus:** `http://localhost:9090`
- **Grafana:** `http://localhost:3000` (`admin` / `admin`)
- **Orders `/metrics`:** `http://localhost:8002/metrics`

---

## 📄 Documentación Académica

- [Parte 2.docx](Parte%202.docx): Guía completa oficial del Taller 2 en formato Word.
- [PARTE_2.md](PARTE_2.md): Guía del Taller 2 en Markdown.
- [TALLER_FINAL.md](TALLER_FINAL.md): Documentación del Taller Final (Observabilidad & Game Day).
- [docs/runbook.md](docs/runbook.md) y [docs/cost-analysis.md](docs/cost-analysis.md): Operación y análisis de costos AWS.
- [chaos-report.md](chaos-report.md): Informe técnico de los experimentos de Chaos Engineering.
- [AGENT.md](AGENT.md): Contexto técnico y checklist de entrega.
