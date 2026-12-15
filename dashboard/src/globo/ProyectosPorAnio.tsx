// Ficha de la comuna: cuántos proyectos ingresaron al SEIA cada año (#167). Sale de la precarga de la comuna
// (GET /api/comunas/proyectos); si la comuna no está precargada, o la API no responde, no dibuja nada.
import { useEffect, useState } from "react";
import { proyectosComuna } from "../api";
import { miles } from "../componentes/comun";
import type { ProyectosComuna } from "../tipos";

/** Años que se dibujan, uno por barra; lo anterior se suma en una línea de texto. */
const ANIOS = 15;

export function ProyectosPorAnio({ cut }: { cut: string }) {
  const [d, setD] = useState<ProyectosComuna | null>(null);
  useEffect(() => {
    setD(null);
    const corte = new AbortController();
    proyectosComuna(cut, corte.signal).then(setD).catch(() => undefined);
    return () => corte.abort();
  }, [cut]);
  if (!d?.disponible || !d.total) return null;

  const hasta = Math.max(new Date().getFullYear(), ...Object.keys(d.por_anio).map(Number));
  const desde = hasta - ANIOS + 1;
  const filas = Array.from({ length: ANIOS }, (_, i) => ({ anio: desde + i, n: d.por_anio[String(desde + i)] ?? 0 }));
  const antes = Object.entries(d.por_anio).reduce((s, [a, n]) => (Number(a) < desde ? s + n : s), 0);
  const tope = Math.max(1, ...filas.map((f) => f.n));
  const recientes = filas.slice(-5).reduce((s, f) => s + f.n, 0);

  return (
    <section className="ficha-por-anio" aria-label="Proyectos por año de ingreso al SEIA">
      <h4>Proyectos por año en que ingresaron al SEIA</h4>
      <p className="nota"><strong>{miles(recientes)}</strong> en los últimos 5 años · {miles(d.total)} en total</p>
      <ol className="por-anio-barras" role="list">
        {filas.map((f) => (
          <li key={f.anio} title={`${f.anio}: ${miles(f.n)}`} aria-label={`${f.anio}: ${miles(f.n)} proyectos`}>
            <span className="por-anio-barra" style={{ height: `${(f.n / tope) * 100}%` }} data-n={f.n} />
          </li>
        ))}
      </ol>
      <div className="por-anio-eje" aria-hidden="true"><span>{desde}</span><span>{hasta}</span></div>
      {(antes > 0 || d.sin_fecha > 0) && (
        <p className="nota">
          {antes > 0 && <>{miles(antes)} antes de {desde}</>}
          {antes > 0 && d.sin_fecha > 0 && " · "}
          {d.sin_fecha > 0 && <>{miles(d.sin_fecha)} sin fecha</>}
        </p>
      )}
      <small className="dato-fuente"><a href={d.fuente.url} target="_blank" rel="noreferrer">{d.fuente.fuente}</a>
        {d.fecha ? ` · ${d.fecha}` : ""} · año en que se presentaron, no en que se construyeron</small>
    </section>
  );
}
