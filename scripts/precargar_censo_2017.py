"""Personas y viviendas de cada comuna en el Censo 2017, para compararlas con el Censo 2024 (#167, «año contra año»).

    .venv/bin/python scripts/precargar_censo_2017.py

Escribe data/comunas/censo_2017.json (versionado: la demo no sale a la red), {cut: {personas, viviendas}}. Lo lee del
mismo servicio del INE que usa «Tu cuadra» (hif/zona/cuadra.py, INE_MANZANAS_2017): suma las manzanas urbanas (capa
0) y las entidades rurales (capa 1) de cada comuna. En la capa rural los totales vienen como texto y ArcGIS no los
suma, así que se bajan las filas sin geometría, de a páginas, y se suman aquí. Comprobación: Chile debe dar
17.574.003 personas (el total oficial del Censo 2017).
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

import httpx

RAIZ = Path(__file__).resolve().parents[1]
SERVICIO = "https://services.arcgis.com/r7t1P5pnkoOLRdhr/arcgis/rest/services/Microdatos_Censo_2017/FeatureServer"
# capa ▶ (campo con el código de comuna, personas, viviendas)
CAPAS = {0: ("CUT", "TOTAL_PERS", "TOTAL_VIV_"), 1: ("COD_COMUNA", "TOTAL_PERS", "TOTAL_VIV_")}
PAGINA = 2000
TOTAL_OFICIAL = 17_574_003


def _numero(v) -> int:
    try:
        return int(float(str(v).replace(",", ".")))
    except (TypeError, ValueError):
        return 0  # «*» o vacío: el INE oculta los totales de entidades muy chicas


def leer(c: httpx.Client) -> dict[str, dict[str, int]]:
    suma: dict[str, dict[str, int]] = defaultdict(lambda: {"personas": 0, "viviendas": 0})
    for capa, (cut, pers, viv) in CAPAS.items():
        desde = 0
        while True:
            r = c.get(f"{SERVICIO}/{capa}/query", params={
                "where": "1=1", "outFields": f"{cut},{pers},{viv}", "returnGeometry": "false", "orderByFields": "OBJECTID",
                "resultOffset": desde, "resultRecordCount": PAGINA, "f": "json"})
            r.raise_for_status()
            filas = r.json().get("features") or []
            for f in filas:
                a = f["attributes"]
                if a.get(cut) is None:
                    continue
                k = f"{int(a[cut]):05d}"
                suma[k]["personas"] += _numero(a.get(pers))
                suma[k]["viviendas"] += _numero(a.get(viv))
            print(f"capa {capa}: {desde + len(filas)} filas", flush=True)
            if len(filas) < PAGINA:
                break
            desde += PAGINA
    return dict(sorted(suma.items()))


def main() -> int:
    with httpx.Client(timeout=120) as c:
        comunas = leer(c)
    total = sum(v["personas"] for v in comunas.values())
    print(f"{len(comunas)} comunas · {total:,} personas (oficial {TOTAL_OFICIAL:,})".replace(",", "."))
    salida = {"generado": date.today().isoformat(), "fuente": "INE · Censo 2017, microdatos por manzana y entidad",
              "url": SERVICIO, "certeza": "✔", "total_personas": total,
              "nota": "Suma de manzanas urbanas y entidades rurales. Las entidades con totales ocultos por el INE "
                      "cuentan como 0, así que una comuna puede quedar unas pocas personas bajo su total oficial.",
              "comunas": comunas}
    (RAIZ / "data" / "comunas" / "censo_2017.json").write_text(
        json.dumps(salida, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return 0 if abs(total - TOTAL_OFICIAL) / TOTAL_OFICIAL < 0.01 else 1


if __name__ == "__main__":
    sys.exit(main())
