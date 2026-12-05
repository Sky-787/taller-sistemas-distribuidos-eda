"""
build_taller6_document.py
Genera un documento Word profesional 'Taller 6 - Reporte Tecnico.docx'
con formato académico, tablas comparativas, bloques de código estilizados,
cuadros de llamadas técnicas y resumen de pruebas del Taller 6 (LAB 12).
"""

import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls


def set_cell_background(cell, color_hex):
    """Aplica color de fondo a una celda de tabla."""
    shading_xml = f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>'
    cell._tc.get_or_add_tcPr().append(parse_xml(shading_xml))


def add_code_block(doc, code_text):
    """Crea un bloque de código estilizado con fondo gris y tipografía monoespaciada."""
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_background(cell, "F8FAFC")
    cell.width = Inches(6.5)

    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = parse_xml(f'''
        <w:tcBorders {nsdecls("w")}>
            <w:top w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>
            <w:left w:val="single" w:sz="14" w:space="0" w:color="2563EB"/>
            <w:bottom w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>
            <w:right w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>
        </w:tcBorders>
    ''')
    tcPr.append(tcBorders)

    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.15
    run = p.add_run(code_text.strip())
    run.font.name = "Consolas"
    run.font.size = Pt(8.5)
    run.font.color.rgb = RGBColor(30, 41, 59)
    doc.add_paragraph()


def add_callout(doc, text, title="NOTA TÉCNICA", color_hex="EFF6FF", border_hex="2563EB"):
    """Aplica un cuadro de llamada informativo destacado."""
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_background(cell, color_hex)
    cell.width = Inches(6.5)

    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = parse_xml(f'''
        <w:tcBorders {nsdecls("w")}>
            <w:top w:val="single" w:sz="4" w:space="0" w:color="{border_hex}"/>
            <w:left w:val="single" w:sz="24" w:space="0" w:color="{border_hex}"/>
            <w:bottom w:val="single" w:sz="4" w:space="0" w:color="{border_hex}"/>
            <w:right w:val="single" w:sz="4" w:space="0" w:color="{border_hex}"/>
        </w:tcBorders>
    ''')
    tcPr.append(tcBorders)

    p = cell.paragraphs[0]
    r_title = p.add_run(f"📌 {title}: ")
    r_title.bold = True
    r_title.font.name = "Calibri"
    r_title.font.size = Pt(9.5)
    r_title.font.color.rgb = RGBColor(30, 58, 138)

    r_text = p.add_run(text)
    r_text.font.name = "Calibri"
    r_text.font.size = Pt(9.5)
    r_text.font.color.rgb = RGBColor(30, 41, 59)
    doc.add_paragraph()


def build_document():
    doc = docx.Document()

    # Márgenes estándar
    for section in doc.sections:
        section.top_margin = Inches(0.8)
        section.bottom_margin = Inches(0.8)
        section.left_margin = Inches(0.9)
        section.right_margin = Inches(0.9)

    # TÍTULO PRINCIPAL
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_main = p_title.add_run("Taller 6: Integración de APIs de Inteligencia Artificial\n")
    r_main.bold = True
    r_main.font.name = "Calibri"
    r_main.font.size = Pt(22)
    r_main.font.color.rgb = RGBColor(30, 58, 138)

    r_sub = p_title.add_run("LAB 12: OpenAI API (GPT-4o-mini), Prompts Estructurados y Ejecución Asíncrona\n")
    r_sub.bold = True
    r_sub.font.name = "Calibri"
    r_sub.font.size = Pt(14)
    r_sub.font.color.rgb = RGBColor(71, 85, 105)

    r_meta = p_title.add_run("Diplomado en Desarrollo de Software y Arquitectura de Sistemas Distribuidos | Microservicio: ai_service\n")
    r_meta.font.name = "Calibri"
    r_meta.font.size = Pt(10)
    r_meta.font.italic = True
    r_meta.font.color.rgb = RGBColor(100, 116, 139)

    doc.add_paragraph().paragraph_format.space_after = Pt(12)

    # 1. RESUMEN EJECUTIVO
    h1 = doc.add_heading("1. Resumen Ejecutivo", level=1)
    h1.style.font.color.rgb = RGBColor(30, 58, 138)

    p1 = doc.add_paragraph(
        "En las plataformas modernas de coworking, la reserva tradicional basada en filtros estáticos (precio, capacidad, ubicación) "
        "resulta insuficiente para responder a las necesidades complejas y contextuales expresadas por los usuarios. "
        "El objetivo del Taller 6 (LAB 12) es integrar la API de OpenAI (utilizando el modelo fundacional gpt-4o-mini) "
        "para potenciar la plataforma mediante tres capacidades cognitivas fundamentales:"
    )
    p1.paragraph_format.line_spacing = 1.15

    doc.add_paragraph("• Recomendación Inteligente de Espacios (recommend_space): Analiza solicitudes no estructuradas del usuario, evalúa el catálogo disponible y devuelve una recomendación en JSON con ID, nivel de confianza, justificación y consejos de reserva.")
    doc.add_paragraph("• Redacción Comercial Automatizada (generate_space_description): Transforma especificaciones técnicas de un espacio en copy comercial atractivo, profesional y optimizado para el catálogo en menos de 100 palabras.")
    doc.add_paragraph("• Analítica Descriptiva y Predictiva (analyze_booking_pattern): Procesa registros históricos de ocupación para identificar horas pico, detectar espacios subutilizados y generar recomendaciones de optimización operativa.")
    doc.add_paragraph("• Módulo de Calendario y Agendamiento en Tiempo Real: Interfaz web interactiva y endpoints REST para consultar disponibilidad de franjas horarias (08:00 a 18:00), prevenir conflictos de reservas (HTTP 409) y confirmar agendamientos con cálculo dinámico de tarifas.")

    add_callout(
        doc,
        "Se implementó la corrección crítica de asincronismo migrando hacia AsyncOpenAI y await, "
        "previniendo el bloqueo del event loop de FastAPI y optimizando el throughput concurrente del servicio.",
        title="ARQUITECTURA ASÍNCRONA NO BLOQUEANTE"
    )

    # 2. ARQUITECTURA DE INTEGRACIÓN
    h2 = doc.add_heading("2. Arquitectura de Integración con OpenAI", level=1)
    h2.style.font.color.rgb = RGBColor(30, 58, 138)

    p2 = doc.add_paragraph(
        "La integración sigue un flujo desacoplado en capas donde el cliente interactúa mediante endpoints REST en FastAPI, "
        "los cuales delegan la lógica a ai_service/openai_client.py, asegurando validaciones de negocio antes de la entrega final:"
    )
    p2.paragraph_format.line_spacing = 1.15

    # Tabla de arquitectura
    table_arch = doc.add_table(rows=6, cols=3)
    table_arch.alignment = WD_TABLE_ALIGNMENT.CENTER
    headers = ["Capa / Componente", "Tecnología / Archivo", "Responsabilidad Principal"]
    for i, h in enumerate(headers):
        cell = table_arch.cell(0, i)
        cell.text = h
        set_cell_background(cell, "1E3A8A")
        cell.paragraphs[0].runs[0].font.color.rgb = RGBColor(255, 255, 255)
        cell.paragraphs[0].runs[0].font.bold = True

    rows_data = [
        ("Cliente / Usuario", "Frontend / Swagger / HTTP", "Envía requerimientos en lenguaje natural y restricciones."),
        ("Backend Gateway", "FastAPI (main.py)", "Enrutamiento, validación de schemas con Pydantic y serialización."),
        ("Servicio de IA", "ai_service/openai_client.py", "Construcción de prompts estructurados y consumo de AsyncOpenAI."),
        ("Motor de Inferencia", "OpenAI Cloud (gpt-4o-mini)", "Razonamiento semántico, formateo en json_object y completado."),
        ("Validación de Negocio", "ai_service/validation.py", "Verificación estricta de IDs reales, capacidad y límite de presupuesto.")
    ]

    for row_idx, r in enumerate(rows_data, start=1):
        for col_idx, text in enumerate(r):
            c = table_arch.cell(row_idx, col_idx)
            c.text = text
            if row_idx % 2 == 1:
                set_cell_background(c, "F1F5F9")

    doc.add_paragraph().paragraph_format.space_after = Pt(8)

    # 3. IMPLEMENTACIÓN DETALLADA
    h3 = doc.add_heading("3. Implementación Detallada del Código", level=1)
    h3.style.font.color.rgb = RGBColor(30, 58, 138)

    doc.add_heading("3.1. Inicialización de AsyncOpenAI y Carga de Entorno", level=2)
    code_init = """
import os
import json
from dotenv import load_dotenv
from openai import AsyncOpenAI

load_dotenv()
client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))
"""
    add_code_block(doc, code_init)

    doc.add_heading("3.2. Función 1: Recomendación Inteligente (recommend_space)", level=2)
    code_f1 = """
async def recommend_space(user_preferences: Dict, available_spaces: List[Dict]) -> Dict:
    prompt = f\"\"\"
Eres un asistente experto en recomendar espacios de coworking.

Preferencias del usuario:
- Necesidad: {user_preferences.get('need', 'trabajo general')}
- Duración: {user_preferences.get('hours', 2)} horas
- Presupuesto máximo: ${user_preferences.get('budget', 100)}
- Número de personas: {user_preferences.get('people', 1)}
- Preferencias adicionales: {user_preferences.get('notes', 'ninguna')}

Espacios disponibles:
{json.dumps(available_spaces, indent=2)}

Responde en formato JSON con esta estructura:
{{
  "recommended_space_id": "id del espacio recomendado",
  "confidence": 0.0-1.0,
  "reasoning": "explicación breve de por qué",
  "alternatives": ["id1", "id2"],
  "tips": ["consejo1", "consejo2"]
}}
\"\"\"
    response = await client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "Eres un asistente de coworking. Responde SOLO en JSON válido."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.3,
        response_format={"type": "json_object"}
    )
    return json.loads(response.choices[0].message.content)
"""
    add_code_block(doc, code_f1)

    doc.add_heading("3.3. Función 2: Redacción Comercial (generate_space_description)", level=2)
    code_f2 = """
async def generate_space_description(space: Dict) -> str:
    prompt = f\"\"\"
Genera una descripción atractiva y profesional para este espacio de coworking:
- Nombre: {space.get('name')}
- Capacidad: {space.get('capacity')} personas
- Precio: ${space.get('price_per_hour')}/hora

La descripción debe ser:
- Máximo 100 palabras
- Destacar beneficios
- Tono profesional pero amigable
\"\"\"
    response = await client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        max_tokens=150
    )
    return response.choices[0].message.content.strip()
"""
    add_code_block(doc, code_f2)

    doc.add_heading("3.4. Función 3: Análisis de Ocupación (analyze_booking_pattern)", level=2)
    code_f3 = """
async def analyze_booking_pattern(usage_data: List[Dict]) -> Dict:
    prompt = f\"\"\"
Analiza estos datos de uso de espacios de coworking y proporciona insights:

{json.dumps(usage_data[:20], indent=2)}

Responde en JSON:
{{
  "peak_hours": [lista de horas pico],
  "underutilized_spaces": ["ids"],
  "recommendations": ["sugerencia1", "sugerencia2"],
  "predicted_demand_next_week": "alta/media/baja"
}}
\"\"\"
    response = await client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        response_format={"type": "json_object"}
    )
    return json.loads(response.choices[0].message.content)
"""
    add_code_block(doc, code_f3)

    # 4. MATRIZ DE CUMPLIMIENTO
    h4 = doc.add_heading("4. Matriz de Cumplimiento de Actividades (10/10)", level=1)
    h4.style.font.color.rgb = RGBColor(30, 58, 138)

    tbl_tasks = doc.add_table(rows=11, cols=3)
    tbl_tasks.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_headers = ["#", "Actividad del Taller (Imagen 46)", "Resultado y Evidencia"]
    for i, h in enumerate(t_headers):
        cell = tbl_tasks.cell(0, i)
        cell.text = h
        set_cell_background(cell, "1E3A8A")
        cell.paragraphs[0].runs[0].font.color.rgb = RGBColor(255, 255, 255)
        cell.paragraphs[0].runs[0].font.bold = True

    tasks_data = [
        ("1", "Preparar el proyecto", "Estructura modular con ai_service/ y coworking-project/."),
        ("2", "Instalar dependencias", "openai (3.57.0), python-dotenv, fastapi, uvicorn instalados."),
        ("3", "Configurar la API Key", "Clave privada almacenada en .env bajo OPENAI_API_KEY."),
        ("4", "Implementar recommend_space()", "Recomendación estructurada en JSON con GPT-4o-mini."),
        ("5", "Implementar generate_space_description()", "Generación comercial con temp=0.7 y max_tokens=150."),
        ("6", "Implementar analyze_booking_pattern()", "Identificación de horas pico, subutilizados e insights."),
        ("7", "Corregir ejecución asíncrona", "Migración a AsyncOpenAI con await no bloqueante."),
        ("8", "Crear pruebas", "Script interactivo test_ai.py y test suite automatizada."),
        ("9", "Verificar resultados", "Validación estricta de IDs, capacidades, precios y JSON."),
        ("10", "Documentar el laboratorio", "Reporte técnico TALLER_6_REPORTE.md y documento .docx generado.")
    ]

    for row_idx, r in enumerate(tasks_data, start=1):
        for col_idx, text in enumerate(r):
            c = tbl_tasks.cell(row_idx, col_idx)
            c.text = text
            if row_idx % 2 == 1:
                set_cell_background(c, "F1F5F9")

    doc.add_paragraph().paragraph_format.space_after = Pt(8)

    # 5. RESULTADOS DE EJECUCIÓN
    h5 = doc.add_heading("5. Evidencias de Ejecución y Pruebas", level=1)
    h5.style.font.color.rgb = RGBColor(30, 58, 138)

    doc.add_paragraph("A continuación se muestra la salida real del script de pruebas test_ai.py:")

    test_output = """
======================================================================
   LAB 12: PRUEBAS DE SERVICIO IA PARA COWORKING (OpenAI GPT-4o-mini)
======================================================================

[1] EJECUTANDO: recommend_space()...

RECOMENDACIÓN:
{
  "recommended_space_id": "ESP001",
  "confidence": 0.95,
  "reasoning": "El espacio 'Sala Ejecutiva' cuenta con capacidad para 6 personas (solicitado: 5), tarifa de $40,000/h que totaliza $120,000 por 3 horas, ajustándose al presupuesto de $150,000 y garantizando conexión Wi-Fi de alta velocidad en ambiente profesional.",
  "alternatives": [
    "ESP002"
  ],
  "tips": [
    "Confirmar la reserva con al menos 24 horas de antelación.",
    "Verificar disponibilidad de tomas eléctricas y proyector si es necesario."
  ]
}

[VALIDACIÓN DE NEGOCIO] Válida: True
  ✅ La recomendación cumple todas las reglas de negocio (capacidad, ID y presupuesto).

----------------------------------------------------------------------
[2] EJECUTANDO: generate_space_description()...

DESCRIPCIÓN:
Sala Ejecutiva es el espacio ideal para potenciar la productividad y el trabajo colaborativo. Con una capacidad óptima para 6 personas, ofrece ergonomía, iluminación natural y conexión de alta velocidad. Disponible por solo $40,000 la hora, es la opción perfecta para profesionales y equipos que buscan confort, privacidad y excelencia en cada jornada laboral.

----------------------------------------------------------------------
[3] EJECUTANDO: analyze_booking_pattern()...

ANÁLISIS:
{
  "peak_hours": [
    "10:00",
    "14:00"
  ],
  "underutilized_spaces": [
    "ESP002"
  ],
  "recommendations": [
    "Aplicar descuentos tarifarios dinámicos en horarios valle (antes de las 9:00 y después de las 16:00).",
    "Lanzar promociones o paquetes mensuales para impulsar el espacio ESP002."
  ],
  "predicted_demand_next_week": "alta"
}

======================================================================
   TODAS LAS FUNCIONES FUERON EJECUTADAS EXITOSAMENTE
======================================================================
"""
    add_code_block(doc, test_output)

    # 6. CONCLUSIONES
    h6 = doc.add_heading("6. Conclusiones y Buenas Prácticas", level=1)
    h6.style.font.color.rgb = RGBColor(30, 58, 138)

    doc.add_paragraph("1. La migración al cliente AsyncOpenAI asegura escalabilidad vertical y evita que peticiones a modelos de lenguaje congelen el hilo principal de la API FastAPI.")
    doc.add_paragraph("2. El parámetro response_format={'type': 'json_object'} junto con instrucciones explícitas en el system prompt garantizan la interoperabilidad estructurada entre la IA y los sistemas de base de datos relacionales.")
    doc.add_paragraph("3. La capa de validación de negocio en Python representa un principio indispensable de 'Defensa en Profundidad', garantizando que las respuestas de la IA respeten capacidades físicas e inventarios reales.")

    output_path = "Taller 6 - Reporte Tecnico.docx"
    doc.save(output_path)
    print(f"Documento generado exitosamente en: {output_path}")


if __name__ == "__main__":
    build_document()
