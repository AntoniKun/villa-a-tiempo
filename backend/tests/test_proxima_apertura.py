"""
Tests para task 2.4: proxima_apertura.

Requirement 1.5: THE sistema SHALL incluir siempre `proxima_apertura`
(timestamp ISO 8601 en Lima de la próxima apertura a las 17:00).

Requirement 8.6: THE sistema SHALL calcular `proxima_apertura` como el
próximo instante en que la hora local sea 17:00:00; si `ahora` es antes
de las 17:00 del mismo día, `proxima_apertura` es ese mismo día; en
cualquier otro caso es el día siguiente.
"""

from datetime import datetime, timedelta, timezone

import pytest

try:
    from zoneinfo import ZoneInfo
    LIMA_TZ = ZoneInfo("America/Lima")
except Exception:
    LIMA_TZ = timezone(timedelta(hours=-5))

from src.estado import calcular_estado


def _lima(year: int, month: int, day: int, hour: int, minute: int, second: int = 0) -> datetime:
    """Construye un datetime en zona horaria de Lima."""
    return datetime(year, month, day, hour, minute, second, tzinfo=LIMA_TZ)


def _parse_proxima(resultado: dict) -> datetime:
    """Parsea el campo proxima_apertura del resultado como datetime."""
    return datetime.fromisoformat(resultado["proxima_apertura"])


# ── Regla 1: antes de las 17:00 → hoy a las 17:00 ───────────────────────────

class TestProximaAperturaHoy:
    """Cuando ahora es antes de las 17:00, proxima_apertura es hoy a las 17:00."""

    def test_madrugada_proxima_apertura_es_hoy(self):
        """02:00 → próxima apertura es el mismo día a las 17:00."""
        ahora = _lima(2026, 6, 16, 2, 0, 0)
        resultado = calcular_estado(ahora)
        proxima = _parse_proxima(resultado)
        assert proxima.hour == 17
        assert proxima.minute == 0
        assert proxima.second == 0
        # Mismo día que ahora
        assert proxima.year == 2026
        assert proxima.month == 6
        assert proxima.day == 16

    def test_manana_sin_basura_proxima_es_hoy(self):
        """10:00 → próxima apertura es el mismo día a las 17:00."""
        ahora = _lima(2026, 12, 14, 10, 0, 0)
        resultado = calcular_estado(ahora)
        proxima = _parse_proxima(resultado)
        assert proxima.year == 2026
        assert proxima.month == 12
        assert proxima.day == 14
        assert proxima.hour == 17

    def test_segundos_antes_de_abrir_proxima_es_hoy(self):
        """16:59:59 → próxima apertura es ese mismo día a las 17:00."""
        ahora = _lima(2026, 6, 15, 16, 59, 59)
        resultado = calcular_estado(ahora)
        proxima = _parse_proxima(resultado)
        assert proxima.year == 2026
        assert proxima.month == 6
        assert proxima.day == 15
        assert proxima.hour == 17


# ── Regla 2: a las 17:00 o después → mañana a las 17:00 ─────────────────────

class TestProximaAperturaManana:
    """Cuando ahora es 17:00 o posterior, proxima_apertura es mañana a las 17:00."""

    def test_17_00_exacto_proxima_apertura_es_manana(self):
        """17:00:00 — la franja acaba de abrir; proxima ya es mañana."""
        ahora = _lima(2026, 6, 15, 17, 0, 0)
        resultado = calcular_estado(ahora)
        proxima = _parse_proxima(resultado)
        assert proxima.year == 2026
        assert proxima.month == 6
        assert proxima.day == 16   # día siguiente
        assert proxima.hour == 17

    def test_franja_saque_18_00_proxima_es_manana(self):
        """18:00 (dentro de la franja de saque) → proxima apertura es mañana."""
        ahora = _lima(2026, 6, 15, 18, 0, 0)
        resultado = calcular_estado(ahora)
        proxima = _parse_proxima(resultado)
        assert proxima.day == 16
        assert proxima.hour == 17

    def test_franja_camion_21_00_proxima_es_manana(self):
        """21:00 (camión en ruta) → proxima apertura es mañana."""
        ahora = _lima(2026, 6, 15, 21, 0, 0)
        resultado = calcular_estado(ahora)
        proxima = _parse_proxima(resultado)
        assert proxima.day == 16
        assert proxima.hour == 17

    def test_medianoche_proxima_es_manana(self):
        """00:00 del día 16 → próxima apertura es el día 16 a las 17:00 (mismo día
        calendario de la madrugada, que es «mañana» respecto al día 15)."""
        ahora = _lima(2026, 6, 16, 0, 0, 0)
        resultado = calcular_estado(ahora)
        proxima = _parse_proxima(resultado)
        # 00:00 < 17:00 → proxima_apertura es hoy (16 jun) a las 17:00
        assert proxima.day == 16
        assert proxima.hour == 17

    def test_19_59_59_todavia_en_franja_saque_proxima_es_manana(self):
        """19:59:59 (fin de la franja de saque) → proxima apertura ya es mañana."""
        ahora = _lima(2026, 6, 15, 19, 59, 59)
        resultado = calcular_estado(ahora)
        proxima = _parse_proxima(resultado)
        assert proxima.day == 16
        assert proxima.hour == 17


# ── Semántica: proxima_apertura siempre posterior a ahora ────────────────────

class TestProximaAperturaEsPosterior:
    """proxima_apertura siempre cae después del instante `ahora`."""

    @pytest.mark.parametrize("hour,minute,second", [
        (0, 0, 0), (2, 0, 0), (10, 30, 0), (16, 59, 59),
        (17, 0, 0), (18, 0, 0), (19, 59, 59),
        (20, 0, 0), (21, 0, 0), (23, 59, 59),
    ])
    def test_proxima_siempre_posterior_a_ahora(self, hour, minute, second):
        ahora = _lima(2026, 6, 15, hour, minute, second)
        resultado = calcular_estado(ahora)
        proxima = _parse_proxima(resultado)
        assert proxima > ahora.replace(tzinfo=None).astimezone(LIMA_TZ) or proxima.tzinfo is not None
        # Comparar con offset explícito
        ahora_aware = ahora.astimezone(LIMA_TZ)
        proxima_aware = proxima.astimezone(LIMA_TZ) if proxima.tzinfo else proxima.replace(tzinfo=LIMA_TZ)
        assert proxima_aware > ahora_aware, (
            f"proxima_apertura {proxima_aware} no es posterior a ahora {ahora_aware}"
        )


# ── Hora exacta siempre 17:00:00 ─────────────────────────────────────────────

class TestProximaAperturaHoraExacta:
    """proxima_apertura siempre tiene hora 17:00:00, sin importar cuándo se pida."""

    @pytest.mark.parametrize("hour,minute", [
        (0, 0), (2, 0), (8, 30), (16, 59),
        (17, 0), (18, 0), (20, 0), (23, 59),
    ])
    def test_hora_siempre_17_00(self, hour, minute):
        ahora = _lima(2026, 6, 15, hour, minute)
        resultado = calcular_estado(ahora)
        proxima = _parse_proxima(resultado)
        proxima_lima = proxima.astimezone(LIMA_TZ) if proxima.tzinfo else proxima
        assert proxima_lima.hour == 17
        assert proxima_lima.minute == 0
        assert proxima_lima.second == 0


# ── Formato ISO 8601 ──────────────────────────────────────────────────────────

class TestProximaAperturaFormato:
    """proxima_apertura es un string ISO 8601 parseable."""

    def test_es_string_iso8601(self):
        ahora = _lima(2026, 6, 15, 10, 0, 0)
        resultado = calcular_estado(ahora)
        pa = resultado["proxima_apertura"]
        assert isinstance(pa, str)
        # Debe ser parseable como datetime
        parsed = datetime.fromisoformat(pa)
        assert isinstance(parsed, datetime)

    def test_contiene_offset_horario(self):
        """El string debe incluir información de zona horaria (-05:00)."""
        ahora = _lima(2026, 6, 15, 10, 0, 0)
        resultado = calcular_estado(ahora)
        pa = resultado["proxima_apertura"]
        # Debe terminar con offset o Z
        assert "+" in pa or "-05" in pa or "-04" in pa or pa.endswith("Z"), (
            f"proxima_apertura '{pa}' no contiene offset de zona horaria"
        )
