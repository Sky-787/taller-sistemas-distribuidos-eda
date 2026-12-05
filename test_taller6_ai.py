"""
test_taller6_ai.py
Suite de pruebas automatizadas para el Taller 6 (LAB 12): Integración de OpenAI API.
Verifica las 3 funciones asíncronas de IA, validaciones de negocio y endpoints FastAPI.
Utiliza unittest.IsolatedAsyncioTestCase y httpx.AsyncClient para testing asíncrono no bloqueante.
"""

import os
import unittest
import warnings
import datetime
from dotenv import load_dotenv
import httpx

# Ignorar advertencias internas de sockets no cerrados en Python 3.13
warnings.filterwarnings("ignore", category=ResourceWarning)
warnings.filterwarnings("ignore", message=".*Event loop is closed.*")

from ai_service.openai_client import (
    recommend_space,
    generate_space_description,
    analyze_booking_pattern,
    client as openai_async_client,
)
from ai_service.validation import validate_recommendation
from main import app

load_dotenv()


class TestTaller6AIService(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.sample_preferences = {
            "need": "Sala de reuniones",
            "hours": 3,
            "budget": 150000,
            "people": 5,
            "notes": "Buena conexión a internet y ambiente tranquilo"
        }

        self.sample_spaces = [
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
            },
            {
                "id": "ESP003",
                "name": "Sala de Conferencias",
                "capacity": 10,
                "price_per_hour": 60000,
                "wifi": True
            }
        ]

        self.sample_usage = [
            {"space_id": "ESP001", "date": "2026-11-10", "hour": 8, "bookings": 5},
            {"space_id": "ESP001", "date": "2026-11-10", "hour": 10, "bookings": 12},
            {"space_id": "ESP001", "date": "2026-11-10", "hour": 14, "bookings": 9},
            {"space_id": "ESP002", "date": "2026-11-10", "hour": 14, "bookings": 2},
            {"space_id": "ESP003", "date": "2026-11-10", "hour": 11, "bookings": 15},
        ]

    # -------------------------------------------------------------------------
    # 1. Verificación de Entorno y Configuración
    # -------------------------------------------------------------------------
    async def test_01_environment_and_api_key_configured(self):
        """Actividad 3: Validar que OPENAI_API_KEY esté configurada en el entorno."""
        api_key = os.getenv("OPENAI_API_KEY")
        self.assertIsNotNone(api_key, "La variable OPENAI_API_KEY no debe ser nula.")
        self.assertTrue(api_key.startswith("sk-"), "La API Key debe comenzar con el prefijo estándar 'sk-'.")
        self.assertIsNotNone(openai_async_client, "El cliente AsyncOpenAI debe estar inicializado.")

    # -------------------------------------------------------------------------
    # 2. Función 1: recommend_space()
    # -------------------------------------------------------------------------
    async def test_02_recommend_space_structure_and_types(self):
        """Actividad 4 y 7: Probar recommend_space() de forma asíncrona y verificar su estructura."""
        result = await recommend_space(self.sample_preferences, self.sample_spaces)

        self.assertIsInstance(result, dict, "El resultado debe ser un diccionario.")
        self.assertIn("recommended_space_id", result, "Debe contener 'recommended_space_id'.")
        self.assertIn("confidence", result, "Debe contener 'confidence'.")
        self.assertIn("reasoning", result, "Debe contener 'reasoning'.")
        self.assertIn("alternatives", result, "Debe contener 'alternatives'.")
        self.assertIn("tips", result, "Debe contener 'tips'.")

        self.assertIsInstance(result["recommended_space_id"], str)
        self.assertIsInstance(result["confidence"], (float, int))
        self.assertIsInstance(result["reasoning"], str)
        self.assertIsInstance(result["alternatives"], list)
        self.assertIsInstance(result["tips"], list)

        self.assertGreaterEqual(float(result["confidence"]), 0.0)
        self.assertLessEqual(float(result["confidence"]), 1.0)

    # -------------------------------------------------------------------------
    # 3. Función 2: generate_space_description()
    # -------------------------------------------------------------------------
    async def test_03_generate_space_description_quality(self):
        """Actividad 5 y 7: Probar generate_space_description() y verificar su contenido comercial."""
        description = await generate_space_description(self.sample_spaces[0])

        self.assertIsInstance(description, str, "La descripción debe ser una cadena de texto.")
        self.assertGreater(len(description), 20, "La descripción debe tener una longitud adecuada.")
        
        self.assertTrue(
            "Sala" in description or "Ejecutiva" in description or "espacio" in description.lower(),
            "La descripción debe referenciar al espacio o contexto comercial."
        )

        words = description.split()
        self.assertLessEqual(len(words), 150, "La descripción no debe exceder las especificaciones de tokens/palabras.")

    # -------------------------------------------------------------------------
    # 4. Función 3: analyze_booking_pattern()
    # -------------------------------------------------------------------------
    async def test_04_analyze_booking_pattern_structure(self):
        """Actividad 6 y 7: Probar analyze_booking_pattern() y verificar análisis estructurado."""
        result = await analyze_booking_pattern(self.sample_usage)

        self.assertIsInstance(result, dict, "El resultado debe ser un diccionario.")
        self.assertIn("peak_hours", result, "Debe contener 'peak_hours'.")
        self.assertIn("underutilized_spaces", result, "Debe contener 'underutilized_spaces'.")
        self.assertIn("recommendations", result, "Debe contener 'recommendations'.")
        self.assertIn("predicted_demand_next_week", result, "Debe contener 'predicted_demand_next_week'.")

        self.assertIsInstance(result["peak_hours"], list)
        self.assertIsInstance(result["underutilized_spaces"], list)
        self.assertIsInstance(result["recommendations"], list)
        self.assertIn(str(result["predicted_demand_next_week"]).lower(), ["alta", "media", "baja"])

    # -------------------------------------------------------------------------
    # 5. Validación de Reglas de Negocio (Actividad 9)
    # -------------------------------------------------------------------------
    async def test_05_business_rules_validation_success(self):
        """Actividad 9: Validar recomendación correcta con capacidad y presupuesto adecuados."""
        valid_rec = {
            "recommended_space_id": "ESP001",
            "confidence": 0.95,
            "reasoning": "Apto para 5 personas y dentro del presupuesto.",
            "alternatives": ["ESP003"],
            "tips": ["Reservar con anticipación."]
        }
        is_valid, errors, warnings = validate_recommendation(
            valid_rec, self.sample_spaces, self.sample_preferences
        )
        self.assertTrue(is_valid)
        self.assertEqual(len(errors), 0)

    async def test_06_business_rules_validation_capacity_failure(self):
        """Actividad 9: Detectar error cuando el espacio recomendado no tiene capacidad suficiente."""
        invalid_rec = {
            "recommended_space_id": "ESP002",  # Capacidad 2, pero usuario pide 5
            "confidence": 0.50,
            "reasoning": "Oficina privada.",
            "alternatives": [],
            "tips": []
        }
        is_valid, errors, warnings = validate_recommendation(
            invalid_rec, self.sample_spaces, self.sample_preferences
        )
        self.assertFalse(is_valid, "Debe invalidar una recomendación con capacidad deficiente.")
        self.assertTrue(any("Capacidad insuficiente" in err for err in errors))

    async def test_07_business_rules_validation_nonexistent_id(self):
        """Actividad 9: Detectar error cuando la IA devuelve un ID inexistente en el catálogo."""
        hallucinated_rec = {
            "recommended_space_id": "ESP999",  # No existe
            "confidence": 0.8,
            "reasoning": "Espacio inventado.",
            "alternatives": [],
            "tips": []
        }
        is_valid, errors, warnings = validate_recommendation(
            hallucinated_rec, self.sample_spaces, self.sample_preferences
        )
        self.assertFalse(is_valid, "Debe marcar inválido un espacio que no existe.")
        self.assertTrue(any("no existe" in err for err in errors))

    # -------------------------------------------------------------------------
    # 6. Endpoints de la API FastAPI (main.py)
    # -------------------------------------------------------------------------
    async def test_08_fastapi_health_endpoint(self):
        """Verificar endpoint de salud GET /health."""
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            response = await client.get("/health")
            self.assertEqual(response.status_code, 200)
            data = response.json()
            self.assertEqual(data.get("status"), "healthy")
            self.assertEqual(data.get("ai_model"), "gpt-4o-mini")

    async def test_09_fastapi_recommend_space_endpoint(self):
        """Verificar endpoint POST /ai/recommend-space con validación Pydantic."""
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            payload = {
                "preferences": self.sample_preferences,
                "available_spaces": self.sample_spaces
            }
            response = await client.post("/ai/recommend-space", json=payload)
            self.assertEqual(response.status_code, 200)
            data = response.json()
            self.assertIn("recommended_space_id", data)
            self.assertIn("confidence", data)
            self.assertIn("reasoning", data)
            self.assertIn("is_valid_business", data)

    async def test_10_fastapi_generate_description_endpoint(self):
        """Verificar endpoint POST /ai/generate-description."""
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            payload = {"space": self.sample_spaces[0]}
            response = await client.post("/ai/generate-description", json=payload)
            self.assertEqual(response.status_code, 200)
            data = response.json()
            self.assertEqual(data.get("space_id"), "ESP001")
            self.assertIn("description", data)
            self.assertGreater(len(data["description"]), 20)

    async def test_11_fastapi_analyze_booking_patterns_endpoint(self):
        """Verificar endpoint POST /ai/analyze-booking-patterns."""
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            payload = {
                "usage_data": [
                    {"space_id": "ESP001", "hour": 10, "bookings": 8},
                    {"space_id": "ESP001", "hour": 14, "bookings": 5},
                    {"space_id": "ESP002", "hour": 10, "bookings": 1}
                ]
            }
            response = await client.post("/ai/analyze-booking-patterns", json=payload)
            self.assertEqual(response.status_code, 200)
            data = response.json()
            self.assertIn("peak_hours", data)
            self.assertIn("underutilized_spaces", data)
            self.assertIn("predicted_demand_next_week", data)

    async def test_12_calendar_booking_create_and_conflict(self):
        """Verificar endpoints del calendario: agendamiento para hoy y prevención de doble reserva."""
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            today_str = datetime.datetime.now().strftime("%Y-%m-%d")
            # 1. Crear reserva exitosa para el día de hoy
            payload = {
                "space_id": "ESP001",
                "date": today_str,
                "start_hour": 8,
                "duration_hours": 2,
                "user_name": "Test User",
                "user_email": "test@coworking.com"
            }
            res_create = await client.post("/api/bookings", json=payload)
            self.assertEqual(res_create.status_code, 200)
            data = res_create.json()
            self.assertIn("booking", data)
            booking_id = data["booking"]["id"]

            # 2. Intentar reservar en el mismo horario (Conflicto esperado HTTP 409)
            res_conflict = await client.post("/api/bookings", json=payload)
            self.assertEqual(res_conflict.status_code, 409)

            # 3. Cancelar reserva
            res_delete = await client.delete(f"/api/bookings/{booking_id}")
            self.assertEqual(res_delete.status_code, 200)

    async def test_13_booking_past_dates_rejected_and_future_allowed(self):
        """Verificar que no permite agendar fechas pasadas (HTTP 400), pero sí permite fechas futuras (HTTP 200)."""
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            now = datetime.datetime.now()
            tomorrow_str = (now + datetime.timedelta(days=1)).strftime("%Y-%m-%d")
            yesterday_str = (now - datetime.timedelta(days=1)).strftime("%Y-%m-%d")

            # 1. Intentar reservar ayer (fecha pasada) -> Esperado HTTP 400
            payload_past = {
                "space_id": "ESP001",
                "date": yesterday_str,
                "start_hour": 10,
                "duration_hours": 2,
                "user_name": "Test User Past",
                "user_email": "past@coworking.com"
            }
            res_past = await client.post("/api/bookings", json=payload_past)
            self.assertEqual(res_past.status_code, 400)
            self.assertIn("pasadas", res_past.json()["detail"].lower())

            # 2. Intentar reservar mañana (fecha futura) -> Debe ser exitoso (HTTP 200)
            payload_future = {
                "space_id": "ESP001",
                "date": tomorrow_str,
                "start_hour": 10,
                "duration_hours": 2,
                "user_name": "Test User Future",
                "user_email": "future@coworking.com"
            }
            res_future = await client.post("/api/bookings", json=payload_future)
            self.assertEqual(res_future.status_code, 200)
            fut_booking = res_future.json()["booking"]
            self.assertEqual(fut_booking["date"], tomorrow_str)

            # Limpiar la reserva creada
            await client.delete(f"/api/bookings/{fut_booking['id']}")

    async def test_14_budget_exceeded_validation(self):
        """Verificar que cuando el presupuesto no alcanza ($16.000 vs $180.000 de ESP003),
        la IA informa el déficit y is_valid_business es False."""
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            payload = {
                "preferences": {
                    "need": "Reunión de junta",
                    "hours": 3,
                    "budget": 16000,
                    "people": 8,
                    "notes": "Requiere proyector"
                }
            }
            response = await client.post("/ai/recommend-space", json=payload)
            self.assertEqual(response.status_code, 200)
            data = response.json()
            # ESP003 es el único para 8 personas (3h x $60.000 = $180.000)
            self.assertEqual(data["recommended_space_id"], "ESP003")
            # Debe estar invalidado por presupuesto
            self.assertFalse(data["is_valid_business"])
            self.assertTrue(len(data["validation_errors"]) > 0)
            # El texto explicativo debe alertar sobre el presupuesto / déficit
            reasoning_lower = data["reasoning"].lower()
            self.assertTrue("superando" in reasoning_lower or "déficit" in reasoning_lower or "excede" in reasoning_lower)


if __name__ == "__main__":
    unittest.main(verbosity=2)
