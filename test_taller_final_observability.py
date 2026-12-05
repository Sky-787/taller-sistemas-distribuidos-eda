"""
test_taller_final_observability.py
Suite de pruebas automatizadas para el Taller Final:
- LAB 15: OpenTelemetry (orders-service/telemetry.py)
- LAB 16: Prometheus Metrics (orders-service/metrics.py + /metrics)
- LAB 17: Docker Compose Observability + Grafana + Alerts
- Chaos Engineering Avanzado (chaos/experiments/game-day.sh)
- Entregables Finales (terraform/, docs/, postman/)
"""

import json
import os
import sys
import unittest
from unittest.mock import MagicMock, patch
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.abspath("orders-service"))

# Habilitar OTel con endpoint local para probar inicialización e inyección de spans en memoria
os.environ.setdefault("OTEL_ENABLED", "true")
os.environ.setdefault("OTEL_ENDPOINT", "http://localhost:4317")

from main import app  # noqa: E402
from database import get_db  # noqa: E402
from middleware import rate_limiter, catalog_circuit  # noqa: E402
from telemetry import get_tracer, inject_trace_context  # noqa: E402
from metrics import (  # noqa: E402
    orders_requests_total,
    orders_request_duration_seconds,
    orders_created_total,
    orders_active,
    catalog_api_calls_total,
    circuit_breaker_state,
)


class TestTallerFinalObservability(unittest.TestCase):
    def setUp(self):
        rate_limiter.requests.clear()
        catalog_circuit.record_success()
        self.client = TestClient(app)

    def tearDown(self):
        app.dependency_overrides.clear()

    def test_01_opentelemetry_tracer_and_context_injection(self):
        """LAB 15: Verifica tracer OTel activo y propagación W3C traceparent."""
        tracer = get_tracer("test-orders")
        self.assertIsNotNone(tracer)
        with tracer.start_as_current_span("test-span"):
            headers = inject_trace_context()
            self.assertIn("traceparent", headers)
            self.assertTrue(headers["traceparent"].startswith("00-"))

    def test_02_prometheus_metrics_endpoint_and_no_rate_limit(self):
        """LAB 16: Verifica /metrics HTTP 200 y exención de Rate Limiting para scraping."""
        for _ in range(105):
            resp = self.client.get("/metrics")
            self.assertEqual(resp.status_code, 200)
        self.assertIn("text/plain", resp.headers.get("content-type", ""))
        body = resp.text
        self.assertIn("orders_requests_total", body)
        self.assertIn("orders_request_duration_seconds", body)
        self.assertIn("orders_created_total", body)
        self.assertIn("orders_active", body)
        self.assertIn("catalog_api_calls_total", body)
        self.assertIn("circuit_breaker_state", body)

    def test_03_http_metrics_middleware_increments_on_requests(self):
        """LAB 16: Verifica incremento de orders_requests_total y duración en llamadas HTTP."""
        before = orders_requests_total.labels(
            method="GET", endpoint="/resilience/circuit-breaker", status_code="200"
        )._value.get()
        resp = self.client.get("/resilience/circuit-breaker")
        self.assertEqual(resp.status_code, 200)
        after = orders_requests_total.labels(
            method="GET", endpoint="/resilience/circuit-breaker", status_code="200"
        )._value.get()
        self.assertEqual(after, before + 1)

        metrics_body = self.client.get("/metrics").text
        self.assertIn('orders_request_duration_seconds_count{endpoint="/resilience/circuit-breaker",method="GET"}', metrics_body)

    def test_04_business_metrics_and_circuit_breaker_gauge(self):
        """LAB 16 + Chaos: Verifica métricas de negocio al crear orden con fallback EDA y estado Circuit Breaker."""
        mock_db = MagicMock()
        mock_query = MagicMock()
        mock_query.filter.return_value.count.return_value = 3
        mock_db.query.return_value = mock_query

        def fake_refresh(obj):
            obj.id = 999

        mock_db.refresh.side_effect = fake_refresh
        app.dependency_overrides[get_db] = lambda: mock_db

        # Forzar caída de catalog-service para activar fallback EDA y registrar métrica
        with patch("middleware.httpx.AsyncClient") as mock_client_cls:
            mock_client = mock_client_cls.return_value.__aenter__.return_value
            mock_client.get.side_effect = ConnectionError("Catalog unreachable")

            before_created = orders_created_total.labels(
                fulfillment_source="EVENT_CACHE_FALLBACK"
            )._value.get()
            before_calls = catalog_api_calls_total.labels(outcome="error")._value.get()

            resp = self.client.post(
                "/orders?space_id=1&user_email=obs@coworking.com&hours=2&enable_eda_fallback=true"
            )
            self.assertEqual(resp.status_code, 201)
            self.assertEqual(resp.json()["fulfillment_source"], "EVENT_CACHE_FALLBACK")

            after_created = orders_created_total.labels(
                fulfillment_source="EVENT_CACHE_FALLBACK"
            )._value.get()
            after_calls = catalog_api_calls_total.labels(outcome="error")._value.get()

            self.assertEqual(after_created, before_created + 1)
            self.assertEqual(after_calls, before_calls + 1)
            self.assertEqual(orders_active._value.get(), 3)

        # Abrir Circuit Breaker (5 fallos) y validar Gauge = 2
        for _ in range(5):
            catalog_circuit.record_failure()
        from metrics import update_circuit_breaker_metric
        update_circuit_breaker_metric(catalog_circuit.state)
        self.assertEqual(circuit_breaker_state._value.get(), 2)

        # Resetear Circuit Breaker y validar Gauge = 0
        reset_resp = self.client.post("/resilience/circuit-breaker/reset")
        self.assertEqual(reset_resp.status_code, 200)
        self.assertEqual(circuit_breaker_state._value.get(), 0)

    def test_05_observability_files_and_docker_compose_structure(self):
        """LAB 17: Verifica docker-compose-observability.yml, prometheus.yml, alerts.yml y Grafana."""
        self.assertTrue(os.path.exists("docker-compose-observability.yml"))
        with open("docker-compose-observability.yml", "r", encoding="utf-8") as f:
            compose_txt = f.read()
        for svc in ["jaeger:", "prometheus:", "grafana:", "postgres:", "postgres-exporter:", "orders-service:"]:
            self.assertIn(svc, compose_txt)
        self.assertIn("pg_isready", compose_txt)
        self.assertIn("OTEL_ENDPOINT=http://jaeger:4317", compose_txt)

        self.assertTrue(os.path.exists("observability/prometheus.yml"))
        with open("observability/prometheus.yml", "r", encoding="utf-8") as f:
            prom_txt = f.read()
        self.assertIn("orders-service:8002", prom_txt)
        self.assertIn("postgres-exporter:9187", prom_txt)
        self.assertIn("alerts.yml", prom_txt)

        self.assertTrue(os.path.exists("observability/alerts.yml"))
        with open("observability/grafana-dashboards/dashboards/coworking-observability-dashboard.json", "r", encoding="utf-8") as f:
            dash = json.load(f)
        self.assertGreaterEqual(len(dash.get("panels", [])), 6)

    def test_06_chaos_game_day_and_final_deliverables(self):
        """Verifica script seguro Game Day y entregables Terraform, Docs y Postman."""
        self.assertTrue(os.path.exists("chaos/experiments/game-day.sh"))
        with open("chaos/experiments/game-day.sh", "r", encoding="utf-8") as f:
            gd = f.read()
        self.assertIn('DRY_RUN="${DRY_RUN:-true}"', gd)
        self.assertIn('CHAOS_APPROVED="${CHAOS_APPROVED:-NO}"', gd)
        self.assertIn("reboot-db-instance", gd)
        self.assertIn("put-function-concurrency", gd)
        self.assertIn("sqs send-message", gd)

        expected_files = [
            "terraform/main.tf",
            "terraform/lambda.tf",
            "terraform/rds.tf",
            "terraform/eventbridge.tf",
            "terraform/outputs.tf",
            "docs/api-spec.yaml",
            "docs/runbook.md",
            "docs/cost-analysis.md",
            "postman/coworking.postman_collection.json",
            "chaos/runbooks/game-day-runbook.md",
            "chaos/reports/game-day-report.md",
        ]
        for path in expected_files:
            self.assertTrue(os.path.exists(path), f"Falta entregable requerido: {path}")

        with open("postman/coworking.postman_collection.json", "r", encoding="utf-8") as f:
            postman = json.load(f)
        self.assertIn("item", postman)
        self.assertGreaterEqual(len(postman["item"]), 4)


if __name__ == "__main__":
    unittest.main(verbosity=2)
