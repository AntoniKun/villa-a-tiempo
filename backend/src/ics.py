"""
ics.py — Generador de archivo iCalendar para Villa a Tiempo.

Devuelve un string ICS con evento diario a las 17:00 (America/Lima)
conforme a RFC 5545.
"""

import uuid
from datetime import datetime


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
    raise NotImplementedError("generar_ics aún no implementado")
