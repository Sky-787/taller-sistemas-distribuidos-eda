#!/bin/bash
set -Eeuo pipefail

echo "======================================"
echo "   GAME DAY: SIMULACION DE DESASTRE"
echo "======================================"
echo ""

# CONFIGURACION (Modo seguro por defecto: DRY_RUN=true)
DRY_RUN="${DRY_RUN:-true}"
CHAOS_APPROVED="${CHAOS_APPROVED:-NO}"
RDS_ID="${RDS_ID:-coworking-db}"
LAMBDA_NAME="${LAMBDA_NAME:-catalog-lambda}"
QUEUE_URL="${QUEUE_URL:-}"
API_URL="${API_URL:-}"
MESSAGES="${MESSAGES:-10}"

# Comprobar herramientas necesarias
for cmd in aws curl; do
  if ! command -v "$cmd" >/dev/null 2>&1; then
    echo "ERROR: No se encuentra el comando $cmd"
    exit 1
  fi
done

# Evitar operaciones reales por accidente
if [[ "$DRY_RUN" != "true" && "$CHAOS_APPROVED" != "YES" ]]; then
  echo "ERROR: Debes autorizar el experimento."
  echo "Configura CHAOS_APPROVED=YES"
  exit 1
fi

run_command() {
  echo ""
  echo "Ejecutando: $*"
  if [[ "$DRY_RUN" == "true" ]]; then
    echo "[SIMULACION] No se ejecuto ninguna operacion."
  else
    "$@"
  fi
}

# ESCENARIO 1: RDS
echo "1. Simulando reinicio de RDS..."
run_command aws rds reboot-db-instance \
  --db-instance-identifier "$RDS_ID"

if [[ -n "$API_URL" ]]; then
  echo "Verificando comportamiento de API y Circuit Breaker en $API_URL..."
  run_command curl -s -o /dev/null -w "HTTP %{http_code}\n" \
    -X POST "${API_URL}/orders?space_id=1&user_email=gameday@coworking.com&hours=2" \
    -H "Content-Type: application/json"
fi

# ESCENARIO 2: LIMITAR CONCURRENCIA LAMBDA
echo ""
echo "2. Limitando concurrencia de Lambda..."
run_command aws lambda put-function-concurrency \
  --function-name "$LAMBDA_NAME" \
  --reserved-concurrent-executions 1

# ESCENARIO 3: CAMBIO DE CONTRATO API
echo ""
echo "3. Simulando cambio de contrato de API..."
echo "IMPORTANTE: El despliegue real requiere una plantilla SAM"
echo "y codigo preparado para BreakingChange=true."
if [[ "$DRY_RUN" == "true" ]]; then
  echo "[SIMULACION] sam deploy --parameter-overrides BreakingChange=true"
else
  echo "Despliegue SAM deshabilitado en este script."
  echo "Realiza esta prueba mediante un pipeline de laboratorio."
fi

# ESCENARIO 4: MENSAJES SQS
echo ""
echo "4. Enviando mensajes de prueba a SQS..."
if [[ -z "$QUEUE_URL" ]]; then
  echo "SQS omitido: define la variable QUEUE_URL."
else
  for ((i=1; i<=MESSAGES; i++)); do
    run_command aws sqs send-message \
      --queue-url "$QUEUE_URL" \
      --message-body "{\"test\": $i}"
  done
fi

# ESCENARIO 5: FALLO DE OPENAI
echo ""
echo "5. Simulando fallo de autenticacion de OpenAI..."
echo "La prueba debe utilizar una clave invalida"
echo "en un entorno de laboratorio aislado."
echo "No se modificaron credenciales desplegadas."

# FINAL
echo ""
echo "======================================"
echo "   GAME DAY FINALIZADO"
echo "======================================"
echo "Revisar:"
echo "- Dashboards de Grafana (http://localhost:3000)"
echo "- Alertas de Prometheus (http://localhost:9090/alerts)"
echo "- Trazas de Jaeger (http://localhost:16686)"
echo "- Logs de CloudWatch"
