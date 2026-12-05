import asyncio
import json

from ai_service.openai_client import (
    recommend_space,
    generate_space_description,
    analyze_booking_pattern
)
from ai_service.validation import validate_recommendation


async def main():
    print("=" * 70)
    print("   LAB 12: PRUEBAS DE SERVICIO IA PARA COWORKING (OpenAI GPT-4o-mini)")
    print("=" * 70)

    # 1. Datos del usuario
    preferences = {
        "need": "Sala de reuniones",
        "hours": 3,
        "budget": 150000,
        "people": 5,
        "notes": "Buena conexión a internet"
    }

    # Espacios disponibles
    spaces = [
        {
            "id": "ESP001",
            "name": "Sala Ejecutiva",
            "capacity": 6,
            "price_per_hour": 40000,
            "wifi": True
        },
        {
            "id": "ESP002",
            "name": "Oficina Privada",
            "capacity": 2,
            "price_per_hour": 25000,
            "wifi": True
        }
    ]

    # Probar recomendación
    print("\n[1] EJECUTANDO: recommend_space()...")
    recommendation = await recommend_space(
        preferences,
        spaces
    )

    print("\nRECOMENDACIÓN:")
    print(json.dumps(recommendation, indent=2, ensure_ascii=False))

    # Validación de negocio de la recomendación
    is_valid, errors, warnings = validate_recommendation(recommendation, spaces, preferences)
    print(f"\n[VALIDACIÓN DE NEGOCIO] Válida: {is_valid}")
    if errors:
        print(f"  ❌ Errores: {errors}")
    if warnings:
        print(f"  ⚠️ Advertencias: {warnings}")
    if is_valid and not errors:
        print("  ✅ La recomendación cumple todas las reglas de negocio (capacidad, ID y presupuesto).")

    # Probar descripción
    print("\n" + "-" * 70)
    print("[2] EJECUTANDO: generate_space_description()...")
    description = await generate_space_description(
        spaces[0]
    )

    print("\nDESCRIPCIÓN:")
    print(description)

    # Probar análisis de reservas
    print("\n" + "-" * 70)
    print("[3] EJECUTANDO: analyze_booking_pattern()...")
    usage = [
        {"space_id": "ESP001", "hour": 10, "bookings": 8},
        {"space_id": "ESP001", "hour": 14, "bookings": 5},
        {"space_id": "ESP002", "hour": 10, "bookings": 1}
    ]

    analysis = await analyze_booking_pattern(usage)

    print("\nANÁLISIS:")
    print(json.dumps(analysis, indent=2, ensure_ascii=False))
    print("\n" + "=" * 70)
    print("   TODAS LAS FUNCIONES FUERON EJECUTADAS EXITOSAMENTE")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())
