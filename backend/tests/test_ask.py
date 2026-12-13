"""
test_ask.py — Tests para ask.py (tareas 11.1–11.5 y parte de 10.1–10.3).

Wave 4 — Requisitos 2.4, 2.5, 2.6, 2.7, 2.9.
No llama a AWS; usa stubs simples.
"""

import json
import pytest
from pathlib import Path
from hypothesis import given, settings
from hypothesis import strategies as st

from src.ask import responder, _buscar_local, _normalizar

# ---------------------------------------------------------------------------
# Datos de prueba: artículos mínimos para los tests
# ---------------------------------------------------------------------------

_ART_HORARIO = {
    "num": "14",
    "titulo": "Horario",
    "texto": "El vecino saca basura de 17:00 a 20:00.",
    "lectura_facil": "Saca tu basura de 5 a 8 de la noche.",
    "palabras_clave": ["horario", "hora", "sacar", "franja", "tarde", "noche"],
    "es_multa_o_prohibicion": False,
}

_ART_QUEMAR = {
    "num": "13",
    "titulo": "Prohibicion de quemar",
    "texto": "Prohibido quemar basura.",
    "lectura_facil": "No puedes quemar basura en ningún lugar.",
    "palabras_clave": ["quemar", "quema", "incinerar", "fuego", "fogata"],
    "es_multa_o_prohibicion": True,
}

_ARTICULOS = [_ART_HORARIO, _ART_QUEMAR]


# ---------------------------------------------------------------------------
# 11.1 — ASK_MODO=local nunca llama al cliente Bedrock
# ---------------------------------------------------------------------------

class _BeddrockStubQueNuncaDebeUsarse:
    def converse(self, **kwargs):
        raise AssertionError("No debe llamar a Bedrock en modo local")


def test_modo_local_no_llama_bedrock():
    resultado = responder(
        "¿a qué hora saco la basura?",
        _BeddrockStubQueNuncaDebeUsarse(),
        _ARTICULOS,
        ask_modo="local",
    )
    assert resultado["fuente"] == "local"
    assert "14" in resultado["articulos"]


# ---------------------------------------------------------------------------
# 11.2 — Bedrock lanza excepción → fuente: "local"
# ---------------------------------------------------------------------------

class _BeddrockStubFalla:
    def converse(self, **kwargs):
        raise Exception("Timeout simulado")


def test_bedrock_falla_usa_plan_b_local():
    resultado = responder(
        "¿a qué hora saco la basura?",
        _BeddrockStubFalla(),
        _ARTICULOS,
        ask_modo="bedrock",
    )
    assert resultado["fuente"] == "local"


# ---------------------------------------------------------------------------
# 11.3 — PBT: coincidencia por palabras_clave → lectura_facil con art. + vigencia si es_multa
# ---------------------------------------------------------------------------

@given(st.sampled_from(_ART_QUEMAR["palabras_clave"]))
@settings(max_examples=50)
def test_property6_match_incluye_lectura_facil_y_vigencia(kw):
    """
    **Validates: Requirements 2.6, 2.7**

    Una pregunta que contiene una palabra clave de un artículo de multa
    debe devolver lectura_facil con cita de artículo y texto de vigencia.
    """
    resultado = _buscar_local(kw, _ARTICULOS)
    assert resultado["fuente"] == "local"
    assert "13" in resultado["articulos"]
    assert "(art. 13)" in resultado["respuesta"]
    assert "2027" in resultado["respuesta"], (
        "Debe incluir texto de vigencia para artículos de multa"
    )


@given(st.sampled_from(_ART_HORARIO["palabras_clave"]))
@settings(max_examples=50)
def test_property6b_match_sin_vigencia_si_no_es_multa(kw):
    """
    Un artículo que no es de multa no debe incluir texto de vigencia.
    """
    resultado = _buscar_local(kw, _ARTICULOS)
    assert resultado["fuente"] == "local"
    assert "14" in resultado["articulos"]
    assert "(art. 14)" in resultado["respuesta"]
    # No debe mencionar vigencia para artículos no-multa
    assert "2027" not in resultado["respuesta"]


# ---------------------------------------------------------------------------
# 11.4 — PBT: tokens sin coincidencia → mensaje estándar
# ---------------------------------------------------------------------------

@given(
    st.text(
        alphabet="bcdfghjklmnpqrstvwxyz",  # sin vocales → imposible coincidir
        min_size=4,
        max_size=10,
    ).filter(lambda s: len(s) >= 4)
)
@settings(max_examples=50)
def test_property7_sin_coincidencia_devuelve_mensaje_estandar(token):
    """
    **Validates: Requirements 2.6**

    Tokens que no están en ningún palabras_clave deben devolver
    el mensaje estándar de «No lo dice la ordenanza».
    """
    resultado = _buscar_local(token, _ARTICULOS)
    assert resultado["fuente"] == "local"
    assert "No lo dice la ordenanza" in resultado["respuesta"]
    assert resultado["articulos"] == []


# ---------------------------------------------------------------------------
# 11.5 — POST /ask sin pregunta devuelve 400
# ---------------------------------------------------------------------------

def test_post_ask_sin_pregunta_devuelve_400():
    import json as _json
    from src.app import lambda_handler

    evento = {
        "rawPath": "/ask",
        "requestContext": {"http": {"method": "POST"}},
        "body": _json.dumps({}),
    }
    resp = lambda_handler(evento, None)
    assert resp["statusCode"] == 400
    body = _json.loads(resp["body"])
    assert "error" in body


def test_post_ask_pregunta_vacia_devuelve_400():
    import json as _json
    from src.app import lambda_handler

    evento = {
        "rawPath": "/ask",
        "requestContext": {"http": {"method": "POST"}},
        "body": _json.dumps({"pregunta": "   "}),
    }
    resp = lambda_handler(evento, None)
    assert resp["statusCode"] == 400


# ---------------------------------------------------------------------------
# _normalizar: pruebas unitarias básicas
# ---------------------------------------------------------------------------

def test_normalizar_elimina_tildes():
    tokens = _normalizar("quemación")
    assert "quemacion" in tokens


def test_normalizar_minusculas():
    tokens = _normalizar("Horario")
    assert "horario" in tokens


def test_normalizar_elimina_stopwords():
    tokens = _normalizar("el horario de la basura")
    assert "el" not in tokens
    assert "de" not in tokens
    assert "la" not in tokens
    assert "horario" in tokens
    assert "basura" in tokens


# ---------------------------------------------------------------------------
# Num no numérico → cita «(NªDisposición Complementaria)» no «(art. Segundo)»
# ---------------------------------------------------------------------------

_ART_DISPOSICION = {
    "num": "Segundo",
    "titulo": "Sensibilización",
    "texto": "Durante 2026 solo se sensibiliza.",
    "lectura_facil": "En 2026 solo se informa; la ordenanza rige desde 2027.",
    "palabras_clave": ["vigencia", "vigente", "rige", "2027", "sensibilizacion"],
    "es_multa_o_prohibicion": False,
}


def test_buscar_local_num_no_numerico_cita_disposicion():
    resultado = _buscar_local("vigencia", [_ART_DISPOSICION])
    assert resultado["fuente"] == "local"
    assert "Segundo" in resultado["articulos"]
    assert "(art. Segundo)" not in resultado["respuesta"]
    assert "(artículo segundo de la Ordenanza 542-MVES)" in resultado["respuesta"]


# ---------------------------------------------------------------------------
# Bedrock: "articulos" se extrae con regex del texto de la respuesta
# ---------------------------------------------------------------------------

class _BeddrockStubConArts:
    """Stub que devuelve un texto con citas (art. N) incrustadas."""
    def converse(self, **kwargs):
        return {
            "output": {
                "message": {
                    "content": [{
                        "text": (
                            "Puedes sacar la basura de 17:00 a 20:00 (art. 14). "
                            "Usa bolsa negra bien cerrada (art. 9)."
                        )
                    }]
                }
            }
        }


def test_bedrock_extrae_articulos_del_texto():
    resultado = responder(
        "¿a qué hora saco la basura?",
        _BeddrockStubConArts(),
        _ARTICULOS,
        ask_modo="bedrock",
    )
    assert resultado["fuente"] == "bedrock"
    assert "14" in resultado["articulos"]
    assert "9" in resultado["articulos"]


def test_bedrock_sin_citas_devuelve_articulos_vacio():
    class _StubSinCitas:
        def converse(self, **kwargs):
            return {
                "output": {
                    "message": {
                        "content": [{"text": "No lo dice la ordenanza."}]
                    }
                }
            }

    resultado = responder(
        "algo raro",
        _StubSinCitas(),
        _ARTICULOS,
        ask_modo="bedrock",
    )
    assert resultado["fuente"] == "bedrock"
    assert resultado["articulos"] == []
