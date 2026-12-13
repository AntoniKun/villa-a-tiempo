"""
Tests para task 2.2: franja del camión (20:00–01:59:59, cruza medianoche).

Requirement 1.3: WHEN la hora local de Lima está entre 20:00:00 y 23:59:59
o entre 00:00:00 y 01:59:59, THE sistema SHALL devolver `puede_sacar: false`
y un `mensaje` que indique que el camión está en ruta según el horario oficial
programado y que la hora real puede variar (art. 14).

Requirement 8.4: WHEN `ahora` cae a las 20:00:00 o en la ventana
20:00:00–01:59:59 (que cruza la medianoche), THE sistema SHALL devolver
`puede_sacar: False` con `en_ruta_camion: True`.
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


# ── Bordes exactos de la franja del camión ───────────────────────────────────

class TestBordesExactos:
    """Prueba los bordes precisos definidos en requirements 1.3 y 8.4."""

    def test_borde_20_00_inicio_franja_camion(self):
        """20:00:00 — inicio exacto de la franja del camión."""
        ahora = _lima(2026, 6, 15, 20, 0, 0)
        resultado = calcular_estado(ahora)
        assert resultado["puede_sacar"] is False
        assert resultado["en_ruta_camion"] is True

    def test_borde_23_59_maximo_misma_noche(self):
        """23:59:00 — máximo de la primera mitad (misma noche)."""
        ahora = _lima(2026, 6, 15, 23, 59, 0)
        resultado = calcular_estado(ahora)
        assert resultado["puede_sacar"] is False
        assert resultado["en_ruta_camion"] is True

    def test_borde_00_30_madrugada(self):
        """00:30 — madrugada, segunda mitad de la franja del camión."""
        ahora = _lima(2026, 6, 16, 0, 30, 0)
        resultado = calcular_estado(ahora)
        assert resultado["puede_sacar"] is False
        assert resultado["en_ruta_camion"] is True

    def test_borde_01_59_ultimo_minuto_camion(self):
        """01:59:00 — último minuto de la franja del camión."""
        ahora = _lima(2026, 6, 16, 1, 59, 0)
        resultado = calcular_estado(ahora)
        assert resultado["puede_sacar"] is False
        assert resultado["en_ruta_camion"] is True

    def test_borde_01_59_59_ultimo_segundo_camion(self):
        """01:59:59 — último segundo antes del cierre de la franja del camión."""
        ahora = _lima(2026, 6, 16, 1, 59, 59)
        resultado = calcular_estado(ahora)
        assert resultado["puede_sacar"] is False
        assert resultado["en_ruta_camion"] is True

    def test_borde_02_00_ya_fuera_camion(self):
        """02:00:00 — exactamente el cierre; ya no está el camión."""
        ahora = _lima(2026, 6, 16, 2, 0, 0)
        resultado = calcular_estado(ahora)
        assert resultado["puede_sacar"] is False
        assert resultado["en_ruta_camion"] is False

    def test_borde_19_59_59_antes_de_franja_camion(self):
        """19:59:59 — último segundo de la franja de saque; camión aún no."""
        ahora = _lima(2026, 6, 15, 19, 59, 59)
        resultado = calcular_estado(ahora)
        assert resultado["puede_sacar"] is True
        assert resultado["en_ruta_camion"] is False


# ── Contenido del mensaje ────────────────────────────────────────────────────

class TestMensajeCamion:
    """Verifica que el mensaje describe el horario oficial programado y cita art. 14."""

    def test_mensaje_misma_noche_contiene_en_ruta(self):
        ahora = _lima(2026, 6, 15, 21, 0, 0)
        resultado = calcular_estado(ahora)
        mensaje = resultado["mensaje"].lower()
        assert "en ruta" in mensaje or "camión" in mensaje or "camion" in mensaje

    def test_mensaje_misma_noche_menciona_horario_oficial(self):
        ahora = _lima(2026, 6, 15, 21, 0, 0)
        resultado = calcular_estado(ahora)
        mensaje = resultado["mensaje"].lower()
        assert "oficial" in mensaje or "programado" in mensaje

    def test_mensaje_misma_noche_cita_art_14(self):
        ahora = _lima(2026, 6, 15, 21, 0, 0)
        resultado = calcular_estado(ahora)
        assert "14" in resultado["mensaje"]

    def test_mensaje_misma_noche_indica_hora_real_puede_variar(self):
        ahora = _lima(2026, 6, 15, 21, 0, 0)
        resultado = calcular_estado(ahora)
        mensaje = resultado["mensaje"].lower()
        assert "variar" in mensaje or "puede variar" in mensaje

    def test_mensaje_madrugada_identico_a_misma_noche(self):
        """El mensaje en madrugada (00:30) debe transmitir lo mismo que a las 21:00."""
        noche = calcular_estado(_lima(2026, 6, 15, 21, 0, 0))
        madrugada = calcular_estado(_lima(2026, 6, 16, 0, 30, 0))
        # Ambos en la misma franja → mismo mensaje
        assert noche["mensaje"] == madrugada["mensaje"]


# ── Flags y campos estructurales ─────────────────────────────────────────────

class TestFlagsEstructurales:
    """Verifica que `puede_sacar` y `en_ruta_camion` son mutuamente excluyentes."""

    @pytest.mark.parametrize("hour,minute", [
        (20, 0), (20, 30), (21, 15), (22, 45), (23, 0), (23, 59),
    ])
    def test_misma_noche_flags(self, hour, minute):
        ahora = _lima(2026, 6, 15, hour, minute)
        resultado = calcular_estado(ahora)
        assert resultado["puede_sacar"] is False
        assert resultado["en_ruta_camion"] is True

    @pytest.mark.parametrize("hour,minute", [
        (0, 0), (0, 30), (1, 0), (1, 30), (1, 59),
    ])
    def test_madrugada_flags(self, hour, minute):
        ahora = _lima(2026, 6, 16, hour, minute)
        resultado = calcular_estado(ahora)
        assert resultado["puede_sacar"] is False
        assert resultado["en_ruta_camion"] is True

    def test_no_ambos_flags_true_en_ninguna_hora(self):
        """puede_sacar y en_ruta_camion nunca son True al mismo tiempo."""
        horas_prueba = [
            _lima(2026, 6, 15, h, m)
            for h, m in [
                (17, 0), (18, 0), (19, 59),   # saque
                (20, 0), (21, 0), (23, 59),   # camión noche
                (2, 0), (10, 0), (16, 59),    # fuera
            ]
        ] + [
            _lima(2026, 6, 16, h, m)
            for h, m in [(0, 0), (0, 30), (1, 59)]  # camión madrugada
        ]
        for dt in horas_prueba:
            r = calcular_estado(dt)
            assert not (r["puede_sacar"] and r["en_ruta_camion"]), (
                f"Ambos flags True a las {dt.strftime('%H:%M')}"
            )
