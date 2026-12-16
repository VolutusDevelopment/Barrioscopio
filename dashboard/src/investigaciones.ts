import { useCallback, useRef, useState } from "react";
import { ErrorApi, investigar, pasajero } from "./api";
import { INICIAL, reducir, type Accion, type Estado } from "./estado";
import type { Consulta, Evento, Hallazgo } from "./tipos";

/**
 * Varias investigaciones a la vez, una por lugar (Temuco, Copiapó, Vallenar…). Cada una corre las 4 etapas de siempre
 * con su propia copia del reductor (estado.ts) y su propio AbortController: la API ya atiende varias en paralelo.
 */
export interface Investigacion {
  id: string;
  /** Número en la conversación (#1, #2…): así la nombra AnIA si hay dos del mismo lugar. */
  n: number;
  consulta: Consulta;
  s: Estado;
  /** Espera su turno: ya hay MAX_EN_CURSO corriendo. */
  enEspera: boolean;
}

/** Lo que se ve en el panel y el globo: un lugar, el reporte conjunto o nada (la portada). */
export type Foco = string | null;
export const CONJUNTO = "conjunto";

/** Corriendo a la vez como máximo: el navegador abre hasta 6 conexiones por servidor (3 investigaciones + la
 *  narración + el resumen comparativo caben) y las investigaciones comparten el cupo de Mistral y Firecrawl. */
export const MAX_EN_CURSO = 3;
/** Espera antes del reintento automático ante un corte pasajero (un 502 al enviar, #179). */
export const ESPERA_REINTENTO_MS = 1500;

/** El flujo de eventos terminó o se cayó antes del evento `fin` (#180). */
export const CORTADA = "La investigación se cortó antes de terminar.";
class Cortada extends Error {
  constructor() {
    super(CORTADA);
  }
}

/** Espera `ms`, o menos si se aborta. */
const esperar = (ms: number, senal: AbortSignal) => new Promise<void>((listo) => {
  const t = window.setTimeout(listo, ms);
  senal.addEventListener("abort", () => { window.clearTimeout(t); listo(); }, { once: true });
});

export const normal = (t: string) =>
  t.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/[^a-z0-9]+/g, " ").trim();
const clave = (c: Consulta) => `${normal(c.lugar)}|${normal(c.pregunta)}`;

/** Cómo se nombra el lugar en las pestañas y ante AnIA: como lo dijo la persona; si no, como lo ubicó el motor. */
export function etiquetaLugar(x: Investigacion): string {
  return x.consulta.lugar.trim() || x.s.lugar?.nombre || x.s.clasificacion?.lugar || "Sin lugar";
}

/** ¿Ya terminó (bien, con error, fuera de alcance o esperando una aclaración)? */
export const terminada = (s: Estado) => s.fase === "listo" || s.fase === "error";
/** ¿Tiene reporte? Terminó con resultados (no fuera de alcance ni esperando que la persona aclare el lugar). */
export const conReporte = (s: Estado) =>
  (s.fase === "listo" || (s.fase === "error" && !!s.ficha)) && !s.fuera && !s.aclaracion?.bloquea;

/** ¿El texto nombra este lugar? (lo que escribió la persona, la comuna o el nombre que dio el motor) */
export function mismoLugar(texto: string, x: Investigacion): boolean {
  const t = normal(texto);
  if (!t) return false;
  return [x.consulta.lugar, x.s.lugar?.comuna, x.s.lugar?.nombre].map((y) => normal(y ?? "")).filter(Boolean)
    .some((y) => y === t || y.includes(t) || t.includes(y));
}

/** Los hallazgos de un lugar: los que nombran su comuna. Los que no nombran ningún lugar investigado van a todos. */
export function hallazgosDe(x: Investigacion | undefined, hallazgos: Hallazgo[], todas: Investigacion[]): Hallazgo[] {
  if (!x) return hallazgos;
  return hallazgos.filter((h) => !normal(h.lugar ?? "") || mismoLugar(h.lugar, x) || !todas.some((y) => mismoLugar(h.lugar, y)));
}

/** Su lugar en la fila (1 = la próxima en partir), o 0 si no espera turno. */
export function puestoEnFila(x: Investigacion, todas: Investigacion[]): number {
  return x.enEspera ? todas.filter((y) => y.enEspera).findIndex((y) => y.id === x.id) + 1 : 0;
}

interface Lanzado { inv: Investigacion; nueva: boolean }

export function useInvestigaciones(alTerminar: (x: Investigacion, final: Estado) => void) {
  const [lista, setLista] = useState<Investigacion[]>([]);
  const [foco, setFocoEstado] = useState<Foco>(null);
  // la lista y el foco al día, sin esperar a React: el agente puede lanzar tres lugares seguidos
  const listaRef = useRef<Investigacion[]>([]);
  const focoRef = useRef<Foco>(null);
  const controles = useRef(new Map<string, AbortController>());
  const contador = useRef(0);
  const avisar = useRef(alTerminar);
  avisar.current = alTerminar;

  const cambiar = useCallback((fn: (xs: Investigacion[]) => Investigacion[]) => {
    listaRef.current = fn(listaRef.current);
    setLista(listaRef.current);
  }, []);
  const enfocar = useCallback((f: Foco) => {
    focoRef.current = f;
    setFocoEstado(f);
  }, []);

  const correr = useCallback((id: string) => {
    const inv = listaRef.current.find((x) => x.id === id);
    if (!inv) return;
    const control = new AbortController();
    controles.current.set(id, control);
    // el mismo reductor de siempre; el estado final queda aquí sin esperar a React
    let final = INICIAL;
    const aplicar = (a: Accion) => {
      final = reducir(final, a);
      const s = final;
      cambiar((xs) => xs.map((x) => (x.id === id ? { ...x, s, enEspera: false } : x)));
    };
    aplicar({ tipo: "empezar" });
    // Un reintento automático, uno solo, tras una espera corta:
    // - un corte pasajero antes de que llegue nada (un 502 de la API, la red que se cayó, #179);
    // - un flujo que se cortó a mitad, sin el evento `fin` (Python se cayó, la conexión se perdió, #180). Se repite
    //   desde cero, salvo que ya haya llegado la ficha: ahí queda el reporte a medias con «Reintentar», en vez de
    //   rehacer toda la consulta.
    const intentar = (n: number): Promise<void> => {
      let llegaron = false;
      let cortada = false; // el proxy de Rust avisó que Python cortó el flujo: es un corte, no un error del motor
      const alEvento = (e: Evento) => {
        llegaron = true;
        if (e.evento === "error" && e.cortada) cortada = true;
        else aplicar({ tipo: "evento", e });
      };
      return investigar(inv.consulta, alEvento, control.signal)
        .then(() => { if (cortada || final.fase === "corriendo") throw new Cortada(); }, (err) => {
          // la lectura se cayó después de que llegaron eventos: es un corte, no un error de la API
          throw llegaron && (err as Error).name !== "AbortError" && !(err instanceof ErrorApi) ? new Cortada() : err;
        })
        .catch(async (err) => {
          const otra = n === 0 && !control.signal.aborted
            && ((!llegaron && pasajero(err)) || (err instanceof Cortada && !final.ficha));
          if (!otra) throw err;
          await esperar(ESPERA_REINTENTO_MS, control.signal);
          if (control.signal.aborted) throw err;
          if (llegaron) aplicar({ tipo: "empezar" }); // de nuevo desde cero: lo que alcanzó a llegar se repetiría
          return intentar(n + 1);
        });
    };
    void intentar(0)
      .catch((err) => {
        if ((err as Error).name === "AbortError") return;
        const reintentable = !(err instanceof ErrorApi) || ![400, 429].includes(err.estado);
        aplicar({ tipo: "fallo", mensaje: (err as Error).message, reintentable });
      })
      .finally(() => {
        controles.current.delete(id);
        if (control.signal.aborted) return; // la quitaron o empezó una consulta nueva: no se avisa
        if (final.fase === "corriendo") aplicar({ tipo: "fallo", mensaje: CORTADA });
        const terminada = listaRef.current.find((x) => x.id === id);
        if (terminada) avisar.current(terminada, final);
        siguienteRef.current();
      });
  }, [cambiar]);

  // las que esperan turno parten apenas hay cupo
  const siguienteRef = useRef(() => {});
  siguienteRef.current = () => {
    for (;;) {
      const corriendo = listaRef.current.filter((x) => x.s.fase === "corriendo").length;
      const proxima = listaRef.current.find((x) => x.enEspera);
      if (!proxima || corriendo >= MAX_EN_CURSO) return;
      correr(proxima.id);
    }
  };

  const abortar = (id: string) => {
    controles.current.get(id)?.abort();
    controles.current.delete(id);
  };

  /**
   * Empieza un lugar. Si ya hay uno con el mismo lugar y pregunta, devuelve ese. Si había uno con error, o uno que
   * esperaba aclarar el lugar con la misma pregunta («¿cuál San Pedro?»), lo reemplaza en su misma pestaña.
   */
  const lanzar = useCallback((consulta: Consulta, opciones: { enfocar?: boolean } = {}): Lanzado => {
    const igual = listaRef.current.find((x) => clave(x.consulta) === clave(consulta) && x.s.fase !== "error");
    if (igual) {
      if (opciones.enfocar) enfocar(igual.id);
      return { inv: igual, nueva: false };
    }
    const reemplaza = listaRef.current.find((x) => x.s.fase !== "corriendo" && !x.enEspera && (
      clave(x.consulta) === clave(consulta)
      || (!!x.s.aclaracion?.bloquea && normal(x.consulta.pregunta) === normal(consulta.pregunta)
          && (!normal(x.consulta.lugar) || normal(consulta.lugar).includes(normal(x.consulta.lugar))))));
    contador.current += 1;
    const nueva: Investigacion = { id: `inv${contador.current}`, n: contador.current, consulta, s: INICIAL, enEspera: true };
    if (reemplaza) abortar(reemplaza.id);
    cambiar((xs) => (reemplaza ? xs.map((x) => (x.id === reemplaza.id ? nueva : x)) : [...xs, nueva]));
    if (opciones.enfocar || focoRef.current === null || (reemplaza && focoRef.current === reemplaza.id)) enfocar(nueva.id);
    siguienteRef.current();
    return { inv: listaRef.current.find((x) => x.id === nueva.id) ?? nueva, nueva: true };
  }, [cambiar, enfocar]);

  /** La misma pestaña con la consulta corregida (los botones de aclaración). */
  const relanzar = useCallback((id: string, cambio: Partial<Consulta>) => {
    const vieja = listaRef.current.find((x) => x.id === id);
    if (!vieja) return;
    abortar(id);
    contador.current += 1;
    const nueva: Investigacion = { id: `inv${contador.current}`, n: contador.current, consulta: { ...vieja.consulta, ...cambio },
                                   s: INICIAL, enEspera: true };
    cambiar((xs) => xs.map((x) => (x.id === id ? nueva : x)));
    if (focoRef.current === id) enfocar(nueva.id);
    siguienteRef.current();
  }, [cambiar, enfocar]);

  const quitar = useCallback((id: string) => {
    abortar(id);
    const resto = listaRef.current.filter((x) => x.id !== id);
    cambiar(() => resto);
    if (focoRef.current === id || (focoRef.current === CONJUNTO && resto.filter((x) => conReporte(x.s)).length < 2)) {
      enfocar(resto.length ? resto[resto.length - 1].id : null);
    }
    siguienteRef.current();
  }, [cambiar, enfocar]);

  const reiniciar = useCallback(() => {
    for (const id of [...controles.current.keys()]) abortar(id);
    cambiar(() => []);
    enfocar(null);
  }, [cambiar, enfocar]);

  return {
    lista, foco, lanzar, relanzar, quitar, reiniciar, enfocar,
    /** La lista al día (para las herramientas del agente, que corren fuera del render). */
    actual: useCallback(() => listaRef.current, []),
  };
}

export type Investigaciones = ReturnType<typeof useInvestigaciones>;

/** «+ Otro lugar»: la misma pregunta, con el nombre del lugar nuevo donde decía el anterior (#149). Prueba el lugar
 *  entero y después su primera parte («Plaza Ñuñoa, Ñuñoa» ▶ «Plaza Ñuñoa»); si la pregunta no lo nombra, queda igual. */
export function cambiarLugarEnPregunta(pregunta: string, antes: string, despues: string): string {
  const escapar = (x: string) => x.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  for (const nombre of [antes.trim(), antes.split(",")[0].trim()]) {
    if (nombre.length < 3) continue;
    const re = new RegExp(`(?<![\\p{L}\\p{N}])${escapar(nombre)}(?![\\p{L}\\p{N}])`, "giu");
    if (re.test(pregunta)) return pregunta.replace(re, despues.trim());
  }
  return pregunta;
}
