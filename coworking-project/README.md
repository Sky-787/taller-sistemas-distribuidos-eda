# Coworking AI Service - LAB 12 (Taller 6)

Microservicio de Inteligencia Artificial desarrollado con FastAPI y OpenAI SDK (`AsyncOpenAI` con modelo `gpt-4o-mini`).

## Estructura del Proyecto

```text
coworking-project/
├── ai_service/
│   ├── __init__.py
│   ├── openai_client.py
│   └── validation.py
├── main.py
├── test_ai.py
├── .env
├── requirements.txt
└── README.md
```

## Instalación

```bash
pip install -r requirements.txt
```

## Configuración

Asegúrate de tener la variable de entorno `OPENAI_API_KEY` en tu archivo `.env`:

```env
OPENAI_API_KEY=tu_api_key_aqui
```

## Ejecución de Pruebas

Para probar las 3 funciones de IA (`recommend_space`, `generate_space_description`, `analyze_booking_pattern`):

```bash
python test_ai.py
```

## Iniciar el Servidor FastAPI

```bash
uvicorn main:app --reload --port 8000
```

Accede a la documentación interactiva Swagger en: `http://localhost:8000/docs`
