"""
Tests de Integración — Taller 7 LAB 13
Servicios Cognitivos Azure AI + OpenAI
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def print_result(title, response):
    """Helper para mostrar resultados formateados."""
    print(f"\n{'='*60}")
    print(f"🧪 {title}")
    print(f"{'='*60}")
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2, ensure_ascii=False))


def test_sentiment_analysis():
    """Test 1: Análisis de Sentimiento."""
    # Test positivo
    r = requests.post(f"{BASE_URL}/api/ai/analyze-sentiment", json={
        "text": "El espacio de coworking es maravilloso, me encanta trabajar aquí"
    })
    print_result("Sentimiento POSITIVO", r)
    assert r.status_code == 200
    assert r.json()["data"]["sentiment"] == "positive"

    # Test negativo
    r = requests.post(f"{BASE_URL}/api/ai/analyze-sentiment", json={
        "text": "El servicio es terrible, las oficinas están sucias y el wifi no funciona"
    })
    print_result("Sentimiento NEGATIVO", r)
    assert r.status_code == 200
    assert r.json()["data"]["sentiment"] == "negative"


def test_language_detection():
    """Test 2: Detección de Idioma."""
    tests = [
        ("Hola, necesito una sala de reuniones", "Spanish"),
        ("I need a meeting room for tomorrow", "English"),
        ("J'ai besoin d'une salle de réunion", "French")
    ]

    for text, expected_lang in tests:
        r = requests.post(f"{BASE_URL}/api/ai/detect-language", json={"text": text})
        print_result(f"Idioma detectado: {expected_lang}", r)
        assert r.status_code == 200


def test_translation():
    """Test 3: Traducción."""
    r = requests.post(f"{BASE_URL}/api/ai/translate", json={
        "text": "Necesito reservar una oficina privada para mañana",
        "target_language": "en"
    })
    print_result("Traducción ES → EN", r)
    assert r.status_code == 200
    assert r.json()["data"]["translated_text"]  # No vacío

    # Traducción EN → FR
    r = requests.post(f"{BASE_URL}/api/ai/translate", json={
        "text": "I need to book a private office",
        "target_language": "fr"
    })
    print_result("Traducción EN → FR", r)
    assert r.status_code == 200


def test_full_pipeline():
    """Test 4: Pipeline completo."""
    r = requests.post(f"{BASE_URL}/api/ai/full-analysis", json={
        "text": "Me encanta este espacio de coworking, es perfecto para mi equipo"
    })
    print_result("Pipeline COMPLETO", r)
    assert r.status_code == 200
    data = r.json()["data"]
    assert data["pipeline_status"] == "completed"
    assert data["language_detection"]["language"] == "Spanish"
    assert data["sentiment_analysis"]["sentiment"] == "positive"
    assert data["translation"] is not None


def test_openai_still_works():
    """Test 5: Verificar que OpenAI sigue funcionando (Taller 6)."""
    r = requests.post(f"{BASE_URL}/ai/recommend-space", json={
        "preferences": {
            "need": "Necesito un espacio tranquilo para programar",
            "hours": 3,
            "budget": 150000,
            "people": 2,
            "notes": "Con buena conexión a internet"
        }
    })
    print_result("OpenAI Recomendación (backward compatible)", r)
    assert r.status_code == 200


if __name__ == "__main__":
    print("🚀 Iniciando tests de Taller 7 - LAB 13")
    print("=" * 60)

    test_sentiment_analysis()
    test_language_detection()
    test_translation()
    test_full_pipeline()
    test_openai_still_works()

    print("\n" + "=" * 60)
    print("✅ TODOS LOS TESTS PASARON EXITOSAMENTE")
    print("=" * 60)
