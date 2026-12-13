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
    def __init__(self):
        self.last_call = {}

    def detect_labels(self, Image: dict, **kwargs):
        self.last_call = Image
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
    assert resultado["aviso_privacidad"] is False


# ---------------------------------------------------------------------------
# 18.3 — analizar con stub de Rekognition agrega etiquetas al borrador
# ---------------------------------------------------------------------------

def test_analizar_con_rekognition_agrega_etiquetas():
    stub = _RekognitionStubConEtiquetas()
    resultado = analizar(
        tipo_problema="quema de basura",
        referencia="Lote 5, sector III",
        s3_key="fotos/abc.jpg",
        rekognition_client=stub,
        rekognition_enabled=True,
        bucket="mi-bucket",
    )
    # Verifica que DetectLabels recibió Bucket y Name correctos
    s3obj = stub.last_call.get("S3Object", {})
    assert s3obj.get("Bucket") == "mi-bucket"
    assert s3obj.get("Name") == "fotos/abc.jpg"

    # Deben aparecer etiquetas en español (Trash→basura, Fire→fuego; Sky ignorado)
    assert len(resultado["etiquetas"]) >= 1
    assert "basura" in resultado["etiquetas"]
    assert "fuego" in resultado["etiquetas"]
    # El borrador debe mencionar las etiquetas traducidas
    assert "basura" in resultado["borrador_reporte"] or "fuego" in resultado["borrador_reporte"]
    # Con foto → frase de adjuntar foto
    assert "Tengo una foto del problema para adjuntar." in resultado["borrador_reporte"]
    # Sin personas en este stub → aviso_privacidad False
    assert resultado["aviso_privacidad"] is False


def test_analizar_rekognition_no_incluye_etiquetas_irrelevantes():
    stub = _RekognitionStubConEtiquetas()
    resultado = analizar(
        tipo_problema="quema de basura",
        referencia="Lote 5",
        s3_key="fotos/abc.jpg",
        rekognition_client=stub,
        rekognition_enabled=True,
        bucket="mi-bucket",
    )
    # "Sky" no es relevante y no debe aparecer (ni en inglés ni como traducción)
    assert "sky" not in [e.lower() for e in resultado["etiquetas"]]
    assert "Sky" not in resultado["etiquetas"]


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


# ---------------------------------------------------------------------------
# Privacidad: aviso_privacidad True cuando Rekognition detecta personas
# ---------------------------------------------------------------------------

class _RekognitionStubConPersona:
    """Stub que devuelve Trash + Person (persona detectada)."""
    def __init__(self):
        self.last_call = {}

    def detect_labels(self, Image: dict, **kwargs):
        self.last_call = Image
        return {
            "Labels": [
                {"Name": "Trash",  "Confidence": 92.0},
                {"Name": "Person", "Confidence": 85.0},
            ]
        }


def test_aviso_privacidad_true_cuando_hay_persona():
    stub = _RekognitionStubConPersona()
    resultado = analizar(
        tipo_problema="basura acumulada",
        referencia="Parque central",
        s3_key="fotos/con-persona.jpg",
        rekognition_client=stub,
        rekognition_enabled=True,
        bucket="mi-bucket",
    )
    assert resultado["aviso_privacidad"] is True


def test_aviso_privacidad_false_sin_persona():
    stub = _RekognitionStubConEtiquetas()  # Trash, Fire, Sky — sin Person
    resultado = analizar(
        tipo_problema="quema de basura",
        referencia="Esquina sur",
        s3_key="fotos/sin-persona.jpg",
        rekognition_client=stub,
        rekognition_enabled=True,
        bucket="mi-bucket",
    )
    assert resultado["aviso_privacidad"] is False


def test_aviso_privacidad_false_sin_rekognition():
    resultado = analizar(
        tipo_problema="basura acumulada",
        referencia="Lote 3",
        s3_key="fotos/foto.jpg",
        rekognition_client=None,
        rekognition_enabled=False,
    )
    assert resultado["aviso_privacidad"] is False
