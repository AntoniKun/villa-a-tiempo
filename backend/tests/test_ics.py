"""
test_ics.py — Tests para ics.py (tareas 5.1, 5.2, 5.3).

Wave 2 — Requisitos 4.1–4.6.
"""

from datetime import datetime
from zoneinfo import ZoneInfo

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from src.ics import generar_ics

LIMA = ZoneInfo("America/Lima")


# ---------------------------------------------------------------------------
# 5.1 — RRULE:FREQ=DAILY aparece en el output
# ---------------------------------------------------------------------------

def test_ics_contiene_rrule_freq_daily():
    ahora = datetime(2026, 12, 15, 10, 0, tzinfo=LIMA)
    resultado = generar_ics(ahora)
    assert "RRULE:FREQ=DAILY" in resultado


# ---------------------------------------------------------------------------
# 5.2 — DTSTART;TZID=America/Lima: con hora 170000 aparece en el output
# ---------------------------------------------------------------------------

def test_ics_dtstart_tzid_lima_170000():
    ahora = datetime(2026, 12, 15, 10, 0, tzinfo=LIMA)
    resultado = generar_ics(ahora)
    assert "DTSTART;TZID=America/Lima:" in resultado
    assert "T170000" in resultado


def test_ics_dtstart_es_fecha_siguiente_si_ya_paso_17():
    """Si la hora actual ya pasó las 17:00, DTSTART debe ser del día siguiente."""
    ahora = datetime(2026, 12, 15, 18, 0, tzinfo=LIMA)
    resultado = generar_ics(ahora)
    assert "DTSTART;TZID=America/Lima:20261216T170000" in resultado


def test_ics_dtstart_es_hoy_si_no_llego_17():
    """Si la hora actual es antes de las 17:00, DTSTART puede ser hoy."""
    ahora = datetime(2026, 12, 15, 10, 0, tzinfo=LIMA)
    resultado = generar_ics(ahora)
    assert "DTSTART;TZID=America/Lima:20261215T170000" in resultado


# ---------------------------------------------------------------------------
# Estructura básica
# ---------------------------------------------------------------------------

def test_ics_estructura_basica():
    ahora = datetime(2026, 12, 15, 10, 0, tzinfo=LIMA)
    resultado = generar_ics(ahora)
    assert resultado.startswith("BEGIN:VCALENDAR")
    assert "END:VCALENDAR" in resultado
    assert "BEGIN:VEVENT" in resultado
    assert "END:VEVENT" in resultado
    assert "BEGIN:VTIMEZONE" in resultado
    assert "TZID:America/Lima" in resultado


def test_ics_lineas_crlf():
    """RFC 5545 requiere CRLF al final de cada línea."""
    ahora = datetime(2026, 12, 15, 10, 0, tzinfo=LIMA)
    resultado = generar_ics(ahora)
    assert "\r\n" in resultado
    # No debe haber saltos de línea desnudos (\n sin \r previo)
    # (aceptamos que el último \r\n al final es correcto)
    lineas = resultado.split("\r\n")
    for linea in lineas[:-1]:  # la última puede ser vacía
        assert "\n" not in linea, f"Línea con LF desnudo: {repr(linea)}"


# ---------------------------------------------------------------------------
# 5.3 — PBT: RRULE, DTSTART y UID único entre dos llamadas
# ---------------------------------------------------------------------------

@given(
    st.datetimes(
        min_value=datetime(2020, 1, 1),
        max_value=datetime(2030, 12, 31),
        timezones=st.just(LIMA),
    )
)
@settings(max_examples=50)
def test_property8_rrule_dtstart_uid_presentes(dt):
    """
    **Validates: Requirements 4.2, 4.3, 4.6**

    Para cualquier datetime de entrada:
      - RRULE:FREQ=DAILY debe estar en el output.
      - DTSTART;TZID=America/Lima: con T170000 debe estar en el output.
      - UID debe estar en el output.
    """
    resultado = generar_ics(dt)
    assert "RRULE:FREQ=DAILY" in resultado
    assert "DTSTART;TZID=America/Lima:" in resultado
    assert "T170000" in resultado
    assert "UID:" in resultado


def test_uid_unico_entre_dos_llamadas():
    """Dos llamadas con la misma hora deben producir UIDs distintos."""
    ahora = datetime(2026, 12, 15, 10, 0, tzinfo=LIMA)
    r1 = generar_ics(ahora)
    r2 = generar_ics(ahora)

    uid1 = next(l for l in r1.splitlines() if l.startswith("UID:"))
    uid2 = next(l for l in r2.splitlines() if l.startswith("UID:"))
    assert uid1 != uid2, "Los UIDs deben ser únicos entre llamadas"
