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

ENLACE_OEFA = "https://www.oefa.gob.pe/reportaresiduos/"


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
    raise NotImplementedError("analizar aún no implementado")
