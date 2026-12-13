"""
ask.py — Pregúntale a Villa: Bedrock con plan B local.

La función pública `responder` intenta responder con Amazon Bedrock
(API Converse, Claude Haiku 4.5). Si ASK_MODO=local o Bedrock falla,
delega a `_buscar_local`, que busca por palabras clave normalizadas en
el campo `palabras_clave` de cada artículo de ordenanza.json.

Los clientes boto3 se reciben como parámetros para facilitar los tests
con stubs sin mocks de red.
"""

import json
import logging
import re
import unicodedata
from pathlib import Path

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

# Stopwords en español que se eliminan al normalizar la pregunta
_STOPWORDS = frozenset([
    "de", "la", "el", "que", "en", "y", "a", "los", "del", "se",
    "con", "por", "es", "un", "una", "su", "al", "lo", "las", "les",
    "le", "nos", "me", "te", "si", "no", "ni", "mi", "tu", "o",
])


def _normalizar(texto: str) -> list[str]:
    """
    Normaliza texto a tokens comparables:
    1. Minúsculas
    2. Elimina tildes con unicodedata.normalize("NFD")
    3. Elimina caracteres no ASCII
    4. Divide por espacios y puntuación
    5. Filtra stopwords y tokens vacíos
    """
    raise NotImplementedError("_normalizar aún no implementado")


def _buscar_local(pregunta: str, articulos: list) -> dict:
    """
    Plan B local: busca en `articulos` el artículo cuyo campo
    `palabras_clave` coincide más con los tokens de `pregunta`.

    Devuelve dict con:
      respuesta   str    — lectura_facil + "(art. N)" o mensaje estándar
      articulos   list   — lista de nums de artículos citados
      fuente      str    — siempre "local"
    """
    raise NotImplementedError("_buscar_local aún no implementado")


def responder(
    pregunta: str,
    bedrock_client,
    ordenanza: list,
    ask_modo: str = "local",
) -> dict:
    """
    Responde la pregunta del vecino.

    Parámetros:
      pregunta        — texto libre del vecino
      bedrock_client  — cliente boto3 bedrock-runtime (o stub para tests)
                        debe crearse con:
                          boto3.client("bedrock-runtime",
                                       region_name="us-east-2",
                                       config=Config(retries={"max_attempts": 1},
                                                     read_timeout=10))
      ordenanza       — lista de artículos de ordenanza.json (campo "articulos")
      ask_modo        — "local" (default) omite Bedrock; "bedrock" lo intenta

    Devuelve dict con:
      respuesta   str    — texto en lectura fácil (≤ 80 palabras)
      articulos   list   — lista de nums de artículos citados
      fuente      str    — "bedrock" | "local"
    """
    raise NotImplementedError("responder aún no implementado")
