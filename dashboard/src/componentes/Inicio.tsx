import { useEffect, useRef, useState } from "react";
import type { Consulta, LenteId, Salud } from "../tipos";
import { useCrecerConTexto } from "./comun";
import { CampoLugar } from "./CampoLugar";
import { Donar } from "./Donar";
import { MiUbicacion } from "./MiUbicacion";
import { Marca } from "./Marca";

const PERFIL_INICIAL = "vivo_aqui";

interface Props {
  salud?: Salud;
  /** /api/salud no responde por ahora (se reintenta sola): el aviso para la persona. Se puede consultar igual. */
  reconectando: string;
  /** Lo que trae la URL (?lugar=…&perfil=…&lente=…), por si la persona vuelve al inicio. */
  inicial: Consulta;
  /** AnIA no abrió y la persona siguió sin ella: su mensaje ya está en la caja y falta el lugar (#184). */
  sinAgente?: boolean;
  onBuscar: (c: Consulta) => void;
  /** Lo que la persona va escribiendo: si llega `salud` con la voz encendida, la portada pasa a AnIA y no se pierde. */
  onBorrador?: (c: Consulta) => void;
}

/** «¿Quién pregunta?»: la persona se identifica con un toque. */
export function Perfiles({ salud, perfil, onPerfil }: { salud?: Salud; perfil: string; onPerfil: (id: string) => void }) {
  const perfiles = Object.entries(salud?.perfiles ?? {}).filter(([id]) => id !== "no_dice");
  if (!perfiles.length) return null;
  return (
    <div className="perfiles" role="radiogroup" aria-labelledby="t-perfil">
      <span id="t-perfil" className="perfiles-etiqueta">¿Quién pregunta?</span>
      {perfiles.map(([id, nombre]) => (
        <button key={id} type="button" role="radio" aria-checked={perfil === id}
                className={perfil === id ? "chip activo" : "chip"} onClick={() => onPerfil(id)}>
          {nombre}
        </button>
      ))}
    </div>
  );
}

/** Primera pantalla sin agente: qué te preocupa (el problema) y quién pregunta (la persona). */
export function Inicio({ salud, reconectando, inicial, sinAgente, onBuscar, onBorrador }: Props) {
  const [pregunta, setPregunta] = useState(inicial.pregunta);
  const cajaPregunta = useRef<HTMLTextAreaElement>(null);
  useCrecerConTexto(cajaPregunta, pregunta);
  const [lugar, setLugar] = useState(inicial.lugar);
  const [perfil, setPerfil] = useState(inicial.perfil || PERFIL_INICIAL);
  const [lente, setLente] = useState(inicial.lente ?? "");
  useEffect(() => { onBorrador?.({ pregunta, lugar, perfil, lente }); }, [pregunta, lugar, perfil, lente]); // eslint-disable-line react-hooks/exhaustive-deps

  // Solo el lugar también sirve (#175): va la pregunta del lente, si vino uno, o el panorama general del lugar,
  // igual que un enlace con solo ?lugar=. Sin /api/salud se puede consultar igual (#177).
  const soloLugar = !pregunta.trim() && !!lugar.trim();
  const consulta = pregunta.trim()
    || (soloLugar ? salud?.lentes[lente as LenteId]?.pregunta || `¿Qué pasa en ${lugar.trim()}?` : "");
  const listo = !!consulta;
  // el botón no se desactiva del todo: al tocarlo sin nada escrito dice qué falta (un botón disabled no avisa) (#149)
  const [falta, setFalta] = useState(false);
  useEffect(() => { if (listo) setFalta(false); }, [listo]);
  const motivo = !listo ? "Escribe tu pregunta o el lugar"
    : !lugar.trim() && !soloLugar ? "Investigar (sin lugar, lo sacamos de tu pregunta)" : "Investigar";
  const enviar = (e?: React.FormEvent) => {
    e?.preventDefault();
    if (!listo) { setFalta(true); cajaPregunta.current?.focus(); return; }
    onBuscar({ pregunta: consulta.slice(0, 500), lugar: lugar.trim(), perfil, lente });
  };

  return (
    <section className="inicio" aria-labelledby="titulo-inicio">
      <Marca />
      <h1 id="titulo-inicio" className="inicio-titulo">¿Qué pasa en tu zona?</h1>
      <p className="inicio-bajada">Cuéntanos qué te preocupa de tu barrio. Revisamos las fuentes oficiales y te lo explicamos en simple.</p>
      {sinAgente && (
        <p className="aviso inicio-aviso" role="status">
          AnIA no está disponible ahora. Dejamos lo que escribiste: agrega la comuna o la dirección y buscamos.
        </p>
      )}

      <form className="caja" onSubmit={enviar}>
        <label className="sr" htmlFor="pregunta">Tu pregunta</label>
        <textarea id="pregunta" ref={cajaPregunta} className="caja-texto" rows={2} maxLength={500} value={pregunta} autoFocus={!sinAgente}
                  placeholder="Ej.: ¿Qué van a construir cerca de mi casa?"
                  onChange={(e) => setPregunta(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) enviar(e);
                  }} />
        {/* quién pregunta va dentro de la caja, antes de enviar: debajo del botón casi nadie lo cambiaba (#149) */}
        <Perfiles salud={salud} perfil={perfil} onPerfil={setPerfil} />
        <div className="caja-pie">
          <label className="caja-lugar">
            <svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true">
              <path d="M12 21s-6.5-5.6-6.5-11a6.5 6.5 0 0 1 13 0c0 5.4-6.5 11-6.5 11Z" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinejoin="round" />
              <circle cx="12" cy="10" r="2.3" fill="none" stroke="currentColor" strokeWidth="1.8" />
            </svg>
            <span className="sr">Lugar (opcional)</span>
            {/* sin AnIA, la pregunta ya viene escrita: lo que falta es el lugar */}
            <CampoLugar salud={salud} value={lugar} onChange={setLugar} autoFocus={sinAgente} conAviso
                        placeholder="Tu dirección o tu comuna" />
          </label>
          <button className={listo ? "enviar" : "enviar enviar-falta"} type="submit" aria-disabled={!listo}
                  aria-label={motivo} title={motivo} aria-describedby={falta ? "caja-falta" : undefined}>
            <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true">
              <path d="M12 19V5M6 11l6-6 6 6" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
          </button>
        </div>
      </form>
      {falta && <p id="caja-falta" className="caja-ayuda" role="status">Escribe tu pregunta, o solo la comuna o la dirección.</p>}
      {soloLugar && <p className="caja-ayuda" aria-live="polite">Sin pregunta, buscamos qué pasa en {lugar.trim()}.</p>}

      {reconectando && <p className="aviso inicio-aviso" role="status">{reconectando}</p>}

      {/* sin casos de ejemplo: lo que se ofrece es tu propio barrio (#149) */}
      {!lugar.trim() && (
        <MiUbicacion onLugar={(texto) => { setLugar(texto); cajaPregunta.current?.focus(); }} />
      )}
      <Donar salud={salud} />
    </section>
  );
}
