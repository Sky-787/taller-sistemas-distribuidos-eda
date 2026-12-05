"""
ai_service/validation.py
Validaciones de negocio para recomendaciones generadas por IA.
Verifica identificadores, capacidades, presupuestos y coherencia de datos.
"""

from typing import Dict, List, Tuple


def validate_recommendation(
    recommendation: Dict,
    available_spaces: List[Dict],
    user_preferences: Dict
) -> Tuple[bool, List[str], List[str]]:
    """
    Verifica que la recomendación devuelta por la IA cumpla las reglas del negocio:
    1. El espacio recomendado debe existir en la lista de espacios disponibles.
    2. La capacidad del espacio debe ser suficiente para el número de personas solicitadas.
    3. El costo total (precio_hora * horas) no debe superar el presupuesto máximo.
    4. Las alternativas sugeridas deben existir en la lista de espacios disponibles.
    5. La confianza debe ser un número flotante entre 0.0 y 1.0.

    Retorna: (is_valid, errors, warnings)
    """
    errors: List[str] = []
    warnings: List[str] = []

    rec_id = recommendation.get("recommended_space_id")
    confidence = recommendation.get("confidence")
    alternatives = recommendation.get("alternatives", [])

    # Validación de formato básico
    if not rec_id:
        errors.append("La recomendación no incluye 'recommended_space_id'.")
    
    if confidence is None or not (0.0 <= float(confidence) <= 1.0):
        warnings.append(f"El nivel de confianza ({confidence}) no está en el rango estándar [0.0, 1.0].")

    # Mapeo de espacios por id
    spaces_map = {s.get("id"): s for s in available_spaces if "id" in s}

    if rec_id and rec_id not in spaces_map:
        errors.append(f"El espacio recomendado '{rec_id}' no existe en el catálogo de espacios disponibles.")
    elif rec_id:
        space = spaces_map[rec_id]
        people_needed = int(user_preferences.get("people", 1))
        hours_needed = float(user_preferences.get("hours", 1))
        budget = float(user_preferences.get("budget", 0))

        capacity = int(space.get("capacity", 0))
        price_per_hour = float(space.get("price_per_hour", 0))
        total_cost = price_per_hour * hours_needed

        # Comprobar capacidad
        if capacity < people_needed:
            errors.append(
                f"Capacidad insuficiente: el espacio '{rec_id}' tiene capacidad para {capacity} personas, "
                f"pero se solicitaron {people_needed}."
            )

        # Comprobar presupuesto (si se supera, se invalida la recomendación)
        if budget > 0 and total_cost > budget:
            deficit = total_cost - budget
            errors.append(
                f"Presupuesto superado: el costo total es ${total_cost:,.0f} "
                f"({hours_needed:.0f}h x ${price_per_hour:,.0f}/h), excediendo el presupuesto límite de ${budget:,.0f} (déficit de ${deficit:,.0f})."
            )

    # Validar alternativas
    for alt_id in alternatives:
        if alt_id not in spaces_map:
            warnings.append(f"El espacio alternativo '{alt_id}' no existe en los espacios disponibles.")

    is_valid = len(errors) == 0
    return is_valid, errors, warnings
