"""Precio estimado de la vivienda en una zona, leído de avisos publicados en internet (#164).

    estimar(comuna, sector="", operacion="venta", tipo="casa")  ─▶ los avisos encontrados, su mediana y cómo se
                                                                    compara con la referencia de la comuna

Busca con Firecrawl (como hif/zona/noticias.py) avisos de venta o arriendo de la zona en los portales que publican en
abierto (Portal Inmobiliario, Mercado Libre, Toctoc, Yapo, Chilepropiedades, iCasas…) y en cualquier otra página que
devuelva el buscador. De cada aviso saca, **con reglas, no con una IA**, el precio (UF o pesos), la superficie y los
dormitorios, y guarda el fragmento literal del que salieron con su enlace: ninguna cifra que no esté en la fuente.

Con eso estima:
- la mediana del precio pedido y del precio por m², con su rango (p25–p75) y cuántos avisos la sostienen;
- la **variación** frente a la mediana del Índice de precios Aguila de la comuna (data/comunas/precios.json, con su
  fecha): una pista de si la zona se está valorizando o devaluando. Son muestras distintas (avisos de hoy frente a un
  índice publicado), así que la certeza es siempre «aproximado», y con menos de MIN_AVISOS avisos no se estima.

Lo que no hace: no lee Facebook Marketplace ni grupos (piden iniciar sesión), no recorre los portales página por
página (solo lo que devuelve una búsqueda, pocas veces al día, con caché) y no es una tasación: el precio de un aviso es
lo que se pide, no lo que se paga.
"""
from __future__ import annotations

import logging
import re
import statistics
import threading
import time
from datetime import date
from typing import Any
from urllib.parse import urlparse

from hif.zona import cercanos, precios

log = logging.getLogger(__name__)

MIN_AVISOS = 5           # con menos, se muestran los avisos pero no se estima mediana ni variación
MAX_AVISOS = 60
MAX_FRAGMENTO = 240
CACHE_S = 6 * 3600       # un aviso no cambia de precio cada hora: la misma búsqueda no se paga dos veces en 6 h
RESULTADOS = 8           # páginas por búsqueda
CREDITOS = 2 + RESULTADOS  # búsqueda + leer cada página

PORTALES = {"portalinmobiliario.com": "Portal Inmobiliario", "mercadolibre.cl": "Mercado Libre",
            "toctoc.com": "Toctoc", "yapo.cl": "Yapo", "chilepropiedades.cl": "Chilepropiedades",
            "icasas.cl": "iCasas", "goplaceit.com": "Goplaceit", "propiedades.emol.com": "El Mercurio Propiedades",
            "enlaceinmobiliario.cl": "Enlace Inmobiliario", "facebook.com": "Facebook", "google.com": "Google"}
NO_CUBRE = ("Facebook Marketplace y los grupos de Facebook piden iniciar sesión: sus avisos no se leen.",
            "El precio de un aviso es el que se pide, no el de la compraventa: no es una tasación.")
OPERACIONES = ("venta", "arriendo")
TIPOS = ("casa", "departamento")

# Rangos plausibles: lo que cae fuera es un error de lectura (un teléfono, un código, el gasto común…).
RANGO = {"venta": (300.0, 150_000.0), "arriendo": (80_000.0, 15_000_000.0)}   # UF / pesos al mes
RANGO_M2 = (15.0, 3_000.0)

_NUM = r"(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d{1,2}))?"
_UF = re.compile(rf"(?:\bUF\s*\$?\s*{_NUM})|(?:{_NUM}\s*UF\b)", re.I)
_PESOS = re.compile(rf"(?<![\w.])(?:CLP\s*)?\$\s*{_NUM}(?!\s*UF)", re.I)
_M2 = re.compile(r"(\d{1,4}(?:[.,]\d{1,2})?)\s*(?:m²|m2|mt2|mts2|mts²|metros cuadrados)", re.I)
# Cifras que no son el precio del aviso: el gasto común, el pie, la reserva, el «desde» de una página de resultados…
_NO_ES = re.compile(r"(?:gastos? com[uú]n(?:es)?|\bG\.?C\.?|contribuciones|reserva|\bpie\b|desde|dividendo|garant[ií]a|"
                    r"comisi[oó]n|cr[eé]dito|renta m[ií]nima)\W{0,6}(?:de\W{0,3})?(?:\$|UF|CLP)?\W{0,3}$", re.I)
_DORM = re.compile(r"(\d{1,2})\s*(?:dormitorios?|dorms?\.?|habitaciones|piezas)", re.I)

_cache: dict[tuple[str, ...], tuple[float, dict[str, Any]]] = {}
_candado = threading.Lock()


def disponible() -> bool:
    """Se puede buscar cuando se pueden buscar noticias: hay Firecrawl y, en el sitio público, cupo del día."""
    from hif.zona import noticias
    return noticias.disponible()


# ---------- leer un aviso ----------

def _numero(entero: str, decimales: str | None) -> float:
    return float(entero.replace(".", "") + ("." + decimales if decimales else ""))


def _m2(texto: str) -> float | None:
    for m in _M2.finditer(texto):
        v = float(m.group(1).replace(".", "").replace(",", ".") if re.search(r"\.\d{3}$", m.group(1))
                  else m.group(1).replace(",", "."))
        if RANGO_M2[0] <= v <= RANGO_M2[1]:
            return v
    return None


def _precios(texto: str, operacion: str) -> list[tuple[int, int, float, str]]:
    """Las cifras de precio de un texto: (inicio, fin, valor, moneda). En venta, UF; en arriendo, pesos."""
    lo, hi = RANGO[operacion]
    salida = []
    patron, moneda = (_UF, "UF") if operacion == "venta" else (_PESOS, "CLP")
    for m in patron.finditer(texto):
        g = [x for x in m.groups()]
        entero, dec = (g[0], g[1]) if g[0] else (g[2], g[3]) if len(g) > 2 else (g[0], g[1])
        if not entero:
            continue
        v = _numero(entero, dec)
        if lo <= v <= hi and not _NO_ES.search(texto[max(0, m.start() - 40):m.start()]):
            salida.append((m.start(), m.end(), v, moneda))
    return salida


def leer(texto: str, operacion: str = "venta") -> list[dict[str, Any]]:
    """Los avisos de un texto (una ficha o una página de resultados con muchas tarjetas). Cada precio abre un aviso;
    la superficie y los dormitorios se buscan entre ese precio y el siguiente. `fragmento` es el texto literal."""
    texto = texto or ""
    cifras = _precios(texto, operacion)
    salida = []
    # Cada portal arma sus tarjetas igual: o la superficie va después del precio, o antes. Se decide con la primera
    # y se aplica a todas, para no tomarle la superficie al aviso vecino.
    # En el formato «antes», hay superficie antes del primer precio y ninguna después del último.
    despues = not (cifras and _m2(texto[max(0, cifras[0][0] - 200):cifras[0][0]])
                   and not _m2(texto[cifras[-1][1]:cifras[-1][1] + 200]))
    for i, (ini, fin, valor, moneda) in enumerate(cifras):
        hasta = cifras[i + 1][0] if i + 1 < len(cifras) else min(len(texto), fin + 400)
        desde = max(0, ini - 200) if i == 0 else max(cifras[i - 1][1], ini - 200)
        lado = texto[fin:hasta] if despues else texto[desde:ini]
        m2 = _m2(lado)
        dorm = _DORM.search(lado)
        fragmento = " ".join(texto[desde:min(hasta, fin + 200)].replace("*", "").split())[:MAX_FRAGMENTO]
        aviso = {"precio": valor, "moneda": moneda, "m2": m2, "dormitorios": int(dorm.group(1)) if dorm else None,
                 "fragmento": fragmento}
        if m2:
            aviso["precio_m2"] = round(valor / m2, 2 if moneda == "UF" else 0)
        salida.append(aviso)
    return salida


def portal_de(url: str) -> str:
    host = urlparse(url or "").netloc.lower().removeprefix("www.")
    return next((nombre for dominio, nombre in PORTALES.items() if host == dominio or host.endswith("." + dominio)),
                host)


# ---------- buscar y resumir ----------

def consulta(comuna: str, sector: str, operacion: str, tipo: str) -> str:
    """Palabras sueltas, como en noticias.py: con «OR» o paréntesis el buscador devuelve enlaces de paso."""
    plural = "casas" if tipo == "casa" else "departamentos"
    donde = f"{sector} {comuna}".strip() if sector and cercanos.clave(sector) != cercanos.clave(comuna) else comuna
    return f"{plural} en {operacion} {donde} " + ("UF m2" if operacion == "venta" else "arriendo mensual m2")


def _buscar(q: str) -> list[dict[str, Any]]:
    from hif.services import firecrawl
    from hif.zona import noticias
    if not noticias._cobrar(CREDITOS):
        return []
    d = firecrawl.search(q, limit=RESULTADOS, country="cl", location="Chile",
                         scrapeOptions={"formats": ["markdown"], "onlyMainContent": True})
    return list((d.get("web") if isinstance(d, dict) else d) or [])


def _cuantil(valores: list[float], q: float) -> float:
    v = sorted(valores)
    if len(v) == 1:
        return v[0]
    pos = (len(v) - 1) * q
    i = int(pos)
    return v[i] + (v[min(i + 1, len(v) - 1)] - v[i]) * (pos - i)


def _referencia(comuna: str, operacion: str, tipo: str) -> dict[str, Any] | None:
    """La mediana del m² del Índice Aguila para la comuna, la operación y el tipo, con su fecha y su fuente."""
    if not precios.disponible():
        return None
    k = cercanos.clave(comuna)
    datos = precios._datos()
    fila = next((c for c in (datos.get("comunas") or {}).values() if cercanos.clave(c.get("comuna", "")) == k), None)
    t = ((fila or {}).get("aguila") or {}).get(operacion, {}).get(tipo)
    if not t:
        return None
    f = precios.fuente("aguila")
    return {"mediana_m2": t["mediana_m2"], "p25_m2": t.get("p25_m2"), "p75_m2": t.get("p75_m2"),
            "unidad": t.get("unidad"), "avisos": t.get("avisos"), "datos_al": t.get("datos_al"),
            "fuente": f.get("fuente"), "url": f.get("url")}


def resumir(avisos: list[dict[str, Any]], referencia: dict[str, Any] | None) -> dict[str, Any]:
    """Mediana y rango del precio y del m², y la variación frente a la referencia (si hay avisos suficientes)."""
    precios_ = [a["precio"] for a in avisos]
    por_m2 = [a["precio_m2"] for a in avisos if a.get("precio_m2")]
    r: dict[str, Any] = {"avisos": len(avisos), "con_superficie": len(por_m2), "suficientes": len(avisos) >= MIN_AVISOS}
    if r["suficientes"]:
        r |= {"mediana": round(statistics.median(precios_), 1), "p25": round(_cuantil(precios_, .25), 1),
              "p75": round(_cuantil(precios_, .75), 1)}
    if len(por_m2) >= MIN_AVISOS:
        r |= {"mediana_m2": round(statistics.median(por_m2), 2), "p25_m2": round(_cuantil(por_m2, .25), 2),
              "p75_m2": round(_cuantil(por_m2, .75), 2)}
        if referencia and referencia.get("mediana_m2"):
            r["variacion_pct"] = round((r["mediana_m2"] / referencia["mediana_m2"] - 1) * 100, 1)
    return r


def _n(x: float, d: int = 0) -> str:
    return f"{x:,.{d}f}".replace(",", "§").replace(".", ",").replace("§", ".")


def frase(r: dict[str, Any]) -> str:
    """El resumen en una o dos frases, con las cifras tal como quedan en el resultado."""
    res, ref = r["resumen"], r.get("referencia")
    moneda = "UF" if r["operacion"] == "venta" else "$"
    fmt = (lambda x: f"UF {_n(x)}") if moneda == "UF" else (lambda x: f"${_n(x)}")
    fmt_m2 = (lambda x: f"UF {_n(x, 1)}") if moneda == "UF" else (lambda x: f"${_n(x)}")
    que = f"{'casas' if r['tipo'] == 'casa' else 'departamentos'} en {r['operacion']} en {r['zona']}"
    ref_txt = (f" Como referencia, el Índice Aguila de la comuna da una mediana de {fmt_m2(ref['mediana_m2'])} el m² "
               f"(datos al {ref['datos_al']})." if ref else "")
    if not res["avisos"]:
        return f"No encontramos avisos de {que} con precio legible." + ref_txt
    if not res["suficientes"]:
        return (f"Encontramos {res['avisos']} aviso{'s' if res['avisos'] != 1 else ''} de {que}: muy pocos para "
                f"estimar un precio (hacen falta {MIN_AVISOS})." + ref_txt)
    partes = [f"En {res['avisos']} avisos de {que}, la mitad pide menos de {fmt(res['mediana'])} "
              f"(entre {fmt(res['p25'])} y {fmt(res['p75'])} el 50 % del medio)."]
    if "mediana_m2" in res:
        partes.append(f"El m² se pide a {fmt_m2(res['mediana_m2'])}")
        if "variacion_pct" in res and ref:
            v = res["variacion_pct"]
            sentido = ("parecido a" if abs(v) < 5 else f"{_n(abs(v), 1)} % {'sobre' if v > 0 else 'bajo'}")
            partes[-1] += (f", {sentido} la mediana del Índice Aguila de la comuna ({fmt_m2(ref['mediana_m2'])}, "
                           f"datos al {ref['datos_al']}).")
        else:
            partes[-1] += "."
    return " ".join(partes)


def de_lugar(lugar: Any, pedido: dict[str, str]) -> dict[str, Any]:
    """`estimar` para un lugar ya ubicado (hif/zona/tipos.py · Lugar): un barrio o una dirección afinan la búsqueda."""
    sector = lugar.nombre.split(",")[0].strip() if lugar.alcance != "comuna" and lugar.nombre else ""
    return estimar(lugar.comuna, sector, pedido["operacion"], pedido["tipo"])


def estimar(comuna: str, sector: str = "", operacion: str = "venta", tipo: str = "casa", *,
            hoy: date | None = None) -> dict[str, Any]:
    """Busca avisos de la zona y estima su precio. Siempre devuelve el mismo formato, con `certeza: aproximado`."""
    operacion = operacion if operacion in OPERACIONES else "venta"
    tipo = tipo if tipo in TIPOS else "casa"
    comuna, sector = " ".join(comuna.split())[:80], " ".join((sector or "").split())[:80]
    clave = (cercanos.clave(comuna), cercanos.clave(sector), operacion, tipo)
    with _candado:
        if (c := _cache.get(clave)) and time.monotonic() - c[0] < CACHE_S:
            return c[1]
    hoy = hoy or date.today()
    q = consulta(comuna, sector, operacion, tipo)
    avisos: list[dict[str, Any]] = []
    vistos: set[tuple[float, float | None]] = set()
    paginas: list[dict[str, str]] = []
    for fila in _buscar(q) if disponible() else []:
        url = fila.get("url") or ""
        texto = "\n".join(str(fila.get(k) or "") for k in ("title", "description", "markdown"))
        encontrados = 0
        for a in leer(texto, operacion):
            if (a["precio"], a["m2"]) in vistos or len(avisos) >= MAX_AVISOS:
                continue
            vistos.add((a["precio"], a["m2"]))
            avisos.append({**a, "url": url, "portal": portal_de(url), "leido": hoy.isoformat()})
            encontrados += 1
        paginas.append({"url": url, "portal": portal_de(url), "titulo": str(fila.get("title") or "")[:160],
                        "avisos": encontrados})
    referencia = _referencia(comuna, operacion, tipo)
    zona = f"{sector}, {comuna}" if sector and cercanos.clave(sector) != cercanos.clave(comuna) else comuna
    r = {"zona": zona, "comuna": comuna, "sector": sector, "operacion": operacion, "tipo": tipo, "busqueda": q,
         "fecha": hoy.isoformat(), "certeza": "aproximado", "avisos": avisos, "paginas": paginas,
         "resumen": resumir(avisos, referencia), "referencia": referencia,
         "portales": sorted({a["portal"] for a in avisos}),
         "advertencias": list(NO_CUBRE) + ([] if disponible() else
                                           ["La búsqueda de avisos no está disponible ahora (sin Firecrawl o sin "
                                            "cupo del día): solo va la referencia de la comuna."])}
    r["texto"] = frase(r)
    if ref_txt := precios.texto_comuna(comuna):
        r["texto_comuna"] = ref_txt
    with _candado:
        _cache[clave] = (time.monotonic(), r)
    return r


# ---------- reconocer la pregunta ----------

_PIDE_PRECIO = re.compile(r"precio|valor|vale|cuesta|sale|cobran|piden|arriend|arrendar|\buf\b", re.I)
_VIVIENDA = re.compile(r"\b(?:casas?|depas?|deptos?|departamentos?|viviendas?|propiedad(?:es)?|terrenos?|inmuebles?|"
                       r"parcelas?|m2|m²|metro cuadrado)\b|arriend", re.I)
_SOLA = re.compile(r"plusval[ií]a|valoriza|devalu|precio de las? (?:casas|viviendas|propiedades)", re.I)


def detectar(pregunta: str) -> dict[str, str] | None:
    """¿La pregunta pide el precio de la vivienda? Devuelve la operación y el tipo que se deducen, o None."""
    p = pregunta or ""
    if re.search(r"tasaci[oó]n|tasar", p, re.I):  # tasar una propiedad en particular no lo hacemos
        return None
    if not (_SOLA.search(p) or (_PIDE_PRECIO.search(p) and _VIVIENDA.search(p))):
        return None
    operacion = "arriendo" if re.search(r"arriend|arrendar", p, re.I) else "venta"
    tipo = "departamento" if re.search(r"\bdepa|departamento|depto", p, re.I) else "casa"
    return {"operacion": operacion, "tipo": tipo}
