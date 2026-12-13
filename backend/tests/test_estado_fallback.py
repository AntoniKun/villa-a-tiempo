"""
Tests para task 2.6: fallback UTC−5 cuando zoneinfo no está disponible.

Requirement 1.1: WHEN el runtime de Lambda no provee zoneinfo/tzdata,
THE sistema SHALL usar un desfase fijo UTC−5 y seguir calculando
`puede_sacar`, `en_ruta_camion` y `proxima_apertura` correctamente.

Verificación: se construye un datetime con `timezone(timedelta(hours=-5))`
(exactamente el objeto que produce la rama except del fallback en estado.py)
y se pasa a `calcular_estado`. El resultado debe ser idéntico al obtenido
con ZoneInfo("America/Lima") para la misma hora local, ya que Lima no tiene
horario de verano (UTC−5 fijo todo el año).
"""

from datetime import datetime, timedelta, timezone

from src.estado import calcular_estado

# Zona horaria de fallback (misma lógica que la rama except en estado.py)
UTC_MINUS_5 = timezone(timedelta(hours=-5))


def _utc5(year: int, month: int, day: int, hour: int, minute: int, second: int = 0) -> datetime:
    """Construye un datetime con el offset fijo UTC−5 (el fallback)."""
    return datetime(year, month, day, hour, minute, second, tzinfo=UTC_MINUS_5)


# ── Franja de saque (17:00–19:59:59) ─────────────────────────────────────────

class TestFranjaDesakueFallback:
    """17:30 UTC-5 → franja de saque activa."""

    def test_puede_sacar_true_en_franja(self):
        resultado = calcular_estado(_utc5(2026, 6, 15, 17, 30))
        assert resultado["puede_sacar"] is True

    def test_en_ruta_camion_false_en_franja(self):
        resultado = calcular_estado(_utc5(2026, 6, 15, 17, 30))
        assert resultado["en_ruta_camion"] is False

    def test_borde_17_00_exacto(self):
        resultado = calcular_estado(_utc5(2026, 6, 15, 17, 0, 0))
        assert resultado["puede_sacar"] is True

    def test_borde_19_59_59_ultimo_segundo(self):
        resultado = calcular_estado(_utc5(2026, 6, 15, 19, 59, 59))
        assert resultado["puede_sacar"] is True


# ── Franja del camión (20:00–01:59:59) ───────────────────────────────────────

class TestFranjaCamionFallback:
    """21:00 UTC-5 → camión en ruta."""

    def test_en_ruta_camion_true_a_las_21(self):
        resultado = calcular_estado(_utc5(2026, 6, 15, 21, 0))
        assert resultado["en_ruta_camion"] is True

    def test_puede_sacar_false_a_las_21(self):
        resultado = calcular_estado(_utc5(2026, 6, 15, 21, 0))
        assert resultado["puede_sacar"] is False

    def test_borde_20_00_exacto(self):
        resultado = calcular_estado(_utc5(2026, 6, 15, 20, 0, 0))
        assert resultado["en_ruta_camion"] is True

    def test_madrugada_01_30_aun_en_ruta(self):
        """01:30 cruza la medianoche; sigue siendo franja del camión."""
        resultado = calcular_estado(_utc5(2026, 6, 16, 1, 30))
        assert resultado["en_ruta_camion"] is True
        assert resultado["puede_sacar"] is False


# ── Ventana cerrada (02:00–16:59:59) ─────────────────────────────────────────

class TestVentanaCerradaFallback:
    """10:00 UTC-5 → ambos flags False."""

    def test_ambos_false_a_las_10(self):
        resultado = calcular_estado(_utc5(2026, 6, 15, 10, 0))
        assert resultado["puede_sacar"] is False
        assert resultado["en_ruta_camion"] is False

    def test_borde_02_00_ya_cerrado(self):
        resultado = calcular_estado(_utc5(2026, 6, 16, 2, 0, 0))
        assert resultado["puede_sacar"] is False
        assert resultado["en_ruta_camion"] is False

    def test_borde_16_59_59_antes_de_abrir(self):
        resultado = calcular_estado(_utc5(2026, 6, 15, 16, 59, 59))
        assert resultado["puede_sacar"] is False
        assert resultado["en_ruta_camion"] is False


# ── Claves requeridas y tipos ─────────────────────────────────────────────────

class TestEstructuraRespuestaFallback:
    """El dict devuelto contiene todas las claves requeridas con el tipo correcto."""

    CLAVES_REQUERIDAS = {
        "puede_sacar", "en_ruta_camion", "mensaje",
        "franja", "servicio", "proxima_apertura", "articulo", "vigencia",
    }

    def test_todas_las_claves_presentes(self):
        resultado = calcular_estado(_utc5(2026, 6, 15, 17, 30))
        assert self.CLAVES_REQUERIDAS.issubset(resultado.keys())

    def test_proxima_apertura_es_string_iso(self):
        resultado = calcular_estado(_utc5(2026, 6, 15, 10, 0))
        pa = resultado["proxima_apertura"]
        assert isinstance(pa, str)
        # Debe parsear como ISO 8601 sin error
        datetime.fromisoformat(pa)

    def test_proxima_apertura_es_las_17_hoy_si_antes_de_franja(self):
        """A las 10:00, proxima_apertura debe apuntar al mismo día a las 17:00."""
        resultado = calcular_estado(_utc5(2026, 6, 15, 10, 0))
        pa = datetime.fromisoformat(resultado["proxima_apertura"])
        assert pa.hour == 17
        assert pa.minute == 0
        assert pa.day == 15

    def test_proxima_apertura_es_manana_si_ya_paso_franja(self):
        """A las 21:00, proxima_apertura debe apuntar al día siguiente a las 17:00."""
        resultado = calcular_estado(_utc5(2026, 6, 15, 21, 0))
        pa = datetime.fromisoformat(resultado["proxima_apertura"])
        assert pa.hour == 17
        assert pa.day == 16

    def test_franja_saque_correcta(self):
        resultado = calcular_estado(_utc5(2026, 6, 15, 17, 30))
        assert resultado["franja"] == {"inicio": "17:00", "fin": "20:00"}

    def test_servicio_camion_correcto(self):
        resultado = calcular_estado(_utc5(2026, 6, 15, 17, 30))
        assert resultado["servicio"] == {"inicio": "20:00", "fin": "02:00"}

    def test_articulo_es_14(self):
        resultado = calcular_estado(_utc5(2026, 6, 15, 17, 30))
        assert resultado["articulo"] == "14"

    def test_flags_son_bool(self):
        resultado = calcular_estado(_utc5(2026, 6, 15, 17, 30))
        assert isinstance(resultado["puede_sacar"], bool)
        assert isinstance(resultado["en_ruta_camion"], bool)
