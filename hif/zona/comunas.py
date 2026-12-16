"""Comunas comparadas (#128): el índice comparativo de las 346 comunas (hif/zona/indice.py, #119) sobre sus límites
oficiales, para pintarlas en el globo y ver cuáles están mejor y peor en cada indicador.

Lee solo lo precargado en data/comunas/ (scripts/precargar_comunas.py): la demo no sale a la red. Cada comuna trae el
valor y el percentil nacional (0 a 100, más es mejor) de cada indicador, el puntaje de cada dimensión y el lugar en el
país. Lo que no tiene dato va como None: el globo la pinta sin relleno y dice «sin dato».
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from hif.zona import cercanos, precios
from hif.zona.indice import DIMENSIONES, INDICADORES, _percentiles

CARPETA = Path(__file__).resolve().parents[2] / "data" / "comunas"

# Cómo se dice cada indicador en el globo: unidad corta del valor y, si aplica, la advertencia que lo acompaña.
UNIDADES = {"alcantarillado": "%", "agua_red": "%", "internet_fija": "%", "lena": "%",
            "delitos": "por 100 mil hab.", "violentos": "por 100 mil hab.", "mp25": "t/año por 10 mil hab.",
            "areas_verdes": "m²/hab.", "salud_aps": "por 10 mil hab.", "colegios": "por cada 100 de 5 a 17 años"}
FUENTE_DE = {"alcantarillado": "censo2024_comunas", "agua_red": "censo2024_comunas", "internet_fija": "censo2024_comunas",
             "lena": "censo2024_comunas", "delitos": "delitos_comunas", "violentos": "delitos_comunas",
             "mp25": "emisiones_retc", "areas_verdes": "areas_verdes_comunas", "salud_aps": "salud",
             "colegios": "escuelas"}
ADVERTENCIA_COLEGIOS = ("Cupos ocupados en los colegios de la comuna, no edificios. Puede pasar de 100: incluye párvulos y "
                        "adultos de esos colegios y alumnos que viven en otra comuna. La población de 5 a 17 años se "
                        "estima con los grupos de 5 años del Censo 2024.")
ADVERTENCIA_DELITOS = ("Casos policiales: denuncias y detenciones en flagrancia. Lo que no se denuncia no aparece, así "
                       "que una tasa más baja no prueba que haya menos delitos.")


@lru_cache(maxsize=1)
def _indice() -> dict[str, Any]:
    ruta = CARPETA / "indice.json"
    return json.loads(ruta.read_text(encoding="utf-8")) if ruta.is_file() else {}


@lru_cache(maxsize=32)
def _limites(cut_reg: str) -> tuple[dict[str, Any], ...]:
    ruta = CARPETA / "limites" / f"{cut_reg}.geojson"
    return tuple(json.loads(ruta.read_text(encoding="utf-8"))["features"]) if ruta.is_file() else ()


@lru_cache(maxsize=1)
def _contornos() -> dict[str, list[list[list[float]]]]:
    """El contorno exterior de cada región: {cut_reg: [anillo, …]} (scripts/precargar_contornos.py). Vacío si falta."""
    ruta = CARPETA / "contornos.json"
    return json.loads(ruta.read_text(encoding="utf-8")).get("regiones", {}) if ruta.is_file() else {}


@lru_cache(maxsize=1)
def _rangos() -> dict[str, dict[str, float]]:
    """Percentil nacional (0 a 100, más es mejor) del puntaje total y de cada dimensión. El puntaje es un promedio de
    percentiles y se amontona cerca de 50: para pintarlo se usa su posición entre las 346 comunas."""
    datos = _indice().get("comunas") or {}
    salida: dict[str, dict[str, float]] = {cut: {} for cut in datos}
    for clave in [*DIMENSIONES, "puntaje"]:
        serie = {cut: d["puntaje"] if clave == "puntaje" else (d.get("dimensiones") or {}).get(clave)
                 for cut, d in datos.items()}
        for cut, p in _percentiles({c: v for c, v in serie.items() if v is not None}, 1).items():
            salida[cut][clave] = p
    return salida


def disponible() -> bool:
    return bool(_indice().get("comunas"))


def regiones() -> list[dict[str, str]]:
    """Las regiones con límites precargados: [{cut_reg, region}], de norte a sur por código."""
    vistas: dict[str, str] = {}
    for c in (_indice().get("comunas") or {}).values():
        if c.get("cut_reg"):
            vistas.setdefault(c["cut_reg"], c["region"])
    return [{"cut_reg": k, "region": v} for k, v in sorted(vistas.items())]


def region_de(comuna: str) -> str:
    """Código de la región de una comuna («Mejillones» ▶ «02»); "" si no la conoce."""
    k = cercanos.clave(comuna)
    return next((c["cut_reg"] for c in (_indice().get("comunas") or {}).values()
                 if c.get("cut_reg") and cercanos.clave(c["comuna"]) == k), "")


def _fuente(ind: str) -> dict[str, str]:
    f = (_indice().get("fuentes") or {}).get(FUENTE_DE[ind]) or {}
    return {"fuente": f.get("fuente", ""), "url": f.get("url", ""), "fecha": f.get("fecha", "")}


def indicadores() -> list[dict[str, Any]]:
    """Lo que se puede pintar: el puntaje total, cada dimensión y cada indicador, con su fuente y fecha.

    Un indicador cuya base no se precargó (sin fuente) queda fuera: no hay nada que pintar."""
    salida: list[dict[str, Any]] = [{"id": "puntaje", "tipo": "total", "nombre": "Índice comparativo (todas las dimensiones)",
                                     "unidad": "puntaje de 0 a 100", "fuente": "Índice comparativo de comunas (#119)",
                                     "url": "", "fecha": _indice().get("generado", "")}]
    for dim, nombre in DIMENSIONES.items():
        salida.append({"id": f"dim:{dim}", "tipo": "dimension", "nombre": nombre, "unidad": "puntaje de 0 a 100",
                       "fuente": "Índice comparativo de comunas (#119)", "url": "",
                       "fecha": _indice().get("generado", ""),
                       "advertencia": ADVERTENCIA_DELITOS if dim == "seguridad" else ""})
    for ind, nombre, dim, sentido, _ in INDICADORES:
        f = _fuente(ind)
        if not f["fuente"]:
            continue
        salida.append({"id": ind, "tipo": "indicador", "nombre": nombre, "dimension": dim, "sentido": sentido,
                       "unidad": UNIDADES[ind], **f,
                       "advertencia": ADVERTENCIA_DELITOS if ind in ("delitos", "violentos")
                       else ADVERTENCIA_COLEGIOS if ind == "colegios" else ""})
    return salida + precios.indicadores()   # «Precio de la vivienda»: eje aparte, no entra al puntaje


def mapa(region: str = "", comuna: str = "") -> dict[str, Any]:
    """FeatureCollection de las comunas de una región (`region`="02"), de la región de `comuna`, o de todo Chile
    (`region`="todas"). Cada feature trae valores, percentiles, dimensiones, puntaje y lugar en el país. `contornos`
    trae el borde exterior de la región, como anillos [[lon, lat], …]; vacío cuando es todo Chile."""
    if not disponible():
        return {"disponible": False, "motivo": "Falta data/comunas/ (scripts/precargar_comunas.py).",
                "geojson": {"type": "FeatureCollection", "features": []}}
    datos = _indice()["comunas"]
    codigos = [r["cut_reg"] for r in regiones()]
    if region == "todas":
        elegidas = codigos
    else:
        region = region or region_de(comuna)
        elegidas = [region] if region in codigos else []
    features = []
    for cut_reg in elegidas:
        for f in _limites(cut_reg):
            cut = f["properties"]["cut"]
            d = datos.get(cut)
            if not d:
                continue
            pv, pp = precios.valores().get(cut, {}), precios.percentiles().get(cut, {})
            features.append({"type": "Feature", "geometry": f["geometry"], "properties": {
                "cut": cut, "comuna": d["comuna"], "cut_reg": cut_reg, "region": d["region"],
                "poblacion": d.get("poblacion"), "valores": {**d["valores"], **pv},
                "percentiles": {**d["percentiles"], **pp},
                "dimensiones": d["dimensiones"], "puntaje": d["puntaje"], "lugar": d.get("lugar"), "de": d.get("de"),
                "rangos": _rangos().get(cut, {}),
                "areas_verdes_dudoso": d.get("areas_verdes_dudoso", False)}})
    nombre = next((r["region"] for r in regiones() if r["cut_reg"] == (elegidas[0] if len(elegidas) == 1 else "")),
                  "Todo Chile" if region == "todas" else "")
    return {"disponible": bool(features), "region": "todas" if region == "todas" else (elegidas[0] if elegidas else ""),
            "region_nombre": nombre, "regiones": regiones(), "indicadores": indicadores(),
            "generado": _indice().get("generado", ""), "nota": _indice().get("nota", ""),
            "limites": _indice().get("limites", {}),
            # la línea de afuera de la región que se está viendo, para que el globo marque dónde termina. En todo Chile
            # no va: dieciséis contornos gruesos, con los cientos de islas del sur, tapan el mapa en vez de ordenarlo
            "contornos": _contornos().get(elegidas[0], []) if len(elegidas) == 1 else [],
            "geojson": {"type": "FeatureCollection", "features": features}}


def proyectos_por_anio(cut: str) -> dict[str, Any]:
    """Cuántos proyectos de la comuna ingresaron al SEIA cada año, de la precarga (data/lentes/<slug>/seia_proyectos.json).
    Es la fecha de presentación, no la de construcción. `disponible` es False si la comuna no está precargada."""
    from hif.zona import recursos  # aquí y no arriba, por si recursos importa este módulo
    try:
        c = recursos.resolver(cut.strip())
    except recursos.ComunaDesconocida:
        return {"disponible": False, "motivo": "No se conoce esa comuna."}
    ruta = recursos.LENTES_DIR / str(c.get("slug") or "") / "seia_proyectos.json"
    if not c.get("precargada") or not ruta.is_file():
        return {"disponible": False, "motivo": "La comuna no tiene los proyectos del SEIA precargados."}
    lista = json.loads(ruta.read_text(encoding="utf-8"))
    anios = [str(p.get("fecha_presentacion") or "")[-4:] for p in lista]
    por_anio = {a: anios.count(a) for a in sorted(set(anios)) if len(a) == 4 and a.isdigit()}
    generado = json.loads((ruta.parent / "resumen.json").read_text(encoding="utf-8")).get("generado", "") \
        if (ruta.parent / "resumen.json").is_file() else ""
    return {"disponible": True, "cut": c["cut"], "comuna": c["nombre"], "total": len(lista), "por_anio": por_anio,
            "sin_fecha": len(lista) - sum(por_anio.values()), "fecha": generado,
            "fuente": {"fuente": "SEIA (precarga)", "url": "https://seia.sea.gob.cl/busqueda/buscarProyecto.php"}}


def _carpeta(cut: str) -> tuple[dict[str, Any] | None, Path | None]:
    """La comuna (de `recursos`) y su carpeta de precarga, o (None, None) si no se conoce."""
    from hif.zona import recursos
    try:
        c = recursos.resolver(cut.strip())
    except recursos.ComunaDesconocida:
        return None, None
    return c, (recursos.LENTES_DIR / str(c.get("slug") or "")) if c.get("precargada") else None


def luz_por_anio(cut: str, anio: int | None = None) -> dict[str, Any]:
    """La luz nocturna de la comuna año por año (luz_anios.json, de scripts/precargar_luz.py --anios). Con `anio`,
    también la imagen de ese año como data URL y su rectángulo, para dibujarla en «Antes y después» (#167)."""
    import base64
    c, carpeta = _carpeta(cut)
    if not c or not carpeta or not (carpeta / "luz_anios.json").is_file():
        return {"disponible": False, "motivo": "La comuna no tiene la luz nocturna por año precargada."}
    serie = json.loads((carpeta / "luz_anios.json").read_text(encoding="utf-8"))
    salida = {"disponible": True, "cut": c["cut"], "comuna": c["nombre"], **serie}
    if anio is not None:
        meta, png = carpeta / f"luz_{anio}.json", carpeta / f"luz_{anio}.png"
        if not (meta.is_file() and png.is_file()):
            salida["imagen"] = None
            salida["motivo"] = f"No hay luz nocturna de {anio} para {c['nombre']}."
        else:
            d = json.loads(meta.read_text(encoding="utf-8"))
            salida["imagen"] = {"anio": anio, "url": "data:image/png;base64," + base64.b64encode(png.read_bytes()).decode(),
                                **d["rectangulo"], "unidad": d["unidad"], "tope": d["tope"], "leyenda": d["rampa"]}
    return salida


def _censo_2017() -> dict[str, Any]:
    ruta = CARPETA / "censo_2017.json"
    return json.loads(ruta.read_text(encoding="utf-8")) if ruta.is_file() else {}


@lru_cache(maxsize=1)
def _series() -> dict[str, Any]:
    """Series anuales por comuna (data/comunas/series.json, de scripts/precargar_series.py)."""
    ruta = CARPETA / "series.json"
    return json.loads(ruta.read_text(encoding="utf-8")) if ruta.is_file() else {}


# (serie de series.json, nombre de la fila, campos extra) de la tabla «año contra año»: #237, #238 y #239
FILAS_SERIES = (
    ("inscritos", "Inscritos en consultorios de la comuna", {}),
    ("matricula", "Matrícula escolar", {}),
    ("vacantes_sae", "Vacantes SAE", {}),
    ("casos_policiales", "Casos policiales por 100 mil hab.", {"decimales": 1, "nota": ADVERTENCIA_DELITOS}),
)


def anio_contra_anio(cut: str, antes: int, despues: int) -> dict[str, Any]:
    """Las cifras de la comuna en dos años, para la tabla de «Antes y después» (#167): personas del censo más
    cercano a cada año, proyectos ingresados al SEIA hasta cada año, la luz nocturna media y, de series.json, los
    inscritos en consultorios, la matrícula, las vacantes del SAE y los casos policiales. Una celda sin dato
    va como None; la fila no se quita."""
    c, _ = _carpeta(cut)
    if not c:
        return {"disponible": False, "motivo": "No se conoce esa comuna."}
    anios = [antes, despues]
    c17 = _censo_2017()
    p17 = ((c17.get("comunas") or {}).get(c["cut"]) or {}).get("personas")
    p24 = (_indice().get("comunas", {}).get(c["cut"]) or {}).get("poblacion")
    censo = lambda a: 2017 if a <= 2020 else 2024  # noqa: E731 — el censo más cercano a cada año
    personas = {"id": "personas", "nombre": "Personas", "certeza": "✔",
                "valores": [p17 if censo(a) == 2017 else (int(p24) if p24 else None) for a in anios],
                "detalle": [f"Censo {censo(a)}" for a in anios],
                "fuente": "INE · Censo 2017 y Censo 2024"}
    if censo(antes) == censo(despues):
        personas["nota"] = f"Los dos años usan el mismo censo ({censo(antes)}): no hay cambio que medir."
    proy = proyectos_por_anio(c["cut"])
    por_anio = proy.get("por_anio") or {}
    proyectos = {"id": "proyectos", "nombre": "Proyectos ingresados al SEIA hasta ese año", "certeza": "✔",
                 "valores": [sum(n for y, n in por_anio.items() if int(y) <= a) if proy.get("disponible") else None
                             for a in anios],
                 "fuente": "SEIA (precarga)"}
    luz = luz_por_anio(c["cut"])
    serie = luz.get("anios") or {}
    luz_fila = {"id": "luz", "nombre": "Luz nocturna media de la comuna", "certeza": "≈", "unidad": "nW/cm²/sr",
                "valores": [(serie.get(str(a)) or {}).get("comuna") for a in anios],
                "fuente": "NASA Black Marble (VIIRS)", "nota": luz.get("nota") or ""}
    filas = [personas, proyectos, luz_fila]
    series = _series()
    for serie_id, nombre, extra in FILAS_SERIES:
        serie = series.get(serie_id)
        if not serie:
            continue
        propios = (serie.get("valores") or {}).get(c["cut"]) or {}
        filas.append({"id": serie_id, "nombre": nombre, "certeza": "✔", "valores": [propios.get(str(a)) for a in anios],
                      "fuente": serie.get("fuente", ""), **extra})
    return {"disponible": True, "cut": c["cut"], "comuna": c["nombre"], "anios": anios,
            "filas": filas,
            "aviso": "Los censos son de 2017 y 2024, no del año de cada foto."}
