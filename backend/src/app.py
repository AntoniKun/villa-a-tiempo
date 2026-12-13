"""
app.py — Lambda handler y router de Villa a Tiempo.

Recibe el evento de API Gateway HTTP API, extrae rawPath y httpMethod,
y delega a la función correspondiente de cada módulo de dominio.
"""

import json
import logging
import os

from src.estado import calcular_estado
from src.ics import generar_ics
from src.ask import responder as ask_responder
from src.tts import sintetizar
from src.reporte import analizar

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

ALLOWED_ORIGIN = os.environ.get("ALLOWED_ORIGIN", "*")


def _responder(status_code: int, body: dict, extra_headers: dict | None = None) -> dict:
    """Construye la respuesta de API Gateway con cabeceras CORS."""
    headers = {
        "Content-Type": "application/json",
        "Access-Control-Allow-Origin": ALLOWED_ORIGIN,
        "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
        "Access-Control-Allow-Headers": "Content-Type",
    }
    if extra_headers:
        headers.update(extra_headers)
    return {
        "statusCode": status_code,
        "headers": headers,
        "body": json.dumps(body, ensure_ascii=False),
    }


def lambda_handler(event: dict, context) -> dict:
    """Punto de entrada de la Lambda. Despacha por (httpMethod, rawPath)."""
    path = event.get("rawPath", "/")
    method = event.get("requestContext", {}).get("http", {}).get("method", "GET").upper()

    logger.info("Solicitud: %s %s", method, path)

    try:
        # OPTIONS — preflight CORS
        if method == "OPTIONS":
            return _responder(200, {})

        # GET /status
        if method == "GET" and path == "/status":
            raise NotImplementedError("Ruta GET /status aún no implementada")

        # GET /reminder.ics
        if method == "GET" and path == "/reminder.ics":
            raise NotImplementedError("Ruta GET /reminder.ics aún no implementada")

        # POST /ask
        if method == "POST" and path == "/ask":
            raise NotImplementedError("Ruta POST /ask aún no implementada")

        # POST /tts
        if method == "POST" and path == "/tts":
            raise NotImplementedError("Ruta POST /tts aún no implementada")

        # POST /upload-url
        if method == "POST" and path == "/upload-url":
            raise NotImplementedError("Ruta POST /upload-url aún no implementada")

        # POST /report/analyze
        if method == "POST" and path == "/report/analyze":
            raise NotImplementedError("Ruta POST /report/analyze aún no implementada")

        # 404 — ruta no registrada
        return _responder(404, {"error": "Ruta no encontrada"})

    except NotImplementedError as exc:
        # Durante el desarrollo: 501 en lugar de 500 para rutas pendientes
        logger.warning("No implementado: %s", exc)
        return _responder(501, {"error": str(exc)})
    except Exception:
        logger.exception("Error interno en %s %s", method, path)
        return _responder(500, {"error": "Error interno"})
