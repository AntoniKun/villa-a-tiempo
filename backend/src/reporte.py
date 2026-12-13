"""
reporte.py — Reporte guiado de problemas de residuos para Villa a Tiempo.

Genera un borrador de reporte listo para pegar en Reporta Residuos del
OEFA, opcionalmente enriquecido con etiquetas de Amazon Rekognition.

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


def analizar(
    tipo_problema: str,
    referencia: str,
    s3_key: str | None,
    rekognition_client,
    rekognition_enabled: bool = False,
) -> dict:
    """
    Genera el borrador de reporte y las instrucciones para el OEFA.

    Parámetros:
      tipo_problema         — descripción del tipo de problema (p. ej. "quema de basura")
      referencia            — referencia del lugar (p. ej. "esquina de la Av. Central")
      s3_key                — clave S3 de la foto subida; None si no hay foto
      rekognition_client    — cliente boto3 rekognition (o stub); puede ser None
      rekognition_enabled   — True si se debe llamar a DetectLabels

    Devuelve dict con:
      etiquetas             list   — etiquetas de Rekognition (vacía si no aplica)
      borrador_reporte      str    — texto en lectura fácil listo para copiar
      instrucciones_oefa    list   — pasos numerados para usar Reporta Residuos
      enlace_oefa           str    — URL de Reporta Residuos
    """
    etiquetas: list[str] = []

    # ── Rekognition (opcional) ────────────────────────────────────────────────
    if rekognition_enabled and s3_key and rekognition_client is not None:
        try:
            # s3_key tiene formato "bucket/key" o solo "key";
            # en esta app siempre pasamos el key; el bucket lo lee de BUCKET_NAME.
            # Para que funcione con stubs, aceptamos el formato más simple.
            bucket_name, _, object_key = s3_key.partition("/")
            if not object_key:
                # s3_key es solo la clave (sin bucket)
                object_key = bucket_name
                bucket_name = ""  # el caller en app.py inyecta BUCKET_NAME

            respuesta_rek = rekognition_client.detect_labels(
                Image={
                    "S3Object": {
                        "Bucket": bucket_name,
                        "Name": object_key,
                    }
                },
                MaxLabels=10,
                MinConfidence=70.0,
            )
            etiquetas = [
                label["Name"]
                for label in respuesta_rek.get("Labels", [])
                if label["Name"].lower() in _ETIQUETAS_RELEVANTES
            ]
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
        lineas_borrador.append("Se adjunta foto como evidencia.")

    borrador_reporte = "\n".join(lineas_borrador)

    return {
        "etiquetas": etiquetas,
        "borrador_reporte": borrador_reporte,
        "instrucciones_oefa": _INSTRUCCIONES_OEFA,
        "enlace_oefa": ENLACE_OEFA,
    }
