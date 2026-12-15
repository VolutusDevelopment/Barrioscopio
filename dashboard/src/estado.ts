import type {
  AccionLente, Aclaracion, Afectacion, Clasificacion, Evento, Ficha, Fuente, LenteInfo, Lugar, PrecioVivienda, Promesa, Proyectos, Respuesta, Tablero,
  Uso,
} from "./tipos";

export interface Estado {
  fase: "inicio" | "corriendo" | "listo" | "error";
  etapa: number;
  clasificacion?: Clasificacion;
  lugar?: Lugar;
  fuentes: Record<string, Fuente>;
  ficha?: Ficha;
  respuesta?: Respuesta;
  lente?: LenteInfo;
  proyectos?: Proyectos;
  afectacion?: Afectacion;
  tablero?: Tablero;
  promesa?: Promesa[];
  acciones?: AccionLente[];
  aclaracion?: Aclaracion;
  fuera?: string;
  /** Lo que la pregunta pide y no respondemos; el reporte del lugar sale igual (#172). */
  limite?: string;
  /** El precio de la vivienda en la zona, si la pregunta lo pidió (#164). */
  precio?: PrecioVivienda;
  error?: string;
  /** ¿Tiene sentido «Reintentar»? No ante el tope por IP (429) ni una consulta mal armada (400). */
  reintentable?: boolean;
  fin?: { segundos: number; uso: Uso };
  /** El id de esta consulta en la bitácora (hif/consultas.py). */
  consulta?: string;
}

export const INICIAL: Estado = { fase: "inicio", etapa: 0, fuentes: {} };

export type Accion = { tipo: "empezar" } | { tipo: "reiniciar" } | { tipo: "evento"; e: Evento }
  | { tipo: "fallo"; mensaje: string; reintentable?: boolean };

export function reducir(s: Estado, a: Accion): Estado {
  if (a.tipo === "empezar") return { ...INICIAL, fase: "corriendo", etapa: 1 };
  if (a.tipo === "reiniciar") return INICIAL;
  if (a.tipo === "fallo") return { ...s, fase: "error", error: a.mensaje, reintentable: a.reintentable ?? true };
  const e = a.e;
  switch (e.evento) {
    case "etapa":
      return { ...s, etapa: e.etapa };
    case "clasificacion": {
      const { evento: _, ...c } = e;
      return { ...s, clasificacion: c };
    }
    case "lugar": {
      const { evento: _, ...l } = e;
      return { ...s, lugar: l };
    }
    case "fuente": {
      const { evento: _, ...f } = e;
      return { ...s, fuentes: { ...s.fuentes, [f.id]: { ...s.fuentes[f.id], ...f } } };
    }
    case "ficha": {
      const { evento: _, ...f } = e;
      return { ...s, ficha: f };
    }
    case "respuesta": {
      const { evento: _, ...r } = e;
      return { ...s, respuesta: r };
    }
    case "lente": {
      const { evento: _, ...l } = e;
      return { ...s, lente: l };
    }
    case "proyectos": {
      const { evento: _, ...p } = e;
      return { ...s, proyectos: p };
    }
    case "afectacion": {
      const { evento: _, ...a } = e;
      return { ...s, afectacion: a };
    }
    case "tablero": {
      const { evento: _, ...t } = e;
      return { ...s, tablero: t };
    }
    case "promesa":
      return { ...s, promesa: e.items };
    case "acciones":
      return { ...s, acciones: e.items };
    case "aclaracion": {
      const { evento: _, ...a } = e;
      return { ...s, aclaracion: a };
    }
    case "fuera_de_alcance":
      return { ...s, fuera: e.mensaje };
    case "limite":
      return { ...s, limite: e.mensaje };
    case "precio": {
      const { evento: _, ...p } = e;
      return { ...s, precio: p };
    }
    case "error":
      return { ...s, fase: "error", error: e.mensaje, reintentable: true };
    case "consulta":
      return { ...s, consulta: e.id };
    case "fin":
      return { ...s, fase: s.fase === "error" ? "error" : "listo", etapa: s.fuera || s.aclaracion?.bloquea ? 1 : 5, fin: { segundos: e.segundos, uso: e.uso } };
    default:
      // Un evento que esta pantalla todavía no muestra (por ejemplo «cielo» o «reportes_vecinos») se ignora:
      // sin esto el estado quedaría undefined y la pantalla se caería a mitad de la investigación.
      return s;
  }
}
