"""Series anuales por comuna para la tabla «año contra año» de «Antes y después» (#237, #238, #239).

    .venv/bin/python scripts/precargar_series.py                 # las cuatro series
    .venv/bin/python scripts/precargar_series.py cead matricula   # solo algunas

Escribe data/comunas/series.json (versionado: la API lo lee sin red), con una entrada por serie:
{fuente, url, nota, actualizado, valores: {cut: {"año": valor}}}.

- `inscritos` (#237): población inscrita validada por FONASA en la atención primaria municipal, por comuna y año,
  desde 2010. FONASA la valida establecimiento por establecimiento (per cápita, corte a septiembre del año anterior);
  la BCN (SIIT, «Estadísticas territoriales») publica la suma por comuna, que es lo que muestra la tabla. El portal de
  datos abiertos de FONASA responde 403 a clientes automáticos, por eso se lee de la BCN.
- `matricula` (#238): matrícula escolar oficial del MINEDUC (resumen por establecimiento), sumada por comuna, desde
  2004. Los códigos de comuna antiguos cambiaron (Arica y Parinacota en 2007, Ñuble en 2018): cada colegio se lleva
  a su comuna de hoy por su RBD en el archivo más nuevo y, si ya cerró, por el nombre de la comuna.
- `vacantes_sae` (#238): vacantes ofrecidas en la etapa regular del Sistema de Admisión Escolar, por año del proceso
  (el proceso 2025 es la admisión 2026), desde 2016. El SAE no trae comuna: se cruza por RBD con la matrícula.
- `casos_policiales` (#239): tasa de casos policiales (denuncias + detenciones en flagrancia, todas las familias) por
  100 mil habitantes del CEAD, la misma consulta de scripts/precargar_nacional.py, todos los años de una vez, una
  consulta por región.
"""
from __future__ import annotations

import argparse
import csv
import html
import io
import json
import re
import subprocess
import sys
import tempfile
import time
from collections import defaultdict
from datetime import date
from pathlib import Path
from urllib.parse import urlencode

import httpx

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "scripts"))

import precargar_nacional as nacional  # noqa: E402  (bajar(), clave(), el abridor de RAR y la consulta al CEAD)

sys.stdout.reconfigure(encoding="utf-8")
DESTINO = RAIZ / "data" / "comunas" / "series.json"
HOY = date.today().isoformat()

SIIT = "https://www.bcn.cl/siit/estadisticasterritoriales/"
SIIT_TEMA, SIIT_VARIABLE = "243", "15637"  # «Población inscrita validada en Servicios de Salud Municipal (FONASA)»
MATRICULA_PAGINA = "https://datosabiertos.mineduc.cl/resumen-de-matricula-por-establecimiento-educacional/"
SAE_PAGINA = "https://datosabiertos.mineduc.cl/sistema-de-admision-escolar-sae/"
CEAD_DESDE = 2005
CEAD_ANIOS_POR_CONSULTA = 4
CEAD_COMUNAS_POR_CONSULTA = 20


def comunas() -> dict[str, dict]:
    """{cut: {comuna, cut_reg, region}} de data/comunas/indice.json."""
    return json.loads((RAIZ / "data" / "comunas" / "indice.json").read_text(encoding="utf-8"))["comunas"]


def por_nombre() -> dict[str, str]:
    return {nacional.clave(c["comuna"]): cut for cut, c in comunas().items()}


# ---------- inscritos FONASA (BCN SIIT) ----------

def inscritos() -> dict:
    pagina = nacional.bajar(f"{SIIT}tema?id={SIIT_TEMA}").decode("utf-8", "replace")
    anios = sorted(set(re.findall(r'<option value="(20\d\d)"', pagina)))
    datos = [("idTema", SIIT_TEMA), ("variables", SIIT_VARIABLE), ("tipoUnidadTerritorial", "1")]
    datos += [("anios", a) for a in anios]
    r = httpx.post(f"{SIIT}servicio/GenerarConsulta", content=urlencode(datos),
                   headers={**nacional.UA, "Content-Type": "application/x-www-form-urlencoded"}, timeout=180, follow_redirects=True)
    r.raise_for_status()
    consulta = re.search(r"descargar-resultados/(\d+)", r.text)
    if not consulta:
        raise SystemExit("La BCN no devolvió la consulta de inscritos.")
    texto = nacional.bajar(f"{SIIT}descargar-resultados/{consulta.group(1)}/datos.csv").decode("utf-8-sig", "replace")
    filas = list(csv.reader(io.StringIO(texto), skipinitialspace=True))
    cabecera, nombres = [c.strip() for c in filas[0]], por_nombre()
    valores: dict[str, dict[str, int]] = {}
    sueltas = []
    for f in filas[1:]:
        # las comunas de regiones nuevas vienen dos veces: con su región antigua y con «(Región de …)»; se juntan
        nombre = re.sub(r"\s*\(Regi[oó]n[^)]*\)", "", f[0]).replace("’", "'")
        cut = nombres.get(nacional.clave(nombre))
        if not cut:
            sueltas.append(f[0])
            continue
        valores.setdefault(cut, {}).update(
            {a: int(float(v)) for a, v in zip(cabecera[2:], f[2:]) if v.strip() not in ("", "-")})
    if sueltas:
        print(f"  inscritos: sin comuna para {sueltas}")
    return {"fuente": "FONASA · Población inscrita validada en la atención primaria municipal (vía BCN, SIIT)",
            "url": f"{SIIT}tema?id={SIIT_TEMA}", "responsable": "Fondo Nacional de Salud (FONASA)",
            "nota": "Personas inscritas en los consultorios y CESFAM municipales de la comuna que FONASA validó para el "
                    "per cápita (corte a septiembre del año anterior). No cuenta a quienes se atienden en Isapre.",
            "valores": valores}


# ---------- MINEDUC: matrícula y vacantes del SAE ----------

def _rars(pagina: str, patron: str) -> dict[int, str]:
    """{año: url} de los RAR o ZIP de una página del MINEDUC (el último si hay dos del mismo año)."""
    html = nacional.bajar(pagina).decode("utf-8", "replace")
    salida = {}
    for url in sorted(set(re.findall(rf'href="([^"]*{patron}[^"]*\.(?:rar|zip))"', html, re.I))):
        anios = re.findall(r"(20\d\d)", url.rsplit("/", 1)[-1])
        if anios:
            salida[int(anios[0])] = url
    return dict(sorted(salida.items()))


def _csv_de(url: str, incluir: str) -> str:
    """El texto del primer CSV del archivo que calce con `incluir` (bsdtar abre RAR y ZIP)."""
    abridor = nacional._abridor_rar()
    if not abridor or not abridor[1]:
        raise SystemExit("Falta bsdtar para abrir los RAR del MINEDUC.")
    with tempfile.TemporaryDirectory() as tmp:
        archivo = Path(tmp) / "a"
        archivo.write_bytes(nacional.bajar(url, timeout=600))
        subprocess.run([abridor[0], "-xf", str(archivo), "--include", incluir], cwd=tmp, check=True, capture_output=True)
        csvs = sorted(p for p in Path(tmp).rglob("*.csv"))
        if not csvs:
            raise SystemExit(f"{url} no trae {incluir}")
        crudo = csvs[0].read_bytes()
    try:
        return crudo.decode("utf-8-sig")
    except UnicodeDecodeError:
        return crudo.decode("latin-1").lstrip("ï»¿")


def _filas(texto: str) -> list[dict[str, str]]:
    primera = texto.split("\n", 1)[0]
    separador = ";" if primera.count(";") > primera.count(",") else ","
    lector = csv.reader(io.StringIO(texto), delimiter=separador)
    cabecera = [c.strip().lower().lstrip("﻿ï»¿") for c in next(lector)]
    return [dict(zip(cabecera, f)) for f in lector]


def _entero(texto: str | None) -> int:
    try:
        return int(float(str(texto or "0").strip().replace(",", ".")))
    except ValueError:
        return 0


def matricula_y_sae(que: set[str]) -> dict[str, dict]:
    nombres = por_nombre()
    validos = set(comunas())
    archivos = _rars(MATRICULA_PAGINA, "Matricula")
    por_anio: dict[int, list[dict[str, str]]] = {}
    for anio, url in archivos.items():
        por_anio[anio] = _filas(_csv_de(url, "*.csv"))
        print(f"  matrícula {anio}: {len(por_anio[anio])} colegios", flush=True)
    # cada RBD a su comuna de hoy: el código del archivo más nuevo en que aparece con un código vigente
    rbd_cut: dict[str, str] = {}
    for anio in sorted(por_anio, reverse=True):
        for r in por_anio[anio]:
            cod = str(_entero(r.get("cod_com_rbd"))).zfill(5)
            rbd = str(_entero(r.get("rbd")))
            if rbd not in rbd_cut and cod in validos and anio >= 2018:
                rbd_cut[rbd] = cod
    sueltos: set[str] = set()

    def cut_de(r: dict[str, str]) -> str | None:
        rbd = str(_entero(r.get("rbd")))
        if rbd in rbd_cut:
            return rbd_cut[rbd]
        cut = nombres.get(nacional.clave(r.get("nom_com_rbd") or ""))
        if not cut:
            sueltos.add((r.get("nom_com_rbd") or "").strip())
        return cut

    salida = {}
    if "matricula" in que:
        valores: dict[str, dict[str, int]] = defaultdict(dict)
        for anio, filas in por_anio.items():
            suma: dict[str, int] = defaultdict(int)
            for r in filas:
                if cut := cut_de(r):
                    suma[cut] += _entero(r.get("mat_total"))
            for cut, n in suma.items():
                valores[cut][str(anio)] = n
        salida["matricula"] = {
            "fuente": "MINEDUC · Resumen de matrícula oficial por establecimiento", "url": MATRICULA_PAGINA,
            "responsable": "Ministerio de Educación (MINEDUC)",
            "nota": "Alumnos matriculados en los colegios de la comuna (todas las dependencias), al 30 de abril de cada "
                    "año. Cuenta dónde estudian, no dónde viven.",
            "valores": dict(valores)}
    if "vacantes_sae" in que:
        valores = defaultdict(dict)
        for anio, url in _rars(SAE_PAGINA, "SAE").items():
            suma = defaultdict(int)
            for r in _filas(_csv_de(url, "*A1_*")):
                cut = rbd_cut.get(str(_entero(r.get("rbd"))))
                if cut:
                    suma[cut] += _entero(r.get("vacantes"))
            for cut, n in suma.items():
                valores[cut][str(anio)] = n
            print(f"  SAE {anio}: {sum(suma.values())} vacantes", flush=True)
        salida["vacantes_sae"] = {
            "fuente": "MINEDUC · Sistema de Admisión Escolar, oferta de la etapa regular", "url": SAE_PAGINA,
            "responsable": "Ministerio de Educación (MINEDUC)",
            "nota": "Vacantes ofrecidas al empezar el proceso de admisión de ese año (el proceso 2025 es la admisión "
                    "2026). Solo colegios con aporte del Estado; los particulares pagados no están. El SAE entró por "
                    "regiones: Magallanes en 2016 y todo el país desde 2019; antes, la comuna queda sin dato.",
            "valores": dict(valores)}
    if sueltos:
        print(f"  MINEDUC: sin comuna para {sorted(sueltos)}")
    return salida


# ---------- CEAD ----------

def casos_policiales() -> dict:
    hasta = date.today().year - 1
    anios = list(range(CEAD_DESDE, hasta + 1))
    por_region: dict[str, list[tuple[str, str]]] = defaultdict(list)
    for cut, c in comunas().items():
        por_region[c["cut_reg"]].append((cut, c["comuna"]))
    valores: dict[str, dict[str, float]] = defaultdict(dict)
    for region, cuts in sorted(por_region.items()):
        tabla: dict[str, dict[str, float]] = defaultdict(dict)
        for i in range(0, len(anios), CEAD_ANIOS_POR_CONSULTA):  # todos juntos el CEAD responde 504
            for j in range(0, len(cuts), CEAD_COMUNAS_POR_CONSULTA):
                for cut, serie in _cead_anios(cuts[j:j + CEAD_COMUNAS_POR_CONSULTA],
                                              anios[i:i + CEAD_ANIOS_POR_CONSULTA]).items():
                    tabla[cut].update(serie)
        for cut, serie in tabla.items():
            valores[cut].update(serie)
        print(f"  CEAD región {region}: {len(tabla)} de {len(cuts)} comunas", flush=True)
    return {"fuente": "CEAD · Casos policiales por 100 mil habitantes (Ministerio de Seguridad Pública)",
            "url": nacional.CEAD_PAGINA,
            "responsable": "Centro de Estudios y Análisis del Delito (CEAD), Ministerio de Seguridad Pública",
            "nota": "Son casos policiales: denuncias y detenciones en flagrancia. Lo que no se denuncia no aparece, así "
                    "que una tasa más baja no prueba que haya menos delitos.",
            "valores": dict(valores)}


def _cead_anios(cuts: list[tuple[str, str]], anios: list[int]) -> dict[str, dict[str, float]]:
    """{cut: {año: tasa}} de las comunas de una región, en una sola consulta con todos los años."""
    datos = [("medida", "2"), ("tipoVal", "1,2"), ("seleccion", "1"), ("descarga", "false")]
    datos += [("anio[]", str(a)) for a in anios]
    for cut, nombre in cuts:
        datos += [("comuna[]", cut), ("comuna_nombres[]", nombre)]
    for fam, nombre in nacional.FAMILIAS.items():
        datos += [("familia[]", fam), ("familia_nombres[]", nombre)]
    for intento in range(4):  # el CEAD a veces responde 504: se reintenta con pausa
        try:
            r = httpx.post(nacional.CEAD_DATOS, content=urlencode(datos), timeout=300,
                           headers={**nacional.UA, "X-Requested-With": "XMLHttpRequest", "Referer": nacional.CEAD_PAGINA,
                                    "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8"})
            r.raise_for_status()
            break
        except httpx.HTTPError:
            if intento == 3:
                raise
            time.sleep(20 * (intento + 1))
    columnas = [int(a) for a in re.findall(r"<center>(\d{4})</center>", r.text)]
    clave = {nacional.clave(n): c for c, n in cuts}
    salida = {}
    for fila in re.findall(r'<tr class="formato_4[^"]*"[^>]*>(.*?)</tr>', r.text, re.S):
        celdas = [re.sub(r"<[^>]+>", "", c) for c in re.findall(r"<td[^>]*>(.*?)</td>", fila, re.S)]
        cut = clave.get(nacional.clave(html.unescape(celdas[0]).replace(" ", " ").strip()))
        if not cut:
            continue
        serie = {}
        for anio, valor in zip(columnas, celdas[1:]):
            valor = valor.strip().replace(".", "").replace(",", ".")
            if valor and valor != "-":
                serie[str(anio)] = round(float(valor), 1)
        salida[cut] = serie
    return salida


def main() -> None:
    todas = ("inscritos", "matricula", "vacantes_sae", "cead")
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("series", nargs="*", choices=todas, default=list(todas))
    a = p.parse_args()
    que = set(a.series)
    actual = json.loads(DESTINO.read_text(encoding="utf-8")) if DESTINO.is_file() else {}
    nuevas: dict[str, dict] = {}
    if "inscritos" in que:
        nuevas["inscritos"] = inscritos()
    if que & {"matricula", "vacantes_sae"}:
        nuevas.update(matricula_y_sae(que))
    if "cead" in que:
        nuevas["casos_policiales"] = casos_policiales()
    for nombre, serie in nuevas.items():
        serie["actualizado"] = HOY
        anios = sorted({a for v in serie["valores"].values() for a in v})
        print(f"✔ {nombre}: {len(serie['valores'])} comunas, {anios[0]}–{anios[-1]}")
        actual[nombre] = serie
    DESTINO.write_text(json.dumps(dict(sorted(actual.items())), ensure_ascii=False, separators=(",", ":")) + "\n",
                       encoding="utf-8")


if __name__ == "__main__":
    main()
