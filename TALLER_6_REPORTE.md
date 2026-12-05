# Taller 6: Integración de APIs de Inteligencia Artificial en Microservicios

## LAB 12: OpenAI API (GPT-4o-mini), Prompts Estructurados y Ejecución Asíncrona

**Curso:** Diplomado en Desarrollo de Software y Arquitectura de Sistemas Distribuidos  
**Proyecto:** Plataforma de Coworking Inteligente  
**Módulo / Servicio:** `ai_service` & `main.py` (FastAPI + AsyncOpenAI)  
**Tecnologías:** Python 3.13, OpenAI SDK (AsyncOpenAI), GPT-4o-mini, FastAPI, Pydantic, Dotenv, Unittest / IsolatedAsyncioTestCase  

---

## 1. Resumen Ejecutivo

En el desarrollo de plataformas modernas de trabajo colaborativo y reservas de espacios (coworking), la experiencia de usuario trasciende los filtros estáticos tradicionales (capacidad, precio mínimo/máximo, ubicación). La integración de modelos fundacionales de Inteligencia Artificial (IA) permite a los usuarios interactuar en lenguaje natural expresando necesidades contextuales complejas, tales como:

> *"Necesito una sala para una reunión de 5 personas durante 3 horas. Mi presupuesto máximo es de $150.000. Necesito buena conexión a internet y un espacio tranquilo."*

El **Taller 6 (LAB 12)** implementa un microservicio completo de inteligencia artificial orientado a satisfacer tres casos de uso medulares:

1. **Recomendación Inteligente de Espacios (`recommend_space`):** Analiza requerimientos no estructurados del cliente y evalúa en tiempo real el inventario de espacios disponibles para recomendar la mejor opción con nivel de confianza, justificación contextualizada, alternativas viables y consejos de reserva en formato JSON estructurado.
2. **Generación Automatizada de Copy Comercial (`generate_space_description`):** Transforma especificaciones técnicas básicas de un espacio (nombre, capacidad, precio) en descripciones comerciales persuasivas, profesionales y optimizadas de menos de 100 palabras para su publicación en el marketplace.
3. **Analítica Descriptiva y Predictiva de Patrones de Ocupación (`analyze_booking_pattern`):** Procesa registros de reservas para identificar horas pico, detectar espacios subutilizados, proponer estrategias tarifarias dinámicas y estimar la demanda proyectada.

Adicionalmente, se implementa una **capa de validación de negocio**, **ejecución asíncrona no bloqueante (`AsyncOpenAI` + `await`)** y una API RESTful desarrollada con **FastAPI** para su consumo perimetral por clientes web y móviles.

---

## 2. Arquitectura de Integración

El siguiente diagrama detalla la arquitectura de extremo a extremo, mostrando el flujo de peticiones desde el usuario final hasta la API de OpenAI y el retorno de recomendaciones estructuradas validadas:

```mermaid
flowchart TD
    User(["👤 Usuario / Cliente"]) -->|Solicitud en Lenguaje Natural + Filtros| API["FastAPI Backend (main.py)"]
    
    subgraph AIService ["Microservicio de IA (ai_service)"]
        API --> RouteRec["POST /ai/recommend-space"]
        API --> RouteDesc["POST /ai/generate-description"]
        API --> RoutePat["POST /ai/analyze-booking-patterns"]
        
        RouteRec --> ClientWrapper["openai_client.py\n(AsyncOpenAI Client)"]
        RouteDesc --> ClientWrapper
        RoutePat --> ClientWrapper
        
        ClientWrapper --> PromptBuilder["Construcción de Prompts Estructurados\n(System Context + User Schema + Escaped JSON)"]
    end
    
    subgraph OpenAICloud ["OpenAI Cloud API Platform"]
        PromptBuilder -->|POST https://api.openai.com/v1/chat/completions\nmodel='gpt-4o-mini', temperature=0.3/0.7\nresponse_format={'type': 'json_object'}| OpenAIGateway["OpenAI API Gateway"]
        OpenAIGateway --> GPT["Modelo GPT-4o-mini"]
        GPT --> JSONResp["Respuesta en JSON Estructurado"]
    end
    
    JSONResp --> ClientWrapper
    
    subgraph BusinessValidation ["Capa de Validación y Resiliencia (validation.py)"]
        ClientWrapper --> Validator["validate_recommendation()"]
        Validator --> CheckID{"¿ID de Espacio Existe?"}
        Validator --> CheckCap{"¿Capacidad >= Personas?"}
        Validator --> CheckCost{"¿Costo Total <= Presupuesto?"}
    end
    
    Validator --> API
    API -->|JSON Validado con Metadata de Negocio| User
```

### Diagrama de Secuencia de Llamada Asíncrona

```mermaid
sequenceDiagram
    autonumber
    actor Cliente as Usuario / Frontend
    participant App as FastAPI (main.py)
    participant AI as ai_service/openai_client.py
    participant Val as ai_service/validation.py
    participant OAI as OpenAI API (gpt-4o-mini)

    Cliente->>App: POST /ai/recommend-space {preferences, spaces}
    App->>AI: await recommend_space(preferences, spaces)
    AI->>AI: Construir Prompt con json.dumps(spaces) y esquema {{...}}
    AI->>OAI: await client.chat.completions.create(model='gpt-4o-mini')
    OAI-->>AI: HTTP 200 OK (JSON String en choices[0].message.content)
    AI->>AI: result = json.loads(content)
    AI-->>App: Diccionario de recomendación
    App->>Val: validate_recommendation(result, spaces, preferences)
    Val-->>App: (is_valid=True, errors=[], warnings=[])
    App-->>Cliente: HTTP 200 OK {recommended_space_id, confidence, reasoning, ...}
```

---

## 3. Estructura del Proyecto

El proyecto sigue una arquitectura modular en dos niveles: raíz del repositorio y paquete autocontenido `coworking-project/`, garantizando compatibilidad total tanto con ejecución directa como con contenedores de microservicios:

```text
taller/
├── ai_service/
│   ├── __init__.py               # Exportación de funciones públicas y cliente
│   ├── openai_client.py          # Cliente AsyncOpenAI y las 3 funciones medulares
│   └── validation.py             # Validaciones de negocio (IDs, capacidad, presupuesto)
├── coworking-project/            # Proyecto autocontenido especificado en el LAB
│   ├── ai_service/
│   │   ├── __init__.py
│   │   ├── openai_client.py
│   │   └── validation.py
│   ├── main.py                   # Backend FastAPI
│   ├── test_ai.py                # Script de pruebas interactivo
│   ├── .env                      # Variables de entorno y API Key privada
│   ├── requirements.txt          # Dependencias oficiales
│   └── README.md                 # Guía de despliegue y documentación
├── main.py                       # Servidor FastAPI principal con Swagger UI
├── test_ai.py                    # Script de prueba rápida oficial del taller
├── test_taller6_ai.py            # Suite de pruebas unitarias y de integración
├── build_taller6_document.py     # Generador de reporte Word (.docx)
├── requirements.txt              # Especificación de paquetes Python
├── .env                          # Configuración de entorno y OPENAI_API_KEY
├── taller_6.md                   # Guía de laboratorio original transcrita
└── TALLER_6_REPORTE.md           # Informe técnico y reporte de solución
```

---

## 4. Implementación Detallada del Código

### 4.1. Configuración del Cliente Asíncrono (`AsyncOpenAI`)

El taller corrige la discrepancia de declarar funciones asíncronas (`async def`) utilizando llamadas síncronas bloqueantes. Para mantener un alto rendimiento concurrente bajo `FastAPI` y el event loop de `asyncio`, se utiliza `AsyncOpenAI`:

```python
import os
import json
import logging
from typing import List, Dict, Optional
from dotenv import load_dotenv
from openai import AsyncOpenAI, RateLimitError, OpenAIError

# Cargar variables de entorno
load_dotenv()

# Inicialización del cliente asíncrono oficial
client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))
```

---

### 4.2. Función 1: Recomendación de Espacios (`recommend_space`)

Recibe las preferencias del usuario y la lista de espacios disponibles, inyectándolos dentro del prompt con sangrías `indent=2`. Para evitar errores de sintaxis en cadenas formateadas f-strings de Python, las llaves de la plantilla JSON se escapan con `{{` y `}}`:

```python
async def recommend_space(
    user_preferences: Dict,
    available_spaces: List[Dict]
) -> Dict:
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

    response = await client.chat.completions.create(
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
```

---

### 4.3. Función 2: Generador de Descripciones Comerciales (`generate_space_description`)

Genera textos atractivos de hasta 100 palabras para impulsar la comercialización del espacio:

```python
async def generate_space_description(space: Dict) -> str:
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

    response = await client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        max_tokens=150
    )

    return response.choices[0].message.content.strip()
```

---

### 4.4. Función 3: Análisis de Patrones de Uso (`analyze_booking_pattern`)

Evalúa los registros históricos de demanda para descubrir cuellos de botella e ineficiencias:

```python
async def analyze_booking_pattern(usage_data: List[Dict]) -> Dict:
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

    response = await client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        response_format={"type": "json_object"}
    )

    return json.loads(response.choices[0].message.content)
```

---

### 4.5. Capa de Validación de Negocio (`ai_service/validation.py`)

Tal como indica el documento de laboratorio en la sección 5.4: *el formato JSON no garantiza por sí solo que el identificador recomendado exista o cumpla las condiciones de capacidad y presupuesto*. Por ello, se implementó el verificador estricto:

```python
def validate_recommendation(recommendation, available_spaces, user_preferences):
    errors = []
    warnings = []
    
    rec_id = recommendation.get("recommended_space_id")
    spaces_map = {s["id"]: s for s in available_spaces if "id" in s}
    
    if rec_id not in spaces_map:
        errors.append(f"El espacio recomendado '{rec_id}' no existe en el catálogo.")
    else:
        space = spaces_map[rec_id]
        if space.get("capacity", 0) < user_preferences.get("people", 1):
            errors.append("Capacidad insuficiente para el grupo solicitado.")
        
        total_cost = space.get("price_per_hour", 0) * user_preferences.get("hours", 1)
        if total_cost > user_preferences.get("budget", float("inf")):
            warnings.append("El costo total excede el presupuesto límite.")

    return len(errors) == 0, errors, warnings
```

---

## 5. Matriz de Cumplimiento de la Lista de Actividades

El taller define 10 actividades obligatorias en la **Imagen 46**:

| # | Actividad | Estado | Evidencia de Implementación |
|---|-----------|:------:|-----------------------------|
| **1** | **Preparar el proyecto** | ✅ Completado | Estructura modular `ai_service/` con `__init__.py`, `coworking-project/` y entorno virtual. |
| **2** | **Instalar dependencias** | ✅ Completado | Paquetes instalados: `openai` (v3.57.0), `python-dotenv`, `fastapi`, `uvicorn`, `pydantic`. |
| **3** | **Configurar la API Key** | ✅ Completado | Almacenada de forma privada en `.env` bajo `OPENAI_API_KEY`. |
| **4** | **Implementar `recommend_space()`** | ✅ Completado | Función asíncrona implementada con `response_format={"type": "json_object"}` y prompt con esquema. |
| **5** | **Implementar `generate_space_description()`** | ✅ Completado | Generación de copy comercial con temperatura 0.7 y límite de 150 tokens. |
| **6** | **Implementar `analyze_booking_pattern()`** | ✅ Completado | Análisis de ocupación devolviendo `peak_hours`, `underutilized_spaces`, `recommendations`. |
| **7** | **Corregir la ejecución asíncrona** | ✅ Completado | Migración integral a `AsyncOpenAI` con llamadas no bloqueantes `await client.chat.completions.create`. |
| **8** | **Crear pruebas** | ✅ Completado | Script interactivo `test_ai.py` y suite automatizada `test_taller6_ai.py`. |
| **9** | **Verificar resultados** | ✅ Completado | Verificación de identificadores válidos, capacidad suficiente, presupuesto y parseo JSON estricto. |
| **10** | **Documentar el laboratorio** | ✅ Completado | Documento técnico exhaustivo `TALLER_6_REPORTE.md`, `README.md` y reporte Word `.docx`. |

---

## 6. Resultados de Ejecución y Evidencias

### 6.1. Salida de `test_ai.py`

```text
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
```

---

## 7. Gotchas y Lecciones Aprendidas

1. **Escape de Llaves en f-strings:** En Python, cuando se inserta una plantilla JSON dentro de una f-string con triple comilla (`f"""..."""`), cualquier llave literal `{` o `}` debe escaparse como `{{` y `}}`. Omitir este detalle produce un error sintáctico inmediato de interpolación (`ValueError: Invalid format specifier`).
2. **Carga Obligatoria de `.env` (`load_dotenv`):** En las capturas del documento original se menciona `python-dotenv` pero ninguna imagen muestra `from dotenv import load_dotenv; load_dotenv()`. Sin invocar `load_dotenv()`, `os.getenv("OPENAI_API_KEY")` evalúa a `None` a menos que la variable esté exportada en el sistema operativo global.
3. **Manejo de Respuestas No Validadas:** Los modelos de lenguaje pueden generar IDs alucinados si no se instruyen adecuadamente. La combinación de `response_format={"type": "json_object"}` con la validación de negocio en Python (`validate_recommendation`) provee una defensa en profundidad robusta.
4. **Manejo de Errores de Cuota (HTTP 429 RateLimit):** Al interactuar con proveedores cloud de IA, la arquitectura debe ser tolerante a límites de gasto o interrupciones. Implementar una capa de respuesta analítica local de contingencia previene caídas catastróficas del microservicio.

---

## 8. Conclusiones

- La adopción del cliente `AsyncOpenAI` optimiza los recursos del servidor web FastAPI, permitiendo procesar cientos de solicitudes de recomendación de forma concurrente sin congelar el hilo de ejecución principal.
- El uso conjunto de mensajes `system` (delimitando el rol y formato JSON) y `user` (suministrando contexto estructurado mediante `json.dumps`) maximiza la precisión del modelo `gpt-4o-mini`.
- La arquitectura desacoplada implementada en `ai_service` permite integrar la inteligencia artificial en cualquier flujo del ecosistema de microservicios distribuido.
