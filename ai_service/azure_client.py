"""
Azure AI Client — Language Analytics + Translator
Taller 7 - LAB 13: Servicios Cognitivos en la Nube
"""
import os
import requests
import uuid
from azure.ai.textanalytics import TextAnalyticsClient
from azure.core.credentials import AzureKeyCredential


class AzureAIClient:
    """Cliente unificado para Azure AI Language + Translator."""

    def __init__(self):
        # Azure Language (Sentiment + Language Detection)
        endpoint = os.getenv("AZURE_LANGUAGE_ENDPOINT")
        key = os.getenv("AZURE_LANGUAGE_KEY")

        if not endpoint or not key:
            raise ValueError("❌ AZURE_LANGUAGE_ENDPOINT y AZURE_LANGUAGE_KEY son requeridos")

        self.text_client = TextAnalyticsClient(
            endpoint=endpoint,
            credential=AzureKeyCredential(key)
        )

        # Azure Translator
        self.translator_key = os.getenv("AZURE_TRANSLATOR_KEY")
        self.translator_region = os.getenv("AZURE_TRANSLATOR_REGION", "eastus")
        self.translator_endpoint = "https://api.cognitive.microsofttranslator.com"

    def analyze_sentiment(self, text: str) -> dict:
        """Analiza el sentimiento de un texto usando Azure AI Language."""
        try:
            response = self.text_client.analyze_sentiment(
                documents=[{"id": "1", "text": text}]
            )
            doc = response[0]

            if doc.is_error:
                return {"error": f"Error de Azure: {doc.error.message}"}

            return {
                "sentiment": doc.sentiment,
                "confidence_scores": {
                    "positive": doc.confidence_scores.positive,
                    "neutral": doc.confidence_scores.neutral,
                    "negative": doc.confidence_scores.negative
                },
                "sentences": [
                    {
                        "text": s.text,
                        "sentiment": s.sentiment,
                        "positive": s.confidence_scores.positive,
                        "neutral": s.confidence_scores.neutral,
                        "negative": s.confidence_scores.negative
                    }
                    for s in doc.sentences
                ]
            }
        except Exception as e:
            return {"error": f"Error en análisis de sentimiento: {str(e)}"}

    def detect_language(self, text: str) -> dict:
        """Detecta el idioma de un texto usando Azure AI Language."""
        try:
            response = self.text_client.detect_language(
                documents=[{"id": "1", "text": text}]
            )
            doc = response[0]

            if doc.is_error:
                return {"error": f"Error de Azure: {doc.error.message}"}

            return {
                "language": doc.primary_language.name,
                "iso_code": doc.primary_language.iso6391_name,
                "confidence": doc.primary_language.confidence_score
            }
        except Exception as e:
            return {"error": f"Error en detección de idioma: {str(e)}"}

    def translate_text(self, text: str, target_language: str = "en", source_language: str = None) -> dict:
        """Traduce texto usando Azure Translator."""
        if not self.translator_key:
            return {"error": "AZURE_TRANSLATOR_KEY no configurada"}

        try:
            path = "/translate?api-version=3.0"
            params = {"to": target_language}
            if source_language:
                params["from"] = source_language

            headers = {
                "Ocp-Apim-Subscription-Key": self.translator_key,
                "Ocp-Apim-Subscription-Region": self.translator_region,
                "Content-type": "application/json",
                "X-ClientTraceId": str(uuid.uuid4())
            }

            body = [{"text": text}]

            response = requests.post(
                self.translator_endpoint + path,
                params=params,
                headers=headers,
                json=body,
                timeout=10
            )
            response.raise_for_status()
            result = response.json()

            translation = result[0]["translations"][0]

            return {
                "original_text": text,
                "translated_text": translation["text"],
                "target_language": translation["to"],
                "detected_language": result[0].get("detectedLanguage", {}).get("language", source_language or "auto")
            }
        except Exception as e:
            return {"error": f"Error en traducción: {str(e)}"}

    def full_text_analysis(self, text: str) -> dict:
        """Pipeline completo: detectar idioma → analizar sentimiento → traducir si no está en inglés."""
        # Paso 1: Detectar idioma
        language_result = self.detect_language(text)
        if "error" in language_result:
            return {"error": language_result["error"]}

        # Paso 2: Analizar sentimiento
        sentiment_result = self.analyze_sentiment(text)
        if "error" in sentiment_result:
            return {"error": sentiment_result["error"]}

        # Paso 3: Traducir si no está en inglés
        translation_result = None
        if language_result["iso_code"] != "en":
            translation_result = self.translate_text(text, target_language="en")

        return {
            "original_text": text,
            "language_detection": language_result,
            "sentiment_analysis": sentiment_result,
            "translation": translation_result,
            "pipeline_status": "completed"
        }
