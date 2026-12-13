"""
estado.py — Lógica pura de estado horario para Villa a Tiempo.

No tiene dependencias de AWS ni E/S externas; recibe un datetime con
zona horaria y devuelve un dict con el estado de la franja de saque.
Se prueba con pytest sin mocks.
"""

from datetime import datetime, time, timedelta

try:
    from zoneinfo import ZoneInfo
    LIMA_TZ = ZoneInfo("America/Lima")
except Exception:
    # Fallback: desfase fijo UTC−5 cuando zoneinfo/tzdata no está disponible
    from datetime import timezone
    LIMA_TZ = timezone(timedelta(hours=-5))

FRANJA_INICIO = time(17, 0, 0)   # 17:00 — apertura franja de saque
FRANJA_FIN    = time(20, 0, 0)   # 20:00 — cierre franja de saque / inicio camión
CAMION_FIN    = time(2, 0, 0)    # 02:00 — fin franja del camión

VIGENCIA = "Rige desde enero de 2027. 2026 es periodo de sensibilización."


def _proxima_apertura(ahora_lima: datetime) -> datetime:
    """
    Devuelve el datetime (con tzinfo Lima) del próximo instante en que
    la franja de saque abre (17:00:00).

    Regla (design.md):
      - Si la hora actual es anterior a las 17:00 del mismo día → hoy a las 17:00.
      - En cualquier otro caso → mañana a las 17:00.
    """
    hoy_17 = ahora_lima.replace(hour=17, minute=0, second=0, microsecond=0)
    if ahora_lima < hoy_17:
        return hoy_17
    return (hoy_17 + timedelta(days=1))


def calcular_estado(ahora: datetime) -> dict:
    """
    Recibe un datetime con tzinfo y devuelve un dict con:

      puede_sacar       bool   — True si la franja de saque está activa (17:00–19:59:59)
      en_ruta_camion    bool   — True si el camión está en ruta (20:00–01:59:59)
      mensaje           str    — Texto para el vecino
      franja            dict   — {inicio, fin} de la franja de saque
      servicio          dict   — {inicio, fin} de la franja del camión
      proxima_apertura  str    — ISO 8601 del próximo instante 17:00 en Lima
      articulo          str    — "14"
      vigencia          str    — Texto de vigencia de la ordenanza
    """
    # Convertir a hora Lima
    ahora_lima = ahora.astimezone(LIMA_TZ)
    t = ahora_lima.time().replace(microsecond=0)

    # ── Franja de saque: 17:00:00–19:59:59 ───────────────────────────────────
    # Requirement 1.2: puede_sacar = True; mensaje indica cierre a las 20:00
    if FRANJA_INICIO <= t < FRANJA_FIN:
        puede_sacar = True
        en_ruta_camion = False
        mensaje = (
            "Puedes sacar tu basura ahora. "
            "La franja cierra a las 20:00. "
            "Usa una bolsa negra bien cerrada (art. 9)."
        )

    # ── Franja del camión: 20:00–23:59:59 ────────────────────────────────────
    # Requirement 1.3 (primera mitad, misma noche)
    elif FRANJA_FIN <= t:
        puede_sacar = False
        en_ruta_camion = True
        mensaje = (
            "Ya no puedes sacar la basura; la franja cerró a las 20:00. "
            "El camión pasa de 20:00 a 02:00 según el horario oficial programado; "
            "la hora real puede variar (art. 14)."
        )

    # ── Franja del camión: 00:00–01:59:59 (madrugada, cruza medianoche) ──────
    # Requirement 1.3 (segunda mitad, madrugada siguiente)
    elif t < CAMION_FIN:
        puede_sacar = False
        en_ruta_camion = True
        mensaje = (
            "Ya no puedes sacar la basura; la franja cerró a las 20:00. "
            "El camión pasa de 20:00 a 02:00 según el horario oficial programado; "
            "la hora real puede variar (art. 14)."
        )

    # ── Ventana cerrada: 02:00–16:59:59 ──────────────────────────────────────
    # Requirement 1.4
    else:
        puede_sacar = False
        en_ruta_camion = False
        mensaje = (
            "Ahora no puedes sacar la basura. "
            "La próxima franja abre hoy a las 17:00."
            if ahora_lima < ahora_lima.replace(hour=17, minute=0, second=0, microsecond=0)
            else (
                "Ahora no puedes sacar la basura. "
                "La próxima franja abre mañana a las 17:00."
            )
        )

    # Requirement 1.5: proxima_apertura
    proxima_apertura = _proxima_apertura(ahora_lima)

    return {
        "puede_sacar": puede_sacar,
        "en_ruta_camion": en_ruta_camion,
        "mensaje": mensaje,
        "franja": {"inicio": "17:00", "fin": "20:00"},
        "servicio": {"inicio": "20:00", "fin": "02:00"},
        "proxima_apertura": proxima_apertura.isoformat(),
        "articulo": "14",
        "vigencia": VIGENCIA,
    }
