"""
reporte.py — Reporte guiado de problemas de residuos para Villa a Tiempo.

Genera un borrador de reporte listo para pegar en el formulario del OEFA,
opcionalmente enriquecido con etiquetas de Amazon Rekognition.

El cliente boto3 (rekognition_client) se recibe como parámetro para
facilitar los tests con stubs sin mocks de red.
"""

import logging

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

ENLACE_OEFA = "https://sistemas.oefa.gob.pe/sifa/frontend/mf-registro-denuncias/#/bienvenida"

_INSTRUCCIONES_OEFA = [
    "1. Abre el formulario de denuncias ambientales del OEFA con el botón de abajo.",
    "2. Elige si quieres denunciar de forma anónima.",
    "3. Marca en el mapa o escribe el lugar del problema.",
    "4. Pega el texto que copiaste en la descripción de los hechos.",
    "5. Adjunta tu foto si tienes una.",
    "6. Envía y guarda el código que te dan. También puedes llamar gratis al 0800-10058.",
]

# Etiquetas de Rekognition consideradas relevantes para residuos
_ETIQUETAS_RELEVANTES = {
    "trash", "garbage", "waste", "litter", "debris", "rubbish",
    "dumpster", "bin", "pile", "pollution", "fire", "smoke",
    "burning", "dump", "junk",
}

# Etiquetas que indican presencia de personas (alerta de privacidad)
_ETIQUETAS_PERSONAS = {"person", "human", "face", "people"}

# Traducción de etiquetas al español (sin duplicados por grupo)
_TRADUCCION = {
    "trash":       "basura",
    "garbage":     "basura",
    "waste":       "basura",
    "litter":      "basura",
    "rubbish":     "basura",
    "junk":        "basura",
    "debris":      "escombros",
    "fire":        "fuego",
    "burning":     "fuego",
    "smoke":       "humo",
    "pollution":   "contaminación",
    "dump":        "botadero",
    "dumpster":    "contenedor",
    "bin":         "contenedor",
    "pile":        "montón",
}


def _traducir_etiquetas(etiquetas_en: list[str]) -> list[str]:
    """Traduce etiquetas al español y elimina duplicados manteniendo el orden."""
    vistas: set[str] = set()
    resultado: list[str] = []
    for e in etiquetas_en:
        es = _TRADUCCION.get(e.lower(), e)
        if es not in vistas:
            vistas.add(es)
            resultado.append(es)
    return resultado


def analizar(
    tipo_problema: str,
    referencia: str,
    s3_key: str | None,
    rekognition_client,
    rekognition_enabled: bool = False,
    bucket: str = "",
) -> dict:
    """
    Genera el borrador de reporte y las instrucciones para el OEFA.

    Parámetros:
      tipo_problema         — descripción del tipo de problema
      referencia            — referencia del lugar
      s3_key                — clave S3 completa de la foto (p. ej. "fotos/<uuid>"); None si no hay foto
      rekognition_client    — cliente boto3 rekognition (o stub); puede ser None
      rekognition_enabled   — True si se debe llamar a DetectLabels
      bucket                — nombre del bucket S3 que contiene la foto

    Devuelve dict con:
      etiquetas             list   — etiquetas en español (vacía si no aplica)
      borrador_reporte      str    — texto en lectura fácil listo para copiar
      instrucciones_oefa    list   — pasos numerados
      enlace_oefa           str    — URL del formulario del OEFA
    """
    etiquetas: list[str] = []
    aviso_privacidad: bool = False

    # ── Rekognition (opcional) ────────────────────────────────────────────────
    if rekognition_enabled and s3_key and rekognition_client is not None:
        try:
            respuesta_rek = rekognition_client.detect_labels(
                Image={
                    "S3Object": {
                        "Bucket": bucket,
                        "Name": s3_key,
                    }
                },
                MaxLabels=10,
                MinConfidence=70.0,
            )
            todas = respuesta_rek.get("Labels", [])
            # Alerta de privacidad si detecta personas
            aviso_privacidad = any(
                label["Name"].lower() in _ETIQUETAS_PERSONAS
                for label in todas
            )
            etiquetas_en = [
                label["Name"]
                for label in todas
                if label["Name"].lower() in _ETIQUETAS_RELEVANTES
            ]
            etiquetas = _traducir_etiquetas(etiquetas_en)
        except Exception as exc:
            logger.warning("Rekognition no disponible: %s", exc)

    # ── Borrador ──────────────────────────────────────────────────────────────
    lineas_borrador = [
        f"Problema: {tipo_problema}",
        f"Ubicación: {referencia}",
        "Distrito: Villa El Salvador, Lima",
    ]
    if etiquetas:
        lineas_borrador.append(f"Elementos detectados en la foto: {', '.join(etiquetas)}")
    if s3_key:
        lineas_borrador.append("Tengo una foto del problema para adjuntar.")

    borrador_reporte = "\n".join(lineas_borrador)

    return {
        "etiquetas": etiquetas,
        "borrador_reporte": borrador_reporte,
        "instrucciones_oefa": _INSTRUCCIONES_OEFA,
        "enlace_oefa": ENLACE_OEFA,
        "aviso_privacidad": aviso_privacidad,
    }
