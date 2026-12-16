import { useEffect, useState } from "react";
import { CONJUNTO, conReporte, etiquetaLugar, puestoEnFila, type Foco, type Investigacion } from "../investigaciones";
import type { Consulta, Salud } from "../tipos";
import { CampoLugar } from "./CampoLugar";
import { EditarConsulta } from "./SeguirConsulta";

interface Props {
  /** La consulta del lugar que se está mirando (no hay en el reporte conjunto). */
  consulta: Consulta | null;
  /** El lugar ya ubicado por el motor, si llegó; si no, lo que escribió la persona. */
  lugar?: string;
  perfil?: string;
  investigaciones: Investigacion[];
  foco: Foco;
  onFoco: (f: string) => void;
  onQuitar: (id: string) => void;
  /** «+ Otro lugar»: la misma pregunta en otro lugar, en paralelo. Devuelve false si ese lugar ya estaba (se enfoca su pestaña). */
  onAgregar: (lugar: string) => boolean;
  onNueva: () => void;
  /** Tocar la barra abre la consulta entera para editarla; esto la vuelve a correr en la misma pestaña (#149). */
  onEditar?: (c: Partial<Consulta>) => void;
  salud?: Salud;
}

/** Cómo va un lugar, en pocas letras: ✓ listo, 2/4 corriendo, en espera, ⚠ con error o esperando aclarar.
 *  `largo` es lo que se lee junto al lugar cuando hay uno solo (y no hay pestaña donde poner el ⚠). */
function estadoCorto(x: Investigacion, todas: Investigacion[]): { texto: string; clase: string; titulo: string; largo: string } {
  const s = x.s;
  if (x.enEspera) {
    const puesto = puestoEnFila(x, todas);
    const texto = `en fila · ${puesto}`;
    return { texto, clase: "espera", largo: texto,
             titulo: puesto === 1 ? "Es la próxima: empieza apenas termine otro lugar" : `Puesto ${puesto} en la fila: antes van ${puesto - 1}` };
  }
  if (s.fase === "corriendo") {
    const t = `${Math.min(s.etapa, 4)}/4`;
    return { texto: t, clase: "corriendo", titulo: "Revisando fuentes oficiales", largo: t };
  }
  if (s.aclaracion?.bloquea) return { texto: "⚠", clase: "aviso", titulo: s.aclaracion.pregunta, largo: "⚠ Falta aclarar" };
  if (s.fuera) return { texto: "⚠", clase: "aviso", titulo: "Fuera de alcance", largo: "⚠ Fuera de alcance" };
  if (conReporte(s)) return { texto: "✓", clase: "listo", titulo: "Listo", largo: "✓ Listo" };
  return { texto: "⚠", clase: "aviso", titulo: s.error ?? "No se pudo terminar", largo: "⚠ No se pudo terminar" };
}

/** La consulta en curso, compacta arriba del globo; debajo, una pestaña por lugar y la salida a una consulta nueva. */
export function BarraConsulta({ consulta, lugar, perfil, investigaciones, foco, onFoco, onQuitar, onAgregar, onNueva,
                               onEditar, salud }: Props) {
  const [agregando, setAgregando] = useState(false);
  const [editando, setEditando] = useState(false);
  useEffect(() => { setEditando(false); }, [foco]);
  const [otro, setOtro] = useState("");
  // «+ Otro lugar» con un lugar que ya estaba: se avisa un rato en vez de cerrar el formulario sin más (#216)
  const [repetido, setRepetido] = useState<string | null>(null);
  useEffect(() => {
    if (!repetido) return;
    const t = window.setTimeout(() => setRepetido(null), 5000);
    return () => window.clearTimeout(t);
  }, [repetido]);
  const donde = lugar || consulta?.lugar;
  const listos = investigaciones.filter((x) => conReporte(x.s)).length;
  // Con un solo lugar no hay fila de pestañas: «Otro lugar» va en la barra. (Antes la fila salía siempre y, con un
  // solo lugar, su único botón quedaba tapado por «Capas».) La fila aparece con dos lugares o al agregar uno.
  const conPestanas = investigaciones.length > 1 || listos >= 2 || agregando;
  // Sin pestañas, el estado del único lugar va junto a su nombre (si no, «aclarar» o el fallo no se veían en la barra).
  const solo = investigaciones.length === 1 && foco !== CONJUNTO ? estadoCorto(investigaciones[0], investigaciones) : null;
  const agregar = (e: React.FormEvent) => {
    e.preventDefault();
    if (!otro.trim()) return;
    const lugarNuevo = otro.trim();
    setRepetido(onAgregar(lugarNuevo) ? null : lugarNuevo);
    setOtro("");
    setAgregando(false);
  };

  return (
    <div className="barra-arriba">
      <header className="barra-consulta">
        {foco !== CONJUNTO && consulta && onEditar ? (
          <button type="button" className="barra-texto barra-editar" aria-expanded={editando}
                  title="Ver la pregunta completa o cambiarla" onClick={() => setEditando(!editando)}>
            {donde && <span className="barra-lugar"><span aria-hidden>📍</span> {donde}</span>}
            {solo && solo.clase !== "listo" && (
              <span className={`pestana-estado pestana-${solo.clase} barra-estado`} title={solo.titulo} role="status">{solo.largo}</span>
            )}
            {perfil && <span className="barra-perfil">{perfil}</span>}
            <span className="barra-pregunta">{consulta.pregunta}</span>
            <svg className="barra-lapiz" viewBox="0 0 24 24" width="15" height="15" aria-hidden="true">
              <path d="M4 20h4L19 9l-4-4L4 16v4ZM13.5 6.5l4 4" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinejoin="round" />
            </svg>
            <span className="sr">Ver o cambiar la pregunta</span>
          </button>
        ) : <p className="barra-texto">
          {foco === CONJUNTO ? (
            <span className="barra-lugar"><span aria-hidden>📄</span> Reporte de {listos} lugares</span>
          ) : (
            <>
              {donde && <span className="barra-lugar"><span aria-hidden>📍</span> {donde}</span>}
              {solo && solo.clase !== "listo" && (
                <span className={`pestana-estado pestana-${solo.clase} barra-estado`} title={solo.titulo} role="status">{solo.largo}</span>
              )}
              {perfil && <span className="barra-perfil">{perfil}</span>}
              {consulta && <span className="barra-pregunta" title={consulta.pregunta}>{consulta.pregunta}</span>}
            </>
          )}
        </p>}
        {!conPestanas && foco !== CONJUNTO && (
          <button type="button" className="boton-otro" onClick={() => setAgregando(true)} aria-label="Agregar otro lugar"
                  title={consulta?.pregunta ? `La misma pregunta en otro lugar: «${consulta.pregunta}»` : "Otro lugar"}>
            <svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true">
              <path d="M12 21s-6.5-5.6-6.5-10.5a6.5 6.5 0 0 1 13 0C18.5 15.4 12 21 12 21Zm0-13v5m-2.5-2.5h5" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
            <span>Otro lugar</span>
          </button>
        )}
        <button type="button" className="boton-nueva" onClick={onNueva} aria-label="Nueva consulta">
          <svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true">
            <path d="M12 5v14M5 12h14" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
          </svg>
          <span>Nueva consulta</span>
        </button>
      </header>

      {editando && consulta && onEditar && (
        <EditarConsulta salud={salud} consulta={consulta} onCerrar={() => setEditando(false)}
                        onCorrer={(c) => { setEditando(false); onEditar(c); }} />
      )}
      {conPestanas && <nav className="pestanas" aria-label="Lugares que se están investigando">
        {investigaciones.length > 1 && investigaciones.map((x) => {
          const e = estadoCorto(x, investigaciones);
          const activa = foco === x.id;
          return (
            <span key={x.id} className={activa ? "pestana activa" : "pestana"}>
              <button type="button" className="pestana-boton" aria-current={activa ? "page" : undefined}
                      onClick={() => onFoco(x.id)} title={`${etiquetaLugar(x)} · ${e.titulo}`}>
                <span className="pestana-nombre">{etiquetaLugar(x)}</span>
                <span className={`pestana-estado pestana-${e.clase}`}>{e.texto}</span>
              </button>
              <button type="button" className="pestana-quitar" aria-label={`Quitar ${etiquetaLugar(x)}`} onClick={() => onQuitar(x.id)}>×</button>
            </span>
          );
        })}
        {listos >= 2 && (
          <button type="button" className={foco === CONJUNTO ? "pestana pestana-conjunto activa" : "pestana pestana-conjunto"}
                  aria-current={foco === CONJUNTO ? "page" : undefined} onClick={() => onFoco(CONJUNTO)}>
            <span aria-hidden>📄</span> Reporte de los {listos}
          </button>
        )}
        {agregando ? (
          <form className="pestana pestana-agregar" onSubmit={agregar}>
            <label className="sr" htmlFor="otro-lugar">Otro lugar</label>
            <CampoLugar id="otro-lugar" autoFocus salud={salud} value={otro} onChange={setOtro}
                        placeholder="Otro lugar, p. ej. Copiapó" onEscape={() => setAgregando(false)} />
            <button type="submit" disabled={!otro.trim()}>Agregar</button>
          </form>
        ) : (
          <button type="button" className="pestana pestana-mas" onClick={() => setAgregando(true)}
                  title={consulta?.pregunta ? `La misma pregunta en otro lugar: «${consulta.pregunta}»` : "Otro lugar"}>
            + Otro lugar
          </button>
        )}
      </nav>}
      {repetido && (
        <p className="aviso aviso-repetido" role="status">
          {repetido} ya estaba con esta pregunta: te llevamos a su pestaña.
        </p>
      )}
    </div>
  );
}
