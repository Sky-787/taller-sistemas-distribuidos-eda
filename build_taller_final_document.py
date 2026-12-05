"""
build_taller_final_document.py
Genera el documento Word 'Taller Final - Reporte Tecnico.docx'
con el resumen técnico de los Labs 15, 16, 17, Arquitectura Final AWS,
Chaos Engineering Avanzado (Game Day) y resultados de verificación.
"""

import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls


def set_cell_bg(cell, color_hex):
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>'))


def add_table(doc, headers, rows):
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    for idx, h in enumerate(headers):
        cell = tbl.cell(0, idx)
        set_cell_bg(cell, "1E3A8A")
        r = cell.paragraphs[0].add_run(h)
        r.bold = True
        r.font.color.rgb = RGBColor(255, 255, 255)
        r.font.size = Pt(9.5)
    for r_idx, row in enumerate(rows, start=1):
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row):
            cell = tbl.cell(r_idx, c_idx)
            set_cell_bg(cell, bg)
            r = cell.paragraphs[0].add_run(val)
            r.font.size = Pt(9)
    doc.add_paragraph()


def build_document():
    doc = docx.Document()
    for s in doc.sections:
        s.top_margin = Inches(0.8)
        s.bottom_margin = Inches(0.8)
        s.left_margin = Inches(0.9)
        s.right_margin = Inches(0.9)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("TALLER FINAL — OBSERVABILIDAD Y CHAOS ENGINEERING AVANZADO")
    r.bold = True
    r.font.size = Pt(16)
    r.font.color.rgb = RGBColor(30, 58, 138)

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.add_run("Proyecto Coworking Platform | OpenTelemetry, Prometheus, Grafana, Jaeger, Terraform & Game Day").font.size = Pt(10.5)

    doc.add_heading("1. Resumen de Implementación (Labs 15, 16 y 17)", level=1)
    add_table(
        doc,
        ["Laboratorio / Módulo", "Archivo Principal", "Descripción Técnica"],
        [
            ["LAB 15: OpenTelemetry", "orders-service/telemetry.py", "Trazas distribuidas OTLP gRPC (4317) con FastAPIInstrumentor, SQLAlchemyInstrumentor y HTTPXClientInstrumentor + propagación W3C TraceContext."],
            ["LAB 16: Prometheus", "orders-service/metrics.py", "Métricas Counter, Histogram y Gauge expuestas en GET /metrics (exento de Rate Limit) y scraping cada 15s en observability/prometheus.yml."],
            ["LAB 17: Docker Stack", "docker-compose-observability.yml", "Stack de 6 servicios (jaeger, prometheus, grafana, postgres, postgres-exporter, orders-service) con healthchecks y aprovisionamiento automático en Grafana."],
            ["Chaos Game Day", "chaos/experiments/game-day.sh", "Simulación segura (DRY_RUN=true, CHAOS_APPROVED=YES) de 5 escenarios de desastre + script local game-day-local.ps1."],
            ["Entregables Finales", "terraform/, docs/, postman/", "Infraestructura AWS en Terraform, OpenAPI spec, Runbook, Cost Analysis y Colección Postman v2.1."],
        ],
    )

    doc.add_heading("2. Métricas Instrumentadas en orders-service", level=1)
    add_table(
        doc,
        ["Métrica", "Tipo", "Propósito"],
        [
            ["orders_requests_total", "Counter", "Total de solicitudes HTTP por método, ruta y status_code."],
            ["orders_request_duration_seconds", "Histogram", "Distribución de latencia HTTP (cálculo de P95 en Grafana)."],
            ["orders_created_total", "Counter", "Órdenes creadas diferenciadas por fulfillment_source (síncrono vs EDA fallback)."],
            ["orders_active", "Gauge", "Órdenes confirmadas activas en PostgreSQL."],
            ["catalog_api_calls_total", "Counter", "Llamadas hacia catalog-service por outcome (success, not_found, error, circuit_open)."],
            ["circuit_breaker_state", "Gauge", "Estado del Circuit Breaker (0=closed, 1=half_open, 2=open)."],
        ],
    )

    doc.add_heading("3. Escenarios de Chaos Engineering (Game Day)", level=1)
    add_table(
        doc,
        ["Escenario", "Mecanismo de Prueba", "Comportamiento Esperado"],
        [
            ["1. Reinicio RDS", "aws rds reboot-db-instance", "Health degradado controlado y recuperación automática sin caída del contenedor."],
            ["2. Concurrencia Lambda = 1", "aws lambda put-function-concurrency", "Circuit Breaker abre tras 5 fallos y conmuta a SPACES_CACHE (EDA fallback)."],
            ["3. Breaking Change API", "Pipeline SAM laboratorio (BreakingChange=true)", "Tolerant Reader soporta price_per_hour y hourly_rate."],
            ["4. Ráfaga SQS", "aws sqs send-message (controlado)", "Consumer procesa en batch; errores persistentes van a catalog-events-dlq."],
            ["5. Fallo Auth OpenAI", "Clave inválida en laboratorio aislado", "Degradación aislada en ai-service sin afectar pedidos."],
        ],
    )

    out_path = "Taller Final - Reporte Tecnico.docx"
    doc.save(out_path)
    print(f"Documento generado: {out_path}")


if __name__ == "__main__":
    build_document()
