"""
test_reporte.py — Tests para reporte.py y /upload-url (tareas 18.1–18.4).

Wave 6 — Requisitos 5.4, 6.1, 6.2, 6.3, 6.4, 6.5.
Usa stubs simples; no llama a AWS.
"""

import json
import pytest

from src.reporte import analizar, ENLACE_OEFA


# ---------------------------------------------------------------------------
# Stubs
# ---------------------------------------------------------------------------

class _RekognitionStubConEtiquetas:
    def detect_labels(self, Image: dict, **kwargs):
        return {
            "Labels": [
                {"Name": "Trash", "Confidence": 95.0},
                {"Name": "Fire", "Confidence": 88.0},
                {"Name": "Sky", "Confidence": 99.0},   # no relevante
            ]
        }


class _RekognitionStubVacio:
    def detect_labels(self, Image: dict, **kwargs):
        return {"Labels": []}


# ---------------------------------------------------------------------------
# 18.1 — POST /report/analyze sin tipo_problema devuelve 400
# ---------------------------------------------------------------------------

def test_report_analyze_sin_tipo_problema_devuelve_400():
    from src.app import lambda_handler

    evento = {
        "rawPath": "/report/analyze",
        "requestContext": {"http": {"method": "POST"}},
        "body": json.dumps({"referencia": "Av. Central 123"}),
    }
    resp = lambda_handler(evento, None)
    assert resp["statusCode"] == 400
    body = json.loads(resp["body"])
    assert "error" in body


def test_report_analyze_sin_referencia_devuelve_400():
    from src.app import lambda_handler

    evento = {
        "rawPath": "/report/analyze",
        "requestContext": {"http": {"method": "POST"}},
        "body": json.dumps({"tipo_problema": "quema de basura"}),
    }
    resp = lambda_handler(evento, None)
    assert resp["statusCode"] == 400


# ---------------------------------------------------------------------------
# 18.2 — analizar sin Rekognition devuelve borrador con enlace_oefa
# ---------------------------------------------------------------------------

def test_analizar_sin_rekognition_devuelve_borrador_con_enlace():
    resultado = analizar(
        tipo_problema="basura acumulada",
        referencia="esquina Av. Central con Av. Pumacahua",
        s3_key=None,
        rekognition_client=None,
        rekognition_enabled=False,
    )
    assert "borrador_reporte" in resultado
    assert "enlace_oefa" in resultado
    assert resultado["enlace_oefa"] == ENLACE_OEFA
    assert "basura acumulada" in resultado["borrador_reporte"]
    assert "esquina Av. Central" in resultado["borrador_reporte"]
    assert isinstance(resultado["instrucciones_oefa"], list)
    assert len(resultado["instrucciones_oefa"]) > 0
    assert resultado["etiquetas"] == []


# ---------------------------------------------------------------------------
# 18.3 — analizar con stub de Rekognition agrega etiquetas al borrador
# ---------------------------------------------------------------------------

def test_analizar_con_rekognition_agrega_etiquetas():
    resultado = analizar(
        tipo_problema="quema de basura",
        referencia="Lote 5, sector III",
        s3_key="mi-bucket/fotos/foto123.jpg",
        rekognition_client=_RekognitionStubConEtiquetas(),
        rekognition_enabled=True,
    )
    # Deben aparecer etiquetas relevantes (Trash, Fire; no Sky)
    assert len(resultado["etiquetas"]) >= 1
    etiquetas_lower = [e.lower() for e in resultado["etiquetas"]]
    assert any(e in etiquetas_lower for e in ("trash", "fire"))
    # El borrador debe mencionar las etiquetas
    assert any(
        e.lower() in resultado["borrador_reporte"].lower()
        for e in resultado["etiquetas"]
    )


def test_analizar_rekognition_no_incluye_etiquetas_irrelevantes():
    resultado = analizar(
        tipo_problema="quema de basura",
        referencia="Lote 5",
        s3_key="mi-bucket/fotos/foto123.jpg",
        rekognition_client=_RekognitionStubConEtiquetas(),
        rekognition_enabled=True,
    )
    etiquetas_lower = [e.lower() for e in resultado["etiquetas"]]
    assert "sky" not in etiquetas_lower


# ---------------------------------------------------------------------------
# 18.4 — POST /upload-url con tipo "video" devuelve 400
# ---------------------------------------------------------------------------

def test_upload_url_tipo_video_devuelve_400():
    from src.app import lambda_handler

    evento = {
        "rawPath": "/upload-url",
        "requestContext": {"http": {"method": "POST"}},
        "body": json.dumps({"tipo": "video"}),
    }
    resp = lambda_handler(evento, None)
    assert resp["statusCode"] == 400
    body = json.loads(resp["body"])
    assert "error" in body


def test_upload_url_sin_tipo_devuelve_400():
    from src.app import lambda_handler

    evento = {
        "rawPath": "/upload-url",
        "requestContext": {"http": {"method": "POST"}},
        "body": json.dumps({}),
    }
    resp = lambda_handler(evento, None)
    assert resp["statusCode"] == 400


def test_instrucciones_oefa_incluye_enlace():
    resultado = analizar(
        tipo_problema="basura en la calle",
        referencia="Av. Mariátegui",
        s3_key=None,
        rekognition_client=None,
        rekognition_enabled=False,
    )
    texto_instrucciones = " ".join(resultado["instrucciones_oefa"])
    assert "oefa.gob.pe" in texto_instrucciones or "formulario de denuncias" in texto_instrucciones
