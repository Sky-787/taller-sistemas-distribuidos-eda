<#
.SYNOPSIS
    Game Day Local (Observabilidad + Circuit Breaker + Chaos controlado en Docker).
.DESCRIPTION
    Permite validar localmente en Windows los escenarios de resiliencia del Taller Final
    contra docker-compose-observability.yml sin requerir credenciales AWS reales.
#>
param(
    [string]$OrdersUrl = "http://localhost:8002",
    [switch]$InjectPostgresChaos
)

$ErrorActionPreference = "Stop"

Write-Host "======================================" -ForegroundColor Cyan
Write-Host "   GAME DAY LOCAL - OBSERVABILIDAD    " -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan

Write-Host "`n1. Esperando disponibilidad y verificando estado inicial de salud y Circuit Breaker..."
for ($attempt = 1; $attempt -le 10; $attempt++) {
    try {
        Invoke-RestMethod -Uri "$OrdersUrl/health" -Method Get | ConvertTo-Json -Depth 4
        break
    } catch {
        if ($attempt -eq 10) { throw }
        Start-Sleep -Seconds 2
    }
}
Invoke-RestMethod -Uri "$OrdersUrl/resilience/circuit-breaker" -Method Get | ConvertTo-Json -Depth 4

Write-Host "`n2. Generando tráfico normal y órdenes con fallback EDA..."
for ($i = 1; $i -le 3; $i++) {
    $resp = Invoke-RestMethod -Uri "$OrdersUrl/orders?space_id=1&user_email=gameday$i@coworking.com&hours=2" -Method Post -ContentType "application/json"
    Write-Host "   Orden #$($resp.id) creada (source=$($resp.fulfillment_source))" -ForegroundColor Green
}

Write-Host "`n3. Probando apertura del Circuit Breaker (5 fallos simulados hacia catalog-service caído)..."
for ($i = 1; $i -le 6; $i++) {
    try {
        Invoke-RestMethod -Uri "$OrdersUrl/resilience/catalog/1" -Method Get | Out-Null
    } catch {
        $code = $_.Exception.Response.StatusCode.value__
        Write-Host "   Intento #$i -> HTTP $code" -ForegroundColor Yellow
    }
}
$cbStatus = Invoke-RestMethod -Uri "$OrdersUrl/resilience/circuit-breaker" -Method Get
Write-Host "   Estado actual del Circuit Breaker: $($cbStatus.state) (fallos=$($cbStatus.failure_count))" -ForegroundColor Magenta

if ($InjectPostgresChaos) {
    Write-Host "`n4. [CAOS DOCKER] Reiniciando contenedor coworking-postgres..." -ForegroundColor Red
    docker restart coworking-postgres | Out-Null
    Start-Sleep -Seconds 2
    try {
        Invoke-RestMethod -Uri "$OrdersUrl/health" -Method Get | ConvertTo-Json -Depth 3
    } catch {
        Write-Host "   PostgreSQL temporalmente inaccesible durante reinicio." -ForegroundColor Yellow
    }
    Write-Host "   Esperando recuperación de PostgreSQL..."
    Start-Sleep -Seconds 6
    Invoke-RestMethod -Uri "$OrdersUrl/health" -Method Get | ConvertTo-Json -Depth 3
}

Write-Host "`n5. Consultando /metrics de Prometheus..."
$metrics = (Invoke-WebRequest -Uri "$OrdersUrl/metrics" -UseBasicParsing).Content
$metricsLines = ($metrics -split "`n") | Where-Object { $_ -match "^(orders_requests_total|orders_created_total|orders_active|catalog_api_calls_total|circuit_breaker_state)" -and $_ -notmatch "^#" }
$metricsLines | Select-Object -First 15 | ForEach-Object { Write-Host "   $_" }

Write-Host "`n6. Restableciendo Circuit Breaker a CLOSED..."
Invoke-RestMethod -Uri "$OrdersUrl/resilience/circuit-breaker/reset" -Method Post | Out-Null

Write-Host "`nGame Day Local completado. Revisa:" -ForegroundColor Cyan
Write-Host " - Jaeger Traces : http://localhost:16686"
Write-Host " - Prometheus    : http://localhost:9090"
Write-Host " - Grafana       : http://localhost:3000 (admin / admin)"
