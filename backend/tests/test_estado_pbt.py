"""
test_estado_pbt.py — Property-Based Tests (Hypothesis) para estado.py.

**Validates: Requirements 1.2, 8.3**

Property 1: Para cualquier datetime t con hora en [17:00:00, 19:59:59]
(America/Lima), calcular_estado(t)["puede_sacar"] es siempre True.
"""

from datetime import datetime
from zoneinfo import ZoneInfo

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from src.estado import calcular_estado

LIMA_TZ = ZoneInfo("America/Lima")


# ---------------------------------------------------------------------------
# Property 1 — franja de saque: 17:00–19:59:59 → puede_sacar siempre True
# ---------------------------------------------------------------------------

@given(
    st.datetimes(
        min_value=datetime(2020, 1, 1),
        max_value=datetime(2030, 12, 31),
        timezones=st.just(LIMA_TZ),
    ).filter(lambda dt: 17 <= dt.hour <= 19)
)
@settings(max_examples=100)
def test_property1_franja_saque_puede_sacar_true(dt):
    """
    **Validates: Requirements 1.2, 8.3**

    Para todo datetime con hora en [17, 19] (America/Lima),
    puede_sacar debe ser True y en_ruta_camion debe ser False.
    """
    resultado = calcular_estado(dt)

    assert resultado["puede_sacar"] is True, (
        f"puede_sacar debería ser True a las {dt.time()} (Lima), "
        f"obtenido: {resultado['puede_sacar']}"
    )
    assert resultado["en_ruta_camion"] is False, (
        f"en_ruta_camion debería ser False a las {dt.time()} (Lima), "
        f"obtenido: {resultado['en_ruta_camion']}"
    )


# ---------------------------------------------------------------------------
# Property 2 — franja del camión: en_ruta_camion siempre True
# ---------------------------------------------------------------------------
# **Validates: Requirements 1.3, 8.4**
#
# La franja del camión cruza la medianoche: 20:00–23:59:59 (misma noche)
# y 00:00–01:59:59 (madrugada siguiente). En ambos sub-rangos,
# `en_ruta_camion` debe ser True y `puede_sacar` debe ser False.


@given(
    st.datetimes(
        min_value=datetime(2020, 1, 1),
        max_value=datetime(2030, 12, 31),
        timezones=st.just(LIMA_TZ),
    ).filter(lambda dt: 20 <= dt.hour <= 23)
)
@settings(max_examples=100)
def test_property2a_camion_misma_noche_en_ruta_true(dt):
    """
    **Validates: Requirements 1.3, 8.4**

    Para todo datetime con hora en [20, 23] (America/Lima),
    en_ruta_camion debe ser True y puede_sacar debe ser False.
    """
    resultado = calcular_estado(dt)

    assert resultado["en_ruta_camion"] is True, (
        f"en_ruta_camion debería ser True a las {dt.time()} (Lima), "
        f"obtenido: {resultado['en_ruta_camion']}"
    )
    assert resultado["puede_sacar"] is False, (
        f"puede_sacar debería ser False a las {dt.time()} (Lima), "
        f"obtenido: {resultado['puede_sacar']}"
    )


@given(
    st.datetimes(
        min_value=datetime(2020, 1, 1),
        max_value=datetime(2030, 12, 31),
        timezones=st.just(LIMA_TZ),
    ).filter(lambda dt: dt.hour == 0 or dt.hour == 1)
)
@settings(max_examples=100)
def test_property2b_camion_madrugada_en_ruta_true(dt):
    """
    **Validates: Requirements 1.3, 8.4**

    Para todo datetime con hora en [00, 01] (America/Lima),
    en_ruta_camion debe ser True y puede_sacar debe ser False.
    El filtro asegura 00:00–01:59:59; la hora 02:00 está excluida
    porque el camión ya no está en ruta a las 02:00:00.
    """
    resultado = calcular_estado(dt)

    assert resultado["en_ruta_camion"] is True, (
        f"en_ruta_camion debería ser True a las {dt.time()} (Lima), "
        f"obtenido: {resultado['en_ruta_camion']}"
    )
    assert resultado["puede_sacar"] is False, (
        f"puede_sacar debería ser False a las {dt.time()} (Lima), "
        f"obtenido: {resultado['puede_sacar']}"
    )


# ---------------------------------------------------------------------------
# Property 3 — ventana cerrada: 02:00–16:59:59 → ambos flags False
# ---------------------------------------------------------------------------
# **Validates: Requirements 1.4, 8.5**
#
# Entre las 02:00:00 y las 16:59:59 (inclusive en ambos extremos),
# la ventana está cerrada: `puede_sacar` y `en_ruta_camion` deben ser False.


@given(
    st.datetimes(
        min_value=datetime(2020, 1, 1),
        max_value=datetime(2030, 12, 31),
        timezones=st.just(LIMA_TZ),
    ).filter(lambda dt: 2 <= dt.hour <= 16)
)
@settings(max_examples=100)
def test_property3_ventana_cerrada_ambos_flags_false(dt):
    """
    **Validates: Requirements 1.4, 8.5**

    Para todo datetime con hora en [02, 16] (America/Lima),
    puede_sacar debe ser False y en_ruta_camion debe ser False.

    El filtro `2 <= dt.hour <= 16` cubre 02:00:00–16:59:59.
    La hora 02:00 en punto queda incluida (el filtro acepta hour == 2
    para cualquier minuto/segundo) y la hora 17:00 queda excluida
    (hour == 16 cubre hasta 16:59:59, que es el último segundo antes
    de que abra la franja de saque).
    """
    resultado = calcular_estado(dt)

    assert resultado["puede_sacar"] is False, (
        f"puede_sacar debería ser False a las {dt.time()} (Lima), "
        f"obtenido: {resultado['puede_sacar']}"
    )
    assert resultado["en_ruta_camion"] is False, (
        f"en_ruta_camion debería ser False a las {dt.time()} (Lima), "
        f"obtenido: {resultado['en_ruta_camion']}"
    )


# ---------------------------------------------------------------------------
# Property 4 — campos estructurales siempre presentes
# ---------------------------------------------------------------------------
# **Validates: Requirements 1.5, 1.6, 8.1**
#
# Para cualquier datetime t con tzinfo, calcular_estado(t) devuelve un dict
# que contiene todas las claves estructurales requeridas por la API.

CLAVES_REQUERIDAS = {
    "puede_sacar",
    "en_ruta_camion",
    "mensaje",
    "franja",
    "servicio",
    "proxima_apertura",
    "articulo",
    "vigencia",
}


@given(
    st.datetimes(
        min_value=datetime(2020, 1, 1),
        max_value=datetime(2030, 12, 31),
        timezones=st.just(LIMA_TZ),
    )
)
@settings(max_examples=100)
def test_property4_campos_estructurales_siempre_presentes(dt):
    """
    **Validates: Requirements 1.5, 1.6, 8.1**

    Para todo datetime válido con tzinfo, calcular_estado(t) debe devolver
    un dict que contiene las 8 claves estructurales requeridas por la API:
    puede_sacar, en_ruta_camion, mensaje, franja, servicio,
    proxima_apertura, articulo, vigencia.
    """
    resultado = calcular_estado(dt)

    faltantes = CLAVES_REQUERIDAS - resultado.keys()
    assert not faltantes, (
        f"Faltan claves en el resultado para {dt.isoformat()}: {faltantes}"
    )


# ---------------------------------------------------------------------------
# Property 5 — proxima_apertura siempre a las 17:00 y estrictamente posterior a t
# ---------------------------------------------------------------------------
# **Validates: Requirements 1.5, 8.6**
#
# Para cualquier datetime t con tzinfo, proxima_apertura debe:
#   1. Tener hora local Lima igual a 17:00:00.
#   2. Ser estrictamente posterior a t.


@given(
    st.datetimes(
        min_value=datetime(2020, 1, 1),
        max_value=datetime(2030, 12, 31),
        timezones=st.just(LIMA_TZ),
    )
)
@settings(max_examples=100)
def test_property5_proxima_apertura_a_las_17_y_posterior(dt):
    """
    **Validates: Requirements 1.5, 8.6**

    Para todo datetime t con tzinfo, calcular_estado(t)["proxima_apertura"]
    debe cumplir:
      - La hora local en America/Lima es exactamente 17:00:00.
      - El instante es estrictamente posterior a t.
    """
    resultado = calcular_estado(dt)

    proxima_str = resultado["proxima_apertura"]
    proxima = datetime.fromisoformat(proxima_str).astimezone(LIMA_TZ)

    assert proxima.hour == 17 and proxima.minute == 0 and proxima.second == 0, (
        f"proxima_apertura debería ser las 17:00:00 Lima, "
        f"obtenido: {proxima.time()} para entrada {dt.isoformat()}"
    )

    # Comparar en la misma zona para evitar problemas de offset
    dt_aware = dt.astimezone(LIMA_TZ)
    assert proxima > dt_aware, (
        f"proxima_apertura ({proxima.isoformat()}) debería ser "
        f"estrictamente posterior a t ({dt_aware.isoformat()})"
    )
