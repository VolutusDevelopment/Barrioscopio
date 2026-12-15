"""Precio estimado de la vivienda en una zona, leído de avisos publicados en internet (#164).

    estimar(comuna, sector="", operacion="venta", tipo="casa")  ─▶ los avisos encontrados, su mediana y cómo se
                                                                    compara con la referencia de la comuna

Busca con Firecrawl (como hif/zona/noticias.py) avisos de venta o arriendo de la zona en los portales que publican en
abierto (Portal Inmobiliario, Mercado Libre, Toctoc, Yapo, Chilepropiedades, iCasas…) y en cualquier otra página que
devuelva el buscador. De cada aviso saca, **con reglas, no con una IA**, el precio (UF o pesos), la superficie y los
dormitorios, y guarda el fragmento literal del que salieron con su enlace: ninguna cifra que no esté en la fuente.

Con eso estima:
- la mediana del precio pedido y del precio por m², con su rango (p25–p75) y cuántos avisos la sostienen;
- la **tendencia oficial**: cuánto subió o bajó en 1, 5 y 10 años el precio pagado en la zona, según el Índice de
  Precios de Vivienda del Banco Central (compraventas del SII, hif/zona/ipv.py), que sí es «oficial»;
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

from hif.zona import cercanos, ipv, precios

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

# Resiliencia: nada de aquí debe botar una investigación. Cada búsqueda se reintenta ante un error pasajero, se prueba
# otra forma de buscar si la primera trae poco, cada página se lee por separado, todo tiene un tiempo máximo y, si aun
# así no hay avisos, se entrega el último resultado bueno (con su fecha) o la referencia de la comuna.
REINTENTOS = 3                     # intentos por búsqueda ante un error pasajero
ESPERA_S = (0.6, 1.8, 4.0)         # espera antes de cada reintento
TIEMPO_MAX_S = 45.0                # tope de toda la estimación: después se responde con lo que haya
CACHE_FALLO_S = 600                # un resultado sin avisos por fallas se vuelve a intentar a los 10 min
VIGENCIA_RESPALDO_S = 7 * 86400    # el último resultado bueno sirve de respaldo hasta 7 días
MAX_TEXTO = 300_000                # caracteres que se leen de una página (una página enorme no traba el lector)
PASAJEROS = {None, 408, 409, 425, 429, 500, 502, 503, 504, 520, 522, 524}

_cache: dict[tuple[str, ...], tuple[float, dict[str, Any]]] = {}
_buenos: dict[tuple[str, ...], tuple[float, dict[str, Any]]] = {}   # el último resultado con avisos suficientes
_candado = threading.Lock()


def disponible() -> bool:
    """Se puede buscar cuando se pueden buscar noticias: hay Firecrawl y, en el sitio público, cupo del día."""
    try:
        from hif.zona import noticias
        return bool(noticias.disponible())
    except Exception as exc:  # noqa: BLE001  (sin poder saberlo, no se busca)
        log.warning("No se pudo saber si hay búsqueda de avisos (%s).", exc)
        return False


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
    la superficie y los dormitorios se buscan entre ese precio y el siguiente. `fragmento` es el texto literal.
    Nunca lanza: un texto que no se puede leer devuelve []."""
    try:
        return _leer(texto, operacion)
    except Exception as exc:  # noqa: BLE001  (una página rara no bota las demás)
        log.warning("No se pudo leer una página de avisos (%s).", exc)
        return []


def _leer(texto: Any, operacion: str) -> list[dict[str, Any]]:
    operacion = operacion if operacion in OPERACIONES else "venta"
    texto = (texto if isinstance(texto, str) else str(texto or ""))[:MAX_TEXTO]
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


def consultas(comuna: str, sector: str, operacion: str, tipo: str) -> list[str]:
    """La búsqueda principal y las de respaldo, en orden: si la primera trae pocos avisos se prueban las otras."""
    principal = consulta(comuna, sector, operacion, tipo)
    plural = "casas" if tipo == "casa" else "departamentos"
    salida = [principal, f"{plural} {operacion} {comuna} portalinmobiliario", f"{plural} {operacion} {comuna} mercadolibre",
              f"{plural} {operacion} {comuna} toctoc yapo"]
    if sector:  # sin el barrio, la comuna sola trae más
        salida.insert(1, consulta(comuna, "", operacion, tipo))
    return list(dict.fromkeys(salida))


def _pasajero(exc: Exception) -> bool:
    """¿Vale la pena reintentar? Caídas de red, tiempos agotados, 429 y 5xx sí; una llave mala o un 400, no."""
    import httpx

    from hif.http import ServiceError
    if isinstance(exc, (httpx.TimeoutException, httpx.TransportError, TimeoutError, ConnectionError)):
        return True
    if isinstance(exc, ServiceError):
        return getattr(exc, "status", None) in PASAJEROS
    return False


def _una_busqueda(q: str, con_paginas: bool, hasta: float, problemas: list[str]) -> list[dict[str, Any]] | None:
    """Una búsqueda con reintentos. None si no se pudo (y por qué queda en `problemas`)."""
    from hif import config
    from hif.services import firecrawl
    from hif.zona import noticias
    if config.missing("firecrawl"):
        problemas.append("sin llave de Firecrawl")
        return None
    if not noticias._cobrar(CREDITOS if con_paginas else 2):
        problemas.append("sin cupo de búsquedas del día")
        return None
    opciones: dict[str, Any] = {"country": "cl", "location": "Chile"}
    if con_paginas:
        opciones["scrapeOptions"] = {"formats": ["markdown"], "onlyMainContent": True}
    for intento in range(REINTENTOS):
        if time.monotonic() >= hasta:
            problemas.append("se acabó el tiempo")
            return None
        try:
            d = firecrawl.search(q, limit=RESULTADOS, **opciones)
            filas = d.get("web") if isinstance(d, dict) else d
            return [f for f in (filas or []) if isinstance(f, dict)]
        except Exception as exc:  # noqa: BLE001
            log.warning("Búsqueda de avisos «%s» falló (intento %d): %s", q, intento + 1, exc)
            if not _pasajero(exc) or intento == REINTENTOS - 1:
                problemas.append(f"la búsqueda falló ({str(exc)[:80]})")
                return None
            time.sleep(min(ESPERA_S[intento], max(0.0, hasta - time.monotonic())))
    return None


def _buscar(q: str | list[str], hasta: float | None = None, problemas: list[str] | None = None,
            suficientes: Any = None) -> list[dict[str, Any]]:
    """Las páginas de resultados de una o varias búsquedas. Primero con el texto de cada página; si eso falla, solo
    los títulos y resúmenes del buscador (más rápido). Se detiene cuando `suficientes(filas)` es verdadero."""
    hasta = hasta or time.monotonic() + TIEMPO_MAX_S
    problemas = problemas if problemas is not None else []
    filas: list[dict[str, Any]] = []
    vistas: set[str] = set()
    for una in ([q] if isinstance(q, str) else q):
        tanda = _una_busqueda(una, True, hasta, problemas)
        if tanda is None and time.monotonic() < hasta and "sin cupo" not in " ".join(problemas) \
                and "sin llave" not in " ".join(problemas):
            tanda = _una_busqueda(una, False, hasta, problemas)  # sin leer las páginas: solo lo que dice el buscador
        for f in tanda or []:
            url = str(f.get("url") or "")
            if url and url in vistas:
                continue
            vistas.add(url)
            filas.append(f)
        if (suficientes and suficientes(filas)) or time.monotonic() >= hasta or "sin cupo" in " ".join(problemas) \
                or "sin llave" in " ".join(problemas):
            break
    return filas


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
    nombre, alcance = str(getattr(lugar, "nombre", "") or ""), getattr(lugar, "alcance", "comuna")
    sector = nombre.split(",")[0].strip() if alcance != "comuna" and nombre else ""
    pedido = pedido or {}
    return estimar(str(getattr(lugar, "comuna", "") or ""), sector, pedido.get("operacion", "venta"),
                   pedido.get("tipo", "casa"))


def _texto(x: Any, largo: int = 80) -> str:
    return " ".join(str(x or "").split())[:largo]


def _avisos_de(filas: list[dict[str, Any]], operacion: str, hoy: date) -> tuple[list[dict[str, Any]], list[dict]]:
    avisos: list[dict[str, Any]] = []
    vistos: set[tuple[float, float | None]] = set()
    paginas: list[dict[str, Any]] = []
    for fila in filas:
        try:
            url = str(fila.get("url") or "")
            texto = "\n".join(str(fila.get(k) or "") for k in ("title", "description", "markdown"))
            encontrados = 0
            for a in leer(texto, operacion):
                if (a["precio"], a["m2"]) in vistos or len(avisos) >= MAX_AVISOS:
                    continue
                vistos.add((a["precio"], a["m2"]))
                avisos.append({**a, "url": url, "portal": portal_de(url), "leido": hoy.isoformat()})
                encontrados += 1
            paginas.append({"url": url, "portal": portal_de(url), "titulo": _texto(fila.get("title"), 160),
                            "avisos": encontrados})
        except Exception as exc:  # noqa: BLE001  (una fila rara no bota las demás)
            log.warning("Fila de búsqueda de avisos ilegible (%s).", exc)
    return avisos, paginas


def _seguro(funcion: Any, *args: Any, defecto: Any = None) -> Any:
    try:
        return funcion(*args)
    except Exception as exc:  # noqa: BLE001
        log.warning("%s falló (%s).", getattr(funcion, "__name__", funcion), exc)
        return defecto


def estimar(comuna: str, sector: str = "", operacion: str = "venta", tipo: str = "casa", *,
            hoy: date | None = None) -> dict[str, Any]:
    """Busca avisos de la zona y estima su precio. Siempre devuelve el mismo formato, con `certeza: aproximado`, y
    **nunca lanza**: si todo falla, va el último resultado bueno (con su fecha) o solo la referencia de la comuna."""
    operacion = operacion if operacion in OPERACIONES else "venta"
    tipo = tipo if tipo in TIPOS else "casa"
    comuna, sector = _texto(comuna), _texto(sector)
    hoy = hoy or date.today()
    clave = (cercanos.clave(comuna), cercanos.clave(sector), operacion, tipo)
    with _candado:
        if (c := _cache.get(clave)) and time.monotonic() - c[0] < (CACHE_S if c[1]["resumen"]["suficientes"]
                                                                    else CACHE_FALLO_S):
            return c[1]
    try:
        r = _estimar(comuna, sector, operacion, tipo, hoy)
    except Exception as exc:  # noqa: BLE001  (lo último que se pierde es la respuesta)
        log.exception("La estimación de precio de %s falló: %s", comuna, exc)
        r = _vacio(comuna, sector, operacion, tipo, hoy, [f"La búsqueda de avisos falló ({str(exc)[:80]})."])
    with _candado:
        if r["resumen"]["suficientes"]:
            _buenos[clave] = (time.time(), r)
        elif (b := _buenos.get(clave)) and time.time() - b[0] < VIGENCIA_RESPALDO_S:
            r = {**b[1], "advertencias": b[1]["advertencias"] + [
                f"Hoy no pudimos leer avisos nuevos: va el último resultado, leído el {b[1]['fecha']}."]}
        _cache[clave] = (time.monotonic(), r)
    return r


def _vacio(comuna: str, sector: str, operacion: str, tipo: str, hoy: date, problemas: list[str]) -> dict[str, Any]:
    return _armar(comuna, sector, operacion, tipo, hoy, [], [], "", problemas)


def _armar(comuna: str, sector: str, operacion: str, tipo: str, hoy: date, avisos: list[dict], paginas: list[dict],
           q: str, problemas: list[str]) -> dict[str, Any]:
    referencia = _seguro(_referencia, comuna, operacion, tipo)
    zona = f"{sector}, {comuna}" if sector and cercanos.clave(sector) != cercanos.clave(comuna) else comuna
    r = {"zona": zona, "comuna": comuna, "sector": sector, "operacion": operacion, "tipo": tipo, "busqueda": q,
         "fecha": hoy.isoformat(), "certeza": "aproximado", "avisos": avisos, "paginas": paginas,
         "resumen": resumir(avisos, referencia), "referencia": referencia,
         "portales": sorted({a["portal"] for a in avisos}), "advertencias": list(NO_CUBRE), "problemas": problemas}
    if problemas and len(avisos) < MIN_AVISOS:
        r["advertencias"].append("La búsqueda de avisos no funcionó del todo ahora (" + "; ".join(
            dict.fromkeys(problemas)) + "): " + ("solo va la referencia de la comuna." if referencia else
                                                  "inténtalo más tarde."))
    r["ipv"] = _seguro(ipv.tendencia, comuna, tipo)  # si suben o bajan: compraventas, Banco Central (oficial)
    r["texto"] = _seguro(frase, r, defecto="") or f"No pudimos estimar el precio en {zona}."
    if r["ipv"] and r["ipv"].get("texto"):
        r["texto"] += " " + r["ipv"]["texto"]
    if ref_txt := _seguro(precios.texto_comuna, comuna):
        r["texto_comuna"] = ref_txt
    return r


def _estimar(comuna: str, sector: str, operacion: str, tipo: str, hoy: date) -> dict[str, Any]:
    if not comuna:
        return _vacio(comuna, sector, operacion, tipo, hoy, ["falta la comuna"])
    problemas: list[str] = []
    qs = consultas(comuna, sector, operacion, tipo)
    filas: list[dict[str, Any]] = []
    if disponible():
        def suficientes(fs: list[dict[str, Any]]) -> bool:
            return len(_avisos_de(fs, operacion, hoy)[0]) >= MIN_AVISOS * 2
        filas = _buscar(qs, time.monotonic() + TIEMPO_MAX_S, problemas, suficientes)
    else:
        problemas.append("sin Firecrawl o sin cupo del día")
    avisos, paginas = _avisos_de(filas, operacion, hoy)
    return _armar(comuna, sector, operacion, tipo, hoy, avisos, paginas, qs[0], problemas)


# ---------- reconocer la pregunta ----------

_PIDE_PRECIO = re.compile(r"precio|valor|vale|cuesta|sale|cobran|piden|arriend|arrendar|\buf\b", re.I)
_VIVIENDA = re.compile(r"\b(?:casas?|depas?|deptos?|departamentos?|viviendas?|propiedad(?:es)?|terrenos?|inmuebles?|"
                       r"parcelas?|m2|m²|metro cuadrado)\b|arriend", re.I)
_SOLA = re.compile(r"plusval[ií]a|valoriza|devalu|precio de las? (?:casas|viviendas|propiedades)", re.I)


def detectar(pregunta: str) -> dict[str, str] | None:
    """¿La pregunta pide el precio de la vivienda? Devuelve la operación y el tipo que se deducen, o None."""
    p = pregunta if isinstance(pregunta, str) else ""
    if re.search(r"tasaci[oó]n|tasar", p, re.I):  # tasar una propiedad en particular no lo hacemos
        return None
    if not (_SOLA.search(p) or (_PIDE_PRECIO.search(p) and _VIVIENDA.search(p))):
        return None
    operacion = "arriendo" if re.search(r"arriend|arrendar", p, re.I) else "venta"
    tipo = "departamento" if re.search(r"\bdepa|departamento|depto", p, re.I) else "casa"
    return {"operacion": operacion, "tipo": tipo}


# ---------- autónomo: solo coordenadas ----------

TIEMPO_PUNTO_S = 60.0    # tope de toda la consulta por coordenadas (las combinaciones corren en paralelo)
_CHILE = (-56.0, -17.4, -109.5, -66.0)  # sur, norte, oeste, este (con Isla de Pascua)


class PuntoInvalido(ValueError):
    """Las coordenadas no son números o no caen en ninguna comuna de Chile."""


def _barrio(lat: float, lon: float, problemas: list[str]) -> str:
    """El barrio del punto (OpenStreetMap). Sin barrio, la búsqueda sigue por comuna: nunca bota la consulta."""
    try:
        from hif.services import nominatim
        return _texto(nominatim.barrio_de(lat, lon))
    except Exception as exc:  # noqa: BLE001
        log.warning("No se pudo saber el barrio de %s,%s (%s).", lat, lon, exc)
        problemas.append("no se pudo saber el barrio: se buscó en toda la comuna")
        return ""


def por_punto(lat: Any, lon: Any, operacion: str = "", tipo: str = "", *, barrio: bool = True,
              hoy: date | None = None) -> dict[str, Any]:
    """Todo lo que se sabe del precio de la vivienda alrededor de un punto, **a partir solo de sus coordenadas**.

    1. Ubica la comuna con los límites oficiales precargados (sin red) y el barrio con OpenStreetMap.
    2. Busca y lee los avisos de cada combinación pedida (venta/arriendo × casa/departamento; vacío = todas), en
       paralelo, cada una con sus reintentos y respaldos (`estimar`).
    3. Suma la tendencia oficial del Banco Central (IPV) y la referencia de la comuna (Índice Aguila, SII).

    Lanza PuntoInvalido solo si el punto no es de Chile; todo lo demás vuelve como `problemas` y `advertencias`."""
    from concurrent.futures import ThreadPoolExecutor, wait

    from hif.zona import cuadra
    t0 = time.monotonic()
    try:
        la, lo = float(lat), float(lon)
    except (TypeError, ValueError):
        raise PuntoInvalido(f"Las coordenadas no son números: {lat!r}, {lon!r}.") from None
    if not (_CHILE[0] <= la <= _CHILE[1] and _CHILE[2] <= lo <= _CHILE[3]):
        raise PuntoInvalido(f"El punto {la}, {lo} no está en Chile (¿lat y lon al revés?).")
    c = _seguro(cuadra.comuna_de, la, lo)
    if not c or not c.get("comuna"):
        raise PuntoInvalido(f"El punto {la}, {lo} no cae en ninguna comuna (¿está en el mar?).")
    comuna, hoy = c["comuna"], hoy or date.today()
    problemas: list[str] = []
    sector = _barrio(la, lo, problemas) if barrio else ""
    combinaciones = [(o, t) for o in ((operacion,) if operacion in OPERACIONES else OPERACIONES)
                     for t in ((tipo,) if tipo in TIPOS else TIPOS)]
    resultados: dict[str, dict[str, Any]] = {}
    pool = ThreadPoolExecutor(max_workers=len(combinaciones))
    try:
        futuros = {pool.submit(estimar, comuna, sector, o, t, hoy=hoy): (o, t) for o, t in combinaciones}
        hechos, pendientes = wait(futuros, timeout=max(0.1, TIEMPO_PUNTO_S - (time.monotonic() - t0)))
        for f in hechos:
            o, t = futuros[f]
            resultados[f"{o}_{t}"] = f.result()   # estimar nunca lanza
        for f in pendientes:
            o, t = futuros[f]
            problemas.append(f"{o} de {t}: no terminó a tiempo")
            resultados[f"{o}_{t}"] = _vacio(comuna, sector, o, t, hoy, ["no terminó a tiempo"])
    finally:
        pool.shutdown(wait=False, cancel_futures=True)
    orden = [f"{o}_{t}" for o, t in combinaciones]
    resultados = {k: resultados[k] for k in orden}
    textos = [r["texto"].split(" Según el Índice de Precios de Vivienda")[0] for r in resultados.values()]
    tendencia = _seguro(ipv.tendencia, comuna, tipo if tipo in TIPOS else "")
    return {
        "punto": {"lat": la, "lon": lo}, "comuna": comuna, "cut": c.get("cut", ""), "region": c.get("region", ""),
        "barrio": sector, "fecha": hoy.isoformat(), "certeza": "aproximado",
        "resumen": " ".join(dict.fromkeys(textos)) + (f" {tendencia['texto']}" if tendencia else ""),
        "resultados": resultados,
        "ipv": tendencia,
        "referencia_comuna": _seguro(precios.texto_comuna, comuna),
        "avisos_total": sum(r["resumen"]["avisos"] for r in resultados.values()),
        "problemas": list(dict.fromkeys(problemas + [p for r in resultados.values() for p in r.get("problemas", [])])),
        "advertencias": list(NO_CUBRE) + ["El barrio sale de OpenStreetMap: los avisos son de la zona que nombran, "
                                          "no de un radio exacto alrededor del punto."],
        "fuentes": [{"fuente": "Límites comunales oficiales (precargados)", "certeza": "oficial"},
                    {"fuente": "© OpenStreetMap (barrio)", "certeza": "aproximado"},
                    {"fuente": "Avisos de portales inmobiliarios (Firecrawl)", "certeza": "aproximado"}]
                   + ([{"fuente": tendencia["fuente"], "url": tendencia["url"], "certeza": "oficial"}]
                      if tendencia else []),
        "segundos": round(time.monotonic() - t0, 1),
    }


def main(argv: list[str] | None = None) -> int:
    """Uso autónomo desde la terminal: `python -m hif.zona.avisos -33.4569 -70.5977 [--operacion venta] [--tipo casa]`.
    Imprime el JSON completo. Código de salida 2 si el punto no es de Chile."""
    import argparse
    import json
    import sys
    ap = argparse.ArgumentParser(description="Precio de la vivienda alrededor de un punto (solo coordenadas).")
    ap.add_argument("lat", type=float)
    ap.add_argument("lon", type=float)
    ap.add_argument("--operacion", choices=OPERACIONES, default="")
    ap.add_argument("--tipo", choices=TIPOS, default="")
    ap.add_argument("--sin-barrio", action="store_true", help="no consultar OpenStreetMap: buscar por comuna")
    a = ap.parse_args(argv)
    try:
        r = por_punto(a.lat, a.lon, a.operacion, a.tipo, barrio=not a.sin_barrio)
    except PuntoInvalido as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(r, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
