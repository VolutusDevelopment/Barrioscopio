"""Precio estimado de la vivienda desde avisos publicados (#164): leer avisos, resumir y comparar con la referencia."""
from __future__ import annotations

from datetime import date

import pytest

from hif.zona import avisos

PORTAL = """Casas en venta en Ñuñoa
**UF 8.900**
3 dormitorios · 2 baños · 120 m² útiles
**UF 12.500,5**
4 dorms · 180 m2 totales
Departamento 5.200 UF, 65 mt2, 2 habitaciones. Gasto común UF 3. Llamar +56 9 1234 5678"""


def test_lee_precio_superficie_y_dormitorios():
    leidos = avisos.leer(PORTAL)
    assert [(a["precio"], a["m2"], a["dormitorios"]) for a in leidos] == [
        (8900.0, 120.0, 3), (12500.5, 180.0, 4), (5200.0, 65.0, 2)]
    assert leidos[0]["precio_m2"] == pytest.approx(74.17)
    assert "UF 8.900" in leidos[0]["fragmento"]  # el fragmento es literal


def test_superficie_antes_del_precio_no_se_cruza_con_el_vecino():
    texto = "120 m² · 3 dorm\nUF 8.900\n\n90 m² · 2 dorm\nUF 6.100\nCasas desde UF 2.000"
    assert [(a["precio"], a["m2"]) for a in avisos.leer(texto)] == [(8900.0, 120.0), (6100.0, 90.0)]


def test_arriendo_en_pesos_sin_gasto_comun():
    leidos = avisos.leer("Arriendo depto $ 650.000 al mes, 55 m2, 2 dormitorios. Gasto común $ 80.000", "arriendo")
    assert [(a["precio"], a["moneda"], a["m2"]) for a in leidos] == [(650000.0, "CLP", 55.0)]


def test_descarta_cifras_fuera_de_rango():
    assert avisos.leer("UF 12 de reserva. Rol 1234-5 UF 999.999.999") == []


def test_portal_de():
    assert avisos.portal_de("https://www.portalinmobiliario.com/venta/casa/nunoa") == "Portal Inmobiliario"
    assert avisos.portal_de("https://casa.mercadolibre.cl/MLC-1") == "Mercado Libre"
    assert avisos.portal_de("https://otro.cl/x") == "otro.cl"


@pytest.mark.parametrize("pregunta, esperado", [
    ("¿Cuánto vale una casa en Ñuñoa?", {"operacion": "venta", "tipo": "casa"}),
    ("precio de arriendo de un depa en Maipú", {"operacion": "arriendo", "tipo": "departamento"}),
    ("¿Hay plusvalía en La Florida?", {"operacion": "venta", "tipo": "casa"}),
    ("¿Qué proyectos vienen a Mejillones?", None),
    ("¿Cuánto cuesta el pasaje del metro?", None),
    ("¿Me hacen la tasación de mi casa?", None),
])
def test_detectar(pregunta, esperado):
    assert avisos.detectar(pregunta) == esperado


def test_resumen_y_variacion_frente_a_la_referencia():
    lista = [{"precio": p, "precio_m2": p / 100} for p in (5000, 6000, 7000, 8000, 9000)]
    r = avisos.resumir(lista, {"mediana_m2": 50.0})
    assert r["mediana"] == 7000 and r["p25"] == 6000 and r["p75"] == 8000
    assert r["mediana_m2"] == 70 and r["variacion_pct"] == 40.0


def test_pocos_avisos_no_estima():
    r = avisos.resumir([{"precio": 5000, "precio_m2": 50}], {"mediana_m2": 50.0})
    assert not r["suficientes"] and "mediana" not in r and "variacion_pct" not in r


def test_estimar_con_busqueda_falsa(monkeypatch):
    avisos._cache.clear()
    monkeypatch.setattr(avisos, "disponible", lambda: True)
    filas = [{"url": "https://www.portalinmobiliario.com/venta/casa/nunoa", "title": "Casas en venta Ñuñoa",
              "markdown": "\n".join(f"UF {p}.000\n3 dormitorios · {m} m² útiles" for p, m in
                                    ((7, 100), (8, 110), (9, 120), (10, 130), (11, 140), (12, 150)))},
             {"url": "https://www.facebook.com/x", "title": "nada", "markdown": "sin precio"}]
    monkeypatch.setattr(avisos, "_buscar", lambda q: filas)
    r = avisos.estimar("Ñuñoa", hoy=date(2026, 12, 15))
    assert r["certeza"] == "aproximado" and r["resumen"]["avisos"] == 6
    assert r["portales"] == ["Portal Inmobiliario"]
    assert r["resumen"]["mediana"] == 9500
    assert r["referencia"] and "variacion_pct" in r["resumen"]  # Ñuñoa tiene Índice Aguila en precios.json
    assert "Índice Aguila" in r["texto"] and any("Facebook" in a for a in r["advertencias"])
    # la misma búsqueda no se paga dos veces
    monkeypatch.setattr(avisos, "_buscar", lambda q: pytest.fail("no debía buscar de nuevo"))
    assert avisos.estimar("Ñuñoa") is r


def test_sin_firecrawl_solo_la_referencia(monkeypatch):
    avisos._cache.clear()
    monkeypatch.setattr(avisos, "disponible", lambda: False)
    r = avisos.estimar("Ñuñoa", operacion="arriendo", tipo="departamento")
    assert r["avisos"] == [] and r["resumen"]["avisos"] == 0
    assert any("no está disponible" in a for a in r["advertencias"])
