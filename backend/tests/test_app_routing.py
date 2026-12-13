"""
test_app_routing.py — Tests de routing y /status para app.py (tareas 7.1–7.6).

Wave 3 — Requisitos 1.5, 1.6, 1.7, 1.8, 4.1, 7.1, 7.2.
No llama a AWS; los módulos de dominio son lógica pura en estas pruebas.
"""

import json
import pytest

from src.app import lambda_handler


def _evento_get(path: str, params: dict | None = None) -> dict:
    """Construye un evento mínimo de API Gateway HTTP API para GET."""
    event = {
        "rawPath": path,
        "requestContext": {"http": {"method": "GET"}},
        "queryStringParameters": params or {},
    }
    return event


def _evento_post(path: str, body: dict) -> dict:
    """Construye un evento mínimo de API Gateway HTTP API para POST."""
    return {
        "rawPath": path,
        "requestContext": {"http": {"method": "POST"}},
        "body": json.dumps(body, ensure_ascii=False),
    }


# ---------------------------------------------------------------------------
# 7.1 — GET /status sin `now` devuelve 200 con campos requeridos y simulado:false
# ---------------------------------------------------------------------------

def test_status_sin_now_devuelve_200():
    resp = lambda_handler(_evento_get("/status"), None)
    assert resp["statusCode"] == 200

    body = json.loads(resp["body"])
    for campo in ("puede_sacar", "franja", "servicio", "vigencia", "simulado"):
        assert campo in body, f"Falta campo '{campo}'"
    assert body["simulado"] is False


# ---------------------------------------------------------------------------
# 7.2 — GET /status?now=... devuelve simulado:true y puede_sacar:false a las 21:00
# ---------------------------------------------------------------------------

def test_status_con_now_devuelve_simulado_true():
    resp = lambda_handler(
        _evento_get("/status", {"now": "2026-12-14T21:00:00-05:00"}),
        None,
    )
    assert resp["statusCode"] == 200
    body = json.loads(resp["body"])
    assert body["simulado"] is True
    assert body["puede_sacar"] is False


# ---------------------------------------------------------------------------
# 7.3 — GET /status?now=invalid devuelve 400
# ---------------------------------------------------------------------------

def test_status_now_invalido_devuelve_400():
    resp = lambda_handler(_evento_get("/status", {"now": "not-a-date"}), None)
    assert resp["statusCode"] == 400
    body = json.loads(resp["body"])
    assert "error" in body


# ---------------------------------------------------------------------------
# 7.4 — GET /reminder.ics devuelve 200 con Content-Type text/calendar y RRULE
# ---------------------------------------------------------------------------

def test_reminder_ics_devuelve_200():
    resp = lambda_handler(_evento_get("/reminder.ics"), None)
    assert resp["statusCode"] == 200
    assert "text/calendar" in resp["headers"]["Content-Type"]
    assert "RRULE:FREQ=DAILY" in resp["body"]


# ---------------------------------------------------------------------------
# 7.5 — Ruta desconocida devuelve 404
# ---------------------------------------------------------------------------

def test_ruta_desconocida_devuelve_404():
    resp = lambda_handler(_evento_get("/no-existe"), None)
    assert resp["statusCode"] == 404
    body = json.loads(resp["body"])
    assert "error" in body


# ---------------------------------------------------------------------------
# 7.6 — Access-Control-Allow-Origin presente en todas las respuestas
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("evento", [
    _evento_get("/status"),
    _evento_get("/reminder.ics"),
    _evento_get("/no-existe"),
    _evento_get("/status", {"now": "not-a-date"}),
])
def test_cors_header_presente_en_todas_las_respuestas(evento):
    resp = lambda_handler(evento, None)
    assert "Access-Control-Allow-Origin" in resp["headers"], (
        f"Falta CORS header en respuesta a {evento['rawPath']}"
    )


def test_cors_header_en_options():
    evento = {
        "rawPath": "/status",
        "requestContext": {"http": {"method": "OPTIONS"}},
    }
    resp = lambda_handler(evento, None)
    assert resp["statusCode"] == 200
    assert "Access-Control-Allow-Origin" in resp["headers"]


# ---------------------------------------------------------------------------
# Extra: now sin zona horaria se interpreta como America/Lima
# ---------------------------------------------------------------------------

def test_status_now_sin_tz_interpreta_como_lima():
    """
    Un `now` sin zona horaria (naive ISO) debe tratarse como America/Lima,
    no UTC. A las 18:00 naive debería ser franja de saque (puede_sacar=True).
    """
    resp = lambda_handler(
        _evento_get("/status", {"now": "2026-12-15T18:00:00"}),
        None,
    )
    assert resp["statusCode"] == 200
    body = json.loads(resp["body"])
    assert body["simulado"] is True
    # Las 18:00 en Lima es franja de saque → puede_sacar debe ser True
    assert body["puede_sacar"] is True, (
        "18:00 sin zona horaria debe interpretarse como Lima, "
        f"no UTC. puede_sacar={body['puede_sacar']}"
    )
