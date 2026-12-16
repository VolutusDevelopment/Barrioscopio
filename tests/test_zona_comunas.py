"""Comunas comparadas en el globo (#128): data/comunas/ precargado, hif/zona/comunas.py y GET /api/comunas. Sin red."""
import pytest
from starlette.testclient import TestClient

from hif.zona import cercanos, comunas, indice


def test_la_region_de_mejillones_trae_sus_nueve_comunas_con_limite_y_datos():
    m = comunas.mapa(comuna="Mejillones")
    assert m["disponible"] and m["region"] == "02" and m["region_nombre"] == "Antofagasta"
    feats = m["geojson"]["features"]
    assert len(feats) == 9 and {f["geometry"]["type"] for f in feats} <= {"Polygon", "MultiPolygon"}
    mej = next(f["properties"] for f in feats if f["properties"]["comuna"] == "Mejillones")
    assert mej["cut"] == "02102" and mej["valores"]["delitos"] > 0
    assert 0 <= mej["percentiles"]["delitos"] <= 100 and 0 <= mej["rangos"]["seguridad"] <= 100
    assert mej["lugar"] and mej["de"] == 346


def test_todo_chile_y_region_por_codigo():
    todas = comunas.mapa(region="todas")
    assert todas["region"] == "todas" and todas["region_nombre"] == "Todo Chile"
    assert len(todas["geojson"]["features"]) >= 340
    rm = comunas.mapa(region="13")
    assert rm["region_nombre"].startswith("Metropolitana") and len(rm["geojson"]["features"]) == 52
    assert comunas.mapa(region="99")["disponible"] is False


def test_cada_indicador_que_se_ofrece_trae_fuente_y_fecha():
    inds = comunas.indicadores()
    assert inds[0]["id"] == "puntaje" and any(i["id"] == "dim:seguridad" for i in inds)
    for i in inds:
        if i["tipo"] == "indicador":
            assert i["fuente"] and i["fecha"] and i["unidad"]
    delitos = next(i for i in inds if i["id"] == "delitos")
    assert "denuncias" in delitos["advertencia"]


def test_los_rangos_van_de_0_a_100_y_mas_es_mejor():
    m = comunas.mapa(region="13")
    for f in m["geojson"]["features"]:
        for v in f["properties"]["rangos"].values():
            assert 0 <= v <= 100
    # en seguridad, la comuna con menos casos policiales por habitante de la región queda más arriba
    con_dato = [f["properties"] for f in m["geojson"]["features"] if f["properties"]["valores"]["delitos"]]
    menos = min(con_dato, key=lambda p: p["valores"]["delitos"])
    mas = max(con_dato, key=lambda p: p["valores"]["delitos"])
    assert menos["percentiles"]["delitos"] > mas["percentiles"]["delitos"]


def test_sin_precarga_dice_que_no_esta(monkeypatch, tmp_path):
    monkeypatch.setattr(comunas, "CARPETA", tmp_path)
    comunas._indice.cache_clear()
    try:
        m = comunas.mapa(comuna="Mejillones")
        assert m["disponible"] is False and "precargar_comunas" in m["motivo"]
    finally:
        comunas._indice.cache_clear()


def test_ruta_api_comunas():
    from hif.zona import api
    r = TestClient(api.app).get("/api/comunas", params={"comuna": "Mejillones"})
    assert r.status_code == 200 and r.json()["region"] == "02"


def test_una_base_que_falta_es_sin_dato_y_no_cero(monkeypatch):
    """Sin data/nacional/escuelas.csv (el MINEDUC respondió 429), los colegios quedan sin dato, no en 0."""
    real = cercanos.tabla

    def sin_escuelas(nombre):
        return () if nombre == "escuelas" else real(nombre)

    monkeypatch.setattr(cercanos, "tabla", sin_escuelas)
    indice.valores.cache_clear()
    try:
        v = indice.valores()
        if not v:
            pytest.skip("Sin data/nacional/: el índice no se puede calcular en esta máquina")
        assert all(x["colegios"] is None for x in v.values())
    finally:
        indice.valores.cache_clear()


def test_contorno_de_la_region_solo_cuando_se_compara_una():
    """El globo dibuja una línea gruesa alrededor de la región que se compara (data/comunas/contornos.json). En todo
    Chile no va: son dieciséis contornos y cientos de islas."""
    una = comunas.mapa(region="13")
    assert una["disponible"] and len(una["contornos"]) >= 1
    for anillo in una["contornos"]:
        assert len(anillo) >= 4 and anillo[0] == anillo[-1], "cada anillo cierra donde empezó"
        assert all(-76 < lon < -66 and -56 < lat < -17 for lon, lat in anillo)
    # la región de una comuna es la misma que pedirla por código
    assert comunas.mapa(comuna="Santiago")["contornos"] == una["contornos"]
    assert comunas.mapa(region="todas")["contornos"] == []


def test_hay_contorno_para_las_16_regiones():
    assert {r["cut_reg"] for r in comunas.regiones()} == set(comunas._contornos())


def test_proyectos_de_una_comuna_por_anio_de_ingreso_al_seia():
    from hif.zona import api
    r = TestClient(api.app).get("/api/comunas/proyectos", params={"cut": "05602"}).json()
    assert r["disponible"] and r["comuna"] == "Algarrobo"
    assert r["total"] == sum(r["por_anio"].values()) + r["sin_fecha"] > 0
    assert all(len(a) == 4 and a.isdigit() and n > 0 for a, n in r["por_anio"].items())
    assert list(r["por_anio"]) == sorted(r["por_anio"])
    assert comunas.proyectos_por_anio("99999")["disponible"] is False
    assert comunas.proyectos_por_anio("")["disponible"] is False


def _luz_falsa(tmp_path, monkeypatch, anios=(2016, 2024)):
    """Una carpeta de precarga con la luz de dos años, sin red ni la corrida completa."""
    import json as _json
    from hif.zona import recursos
    carpeta = tmp_path / "algarrobo"
    carpeta.mkdir()
    import shutil
    for archivo in ("seia_proyectos.json", "resumen.json"):  # los proyectos de verdad, para la fila del SEIA
        shutil.copy(recursos.LENTES_DIR / "algarrobo" / archivo, carpeta / archivo)
    serie = {str(a): {"comuna": 1.5 + i, "region": 1.0, "noches": 12} for i, a in enumerate(anios)}
    (carpeta / "luz_anios.json").write_text(_json.dumps({"fuente": "NASA", "unidad": "nW/cm²/sr", "certeza": "≈",
                                                        "anios": serie, "nota": "calibración"}), encoding="utf-8")
    for a in anios:
        (carpeta / f"luz_{a}.png").write_bytes(b"\x89PNG")
        (carpeta / f"luz_{a}.json").write_text(_json.dumps({"rectangulo": {"oeste": -72, "sur": -34, "este": -71,
                                                                           "norte": -33}, "unidad": "u", "tope": 38.2,
                                                           "rampa": []}), encoding="utf-8")
    monkeypatch.setattr(recursos, "LENTES_DIR", tmp_path)


def test_luz_por_anio_trae_la_serie_y_la_imagen_del_anio(tmp_path, monkeypatch):
    from hif.zona import api
    _luz_falsa(tmp_path, monkeypatch)
    r = TestClient(api.app).get("/api/comunas/luz", params={"cut": "05602"}).json()
    assert r["disponible"] and list(r["anios"]) == ["2016", "2024"] and r["certeza"] == "≈" and "imagen" not in r
    con = comunas.luz_por_anio("05602", 2024)["imagen"]
    assert con["anio"] == 2024 and con["url"].startswith("data:image/png;base64,") and con["oeste"] == -72
    falta = comunas.luz_por_anio("05602", 2013)
    assert falta["imagen"] is None and "2013" in falta["motivo"]
    assert comunas.luz_por_anio("99999")["disponible"] is False


def test_luz_por_anio_desde_un_punto():
    from hif.zona import api
    r = TestClient(api.app).get("/api/comunas/luz", params={"lat": -33.3587, "lon": -71.6525}).json()
    assert r.get("cut", "05602") == "05602"  # Algarrobo; sin la serie precargada responde disponible: false


def test_anio_contra_anio_usa_el_censo_mas_cercano_y_acumula_proyectos(tmp_path, monkeypatch):
    from hif.zona import api
    proy = comunas.proyectos_por_anio("05602")
    _luz_falsa(tmp_path, monkeypatch)
    r = TestClient(api.app).get("/api/comunas/anios", params={"cut": "05602", "antes": 2016, "despues": 2024}).json()
    filas = {f["id"]: f for f in r["filas"]}
    assert r["anios"] == [2016, 2024] and "no del año de cada foto" in r["aviso"]
    assert filas["personas"]["detalle"] == ["Censo 2017", "Censo 2024"]
    assert filas["personas"]["valores"][0] > 10000 and filas["personas"]["valores"][1] > 10000
    esperado = [sum(n for a, n in proy["por_anio"].items() if int(a) <= y) for y in (2016, 2024)]
    assert filas["proyectos"]["valores"] == esperado
    assert filas["luz"]["valores"] == [1.5, 2.5] and filas["luz"]["certeza"] == "≈"
    mismo = comunas.anio_contra_anio("05602", 2019, 2020)
    assert {f["id"]: f for f in mismo["filas"]}["personas"]["detalle"] == ["Censo 2017", "Censo 2017"]
    assert "mismo censo" in {f["id"]: f for f in mismo["filas"]}["personas"]["nota"]
    assert comunas.anio_contra_anio("05602", 2013, 2014)["filas"][2]["valores"] == [None, None]  # sin dato, la fila queda
    assert comunas.anio_contra_anio("99999", 2018, 2024)["disponible"] is False
    assert TestClient(api.app).get("/api/comunas/anios", params={"cut": "05602"}).status_code == 400


def test_anio_contra_anio_suma_inscritos_matricula_vacantes_y_casos_policiales(monkeypatch):
    # #237, #238 y #239: una fila por serie de data/comunas/series.json, None si el año no tiene dato
    falsas = {"inscritos": {"fuente": "FONASA", "valores": {"05602": {"2016": 9000, "2024": 11000}}},
              "matricula": {"fuente": "MINEDUC", "valores": {"05602": {"2016": 2100, "2024": 2400}}},
              "vacantes_sae": {"fuente": "SAE", "valores": {"05602": {"2024": 300}}},
              "casos_policiales": {"fuente": "CEAD", "valores": {"05602": {"2016": 12000.5, "2024": 15371.2}}}}
    monkeypatch.setattr(comunas, "_series", lambda: falsas)
    filas = {f["id"]: f for f in comunas.anio_contra_anio("05602", 2016, 2024)["filas"]}
    assert filas["inscritos"]["nombre"] == "Inscritos en consultorios de la comuna"
    assert filas["inscritos"]["valores"] == [9000, 11000] and filas["inscritos"]["fuente"] == "FONASA"
    assert filas["matricula"]["valores"] == [2100, 2400]
    assert filas["vacantes_sae"]["valores"] == [None, 300]  # el SAE empieza en 2016: sin dato, la fila queda
    assert filas["casos_policiales"]["valores"] == [12000.5, 15371.2]
    assert filas["casos_policiales"]["decimales"] == 1 and "no se denuncia" in filas["casos_policiales"]["nota"]
    assert {f["id"] for f in comunas.anio_contra_anio("05602", 2001, 2002)["filas"]} >= set(falsas)
    monkeypatch.setattr(comunas, "_series", lambda: {})
    assert "inscritos" not in {f["id"] for f in comunas.anio_contra_anio("05602", 2016, 2024)["filas"]}


def test_series_precargadas_cubren_las_comunas():
    series = comunas._series()
    for nombre in ("inscritos", "matricula", "vacantes_sae", "casos_policiales"):
        assert len(series[nombre]["valores"]) >= 340, nombre
    assert series["inscritos"]["valores"]["05602"]["2024"] > 1000
    assert series["casos_policiales"]["valores"]["05602"]["2024"] == 15371.2  # la tabla del CEAD para Algarrobo
