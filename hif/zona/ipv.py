"""¿Suben o bajan los precios de la vivienda en la zona de una comuna? El IPV del Banco Central (#164).

    tendencia("Ñuñoa", "departamento")  ─▶ la serie de su zona (RM Oriente Dptos), el último trimestre y la variación
                                           en 1, 5 y 10 años

El Índice de Precios de Vivienda se calcula con las compraventas inscritas en el SII, no con avisos: es la referencia
oficial de cuánto cambia el precio pagado. No es por comuna: es por zona (Norte, Centro, Sur, Región Metropolitana y
cuatro sectores de Santiago). Qué comuna va en cada zona es el Anexo 1 de la metodología del Banco Central (Estudios
Económicos Estadísticos 139); una comuna de la RM que el anexo no nombra usa la serie de toda la RM.

Lee solo data/comunas/ipv.json (scripts/precargar_ipv.py). Nunca lanza: sin dato, devuelve None.
"""
from __future__ import annotations

import json
import logging
from functools import lru_cache
from pathlib import Path
from typing import Any

from hif.zona import cercanos

log = logging.getLogger(__name__)

RUTA = Path(__file__).resolve().parents[2] / "data" / "comunas" / "ipv.json"
PRECIOS = RUTA.with_name("precios.json")   # trae el código CUT de las 346 comunas (la región son sus dos primeros dígitos)

# Anexo 1: regiones por código CUT
REGIONES = {"Zona Norte": ("15", "01", "02", "03"),
            "Zona Centro": ("04", "05", "06", "07", "16"),
            "Zona Sur": ("08", "09", "14", "10", "11", "12")}
# Anexo 1: comunas de la Región Metropolitana por sector
SECTORES_RM = {
    "RM Centro": ("Santiago", "Recoleta", "Independencia"),
    "RM Poniente": ("Quinta Normal", "Maipú", "Pudahuel", "Renca", "Conchalí", "Lo Prado", "Cerro Navia",
                    "Estación Central", "Huechuraba", "Cerrillos", "Colina", "Lampa", "Tiltil", "Talagante",
                    "Isla de Maipo", "El Monte", "Padre Hurtado", "Melipilla", "María Pinto", "Curacaví", "San Pedro",
                    "Alhué"),
    "RM Oriente": ("Providencia", "Ñuñoa", "Las Condes", "Vitacura", "La Florida", "Macul", "Peñalolén",
                   "Lo Barnechea", "La Reina"),
    "RM Sur": ("San Miguel", "La Cisterna", "La Granja", "San Ramón", "La Pintana", "Pedro Aguirre Cerda",
               "San Joaquín", "Lo Espejo", "El Bosque", "Puente Alto", "Pirque", "San José de Maipo", "San Bernardo",
               "Calera de Tango", "Buin", "Paine"),
}
_SECTOR = {cercanos.clave(c): s for s, comunas in SECTORES_RM.items() for c in comunas}
_POR_TIPO = {"RM Oriente": {"casa": "RM Oriente Casas", "departamento": "RM Oriente Dptos"}}
_NACIONAL = {"casa": "IPV Casas", "departamento": "IPV Departamentos", "": "IPV General"}


@lru_cache(maxsize=1)
def _datos() -> dict[str, Any]:
    try:
        return json.loads(RUTA.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        log.warning("No se pudo leer %s (%s).", RUTA.name, exc)
        return {}


@lru_cache(maxsize=1)
def _cuts() -> dict[str, tuple[str, str]]:
    """clave de la comuna ▶ (CUT, nombre)."""
    try:
        comunas = json.loads(PRECIOS.read_text(encoding="utf-8")).get("comunas") or {}
    except (OSError, ValueError):
        return {}
    return {cercanos.clave(c.get("comuna", "")): (cut, c.get("comuna", "")) for cut, c in comunas.items()}


def disponible() -> bool:
    return bool(_datos().get("series"))


def zona_de(comuna: str) -> str | None:
    """La serie de zona del IPV que corresponde a la comuna, o None si no se reconoce la comuna."""
    k = cercanos.clave(comuna or "")
    if k in _SECTOR:
        return _SECTOR[k]
    cut = (_cuts().get(k) or ("", ""))[0]
    if not cut:
        return None
    if cut[:2] == "13":
        return "Región Metropolitana"
    return next((z for z, regiones in REGIONES.items() if cut[:2] in regiones), None)


def _variacion(serie: list[float | None], atras: int) -> float | None:
    if len(serie) <= atras or serie[-1] is None or not serie[-1 - atras]:
        return None
    return round((serie[-1] / serie[-1 - atras] - 1) * 100, 1)


def _trimestre(periodo: str) -> str:
    """«2026-T2» ▶ «2.º trimestre de 2026»."""
    try:
        anio, t = periodo.split("-T")
        return f"{t}.º trimestre de {anio}"
    except ValueError:
        return periodo


def tendencia(comuna: str, tipo: str = "") -> dict[str, Any] | None:
    """La serie del IPV de la zona de la comuna (por tipo, si la zona lo tiene) y cuánto cambió. None sin dato."""
    try:
        return _tendencia(comuna, tipo)
    except Exception as exc:  # noqa: BLE001  (el IPV es un agregado: nunca bota la respuesta)
        log.warning("IPV de %s no disponible (%s).", comuna, exc)
        return None


def _tendencia(comuna: str, tipo: str) -> dict[str, Any] | None:
    d = _datos()
    series, periodos = d.get("series") or {}, d.get("periodos") or []
    zona = zona_de(comuna)
    nombre = _POR_TIPO.get(zona or "", {}).get(tipo) or zona
    if not nombre or nombre not in series:
        nombre, alcance = _NACIONAL.get(tipo, "IPV General"), "nacional"
    else:
        alcance = "zona"
    serie = series.get(nombre) or []
    # el último trimestre con dato (una serie puede venir con huecos al final)
    while serie and serie[-1] is None:
        serie = serie[:-1]
    if not serie:
        return None
    hasta = periodos[len(serie) - 1]
    fuente = d.get("fuente") or {}
    r = {"serie": nombre, "zona": zona, "alcance": alcance, "periodo": hasta, "valor": serie[-1],
         "var_1_anio_pct": _variacion(serie, 4), "var_5_anios_pct": _variacion(serie, 20),
         "var_10_anios_pct": _variacion(serie, 40),
         "historia": [{"periodo": p, "valor": v} for p, v in zip(periodos[len(serie) - 40:len(serie)],
                                                                 serie[-40:]) if v is not None],
         "certeza": "oficial", "fuente": fuente.get("fuente"), "url": fuente.get("url"),
         "metodologia": fuente.get("metodologia")}
    r["texto"] = frase(r, comuna)
    return r


def _pct(x: float) -> str:
    return f"{abs(x):.1f}".replace(".", ",") + " %"


def frase(r: dict[str, Any], comuna: str = "") -> str:
    """Una frase con las cifras del resultado: cuánto cambió el precio pagado en la zona."""
    donde = (f"en la zona de {comuna} ({r['serie']})" if r["alcance"] == "zona" else
             f"en el país ({r['serie']}; el Banco Central no publica una serie para la zona de {comuna})" if comuna
             else f"en el país ({r['serie']})")
    partes = []
    for clave, plazo in (("var_1_anio_pct", "un año"), ("var_5_anios_pct", "cinco años")):
        if (v := r.get(clave)) is not None:
            partes.append(f"{'subió' if v > 0 else 'bajó' if v < 0 else 'no cambió'} "
                          f"{_pct(v) + ' ' if v else ''}en {plazo}")
    if not partes:
        return ""
    return (f"Según el Índice de Precios de Vivienda del Banco Central (compraventas, al {_trimestre(r['periodo'])}), "
            f"el precio pagado {donde} " + " y ".join(partes) + ".")
