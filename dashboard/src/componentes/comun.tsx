import { useLayoutEffect, useState, type RefObject } from "react";
import type { Certeza, EstadoProyecto } from "../tipos";

/** El navegador ya ajusta la caja al texto con `field-sizing: content` (Chrome y Safari recientes). */
const crecePorCss = typeof CSS !== "undefined" && CSS.supports?.("field-sizing", "content");

/**
 * Respaldo de `field-sizing: content` donde no existe (Firefox, Safari antiguo): la caja crece con lo escrito hasta
 * su `max-height` del CSS, en vez de quedar baja y desplazar una pregunta larga por dentro (#210).
 */
export function useCrecerConTexto(ref: RefObject<HTMLTextAreaElement | null>, valor: string) {
  useLayoutEffect(() => {
    const el = ref.current;
    if (crecePorCss || !el) return;
    el.style.height = "auto";
    el.style.height = `${el.scrollHeight + el.offsetHeight - el.clientHeight}px`;
  }, [ref, valor]);
}

const oscuro = typeof window !== "undefined" && window.matchMedia?.("(prefers-color-scheme: dark)").matches;

/**
 * Color por estado del proyecto. Validado con el script de dataviz (todos los pares, claro y oscuro): azul, amarillo,
 * rojo y aqua pasan CVD y visión normal. «Fiscalizado» va en gris neutro (sin tono), y siempre con su etiqueta.
 */
export const ESTADO: Record<EstadoProyecto, { texto: string; color: string }> = {
  aprobado: { texto: "Aprobado", color: oscuro ? "#338ced" : "#257de0" },
  en_tramite: { texto: "En trámite", color: oscuro ? "#d28e05" : "#f2a600" },
  en_construccion: { texto: "En construcción", color: oscuro ? "#0aac23" : "#008a17" },
  sancionado: { texto: "Sancionado", color: "#dc3c3d" },
  fiscalizado: { texto: "Fiscalizado, sin sanción", color: "#8a8f98" },
};
export const COLOR_PROTEGIDA = oscuro ? "#00a888" : "#00b894";
export const COLOR_RELAVE = oscuro ? "#e76624" : "#f47230";
export const COLOR_LUGAR = oscuro ? "#efefef" : "#191919";

export const CERTEZA = {
  oficial: { icono: "✔", texto: "Oficial" },
  aproximado: { icono: "≈", texto: "Aproximado" },
  sin_dato: { icono: "?", texto: "Sin dato" },
} as const;

export const miles = (n: unknown, decimales = 0) =>
  Number(n ?? 0).toLocaleString("es-CL", { maximumFractionDigits: decimales });

export function fechaCorta(iso: string): string {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(iso)) return iso;
  return new Date(`${iso}T12:00:00`).toLocaleDateString("es-CL", { day: "numeric", month: "short", year: "numeric" });
}

export function Sello({ certeza }: { certeza: Certeza }) {
  const c = CERTEZA[certeza];
  return <span className={`sello sello-${certeza}`}><span aria-hidden>{c.icono}</span> {c.texto}</span>;
}

export function SelloEstado({ estado }: { estado: EstadoProyecto }) {
  const e = ESTADO[estado];
  return (
    <span className="sello sello-estado">
      <span className="punto" style={{ background: e.color }} aria-hidden />{e.texto}
    </span>
  );
}

export function FuenteFecha({ fuente, url, fecha }: { fuente: string; url?: string; fecha?: string }) {
  return (
    <small className="dato-fuente">
      {url ? <a href={url} target="_blank" rel="noreferrer">{fuente}</a> : fuente}
      {fecha ? ` · ${fechaCorta(fecha)}` : ""}
    </small>
  );
}

/** Copia al portapapeles sin lanzar: el navegador de una app o un sitio sin https lo rechazan (o no traen `clipboard`). */
export async function alPortapapeles(texto: string): Promise<boolean> {
  try {
    await navigator.clipboard.writeText(texto);
    return true;
  } catch {
    return false;
  }
}

/** Aviso cuando copiar falla: el texto queda a la vista para seleccionarlo a mano. */
export const NO_SE_COPIO = "Tu navegador no dejó copiar: selecciona el texto y cópialo tú.";

/** Un borrador que la persona revisa y envía ella: se puede editar, copiar y abrir el canal. */
export function Borrador({ texto, url, etiqueta = "Copiar borrador" }: { texto: string; url?: string; etiqueta?: string }) {
  const [valor, setValor] = useState(texto);
  const [copiado, setCopiado] = useState(false);
  const [fallo, setFallo] = useState(false);
  const copiar = async () => {
    const ok = await alPortapapeles(valor);
    setFallo(!ok);
    if (!ok) return;
    setCopiado(true);
    setTimeout(() => setCopiado(false), 1800);
  };
  return (
    <div className="borrador-editable">
      <textarea value={valor} onChange={(e) => setValor(e.target.value)} rows={4} aria-label="Borrador" />
      <div className="borrador-acciones">
        <button type="button" className="boton-secundario" onClick={copiar}>{copiado ? "Copiado ✔" : etiqueta}</button>
        {url && <a href={url} target="_blank" rel="noreferrer">Abrir el canal ↗</a>}
      </div>
      {fallo && <p className="nota" role="alert">{NO_SE_COPIO}</p>}
    </div>
  );
}
