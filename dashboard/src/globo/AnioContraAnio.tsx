// «Antes y después» (#167): las cifras de la comuna en los dos años elegidos, junto a las imágenes. Personas del
// censo más cercano a cada año, proyectos ingresados al SEIA hasta cada año, la luz nocturna media, inscritos en
// consultorios, matrícula, vacantes del SAE y casos policiales (#237, #238, #239). Si la API no
// responde, no dibuja nada y la comparación sigue funcionando.
import { useEffect, useState } from "react";
import { anioContraAnio } from "../api";
import { miles } from "../componentes/comun";
import type { AnioContraAnio as Datos } from "../tipos";

export function AnioContraAnio({ lat, lon, antes, despues }: { lat: number; lon: number; antes: number; despues: number }) {
  const [d, setD] = useState<Datos | null>(null);
  useEffect(() => {
    setD(null);
    const corte = new AbortController();
    anioContraAnio({ lat, lon }, antes, despues, corte.signal).then(setD).catch(() => undefined);
    return () => corte.abort();
  }, [lat, lon, antes, despues]);
  if (!d?.disponible) return null;
  const valor = (v: number | null, decimales: number) => (v === null ? <span className="sin-dato">sin dato</span> : miles(v, decimales));
  return (
    <section className="anio-contra-anio" aria-label={`${d.comuna}: ${d.anios[0]} contra ${d.anios[1]}`}>
      <h4>{d.comuna}: {d.anios[0]} contra {d.anios[1]}</h4>
      <table>
        <thead><tr><th scope="col"></th><th scope="col">{d.anios[0]}</th><th scope="col">{d.anios[1]}</th></tr></thead>
        <tbody>
          {d.filas.map((f) => (
            <tr key={f.id} data-fila={f.id}>
              <th scope="row">{f.certeza === "≈" ? "≈ " : ""}{f.nombre}{f.unidad ? <small> ({f.unidad})</small> : null}</th>
              {f.valores.map((v, i) => (
                <td key={i}>{valor(v, f.decimales ?? (f.id === "luz" ? 2 : 0))}{f.detalle?.[i] && <small>{f.detalle[i]}</small>}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
      <small className="dato-advertencia">{d.aviso}
        {d.filas.filter((f) => f.nota).map((f) => <span key={f.id}> {f.nota}</span>)}</small>
      <small className="dato-fuente">{d.filas.map((f) => f.fuente).join(" · ")}</small>
    </section>
  );
}
