import { useState } from "react";
import type { AccionLente, Aclaracion, DocumentoPredio } from "../tipos";
import { Borrador } from "./comun";

/** «¿A quién le pregunto?»: borradores por lente. Nunca se envían solos: la persona los revisa y los manda. */
export function AccionesVista({ items }: { items: AccionLente[] }) {
  if (!items.length) return null;
  return (
    <section className="tarjeta" aria-labelledby="titulo-acciones">
      <p className="antetitulo">¿A quién le pregunto?</p>
      <h3 id="titulo-acciones">Qué puedes hacer</h3>
      <p className="nota">Son borradores: revísalos, complétalos y envíalos tú. No enviamos nada por ti.</p>
      <ul className="acciones">
        {items.map((a) => (
          <li key={a.titulo}>
            <details>
              <summary><strong>{a.titulo}</strong><small>{a.canal} · {a.destinatario}</small></summary>
              {a.documentos?.length ? <Checklist docs={a.documentos} /> : <Borrador texto={a.borrador} url={a.url} />}
            </details>
          </li>
        ))}
      </ul>
    </section>
  );
}

/** Lo que revisa un estudio de títulos antes de comprar o construir: cada documento con quién lo emite y para qué. */
function Checklist({ docs }: { docs: DocumentoPredio[] }) {
  return (
    <ul className="checklist">
      {docs.map((d) => (
        <li key={d.nombre}>
          <label>
            <input type="checkbox" />{" "}
            <strong>{d.url ? <a href={d.url} target="_blank" rel="noreferrer">{d.nombre}</a> : d.nombre}</strong>
          </label>
          <small>{d.donde}: {d.para_que}</small>
        </li>
      ))}
    </ul>
  );
}

/**
 * Lo que falta para seguir. Si falta el lugar, además de los botones hay un campo para escribir otro: la consulta se
 * relanza ahí mismo, sin volver a la caja (#176).
 */
export function AclaracionVista({ a, onElegir, deshabilitado }: {
  a: Aclaracion; onElegir: (valor: string) => void; deshabilitado: boolean;
}) {
  const [lugar, setLugar] = useState("");
  const enviar = (e: React.FormEvent) => {
    e.preventDefault();
    if (lugar.trim() && !deshabilitado) onElegir(lugar.trim());
  };
  return (
    <div className={a.bloquea ? "aclaracion aclaracion-bloquea" : "aclaracion"} role="group" aria-label={a.pregunta}>
      <span>{a.pregunta}</span>
      {a.opciones.map((o) => (
        <button key={o.valor} type="button" className="chip" disabled={deshabilitado} onClick={() => onElegir(o.valor)}>
          {o.etiqueta}
        </button>
      ))}
      {a.campo === "lugar" && (
        <form className="aclaracion-campo" onSubmit={enviar}>
          <label className="sr" htmlFor="aclaracion-lugar">Comuna o dirección</label>
          <input id="aclaracion-lugar" type="text" value={lugar} maxLength={200} disabled={deshabilitado}
                 placeholder={a.opciones.length ? "Otro lugar" : "Comuna o dirección"}
                 onChange={(e) => setLugar(e.target.value)} />
          <button type="submit" className="chip" disabled={deshabilitado || !lugar.trim()}>Buscar</button>
        </form>
      )}
    </div>
  );
}
