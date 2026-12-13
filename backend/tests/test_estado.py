"""
test_estado.py — Tests para los 8 bordes horarios exactos (Requisito 8.2).

Cubre las transiciones de franja definidas en design.md:
  - Ventana cerrada → franja de saque:   16:59 → 17:00
  - Franja de saque → franja de camión:  19:59 → 20:00
  - Franja de camión cruza medianoche:   23:59 → 00:30 → 01:59
  - Fin franja de camión:                01:59 → 02:00

No usa mocks ni AWS; calcular_estado es lógica pura.
"""

import pytest
from datetime import datetime
from zoneinfo import ZoneInfo

from src.estado import calcular_estado

LIMA = ZoneInfo("America/Lima")

# Fecha de referencia: 15 de diciembre de 2026 (día normal, no DST en Lima)
DATE = (2026, 12, 15)

# ---------------------------------------------------------------------------
# Parámetros: (hora, minuto, puede_sacar, en_ruta_camion, descripción)
# ---------------------------------------------------------------------------
BOUNDARY_CASES = [
    (16, 59, False, False, "16:59 — ventana cerrada antes de la franja de saque"),
    (17,  0, True,  False, "17:00 — inicio de la franja de saque"),
    (19, 59, True,  False, "19:59 — último minuto dentro de la franja de saque"),
    (20,  0, False, True,  "20:00 — inicio de la franja del camión"),
    (23, 59, False, True,  "23:59 — camión en ruta, misma noche"),
    ( 0, 30, False, True,  "00:30 — camión en ruta, madrugada"),
    ( 1, 59, False, True,  "01:59 — último minuto de la franja del camión"),
    ( 2,  0, False, False, "02:00 — fin de la franja del camión, ventana cerrada"),
]


@pytest.mark.parametrize(
    "hora, minuto, puede_sacar, en_ruta_camion, descripcion",
    BOUNDARY_CASES,
    ids=[c[4] for c in BOUNDARY_CASES],
)
def test_boundary(hora, minuto, puede_sacar, en_ruta_camion, descripcion):
    """Verifica puede_sacar y en_ruta_camion para cada borde horario exacto."""
    # Las horas de madrugada (00:xx, 01:xx, 02:xx) pertenecen al día siguiente
    # (noche del 15 → madrugada del 16); usamos el día correcto.
    dia = 16 if hora < 17 and hora != 16 else 15
    t = datetime(2026, 12, dia, hora, minuto, tzinfo=LIMA)

    resultado = calcular_estado(t)

    assert resultado["puede_sacar"] == puede_sacar, (
        f"[{descripcion}] puede_sacar esperado={puede_sacar}, "
        f"obtenido={resultado['puede_sacar']}"
    )
    assert resultado["en_ruta_camion"] == en_ruta_camion, (
        f"[{descripcion}] en_ruta_camion esperado={en_ruta_camion}, "
        f"obtenido={resultado['en_ruta_camion']}"
    )


@pytest.mark.parametrize(
    "hora, minuto, puede_sacar, en_ruta_camion, descripcion",
    BOUNDARY_CASES,
    ids=[c[4] for c in BOUNDARY_CASES],
)
def test_boundary_mensaje_no_vacio(hora, minuto, puede_sacar, en_ruta_camion, descripcion):
    """El campo 'mensaje' nunca debe estar vacío en ningún borde horario."""
    dia = 16 if hora < 17 and hora != 16 else 15
    t = datetime(2026, 12, dia, hora, minuto, tzinfo=LIMA)

    resultado = calcular_estado(t)

    assert isinstance(resultado["mensaje"], str) and resultado["mensaje"].strip(), (
        f"[{descripcion}] mensaje está vacío"
    )


def test_estructura_completa():
    """calcular_estado devuelve todas las claves requeridas por la API."""
    t = datetime(2026, 12, 15, 17, 0, tzinfo=LIMA)
    resultado = calcular_estado(t)

    claves_requeridas = {
        "puede_sacar", "en_ruta_camion", "mensaje",
        "franja", "servicio", "proxima_apertura", "articulo", "vigencia",
    }
    assert claves_requeridas.issubset(resultado.keys()), (
        f"Faltan claves: {claves_requeridas - resultado.keys()}"
    )
