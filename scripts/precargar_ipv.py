"""Índice de Precios de Vivienda (IPV) del Banco Central, para saber si los precios de una zona suben o bajan (#164).

    .venv/bin/python scripts/precargar_ipv.py
    .venv/bin/python scripts/precargar_ipv.py --desde carpeta/   # con los dos cuadros ya bajados (general.html, zonas.html)

Escribe data/comunas/ipv.json (versionado: la demo no sale a la red). El IPV se calcula con las **compraventas**
inscritas en el SII (formulario 2890), no con avisos: es la referencia oficial del precio pagado. Es trimestral,
base 2008 = 100, desde I.2002, y sale con unos 120 días de rezago (fines de enero, abril, julio y octubre).

Lee dos cuadros de la Base de Datos Estadísticos (BDE) del Banco Central, sin llave:
- IPV general por tipo: casas, departamentos, nuevas y usadas (F034.IPV*.FLU.BCCH.2008.0.T);
- IPV por zona: Norte, Centro, Sur, Región Metropolitana y sus cuatro sectores, con RM Oriente casas y
  departamentos (F034.IPVZ*.FLU.BCCH.2008.0.T).

El cuadro antiguo (IS_PRECIOS_GEO, base 2002) se cortó en II.2018: no usarlo.
Qué comunas van en cada zona está en hif/zona/ipv.py (Anexo 1 de la metodología, Estudios Económicos Estadísticos 139).
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
import time
from datetime import date
from pathlib import Path

import httpx

RAIZ = Path(__file__).resolve().parents[1]
sys.stdout.reconfigure(encoding="utf-8")

DESTINO = RAIZ / "data" / "comunas" / "ipv.json"
BDE = "https://si3.bcentral.cl/Siete/ES/Siete/Cuadro/CAP_IND_VIVIENDA/MN_IND_VIVIENDA/"
CUADROS = {"general": BDE + "IS_GENERAL_PROPIEDAD_08/638289254701071624",
           "zonas": BDE + "IS_PRECIOS_GEO_2008/638290933495338575"}
RANGO = {"cbFechaInicio": "2002", "cbFechaTermino": str(date.today().year), "cbFrecuencia": "QUARTERLY",
         "cbCalculo": "NONE", "cbFechaBase": ""}
METODOLOGIA = "https://www.bcentral.cl/documents/33528/133326/EEE_139.pdf"
PAGINA = "https://www.bcentral.cl/contenido/-/detalle/contenido-general-indice-de-precios-de-vivienda-ipv-"
UA = {"User-Agent": "Mozilla/5.0 (compatible; barrioscopio-precarga/0.1)"}
_PERIODO = re.compile(r"^(I|II|III|IV)\.(\d{4})$")


def _bajar(url: str) -> str:
    """El cuadro en HTML, con reintentos: la BDE a veces responde lento o con 5xx."""
    for intento in range(4):
        try:
            r = httpx.get(url, params=RANGO, headers=UA, timeout=90, follow_redirects=True)
            r.raise_for_status()
            return r.text
        except (httpx.HTTPError, httpx.TimeoutException) as exc:
            if intento == 3:
                raise
            print(f"  reintento {intento + 1} ({exc})", flush=True)
            time.sleep(2 * (intento + 1))
    raise RuntimeError("inalcanzable")


def _num(texto: str) -> float | None:
    t = texto.strip().replace(".", "").replace(",", ".")
    try:
        return float(t)
    except ValueError:
        return None


def leer_cuadro(texto: str) -> tuple[list[str], dict[str, list[float | None]]]:
    """Los períodos («2026-T2») y una serie por fila, del HTML de un cuadro de la BDE."""
    periodos: list[str] = []
    series: dict[str, list[float | None]] = {}
    for fila in re.findall(r"<tr[^>]*>(.*?)</tr>", texto, re.S):
        celdas = [" ".join(html.unescape(re.sub(r"<[^>]+>", "", c)).split())
                  for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", fila, re.S)]
        if len(celdas) < 3:
            continue
        nombre, valores = celdas[1].rstrip("."), celdas[2:]
        if nombre == "Serie":
            if not periodos:
                trimestres = {"I": 1, "II": 2, "III": 3, "IV": 4}
                periodos = [f"{m.group(2)}-T{trimestres[m.group(1)]}" for v in valores if (m := _PERIODO.match(v))]
            continue
        if periodos and nombre and nombre not in series:
            serie = [_num(v) for v in valores[:len(periodos)]]
            if any(x is not None for x in serie):
                series[nombre] = serie
    if not periodos or not series:
        raise ValueError("El cuadro de la BDE no trae la tabla esperada: ¿cambió el formato?")
    return periodos, series


def precargar(desde: Path | None) -> Path:
    periodos: list[str] = []
    series: dict[str, list[float | None]] = {}
    for clave, url in CUADROS.items():
        texto = (desde / f"{clave}.html").read_text(encoding="utf-8") if desde else _bajar(url)
        p, s = leer_cuadro(texto)
        if periodos and p != periodos:
            raise ValueError(f"Los cuadros no tienen los mismos períodos ({clave}).")
        periodos = p
        series.update(s)
        print(f"  {clave}: {len(s)} series, {p[0]} a {p[-1]}", flush=True)
    # se recortan los trimestres finales sin ningún dato (el cuadro llega hasta el año en curso)
    ultimo = max(i for i in range(len(periodos)) if any(v[i] is not None for v in series.values()))
    periodos = periodos[:ultimo + 1]
    series = {k: v[:ultimo + 1] for k, v in series.items()}
    salida = {
        "generado": date.today().isoformat(),
        "fuente": {"fuente": "Banco Central de Chile · Índice de Precios de Vivienda (IPV), base 2008 = 100",
                   "url": PAGINA, "responsable": "Banco Central de Chile", "metodologia": METODOLOGIA,
                   "cuadros": CUADROS, "fecha": periodos[-1],
                   "nota": ("Precios de compraventas inscritas en el SII (formulario 2890), trimestral, con unos 120 "
                            "días de rezago. Mide cuánto cambian los precios, no cuánto cuestan.")},
        "periodos": periodos,
        "series": series,
    }
    DESTINO.write_text(json.dumps(salida, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"✔ {DESTINO.relative_to(RAIZ)}: {len(series)} series hasta {periodos[-1]}, "
          f"{DESTINO.stat().st_size // 1024} KB")
    return DESTINO


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--desde", type=Path, help="carpeta con general.html y zonas.html ya bajados")
    precargar(ap.parse_args().desde)


if __name__ == "__main__":
    main()
