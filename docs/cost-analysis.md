# Análisis de Costos Estimado (AWS Cloud) — Coworking Platform

Estimación mensual referencial para un entorno **académico / laboratorio de tráfico moderado** (~100,000 solicitudes HTTP/mes y ~50,000 eventos asíncronos/mes en `us-east-2`).

| Componente AWS | Configuración / Uso Estimado | Costo Mensual Estimado (USD) | Notas |
|---|---|---|---|
| **Amazon API Gateway (HTTP API)** | 100k requests/mes | ~$0.10 | Tier gratuito cubre 1M/mes los primeros 12 meses |
| **AWS Lambda (`catalog-lambda`, `consumer-lambda`, `ai-service-lambda`)** | 150k invocaciones, 256–512 MB, ~300 ms | ~$0.00 – $0.50 | Dentro de Free Tier (1M req y 400k GB-s/mes) |
| **Amazon EventBridge** | 50k eventos personalizados (`SpaceChanged`) | ~$0.05 | $1.00 por millón de eventos |
| **Amazon SQS (`catalog-events` + DLQ)** | 150k operaciones SQS | ~$0.00 | Free Tier incluye 1M solicitudes/mes |
| **Amazon ECS Fargate (`orders-service`)** | 1 tarea (0.25 vCPU, 0.5 GB RAM, 24/7) | ~$9.00 – $12.00 | Puede reducirse apagando tareas fuera de horario |
| **Amazon RDS PostgreSQL (`db.t3.micro`)** | 1 instancia Single-AZ, 20 GB gp2 | ~$13.00 – $15.00 | Incluido parcialmente en Free Tier (750h/mes) el primer año |
| **CloudWatch Logs / Metrics & AWS X-Ray** | < 5 GB ingestión logs, 100k trazas | ~$1.00 – $3.00 | Retención configurada a 14 días para controlar costo |
| **APIs Cognitivas Externas (OpenAI / Azure AI)** | Uso bajo demanda en pruebas | ~$1.00 – $5.00 | Depende de tokens y caracteres procesados |
| **Total Estimado** | **Sin Free Tier / Con Free Tier** | **~$24 – $35 / ~$3 – $8** | — |

## Recomendaciones de Optimización de Costos
1. Usar **AWS Free Tier** o **LocalStack + Docker Compose** (`docker-compose-observability.yml`) para desarrollo diario.
2. Mantener retención de logs CloudWatch en **14 días** (ya aplicado en `terraform/main.tf`).
3. Usar **ECS Service Auto Scaling** o apagar instancias RDS de laboratorio cuando no se estén ejecutando pruebas.
4. En observabilidad local, **Prometheus + Grafana + Jaeger** tienen costo de licencia **$0** (Open Source).
