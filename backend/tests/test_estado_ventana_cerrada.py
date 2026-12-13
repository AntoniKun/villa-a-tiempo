"""
Tests para task 2.3: ventana cerrada (02:00–16:59:59).

Requirement 1.4: WHEN la hora local de Lima es exactamente 02:00:00 o está
entre 02:00:00 y 16:59:59, THE sistema SHALL devolver `puede_sacar: false` y
un `mensaje` que indique la próxima apertura de la franja (hoy o mañana
a las 17:00).

Requirement 8.5: WHEN `ahora` cae a las 02:00:00 o en la ventana
02:00:00–16:59:59, THE sistema SHALL devolver `puede_sacar: False` con
`en_ruta_camion: False`.
"""

from datetime import datetime, timedelta

import pytest

try:
    from zoneinfo import ZoneInfo
    LIMA_TZ = ZoneInfo("America/Lima")
except Exception:
    from datetime import timezone
    LIMA_TZ = timezone(timedelta(hours=-5))

from src.estado import calcular_estado


def _lima(year: int, month: int, day: int, hour: int, minute: int, second: int = 0) -> datetime:
    """Construye un datetime en zona horaria de Lima."""
    return datetime(year, month, day, hour, minute, second, tzinfo=LIMA_TZ)


# ── Bordes exactos de la ventana cerrada ─────────────────────────────────────

class TestBordesVentanaCerrada:
    """Prueba los bordes precisos de la ventana cerrada según req. 1.4 y 8.5."""

    def test_borde_02_00_inicio_ventana_cerrada(self):
        """02:00:00 — primer instante de la ventana cerrada (req. 1.4, req. 8.5)."""
        ahora = _lima(2026, 6, 16, 2, 0, 0)
        resultado = calcular_estado(ahora)
        assert resultado["puede_sacar"] is False
        assert resultado["en_ruta_camion"] is False

    def test_borde_02_00_01_segundo_despues(self):
        """02:00:01 — un segundo dentro de la ventana cerrada."""
        ahora = _lima(2026, 6, 16, 2, 0, 1)
        resultado = calcular_estado(ahora)
        assert resultado["puede_sacar"] is False
        assert resultado["en_ruta_camion"] is False

    def test_borde_16_59_ultimo_minuto_ventana_cerrada(self):
        """16:59:00 — último minuto de la ventana cerrada."""
        ahora = _lima(2026, 6, 15, 16, 59, 0)
        resultado = calcular_estado(ahora)
        assert resultado["puede_sacar"] is False
        assert resultado["en_ruta_camion"] is False

    def test_borde_16_59_59_ultimo_segundo_ventana_cerrada(self):
        """16:59:59 — último segundo antes de que abra la franja de saque."""
        ahora = _lima(2026, 6, 15, 16, 59, 59)
        resultado = calcular_estado(ahora)
        assert resultado["puede_sacar"] is False
        assert resultado["en_ruta_camion"] is False

    def test_borde_17_00_ya_no_ventana_cerrada(self):
        """17:00:00 — apertura de la franja de saque; ya no es ventana cerrada."""
        ahora = _lima(2026, 6, 15, 17, 0, 0)
        resultado = calcular_estado(ahora)
        assert resultado["puede_sacar"] is True
        assert resultado["en_ruta_camion"] is False


# ── Flags en puntos intermedios ───────────────────────────────────────────────

class TestFlagsVentanaCerrada:
    """Verifica que `puede_sacar` y `en_ruta_camion` son False en toda la ventana."""

    @pytest.mark.parametrize("hour,minute", [
        (2, 0), (2, 30), (3, 0), (6, 0), (8, 30),
        (10, 0), (12, 0), (14, 0), (16, 0), (16, 59),
    ])
    def test_flags_false_durante_ventana_cerrada(self, hour, minute):
        ahora = _lima(2026, 6, 15, hour, minute)
        resultado = calcular_estado(ahora)
        assert resultado["puede_sacar"] is False, (
            f"puede_sacar debería ser False a las {hour:02d}:{minute:02d}"
        )
        assert resultado["en_ruta_camion"] is False, (
            f"en_ruta_camion debería ser False a las {hour:02d}:{minute:02d}"
        )


# ── Contenido del mensaje ─────────────────────────────────────────────────────

class TestMensajeVentanaCerrada:
    """Verifica que el mensaje indica la próxima apertura (req. 1.4)."""

    def test_mensaje_antes_17_indica_apertura_hoy(self):
        """Antes de las 17:00: mensaje debe mencionar 'hoy' y '17:00'."""
        ahora = _lima(2026, 6, 15, 10, 0, 0)
        resultado = calcular_estado(ahora)
        mensaje = resultado["mensaje"].lower()
        assert "17" in resultado["mensaje"]
        assert "hoy" in mensaje

    def test_mensaje_02_00_indica_apertura_hoy(self):
        """02:00:00: mensaje debe mencionar 'hoy' y '17:00' (antes de las 17:00)."""
        ahora = _lima(2026, 6, 16, 2, 0, 0)
        resultado = calcular_estado(ahora)
        mensaje = resultado["mensaje"].lower()
        assert "17" in resultado["mensaje"]
        assert "hoy" in mensaje

    def test_mensaje_no_puede_sacar(self):
        """Mensaje debe indicar que no se puede sacar la basura ahora."""
        ahora = _lima(2026, 6, 15, 10, 0, 0)
        resultado = calcular_estado(ahora)
        mensaje = resultado["mensaje"].lower()
        assert "no puedes" in mensaje or "no se puede" in mensaje or "no puede" in mensaje
