"""Precarga la luz nocturna (radiancia VIIRS de NASA Black Marble, vía NASA GIBS) de una o más lentes (#105).

    uv run python scripts/precargar_luz.py mejillones calbuco      # el año pasado completo
    uv run python scripts/precargar_luz.py colina --anio 2024
    uv run python scripts/precargar_luz.py colina --anios 2012-2025   # un año por imagen, y la serie (#167)
    uv run python scripts/precargar_luz.py mejillones --solo-fuentes   # sin red: registra luz.json en fuentes.json

Sin cuenta ni llave: pide a Nominatim (OpenStreetMap) el límite de la comuna y de su región, y al WMS abierto de
NASA GIBS 12 noches del año (el 15 de cada mes) de la capa VNP46A2 en la grilla nativa, en un rectángulo alrededor
de la comuna y, más grueso, en la región. Promedia la radiancia por píxel (leída de la paleta pública de GIBS) y
escribe data/lentes/<slug>/luz.png (la imagen del globo) y luz.json (fuente, fechas, rectángulo y la radiancia media
de la comuna y de la región). Con --sin-fuentes no toca fuentes.json. Ver hif/lentes/luz.py.
"""
from __future__ import annotations

import argparse
import json
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

import httpx

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
sys.stdout.reconfigure(encoding="utf-8")

from hif.lentes import luz  # noqa: E402

COMUNA = ("municipality", "city", "town", "village", "suburb", "city_district", "hamlet")


def registrar_fuente(destino: Path) -> None:
    """Suma (o actualiza) la entrada «luz» en fuentes.json, con lo que dice luz.json."""
    d = json.loads((destino / "luz.json").read_text(encoding="utf-8"))
    ruta = destino / "fuentes.json"
    fuentes = json.loads(ruta.read_text(encoding="utf-8")) if ruta.is_file() else []
    entrada = {"id": "luz", "nombre": f"{d['fuente']} ({d['servicio']}, capa {d['capa_gibs']})",
               "leido": d["fecha_consulta"], "archivo": "luz.json",
               "registros": {"anio": d["anio"], "noches": len(d["fechas"]), "fecha_corte": d["fecha_corte"],
                             "certeza": d["certeza"], "licencia": d["licencia"], "limites": d["limites"]}}
    if (destino / "luz_anios.json").is_file():
        entrada["registros"]["anios"] = list(json.loads((destino / "luz_anios.json").read_text(encoding="utf-8"))["anios"])
    fuentes = [f for f in fuentes if f.get("id") != "luz"] + [entrada]
    ruta.write_text(json.dumps(fuentes, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


_NOMINATIM = threading.Lock()  # Nominatim pide una consulta por segundo, también con varios hilos


def _limites(c: httpx.Client, comuna: str) -> tuple[dict, dict]:
    with _NOMINATIM:
        return _limites_sin_lock(c, comuna)


def _limites_sin_lock(c: httpx.Client, comuna: str) -> tuple[dict, dict]:
    try:
        lim_comuna = luz.limite(c, f"{comuna}, Chile", COMUNA)
    except LookupError:  # Santiago: Nominatim clasifica la comuna (admin_level 8) como «neighbourhood»
        time.sleep(1.1)
        lim_comuna = luz.limite(c, f"{comuna}, Chile", COMUNA + ("neighbourhood",))
    time.sleep(1.1)  # Nominatim: una consulta por segundo como máximo
    lim_region = luz.limite(c, f"{lim_comuna['region']}, Chile", ("state",))
    time.sleep(1.1)
    return lim_comuna, lim_region


_REGIONES: dict[tuple[str, int], dict] = {}
_CANDADOS: dict[tuple[str, int], threading.Lock] = {}


def _un_anio(c: httpx.Client, destino: Path, comuna: str, anio: int, lim_comuna: dict, lim_region: dict,
             paleta) -> dict:
    """Promedia las 12 noches de un año y escribe luz_<año>.png y luz_<año>.json."""
    fechas = luz.fechas_del_anio(anio)
    g = luz.rectangulo_lente(luz.caja(lim_comuna["geometria"]))
    print(f"{destino.name}: {comuna} · imagen {g['ancho']}×{g['alto']} px · {len(fechas)} noches de {anio}", flush=True)
    media, tope, noches = luz.promediar((luz.descargar_noche(c, g, f) for f in fechas), paleta)
    gr = luz.rectangulo_region(luz.caja(lim_region["geometria"]))
    clave = (lim_region["osm"], anio)
    with _CANDADOS.setdefault(clave, threading.Lock()):
        if clave not in _REGIONES:  # la región es la misma para todas sus comunas: se baja una vez por año
            media_r, tope_r, _ = luz.promediar((luz.descargar_noche(c, gr, f) for f in fechas), paleta)
            _REGIONES[clave] = luz.resumir(media_r, tope_r, luz.mascara(lim_region["geometria"], gr))
    if noches < len(fechas):
        print(f"  ojo: solo {noches} de {len(fechas)} noches traían datos")
    if noches == 0:
        raise LookupError(f"GIBS no trae ninguna noche de {anio}")
    d = luz.armar(comuna=comuna, region=lim_region["nombre"], anio=anio, fechas=fechas, g=g, media=media, tope=tope,
                  dentro_comuna=luz.mascara(lim_comuna["geometria"], g),
                  resumen_region=_REGIONES[clave], paso_region=round(gr["paso"], 6),
                  osm={"comuna": f"OpenStreetMap, {lim_comuna['osm']}", "region": f"OpenStreetMap, {lim_region['osm']}"})
    d["noches_con_datos"] = noches
    png = luz.pintar(media)  # la misma paleta fija todos los años: se comparan entre sí
    (destino / f"luz_{anio}.png").write_bytes(png)
    (destino / f"luz_{anio}.json").write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    cm, rg = d["comuna"], d["region"]
    print(f"  comuna: media {cm['media']} · región: media {rg['media']} · {len(png) / 1024:.0f} KB", flush=True)
    return d


def escribir_serie(destino: Path) -> dict | None:
    """luz_anios.json: la radiancia media de la comuna y de la región en cada año precargado (#167)."""
    anios = sorted(int(f.stem.split("_")[1]) for f in destino.glob("luz_[0-9][0-9][0-9][0-9].json"))
    if not anios:
        return None
    serie = {}
    for a in anios:
        d = json.loads((destino / f"luz_{a}.json").read_text(encoding="utf-8"))
        serie[str(a)] = {"comuna": d["comuna"]["media"], "region": d["region"]["media"],
                         "noches": d.get("noches_con_datos", len(d["fechas"]))}
    ultimo = json.loads((destino / f"luz_{anios[-1]}.json").read_text(encoding="utf-8"))
    salida = {"fuente": ultimo["fuente"], "unidad": "nW/cm²/sr", "certeza": "≈", "anios": serie,
              "nota": "VIIRS cambió de calibración entre algunos años: compara la forma de la serie, no el número exacto."}
    (destino / "luz_anios.json").write_text(json.dumps(salida, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return salida


def precargar(slug: str, anios: list[int], rehacer: bool = False) -> None:
    destino = RAIZ / "data" / "lentes" / slug
    comuna = json.loads((destino / "resumen.json").read_text(encoding="utf-8"))["comuna"]
    comuna = {"Calera": "La Calera"}.get(comuna, comuna)  # como la nombra OpenStreetMap
    faltan = [a for a in anios if rehacer or not (destino / f"luz_{a}.png").is_file()]
    if faltan:
        with httpx.Client(headers=luz.UA, timeout=120, follow_redirects=True) as c:
            lim_comuna, lim_region = _limites(c, comuna)  # una vez por comuna, no por año
            paleta = luz.descargar_paleta(c)
            for a in faltan:
                try:
                    _un_anio(c, destino, comuna, a, lim_comuna, lim_region, paleta)
                except (LookupError, httpx.HTTPError) as e:
                    print(f"  {slug} {a}: sin datos ({e})", flush=True)
    escribir_serie(destino)
    # luz.png / luz.json (la capa de hoy) siguen siendo el año más reciente
    hechos = sorted(int(f.stem.split("_")[1]) for f in destino.glob("luz_[0-9][0-9][0-9][0-9].json"))
    actual = json.loads((destino / "luz.json").read_text(encoding="utf-8")).get("anio", 0) \
        if (destino / "luz.json").is_file() else 0
    if hechos and hechos[-1] >= actual:
        (destino / "luz.png").write_bytes((destino / f"luz_{hechos[-1]}.png").read_bytes())
        (destino / "luz.json").write_bytes((destino / f"luz_{hechos[-1]}.json").read_bytes())


def _rango(texto: str) -> list[int]:
    desde, _, hasta = texto.partition("-")
    return list(range(int(desde), int(hasta or desde) + 1))


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("slugs", nargs="+", help="carpetas de lente, ej. mejillones calbuco")
    p.add_argument("--anio", type=int, default=date.today().year - 1, help="año a promediar (por defecto, el pasado)")
    p.add_argument("--anios", type=_rango, help="varios años, ej. 2012-2025 (luz_<año>.png y luz_anios.json, #167)")
    p.add_argument("--hilos", type=int, default=1, help="comunas a la vez (GIBS aguanta unas 6)")
    p.add_argument("--rehacer", action="store_true", help="vuelve a bajar los años que ya están")
    p.add_argument("--sin-fuentes", action="store_true", help="no tocar fuentes.json")
    p.add_argument("--solo-fuentes", action="store_true", help="sin red: solo registrar luz.json en fuentes.json")
    args = p.parse_args()
    def una(slug: str) -> None:
        try:
            if not args.solo_fuentes:
                precargar(slug, args.anios or [args.anio], args.rehacer)
            if not args.sin_fuentes:
                registrar_fuente(RAIZ / "data" / "lentes" / slug)
        except Exception as e:  # noqa: BLE001 — una comuna que falla no detiene las otras
            print(f"{slug}: falló ({e})", flush=True)
    with ThreadPoolExecutor(max(1, args.hilos)) as ex:
        list(ex.map(una, args.slugs))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
