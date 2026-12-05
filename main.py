"""
main.py
Backend FastAPI para los Servicios de Inteligencia Artificial de Coworking.
LAB 12 (Taller 6) - Diplomado en Sistemas Distribuidos y Arquitectura de Software.
"""

import os
from typing import List, Optional, Dict, Any
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from ai_service.openai_client import (
    recommend_space,
    generate_space_description,
    analyze_booking_pattern,
)
from ai_service.validation import validate_recommendation

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_FILE = os.path.join(BASE_DIR, "templates", "index.html")

app = FastAPI(
    title="Coworking AI Service API",
    description="Microservicio de Inteligencia Artificial para recomendación, redacción comercial y análisis de patrones en espacios de coworking.",
    version="1.0.0",
)

# Configuración de CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# -----------------------------------------------------------------------------
# Esquemas Pydantic
# -----------------------------------------------------------------------------
class UserPreferences(BaseModel):
    need: str = Field(default="Sala de reuniones", description="Tipo de necesidad o actividad")
    hours: int = Field(default=3, ge=1, le=24, description="Duración requerida en horas")
    budget: float = Field(default=150000.0, ge=0, description="Presupuesto máximo disponible")
    people: int = Field(default=5, ge=1, description="Cantidad de personas a albergar")
    notes: Optional[str] = Field(default="Buena conexión a internet y ambiente tranquilo", description="Notas adicionales")


class Space(BaseModel):
    id: str = Field(..., description="Identificador único del espacio (ej. ESP001)")
    name: str = Field(..., description="Nombre comercial del espacio")
    capacity: int = Field(..., ge=1, description="Capacidad máxima de personas")
    price_per_hour: float = Field(..., ge=0, description="Precio por hora en moneda local")
    wifi: bool = Field(default=True, description="Disponibilidad de conexión Wi-Fi")


class RecommendationRequest(BaseModel):
    preferences: UserPreferences
    available_spaces: Optional[List[Space]] = Field(
        default=None,
        description="Lista de espacios disponibles. Si se omite o está vacía, se cargan automáticamente los espacios del catálogo."
    )

    model_config = {
        "json_schema_extra": {
            "example": {
                "preferences": {
                    "need": "Sala de reuniones para clientes",
                    "hours": 3,
                    "budget": 150000,
                    "people": 5,
                    "notes": "Buena conexión a internet y ambiente profesional"
                },
                "available_spaces": [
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
            }
        }
    }


class RecommendationResponse(BaseModel):
    recommended_space_id: str
    confidence: float
    reasoning: str
    alternatives: List[str]
    tips: List[str]
    is_valid_business: Optional[bool] = None
    validation_warnings: Optional[List[str]] = None
    validation_errors: Optional[List[str]] = None


class DescriptionRequest(BaseModel):
    space: Space


class DescriptionResponse(BaseModel):
    space_id: str
    space_name: str
    description: str


class UsageRecord(BaseModel):
    space_id: str
    date: Optional[str] = None
    hour: int = Field(..., ge=0, le=23, description="Hora de la reserva (0-23)")
    bookings: int = Field(..., ge=0, description="Número de reservas registradas")


class AnalysisRequest(BaseModel):
    usage_data: List[UsageRecord]


class AnalysisResponse(BaseModel):
    peak_hours: List[str]
    underutilized_spaces: List[str]
    recommendations: List[str]
    predicted_demand_next_week: str


# -----------------------------------------------------------------------------
# Esquemas para Agendamiento y Calendario de Reservas
# -----------------------------------------------------------------------------
class BookingRequest(BaseModel):
    space_id: str = Field(..., description="ID del espacio (ej. ESP001)")
    user_name: str = Field(..., description="Nombre del solicitante")
    user_email: str = Field(default="usuario@coworking.com", description="Correo electrónico")
    date: str = Field(..., description="Fecha en formato YYYY-MM-DD")
    start_hour: int = Field(..., ge=7, le=21, description="Hora de inicio (7 a 21)")
    duration_hours: int = Field(default=2, ge=1, le=10, description="Duración en horas")
    notes: Optional[str] = Field(default=None, description="Notas adicionales o requerimientos")


class BookingRecord(BaseModel):
    id: str
    space_id: str
    space_name: str
    user_name: str
    user_email: str
    date: str
    start_hour: int
    end_hour: int
    duration_hours: int
    total_price: float
    status: str
    created_at: str


# Almacenamiento en memoria para reservas del calendario
SPACES_CATALOG = {
    "ESP001": {"name": "Sala Ejecutiva", "capacity": 6, "price_per_hour": 40000.0},
    "ESP002": {"name": "Oficina Privada", "capacity": 2, "price_per_hour": 25000.0},
    "ESP003": {"name": "Sala de Conferencias", "capacity": 10, "price_per_hour": 60000.0},
    "ESP004": {"name": "Hot Desk Creativo", "capacity": 1, "price_per_hour": 15000.0},
}

from datetime import datetime, timedelta

def _generate_initial_bookings() -> List[Dict]:
    today = datetime.now().strftime("%Y-%m-%d")
    return [
        {
            "id": "RES-001",
            "space_id": "ESP001",
            "space_name": "Sala Ejecutiva",
            "user_name": "Carolina Mendoza",
            "user_email": "carolina@techcorp.com",
            "date": today,
            "start_hour": 10,
            "end_hour": 12,
            "duration_hours": 2,
            "total_price": 80000.0,
            "status": "CONFIRMADA",
            "created_at": f"{today} 08:30"
        },
        {
            "id": "RES-002",
            "space_id": "ESP001",
            "space_name": "Sala Ejecutiva",
            "user_name": "Esteban Ramos",
            "user_email": "esteban@startup.io",
            "date": today,
            "start_hour": 14,
            "end_hour": 16,
            "duration_hours": 2,
            "total_price": 80000.0,
            "status": "CONFIRMADA",
            "created_at": f"{today} 09:15"
        },
        {
            "id": "RES-003",
            "space_id": "ESP003",
            "space_name": "Sala de Conferencias",
            "user_name": "Julián Castro",
            "user_email": "julian@consulting.co",
            "date": today,
            "start_hour": 16,
            "end_hour": 18,
            "duration_hours": 2,
            "total_price": 120000.0,
            "status": "CONFIRMADA",
            "created_at": f"{today} 10:00"
        }
    ]

BOOKINGS_STORE: List[Dict] = _generate_initial_bookings()



# -----------------------------------------------------------------------------
# Endpoints
# -----------------------------------------------------------------------------
@app.get("/", response_class=HTMLResponse, tags=["Dashboard UI"])
async def root():
    """Sirve la interfaz web interactiva HTML para el docente y usuarios."""
    if os.path.exists(TEMPLATE_FILE):
        with open(TEMPLATE_FILE, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read(), status_code=200)
    return HTMLResponse(content="<h1>Coworking AI Platform (LAB 12)</h1><p>Interfaz activa en /docs</p>", status_code=200)


@app.get("/api", tags=["Health"])
async def api_info():
    return {
        "service": "coworking-ai-service",
        "lab": "LAB 12 (Taller 6) + LAB 13 (Taller 7)",
        "status": "online",
        "docs": "/docs",
        "endpoints": [
            "POST /ai/recommend-space",
            "POST /ai/generate-description",
            "POST /ai/analyze-booking-patterns",
            "GET /ai/sample-spaces",
            "POST /api/ai/analyze-sentiment (Azure AI)",
            "POST /api/ai/detect-language (Azure AI)",
            "POST /api/ai/translate (Azure Translator)",
            "POST /api/ai/full-analysis (Azure Pipeline)",
        ]
    }


@app.get("/health", tags=["Health"])
async def health():
    return {
        "status": "healthy",
        "ai_model": "gpt-4o-mini",
        "framework": "FastAPI + AsyncOpenAI",
    }


@app.get("/ai/sample-spaces", response_model=List[Space], tags=["Coworking AI"])
async def get_sample_spaces():
    """Retorna un conjunto de espacios de ejemplo para pruebas."""
    return [
        Space(id="ESP001", name="Sala Ejecutiva", capacity=6, price_per_hour=40000, wifi=True),
        Space(id="ESP002", name="Oficina Privada", capacity=2, price_per_hour=25000, wifi=True),
        Space(id="ESP003", name="Sala de Conferencias", capacity=10, price_per_hour=60000, wifi=True),
        Space(id="ESP004", name="Hot Desk Creativo", capacity=1, price_per_hour=15000, wifi=True),
    ]


@app.post("/ai/recommend-space", response_model=RecommendationResponse, tags=["Coworking AI"])
async def api_recommend_space(req: RecommendationRequest):
    """
    Recomienda el espacio ideal basado en necesidades, horas, presupuesto y capacidad.
    """
    pref_dict = req.preferences.model_dump()

    # Si no se suministran espacios o vienen con el texto por defecto 'string' de Swagger, usar catálogo oficial
    if not req.available_spaces or any(s.id == "string" for s in req.available_spaces):
        spaces_dict = [
            {"id": "ESP001", "name": "Sala Ejecutiva", "capacity": 6, "price_per_hour": 40000.0, "wifi": True},
            {"id": "ESP002", "name": "Oficina Privada", "capacity": 2, "price_per_hour": 25000.0, "wifi": True},
            {"id": "ESP003", "name": "Sala de Conferencias", "capacity": 10, "price_per_hour": 60000.0, "wifi": True},
        ]
    else:
        spaces_dict = [s.model_dump() for s in req.available_spaces]

    result = await recommend_space(pref_dict, spaces_dict)
    is_valid, errors, warnings = validate_recommendation(result, spaces_dict, pref_dict)

    all_alerts = errors + warnings
    return RecommendationResponse(
        recommended_space_id=result.get("recommended_space_id", ""),
        confidence=float(result.get("confidence", 0.0)),
        reasoning=result.get("reasoning", ""),
        alternatives=result.get("alternatives", []),
        tips=result.get("tips", []),
        is_valid_business=is_valid,
        validation_warnings=all_alerts,
        validation_errors=errors,
    )


@app.post("/ai/recommend-from-catalog", tags=["Coworking AI"])
async def api_recommend_from_catalog(preferences: UserPreferences):
    """
    Consulta en vivo al microservicio catalog-service (puerto 8001) para obtener
    los espacios disponibles y generar la recomendación inteligente.
    Si catalog-service no está encendido, usa los espacios de fallback automáticamente.
    """
    import httpx
    spaces_dict = []
    source = "catalogo interno"
    try:
        async with httpx.AsyncClient(timeout=2.0) as client:
            resp = await client.get("http://localhost:8001/spaces")
            if resp.status_code == 200:
                raw_spaces = resp.json()
                for s in raw_spaces:
                    spaces_dict.append({
                        "id": f"ESP{s.get('id', 1):03d}",
                        "name": s.get("name", "Espacio"),
                        "capacity": s.get("capacity", 2),
                        "price_per_hour": float(s.get("hourly_rate", s.get("price_per_hour", 30000))),
                        "wifi": True
                    })
                source = "catalog-service (puerto 8001 en vivo)"
    except Exception:
        pass

    if not spaces_dict:
        spaces_dict = [
            {"id": "ESP001", "name": "Sala Ejecutiva", "capacity": 6, "price_per_hour": 40000, "wifi": True},
            {"id": "ESP002", "name": "Oficina Privada", "capacity": 2, "price_per_hour": 25000, "wifi": True},
            {"id": "ESP003", "name": "Sala de Conferencias", "capacity": 10, "price_per_hour": 60000, "wifi": True},
        ]

    pref_dict = preferences.model_dump()
    result = await recommend_space(pref_dict, spaces_dict)
    is_valid, errors, warnings = validate_recommendation(result, spaces_dict, pref_dict)

    return {
        "catalog_source": source,
        "recommendation": result,
        "is_valid_business": is_valid,
        "warnings": warnings,
        "errors": errors,
    }



@app.post("/ai/generate-description", response_model=DescriptionResponse, tags=["Coworking AI"])
async def api_generate_description(req: DescriptionRequest):
    """
    Genera automáticamente una descripción comercial atractiva y optimizada para el espacio.
    """
    space_dict = req.space.model_dump()
    desc = await generate_space_description(space_dict)
    return DescriptionResponse(
        space_id=req.space.id,
        space_name=req.space.name,
        description=desc,
    )


@app.post("/ai/analyze-booking-patterns", response_model=AnalysisResponse, tags=["Coworking AI"])
async def api_analyze_booking_patterns(req: AnalysisRequest):
    """
    Analiza registros históricos de ocupación y retorna horas pico, espacios subutilizados y recomendaciones.
    """
    if not req.usage_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La lista de datos de utilización no puede estar vacía."
        )

    usage_dict = [u.model_dump() for u in req.usage_data]
    result = await analyze_booking_pattern(usage_dict)

    return AnalysisResponse(
        peak_hours=result.get("peak_hours", []),
        underutilized_spaces=result.get("underutilized_spaces", []),
        recommendations=result.get("recommendations", []),
        predicted_demand_next_week=result.get("predicted_demand_next_week", "media"),
    )


# -----------------------------------------------------------------------------
# Endpoints de Calendario y Agendamiento de Reservas
# -----------------------------------------------------------------------------
@app.get("/api/bookings", tags=["Calendario de Reservas"])
async def get_bookings(date: Optional[str] = None, space_id: Optional[str] = None):
    """Retorna la lista de reservas agendadas, filtrable por fecha y espacio."""
    results = BOOKINGS_STORE
    if date:
        results = [b for b in results if b["date"] == date]
    if space_id:
        results = [b for b in results if b["space_id"] == space_id]
    return results


@app.post("/api/bookings", tags=["Calendario de Reservas"])
async def create_booking(req: BookingRequest):
    """
    Agenda una nueva reserva en el calendario, validando disponibilidad de franja horaria.
    """
    if req.space_id not in SPACES_CATALOG:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"El espacio '{req.space_id}' no existe en el catálogo."
        )

    today_str = datetime.now().strftime("%Y-%m-%d")

    # 1. No permitir fechas pasadas (días anteriores a hoy)
    if req.date < today_str:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Fecha inválida: No se pueden agendar reservas en fechas pasadas ({req.date} es anterior a hoy {today_str})."
        )

    space_info = SPACES_CATALOG[req.space_id]
    start = req.start_hour
    end = start + req.duration_hours

    # Validar solapamiento / conflictos de horario en el mismo espacio y fecha
    for b in BOOKINGS_STORE:
        if b["space_id"] == req.space_id and b["date"] == req.date:
            # Conflicto si el intervalo [start, end) se solapa con [b.start_hour, b.end_hour)
            if not (end <= b["start_hour"] or start >= b["end_hour"]):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Conflicto de horario: {space_info['name']} ya está reservado de {b['start_hour']:02d}:00 a {b['end_hour']:02d}:00 por {b['user_name']}."
                )

    new_id = f"RES-{len(BOOKINGS_STORE) + 101:03d}"
    total_price = space_info["price_per_hour"] * req.duration_hours

    new_booking = {
        "id": new_id,
        "space_id": req.space_id,
        "space_name": space_info["name"],
        "user_name": req.user_name,
        "user_email": req.user_email,
        "date": req.date,
        "start_hour": start,
        "end_hour": end,
        "duration_hours": req.duration_hours,
        "total_price": total_price,
        "status": "CONFIRMADA",
        "notes": req.notes,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M")
    }

    BOOKINGS_STORE.append(new_booking)
    return {
        "message": "¡Reserva agendada exitosamente en el calendario!",
        "booking": new_booking
    }


@app.delete("/api/bookings/{booking_id}", tags=["Calendario de Reservas"])
async def cancel_booking(booking_id: str):
    """Cancela una reserva existente."""
    global BOOKINGS_STORE
    initial_len = len(BOOKINGS_STORE)
    BOOKINGS_STORE = [b for b in BOOKINGS_STORE if b["id"] != booking_id]
    if len(BOOKINGS_STORE) == initial_len:
        raise HTTPException(status_code=404, detail="Reserva no encontrada.")
    return {"message": f"Reserva {booking_id} cancelada exitosamente."}



# ─── Azure AI Endpoints (Taller 7 - LAB 13) ────────────────────────────────

class AzureTextRequest(BaseModel):
    text: str = Field(
        default="El espacio de coworking es maravilloso, me encanta trabajar aquí",
        description="Texto a analizar con Azure AI",
    )


class AzureTranslateRequest(BaseModel):
    text: str = Field(
        default="Necesito reservar una oficina privada para mañana",
        description="Texto a traducir con Azure Translator",
    )
    target_language: str = Field(
        default="en",
        description="Código ISO del idioma destino (ej. en, fr, es, pt)",
    )


# Inicializar Azure Client
try:
    from ai_service.azure_client import AzureAIClient
    azure_client = AzureAIClient()
    print("✅ Azure AI Client inicializado correctamente")
except Exception as e:
    azure_client = None
    print(f"⚠️ Azure AI Client no disponible: {e}")


@app.post("/api/ai/analyze-sentiment", tags=["Azure AI - Taller 7"])
async def analyze_sentiment(request: AzureTextRequest):
    """Analiza el sentimiento de un texto usando Azure AI."""
    if not azure_client:
        raise HTTPException(status_code=503, detail="Azure AI no disponible")

    if not request.text.strip():
        raise HTTPException(status_code=400, detail="El campo 'text' es requerido")

    result = azure_client.analyze_sentiment(request.text)
    if "error" in result:
        raise HTTPException(status_code=500, detail=result["error"])

    return {"status": "success", "data": result}


@app.post("/api/ai/detect-language", tags=["Azure AI - Taller 7"])
async def detect_language(request: AzureTextRequest):
    """Detecta el idioma de un texto usando Azure AI."""
    if not azure_client:
        raise HTTPException(status_code=503, detail="Azure AI no disponible")

    if not request.text.strip():
        raise HTTPException(status_code=400, detail="El campo 'text' es requerido")

    result = azure_client.detect_language(request.text)
    if "error" in result:
        raise HTTPException(status_code=500, detail=result["error"])

    return {"status": "success", "data": result}


@app.post("/api/ai/translate", tags=["Azure AI - Taller 7"])
async def translate_text(request: AzureTranslateRequest):
    """Traduce texto usando Azure Translator."""
    if not azure_client:
        raise HTTPException(status_code=503, detail="Azure AI no disponible")

    if not request.text.strip():
        raise HTTPException(status_code=400, detail="El campo 'text' es requerido")

    result = azure_client.translate_text(request.text, target_language=request.target_language)
    if "error" in result:
        raise HTTPException(status_code=500, detail=result["error"])

    return {"status": "success", "data": result}


@app.post("/api/ai/full-analysis", tags=["Azure AI - Taller 7"])
async def full_text_analysis(request: AzureTextRequest):
    """Pipeline completo: idioma → sentimiento → traducción."""
    if not azure_client:
        raise HTTPException(status_code=503, detail="Azure AI no disponible")

    if not request.text.strip():
        raise HTTPException(status_code=400, detail="El campo 'text' es requerido")

    result = azure_client.full_text_analysis(request.text)
    if "error" in result:
        raise HTTPException(status_code=500, detail=result["error"])

    return {"status": "success", "data": result}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)

