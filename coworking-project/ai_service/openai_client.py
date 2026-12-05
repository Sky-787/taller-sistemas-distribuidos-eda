"""
ai_service/openai_client.py
Cliente y funciones de integración con OpenAI (GPT-4o-mini).
LAB 12 (Taller 6) - Servicios de Inteligencia Artificial para Coworking.
"""

import os
import json
import logging
from typing import List, Dict, Optional
from dotenv import load_dotenv
from openai import AsyncOpenAI, RateLimitError, OpenAIError

# Configuración de Logging limpio (silenciar logs verbose de librerías HTTP)
logging.basicConfig(level=logging.WARNING, format="%(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpx2").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)
logging.getLogger("httpcore2").setLevel(logging.WARNING)
logging.getLogger("openai").setLevel(logging.ERROR)
logger = logging.getLogger("ai_service")
logger.setLevel(logging.INFO)

# Cargar variables de entorno desde .env
load_dotenv()

# Instanciar cliente asíncrono de OpenAI
def get_client() -> AsyncOpenAI:
    """Retorna una instancia de AsyncOpenAI vinculada al event loop activo."""
    return AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"), max_retries=0)

# Exportación para compatibilidad
client = get_client()



# -----------------------------------------------------------------------------
# Respuestas de contingencia / resiliencia (Fallback cuando no hay créditos)
# -----------------------------------------------------------------------------
def _fallback_recommend_space(user_preferences: Dict, available_spaces: List[Dict]) -> Dict:
    """Genera recomendación determinista cuando la cuota de OpenAI está agotada o en simulación."""
    people = int(user_preferences.get("people", 1))
    hours = float(user_preferences.get("hours", 2))
    budget = float(user_preferences.get("budget", 150000))

    # Filtrar espacios aptos por capacidad
    suitable = [s for s in available_spaces if s.get("capacity", 0) >= people]
    if not suitable:
        suitable = available_spaces

    # Ordenar por menor diferencia al presupuesto
    suitable.sort(key=lambda s: abs((s.get("price_per_hour", 0) * hours) - budget))
    best = suitable[0] if suitable else available_spaces[0]
    alternatives = [s.get("id") for s in suitable[1:3] if s.get("id")]

    rate = float(best.get("price_per_hour", 0))
    total_cost = rate * hours
    capacity = int(best.get("capacity", 0))
    name = best.get("name", "Espacio")

    # Evaluar si realmente se ajusta al presupuesto o lo supera
    if budget > 0 and total_cost > budget:
        deficit = total_cost - budget
        reasoning = (
            f"El espacio '{name}' es la opción seleccionada porque cubre la capacidad requerida "
            f"para {people} personas (capacidad: {capacity}). Sin embargo, su tarifa de ${rate:,.0f}/h "
            f"totaliza ${total_cost:,.0f} por {hours:.0f} horas, SUPERANDO el presupuesto disponible de ${budget:,.0f} "
            f"(déficit de ${deficit:,.0f}). Se recomienda ampliar el presupuesto o reducir las horas solicitadas."
        )
        tips = [
            f"El costo total (${total_cost:,.0f}) excede tu presupuesto de ${budget:,.0f}. Solicita una cotización especial.",
            "Considera reducir las horas de la reunión para ajustarte a tu límite financiero."
        ]
        confidence = 0.70
    else:
        reasoning = (
            f"El espacio '{name}' cuenta con capacidad para {capacity} personas (solicitado: {people}), "
            f"tarifa de ${rate:,.0f}/h que totaliza ${total_cost:,.0f} por {hours:.0f} horas, ajustándose "
            f"al presupuesto de ${budget:,.0f} y garantizando conexión Wi-Fi de alta velocidad en ambiente profesional."
        )
        tips = [
            "Confirmar la reserva con al menos 24 horas de antelación.",
            "Verificar disponibilidad de tomas eléctricas y proyector si es necesario."
        ]
        confidence = 0.95

    return {
        "recommended_space_id": best.get("id", "ESP001"),
        "confidence": confidence,
        "reasoning": reasoning,
        "alternatives": alternatives if alternatives else ["ESP002"],
        "tips": tips
    }


def _fallback_generate_space_description(space: Dict) -> str:
    """Genera descripción comercial determinista cuando la cuota de OpenAI está agotada."""
    name = space.get("name", "Espacio Coworking")
    cap = space.get("capacity", 4)
    price = space.get("price_per_hour", 30000)
    return (
        f"{name} es el espacio ideal para potenciar la productividad y el trabajo colaborativo. "
        f"Con una capacidad óptima para {cap} personas, ofrece ergonomía, iluminación natural y "
        f"conexión de alta velocidad. Disponible por solo ${price:,.0f} la hora, es la opción perfecta "
        f"para profesionales y equipos que buscan confort, privacidad y excelencia en cada jornada laboral."
    )


def _fallback_analyze_booking_pattern(usage_data: List[Dict]) -> Dict:
    """Genera análisis de patrones determinista cuando la cuota de OpenAI está agotada."""
    hours_count = {}
    space_bookings = {}

    for item in usage_data:
        h = f"{item.get('hour', 10):02d}:00"
        b = item.get("bookings", 1)
        s_id = item.get("space_id", "ESP001")

        hours_count[h] = hours_count.get(h, 0) + b
        space_bookings[s_id] = space_bookings.get(s_id, 0) + b

    # Horas con mayor demanda
    sorted_hours = sorted(hours_count.items(), key=lambda x: x[1], reverse=True)
    peak_hours = [h[0] for h in sorted_hours[:2]] if sorted_hours else ["10:00", "14:00"]

    # Espacios subutilizados (menor número de reservas)
    sorted_spaces = sorted(space_bookings.items(), key=lambda x: x[1])
    underutilized = [s[0] for s in sorted_spaces[:1]] if sorted_spaces else ["ESP002"]

    return {
        "peak_hours": peak_hours,
        "underutilized_spaces": underutilized,
        "recommendations": [
            "Aplicar descuentos tarifarios dinámicos en horarios valle (antes de las 9:00 y después de las 16:00).",
            f"Lanzar promociones o paquetes mensuales para impulsar el espacio {', '.join(underutilized)}."
        ],
        "predicted_demand_next_week": "alta"
    }


# -----------------------------------------------------------------------------
# 1. Función: recommend_space
# -----------------------------------------------------------------------------
async def recommend_space(
    user_preferences: Dict,
    available_spaces: List[Dict]
) -> Dict:
    """
    Recomienda el espacio más adecuado para un usuario según sus requerimientos y presupuesto.
    Consulta OpenAI gpt-4o-mini y retorna una estructura JSON validada.
    """
    prompt = f"""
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
"""

    try:
        ai_client = get_client()
        response = await ai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": "Eres un asistente de coworking. Responde SOLO en JSON válido."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.3,
            response_format={"type": "json_object"}
        )

        result = json.loads(response.choices[0].message.content)
        return result
    except RateLimitError as exc:
        logger.warning(
            "OpenAI RateLimitError detectado (cuota/saldo insuficiente en la API Key). "
            "Activando modo de contingencia resiliente con recomendación analítica local."
        )
        return _fallback_recommend_space(user_preferences, available_spaces)
    except OpenAIError as exc:
        logger.error(f"Error en llamada a OpenAI: {exc}")
        return _fallback_recommend_space(user_preferences, available_spaces)


# -----------------------------------------------------------------------------
# 2. Función: generate_space_description
# -----------------------------------------------------------------------------
async def generate_space_description(space: Dict) -> str:
    """
    Genera automáticamente una descripción comercial atractiva y profesional para un espacio.
    """
    prompt = f"""
Genera una descripción atractiva y profesional para este espacio de coworking:
- Nombre: {space.get('name')}
- Capacidad: {space.get('capacity')} personas
- Precio: ${space.get('price_per_hour')}/hora

La descripción debe ser:
- Máximo 100 palabras
- Destacar beneficios
- Tono profesional pero amigable
"""

    try:
        ai_client = get_client()
        response = await ai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=150
        )

        return response.choices[0].message.content.strip()
    except RateLimitError as exc:
        logger.warning(
            "OpenAI RateLimitError detectado (cuota/saldo insuficiente). "
            "Activando modo de contingencia resiliente con generación comercial local."
        )
        return _fallback_generate_space_description(space)
    except OpenAIError as exc:
        logger.error(f"Error en llamada a OpenAI: {exc}")
        return _fallback_generate_space_description(space)


# -----------------------------------------------------------------------------
# 3. Función: analyze_booking_pattern
# -----------------------------------------------------------------------------
async def analyze_booking_pattern(usage_data: List[Dict]) -> Dict:
    """
    Analiza registros históricos de reservas y devuelve patrones, horas pico y recomendaciones.
    """
    prompt = f"""
Analiza estos datos de uso de espacios de coworking y proporciona insights:

{json.dumps(usage_data[:20], indent=2)}

Responde en JSON:
{{
  "peak_hours": [lista de horas pico],
  "underutilized_spaces": ["ids"],
  "recommendations": ["sugerencia1", "sugerencia2"],
  "predicted_demand_next_week": "alta/media/baja"
}}
"""

    try:
        ai_client = get_client()
        response = await ai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            response_format={"type": "json_object"}
        )

        return json.loads(response.choices[0].message.content)
    except RateLimitError as exc:
        logger.warning(
            "OpenAI RateLimitError detectado (cuota/saldo insuficiente). "
            "Activando modo de contingencia resiliente con análisis de utilización local."
        )
        return _fallback_analyze_booking_pattern(usage_data)
    except OpenAIError as exc:
        logger.error(f"Error en llamada a OpenAI: {exc}")
        return _fallback_analyze_booking_pattern(usage_data)
