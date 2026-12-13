"""
tts.py — Texto a voz con Amazon Polly para Villa a Tiempo.

Sintetiza texto con Polly (motor standard, voz Lupe, es-US, mp3),
guarda el MP3 en S3 bajo el prefijo tts/ y devuelve una URL prefirmada.

Los clientes boto3 (polly_client, s3_client) se reciben como parámetros
para facilitar los tests con stubs sin mocks de red.
"""

import logging
import uuid

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


def sintetizar(
    texto: str,
    polly_client,
    s3_client,
    bucket: str,
    s3_prefix: str = "tts/",
) -> dict:
    """
    Sintetiza `texto` con Polly y almacena el resultado en S3.

    Parámetros:
      texto        — texto a sintetizar (no vacío)
      polly_client — cliente boto3 polly (o stub para tests)
      s3_client    — cliente boto3 s3 (o stub para tests)
      bucket       — nombre del bucket S3 de media
      s3_prefix    — prefijo en S3; por defecto "tts/"

    Devuelve dict con:
      audio_url    str  — URL prefirmada de S3 (validez 3600 s)

    Lanza:
      Exception si Polly o S3 fallan (el caller en app.py devuelve 502).
    """
    respuesta = polly_client.synthesize_speech(
        Engine="standard",
        VoiceId="Lupe",
        LanguageCode="es-US",
        OutputFormat="mp3",
        Text=texto,
    )

    audio_data = respuesta["AudioStream"].read()

    s3_key = f"{s3_prefix}{uuid.uuid4()}.mp3"
    s3_client.put_object(
        Bucket=bucket,
        Key=s3_key,
        Body=audio_data,
        ContentType="audio/mpeg",
    )

    audio_url = s3_client.generate_presigned_url(
        "get_object",
        Params={"Bucket": bucket, "Key": s3_key},
        ExpiresIn=3600,
    )

    return {"audio_url": audio_url}
