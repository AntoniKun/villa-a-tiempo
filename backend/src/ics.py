"""
ics.py — Generador de archivo iCalendar para Villa a Tiempo.

Devuelve un string ICS con evento diario a las 17:00 (America/Lima)
conforme a RFC 5545.
"""

import uuid
from datetime import datetime, timedelta


def _proxima_17(ahora: datetime) -> datetime:
    """
    Devuelve el próximo instante 17:00:00 estrictamente posterior a `ahora`
    en la misma zona horaria que recibe.
    """
    candidato = ahora.replace(hour=17, minute=0, second=0, microsecond=0)
    if candidato <= ahora:
        candidato += timedelta(days=1)
    return candidato


def generar_ics(ahora: datetime) -> str:
    """
    Recibe la hora actual (datetime con tzinfo) y devuelve un string ICS
    con:
      - VTIMEZONE para America/Lima (UTC−5, sin DST)
      - DTSTART;TZID=America/Lima: próximo día a las 17:00
      - RRULE:FREQ=DAILY
      - SUMMARY y DESCRIPTION según la ordenanza
      - UID único generado con uuid4

    Las líneas del archivo van separadas por CRLF (\\r\\n) según RFC 5545.
    """
    inicio = _proxima_17(ahora)
    dtstart = inicio.strftime("%Y%m%dT170000")
    uid = str(uuid.uuid4())

    lineas = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Villa a Tiempo//Recordatorio de basura//ES",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        # ── VTIMEZONE: America/Lima (UTC−5, sin DST) ─────────────────────────
        "BEGIN:VTIMEZONE",
        "TZID:America/Lima",
        "BEGIN:STANDARD",
        "DTSTART:19700101T000000",
        "TZOFFSETFROM:-0500",
        "TZOFFSETTO:-0500",
        "TZNAME:PET",
        "END:STANDARD",
        "END:VTIMEZONE",
        # ── VEVENT ────────────────────────────────────────────────────────────
        "BEGIN:VEVENT",
        f"UID:{uid}",
        f"DTSTART;TZID=America/Lima:{dtstart}",
        "DURATION:PT3H",
        "RRULE:FREQ=DAILY",
        "SUMMARY:Sacar la basura — Villa a Tiempo",
        (
            "DESCRIPTION:Recuerda sacar tu basura entre las 17:00 y las 20:00. "
            "Usa una bolsa negra bien cerrada (art. 9\\, Ordenanza 542-MVES). "
            "El camión pasa de 20:00 a 02:00. "
            "Proyecto de hackathon\\, no es un servicio oficial."
        ),
        "END:VEVENT",
        "END:VCALENDAR",
    ]

    return "\r\n".join(lineas) + "\r\n"
