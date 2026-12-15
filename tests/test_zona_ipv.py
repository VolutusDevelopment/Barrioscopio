"""El Índice de Precios de Vivienda del Banco Central por zona (#164): zonas, variaciones y lectura de la BDE."""
from __future__ import annotations

import pytest

from hif.zona import avisos, ipv
from scripts import precargar_ipv


@pytest.mark.parametrize("comuna, zona", [
    ("Ñuñoa", "RM Oriente"), ("Santiago", "RM Centro"), ("Maipú", "RM Poniente"), ("Puente Alto", "RM Sur"),
    ("Quilicura", "Región Metropolitana"),   # de la RM, pero el anexo no la nombra
    ("Arica", "Zona Norte"), ("Valparaíso", "Zona Centro"), ("Chillán", "Zona Centro"), ("Punta Arenas", "Zona Sur"),
    ("Comuna que no existe", None),
])
def test_zona_de(comuna, zona):
    assert ipv.zona_de(comuna) == zona


def test_todas_las_comunas_tienen_zona():
    assert all(ipv.zona_de(n) for _, n in ipv._cuts().values())


def test_tendencia_usa_la_serie_por_tipo_si_la_zona_la_tiene():
    r = ipv.tendencia("Ñuñoa", "departamento")
    assert r["serie"] == "RM Oriente Dptos" and r["alcance"] == "zona" and r["certeza"] == "oficial"
    assert ipv.tendencia("Ñuñoa", "")["serie"] == "RM Oriente"
    assert ipv.tendencia("Temuco", "casa")["serie"] == "Zona Sur"


def test_variaciones_calzan_con_la_serie():
    r = ipv.tendencia("Temuco")
    serie = ipv._datos()["series"]["Zona Sur"]
    assert r["valor"] == serie[-1]
    assert r["var_1_anio_pct"] == round((serie[-1] / serie[-5] - 1) * 100, 1)
    assert r["periodo"] == ipv._datos()["periodos"][-1] and len(r["historia"]) == 40
    assert "Banco Central" in r["texto"] and "Zona Sur" in r["texto"]


def test_sin_zona_usa_la_serie_nacional_y_lo_dice():
    r = ipv.tendencia("Comuna que no existe", "casa")
    assert r["serie"] == "IPV Casas" and r["alcance"] == "nacional" and "no publica una serie" in r["texto"]


def test_sin_archivo_no_lanza(monkeypatch):
    monkeypatch.setattr(ipv, "_datos", lambda: {})
    assert ipv.tendencia("Ñuñoa") is None and not ipv.disponible()


def test_una_serie_con_huecos_al_final_usa_el_ultimo_dato(monkeypatch):
    monkeypatch.setattr(ipv, "_datos", lambda: {"periodos": ["2025-T1", "2025-T2", "2025-T3"],
                                                "series": {"Zona Sur": [100.0, 110.0, None]}, "fuente": {}})
    r = ipv.tendencia("Temuco")
    assert r["periodo"] == "2025-T2" and r["valor"] == 110.0 and r["var_1_anio_pct"] is None


def test_la_estimacion_de_precio_trae_el_ipv(monkeypatch):
    avisos._cache.clear()
    monkeypatch.setattr(avisos, "disponible", lambda: False)
    r = avisos.estimar("Temuco")
    assert r["ipv"]["serie"] == "Zona Sur" and "Banco Central" in r["texto"]


BDE = """<table><tr><th></th><th>Serie</th><th>I.2025</th><th>II.2025</th><th>III.2025</th></tr>
<tr><td></td><td>Zona Norte</td><td>190,5</td><td>1.200,0</td><td></td></tr>
<tr><td></td><td>IPV Casas Nuevas</td><td></td><td></td><td></td></tr></table>"""


def test_leer_cuadro_de_la_bde():
    periodos, series = precargar_ipv.leer_cuadro(BDE)
    assert periodos == ["2025-T1", "2025-T2", "2025-T3"]
    assert series == {"Zona Norte": [190.5, 1200.0, None]}   # la serie vacía no entra


def test_leer_cuadro_sin_tabla_avisa():
    with pytest.raises(ValueError):
        precargar_ipv.leer_cuadro("<html>Incapsula</html>")
