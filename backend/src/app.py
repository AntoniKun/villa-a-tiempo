"""
app.py — Lambda handler y router de Villa a Tiempo.

Recibe el evento de API Gateway HTTP API, extrae rawPath y httpMethod,
y delega a la función correspondiente de cada módulo de dominio.
"""

import json
import logging
import os
import uuid
from datetime import datetime, timezone

from src.estado import calcular_estado, LIMA_TZ
from src.ics import generar_ics

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

ALLOWED_ORIGIN = os.environ.get("ALLOWED_ORIGIN", "*")
BUCKET_NAME = os.environ.get("BUCKET_NAME", "")
ASK_MODO = os.environ.get("ASK_MODO", "local")
REKOGNITION_ENABLED = os.environ.get("REKOGNITION_ENABLED", "false").lower() == "true"


def _responder(status_code: int, body: dict | str, extra_headers: dict | None = None) -> dict:
    """Construye la respuesta de API Gateway con cabeceras CORS."""
    headers = {
        "Content-Type": "application/json",
        "Access-Control-Allow-Origin": ALLOWED_ORIGIN,
        "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
        "Access-Control-Allow-Headers": "Content-Type",
    }
    if extra_headers:
        headers.update(extra_headers)
    if isinstance(body, str):
        return {
            "statusCode": status_code,
            "headers": headers,
            "body": body,
        }
    return {
        "statusCode": status_code,
        "headers": headers,
        "body": json.dumps(body, ensure_ascii=False),
    }


def _parsear_now(raw: str) -> datetime:
    """
    Parsea un string ISO 8601. Si llega sin información de zona horaria,
    se interpreta como hora de America/Lima (UTC−5).
    Lanza ValueError si el formato no es válido.
    """
    dt = datetime.fromisoformat(raw)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=LIMA_TZ)
    return dt


def _make_s3_client():
    """
    Crea un cliente S3 en us-east-2 con SigV4 y virtual-hosted style,
    para que las URL prefirmadas funcionen sin redirecciones.
    """
    import boto3
    from botocore.config import Config
    return boto3.client(
        "s3",
        region_name="us-east-2",
        endpoint_url="https://s3.us-east-2.amazonaws.com",
        config=Config(
            signature_version="s3v4",
            s3={"addressing_style": "virtual"},
        ),
    )


def _handle_status(event: dict) -> dict:
    """GET /status — estado de la franja horaria."""
    params = event.get("queryStringParameters") or {}
    now_raw = params.get("now")
    simulado = False

    if now_raw:
        try:
            ahora = _parsear_now(now_raw)
        except (ValueError, TypeError) as exc:
            return _responder(400, {"error": f"Parámetro 'now' inválido: {exc}"})
        simulado = True
    else:
        ahora = datetime.now(tz=timezone.utc)

    estado = calcular_estado(ahora)
    estado["simulado"] = simulado
    return _responder(200, estado)


def _handle_reminder_ics(event: dict) -> dict:
    """GET /reminder.ics — archivo iCalendar diario a las 17:00 Lima."""
    ahora = datetime.now(tz=LIMA_TZ)
    contenido = generar_ics(ahora)
    return _responder(
        200,
        contenido,
        extra_headers={
            "Content-Type": "text/calendar; charset=utf-8",
            "Content-Disposition": "attachment; filename=recordatorio-basura.ics",
        },
    )


def _handle_ask(event: dict) -> dict:
    """POST /ask — pregunta libre sobre la ordenanza."""
    # Importación diferida para evitar boto3 en tests de routing
    import json as _json
    from pathlib import Path
    from src.ask import responder as ask_responder

    try:
        body = _json.loads(event.get("body") or "{}")
    except _json.JSONDecodeError:
        return _responder(400, {"error": "Body JSON inválido"})

    pregunta = (body.get("pregunta") or "").strip()
    if not pregunta:
        return _responder(400, {"error": "El campo 'pregunta' es obligatorio"})

    ordenanza_path = Path(__file__).resolve().parent.parent / "data" / "ordenanza.json"
    with ordenanza_path.open(encoding="utf-8") as f:
        ordenanza_data = _json.load(f)
    articulos = ordenanza_data.get("articulos", [])

    modo = ASK_MODO

    if modo == "bedrock":
        import boto3
        from botocore.config import Config
        bedrock_client = boto3.client(
            "bedrock-runtime",
            region_name="us-east-2",
            config=Config(retries={"max_attempts": 1}, read_timeout=10),
        )
    else:
        bedrock_client = None

    resultado = ask_responder(pregunta, bedrock_client, articulos, ask_modo=modo)
    return _responder(200, resultado)


def _handle_tts(event: dict) -> dict:
    """POST /tts — síntesis de voz con Polly."""
    import json as _json

    try:
        body = _json.loads(event.get("body") or "{}")
    except _json.JSONDecodeError:
        return _responder(400, {"error": "Body JSON inválido"})

    texto = (body.get("texto") or "").strip()
    if not texto:
        return _responder(400, {"error": "El campo 'texto' es obligatorio"})

    try:
        import boto3
        from src.tts import sintetizar
        polly_client = boto3.client("polly", region_name="us-east-2")
        s3_client = _make_s3_client()
        resultado = sintetizar(texto, polly_client, s3_client, BUCKET_NAME)
        return _responder(200, resultado)
    except Exception:
        logger.exception("Error en síntesis TTS")
        return _responder(502, {"error": "Error al sintetizar audio"})


def _handle_upload_url(event: dict) -> dict:
    """POST /upload-url — URL prefirmada PUT para fotos o audios."""
    import json as _json

    try:
        body = _json.loads(event.get("body") or "{}")
    except _json.JSONDecodeError:
        return _responder(400, {"error": "Body JSON inválido"})

    tipo = (body.get("tipo") or "").strip().lower()
    if tipo not in ("foto", "audio"):
        return _responder(400, {"error": "El campo 'tipo' debe ser 'foto' o 'audio'"})

    prefijo = "fotos/" if tipo == "foto" else "audios/"
    s3_key = f"{prefijo}{uuid.uuid4()}"

    s3_client = _make_s3_client()
    upload_url = s3_client.generate_presigned_url(
        "put_object",
        Params={"Bucket": BUCKET_NAME, "Key": s3_key},
        ExpiresIn=300,
    )
    return _responder(200, {"upload_url": upload_url, "s3_key": s3_key})


def _handle_report_analyze(event: dict) -> dict:
    """POST /report/analyze — genera borrador de reporte guiado."""
    import json as _json

    try:
        body = _json.loads(event.get("body") or "{}")
    except _json.JSONDecodeError:
        return _responder(400, {"error": "Body JSON inválido"})

    tipo_problema = (body.get("tipo_problema") or "").strip()
    referencia = (body.get("referencia") or "").strip()

    if not tipo_problema or not referencia:
        return _responder(
            400,
            {"error": "Los campos 'tipo_problema' y 'referencia' son obligatorios"},
        )

    s3_key = body.get("s3_key")

    from src.reporte import analizar
    if REKOGNITION_ENABLED:
        import boto3
        rekognition_client = boto3.client("rekognition", region_name="us-east-2")
    else:
        rekognition_client = None

    resultado = analizar(
        tipo_problema=tipo_problema,
        referencia=referencia,
        s3_key=s3_key,
        rekognition_client=rekognition_client,
        rekognition_enabled=REKOGNITION_ENABLED,
        bucket=BUCKET_NAME,
    )
    return _responder(200, resultado)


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
            return _handle_status(event)

        # GET /reminder.ics
        if method == "GET" and path == "/reminder.ics":
            return _handle_reminder_ics(event)

        # POST /ask
        if method == "POST" and path == "/ask":
            return _handle_ask(event)

        # POST /tts
        if method == "POST" and path == "/tts":
            return _handle_tts(event)

        # POST /upload-url
        if method == "POST" and path == "/upload-url":
            return _handle_upload_url(event)

        # POST /report/analyze
        if method == "POST" and path == "/report/analyze":
            return _handle_report_analyze(event)

        # 404 — ruta no registrada
        return _responder(404, {"error": "Ruta no encontrada"})

    except Exception:
        logger.exception("Error interno en %s %s", method, path)
        return _responder(500, {"error": "Error interno"})
