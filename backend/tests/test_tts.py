"""
test_tts.py — Tests para tts.py (tareas 14.1–14.3).

Wave 5 — Requisitos 3.1, 3.2, 3.4.
Usa stubs simples; no llama a AWS.
"""

import io
import json
import pytest

from src.tts import sintetizar


# ---------------------------------------------------------------------------
# Stubs
# ---------------------------------------------------------------------------

class _AudioStream:
    def __init__(self, data: bytes = b"MP3_FAKE"):
        self._data = data

    def read(self) -> bytes:
        return self._data


class _PollyStub:
    def __init__(self):
        self.last_call = {}

    def synthesize_speech(self, **kwargs):
        self.last_call = kwargs
        return {"AudioStream": _AudioStream()}


class _S3Stub:
    def __init__(self):
        self.objects: dict[str, bytes] = {}
        self.presigned_urls: list[str] = []

    def put_object(self, Bucket: str, Key: str, Body: bytes, **kwargs):
        self.objects[Key] = Body

    def generate_presigned_url(self, operation: str, Params: dict, ExpiresIn: int) -> str:
        url = f"https://fake-s3/{Params['Bucket']}/{Params['Key']}?expires={ExpiresIn}"
        self.presigned_urls.append(url)
        return url


# ---------------------------------------------------------------------------
# 14.1 — Verifica Engine="standard" y VoiceId="Lupe"
# ---------------------------------------------------------------------------

def test_polly_usa_engine_standard_y_voz_lupe():
    polly = _PollyStub()
    s3 = _S3Stub()
    sintetizar("Hola vecino", polly, s3, "mi-bucket")

    assert polly.last_call.get("Engine") == "standard"
    assert polly.last_call.get("VoiceId") == "Lupe"


def test_polly_usa_idioma_es_us():
    polly = _PollyStub()
    s3 = _S3Stub()
    sintetizar("Hola vecino", polly, s3, "mi-bucket")
    assert polly.last_call.get("LanguageCode") == "es-US"


def test_polly_formato_mp3():
    polly = _PollyStub()
    s3 = _S3Stub()
    sintetizar("Hola vecino", polly, s3, "mi-bucket")
    assert polly.last_call.get("OutputFormat") == "mp3"


# ---------------------------------------------------------------------------
# 14.2 — El objeto se guarda bajo el prefijo "tts/"
# ---------------------------------------------------------------------------

def test_s3_guarda_bajo_prefijo_tts():
    polly = _PollyStub()
    s3 = _S3Stub()
    sintetizar("Hola vecino", polly, s3, "mi-bucket")

    assert s3.objects, "No se guardó ningún objeto en S3"
    for key in s3.objects:
        assert key.startswith("tts/"), f"Clave sin prefijo 'tts/': {key}"


def test_s3_devuelve_audio_url():
    polly = _PollyStub()
    s3 = _S3Stub()
    resultado = sintetizar("Hola vecino", polly, s3, "mi-bucket")

    assert "audio_url" in resultado
    assert resultado["audio_url"].startswith("https://")


# ---------------------------------------------------------------------------
# 14.3 — POST /tts sin texto devuelve 400
# ---------------------------------------------------------------------------

def test_post_tts_sin_texto_devuelve_400():
    from src.app import lambda_handler

    evento = {
        "rawPath": "/tts",
        "requestContext": {"http": {"method": "POST"}},
        "body": json.dumps({}),
    }
    resp = lambda_handler(evento, None)
    assert resp["statusCode"] == 400
    body = json.loads(resp["body"])
    assert "error" in body


def test_post_tts_texto_vacio_devuelve_400():
    from src.app import lambda_handler

    evento = {
        "rawPath": "/tts",
        "requestContext": {"http": {"method": "POST"}},
        "body": json.dumps({"texto": "   "}),
    }
    resp = lambda_handler(evento, None)
    assert resp["statusCode"] == 400
