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

_VIGENCIA = "Rige desde enero de 2027. 2026 es periodo de sensibilización."

_MSG_NO_ENCONTRADO = (
    "No lo dice la ordenanza; consulta con la Municipalidad de VES."
)

# ── Prompt del sistema para Bedrock ──────────────────────────────────────────
_SYSTEM_PROMPT_TEMPLATE = """\
Eres el asistente "Villa a Tiempo". Responde SOLO con información de la siguiente ordenanza de residuos de Villa El Salvador (Lima, Perú). Responde en español peruano sencillo, en lectura fácil, con un máximo de 80 palabras. Siempre cita el artículo con «(art. N)». Si la pregunta es sobre multas u obligaciones, agrega: «{vigencia}». Si la información no está en la ordenanza, responde exactamente: «No lo dice la ordenanza; consulta con la Municipalidad de VES.»

ORDENANZA:
{articulos_texto}
"""


def _normalizar(texto: str) -> list[str]:
    """
    Normaliza texto a tokens comparables:
    1. Minúsculas
    2. Elimina tildes con unicodedata.normalize("NFD")
    3. Elimina caracteres no ASCII
    4. Divide por espacios y puntuación
    5. Filtra stopwords y tokens vacíos
    """
    # 1. Minúsculas
    texto = texto.lower()
    # 2 & 3. Eliminar tildes: NFD separa base + diacrítico; se queda solo el base ASCII
    nfd = unicodedata.normalize("NFD", texto)
    solo_ascii = nfd.encode("ascii", "ignore").decode("ascii")
    # 4. Dividir por espacios y puntuación
    tokens = re.split(r"[^a-z0-9]+", solo_ascii)
    # 5. Filtrar stopwords y vacíos
    return [t for t in tokens if t and t not in _STOPWORDS]


def _buscar_local(pregunta: str, articulos: list) -> dict:
    """
    Plan B local: busca en `articulos` el artículo cuyo campo
    `palabras_clave` coincide más con los tokens de `pregunta`.

    Devuelve dict con:
      respuesta   str    — lectura_facil + "(art. N)" o mensaje estándar
      articulos   list   — lista de nums de artículos citados
      fuente      str    — siempre "local"
    """
    tokens = set(_normalizar(pregunta))

    mejor_puntuacion = 0
    mejor_articulo = None

    for art in articulos:
        kw = set(_normalizar(" ".join(art.get("palabras_clave", []))))
        puntuacion = len(tokens & kw)
        if puntuacion > mejor_puntuacion:
            mejor_puntuacion = puntuacion
            mejor_articulo = art

    if mejor_puntuacion == 0 or mejor_articulo is None:
        return {
            "respuesta": _MSG_NO_ENCONTRADO,
            "articulos": [],
            "fuente": "local",
        }

    num = mejor_articulo["num"]
    # Nums que no son dígitos son disposiciones (p. ej. "Segundo")
    if re.match(r"^\d+$", num):
        cita = f"(art. {num})"
    else:
        num_fem = re.sub(r"o$", "a", num) if re.search(r"o$", num) else num
        cita = f"({num_fem} Disposición Complementaria)"
    respuesta = f"{mejor_articulo['lectura_facil']} {cita}"
    if mejor_articulo.get("es_multa_o_prohibicion"):
        respuesta += f" {_VIGENCIA}"

    return {
        "respuesta": respuesta,
        "articulos": [num],
        "fuente": "local",
    }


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
    if ask_modo != "bedrock":
        return _buscar_local(pregunta, ordenanza)

    # Construir el texto del prompt con todos los artículos
    articulos_texto = "\n".join(
        f"Art. {a['num']} — {a['titulo']}: {a['lectura_facil']}"
        for a in ordenanza
    )
    system_prompt = _SYSTEM_PROMPT_TEMPLATE.format(
        vigencia=_VIGENCIA,
        articulos_texto=articulos_texto,
    )

    try:
        response = bedrock_client.converse(
            modelId="us.anthropic.claude-haiku-4-5-20251001-v1:0",
            system=[{"text": system_prompt}],
            messages=[{"role": "user", "content": [{"text": pregunta}]}],
            inferenceConfig={"maxTokens": 300},
        )
        texto = response["output"]["message"]["content"][0]["text"].strip()
        # Extraer números de artículo citados en el texto: «(art. N)»
        arts_citados = re.findall(r"\(art\.\s*(\w+)\)", texto)
        return {
            "respuesta": texto,
            "articulos": arts_citados,
            "fuente": "bedrock",
        }
    except Exception as exc:
        logger.warning("Bedrock no disponible, usando plan B local: %s", exc)
        return _buscar_local(pregunta, ordenanza)
