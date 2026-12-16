import { useRef, useState } from "react";
import type { Consulta, Salud } from "../tipos";
import { CampoLugar } from "./CampoLugar";
import { useCrecerConTexto } from "./comun";
import { Perfiles } from "./Inicio";

/** Al final del reporte, sin AnIA: otra pregunta sobre el mismo lugar y con el mismo perfil, sin volver a la portada
 *  (#149). Va en una pestaña nueva: el reporte de antes no se pierde. */
export function SeguirPreguntando({ lugar, onPreguntar }: { lugar: string; onPreguntar: (pregunta: string) => void }) {
  const [texto, setTexto] = useState("");
  const caja = useRef<HTMLTextAreaElement>(null);
  useCrecerConTexto(caja, texto);
  const enviar = (e?: React.FormEvent) => {
    e?.preventDefault();
    if (!texto.trim()) return;
    onPreguntar(texto.trim().slice(0, 500));
    setTexto("");
  };
  return (
    <section className="seguir" aria-labelledby="t-seguir">
      <p className="antetitulo" id="t-seguir">Pregunta otra cosa{lugar ? ` sobre ${lugar}` : ""}</p>
      <form className="caja caja-seguir" onSubmit={enviar}>
        <label className="sr" htmlFor="seguir-pregunta">Otra pregunta{lugar ? ` sobre ${lugar}` : ""}</label>
        <textarea id="seguir-pregunta" ref={caja} className="caja-texto" rows={1} maxLength={500} value={texto}
                  placeholder={lugar ? `Ej.: ¿Qué riesgos naturales hay en ${lugar}?` : "Tu pregunta"}
                  onChange={(e) => setTexto(e.target.value)}
                  onKeyDown={(e) => { if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) enviar(e); }} />
        <button className="enviar" type="submit" disabled={!texto.trim()} aria-label="Investigar" title="Investigar">
          <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true">
            <path d="M12 19V5M6 11l6-6 6 6" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" />
          </svg>
        </button>
      </form>
    </section>
  );
}

/** Tocar la barra de arriba: la pregunta entera (en el celular casi no se leía) y, si se quiere, cambiar la pregunta,
 *  el lugar o el perfil y volver a investigar en la misma pestaña (#149). */
export function EditarConsulta({ salud, consulta, onCorrer, onCerrar }:
  { salud?: Salud; consulta: Consulta; onCorrer: (c: Partial<Consulta>) => void; onCerrar: () => void }) {
  const [pregunta, setPregunta] = useState(consulta.pregunta);
  const [lugar, setLugar] = useState(consulta.lugar);
  const [perfil, setPerfil] = useState(consulta.perfil || "vivo_aqui");
  const caja = useRef<HTMLTextAreaElement>(null);
  useCrecerConTexto(caja, pregunta);
  const cambio = pregunta.trim() !== consulta.pregunta || lugar.trim() !== consulta.lugar || perfil !== (consulta.perfil || "vivo_aqui");
  const correr = (e: React.FormEvent) => {
    e.preventDefault();
    if (!pregunta.trim() || !cambio) return;
    // el tema que se corrigió a mano era para la pregunta anterior
    onCorrer({ pregunta: pregunta.trim().slice(0, 500), lugar: lugar.trim(), perfil, tipo: undefined });
  };
  return (
    <form className="editar-consulta" onSubmit={correr} aria-label="Tu consulta"
          onKeyDown={(e) => { if (e.key === "Escape") { e.stopPropagation(); onCerrar(); } }}>
      <label className="antetitulo" htmlFor="editar-pregunta">Tu pregunta</label>
      <textarea id="editar-pregunta" ref={caja} className="caja-texto" rows={2} maxLength={500} value={pregunta} autoFocus
                onChange={(e) => setPregunta(e.target.value)} />
      <label className="caja-lugar">
        <span className="sr">Lugar</span>
        <CampoLugar salud={salud} value={lugar} onChange={setLugar} placeholder="Comuna o dirección" conAviso />
      </label>
      <Perfiles salud={salud} perfil={perfil} onPerfil={setPerfil} />
      <div className="editar-acciones">
        <button type="button" className="boton-secundario" onClick={onCerrar}>Cerrar</button>
        <button type="submit" className="boton-principal" disabled={!pregunta.trim() || !cambio}>Volver a investigar</button>
      </div>
    </form>
  );
}
