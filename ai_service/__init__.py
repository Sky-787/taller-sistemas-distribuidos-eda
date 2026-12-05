"""
ai_service/__init__.py
Módulo de servicios de inteligencia artificial para la plataforma de Coworking.
LAB 12 (Taller 6) + LAB 13 (Taller 7) - Diplomado en Sistemas Distribuidos y Arquitectura de Software.
"""

from .openai_client import (
    recommend_space,
    generate_space_description,
    analyze_booking_pattern,
    client,
)
from .validation import validate_recommendation
from .azure_client import AzureAIClient

__all__ = [
    "recommend_space",
    "generate_space_description",
    "analyze_booking_pattern",
    "validate_recommendation",
    "client",
    "AzureAIClient",
]
