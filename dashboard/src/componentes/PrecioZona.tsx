import type { PrecioVivienda } from "../tipos";

const n = (x: number, d = 0) => x.toLocaleString("es-CL", { minimumFractionDigits: d, maximumFractionDigits: d });

/** El precio de la vivienda en la zona (#164): el resumen, los avisos con su enlace y lo que no cubre. Son precios
 *  pedidos en avisos, no tasaciones: la tarjeta lo dice siempre. */
export function PrecioZona({ p }: { p: PrecioVivienda }) {
  const precio = (x: number) => (p.operacion === "venta" ? `UF ${n(x)}` : `$${n(x)}`);
  const porM2 = (x: number) => (p.operacion === "venta" ? `UF ${n(x, 1)}` : `$${n(x)}`);
  return (
    <section className="tarjeta" aria-label="Precio de la vivienda en la zona">
      <p className="antetitulo">Precio de la vivienda · aproximado</p>
      <p>{p.texto}</p>
      {p.avisos.length > 0 && (
        <details>
          <summary>Ver los {p.avisos.length} avisos{p.portales.length ? ` (${p.portales.join(", ")})` : ""}</summary>
          <ul>
            {p.avisos.map((a, i) => (
              <li key={`${a.url}-${i}`}>
                <a href={a.url} target="_blank" rel="noopener noreferrer">{precio(a.precio)}</a>
                {a.m2 ? ` · ${n(a.m2)} m²` : ""}{a.dormitorios ? ` · ${a.dormitorios} dorm.` : ""}
                {a.precio_m2 ? ` · ${porM2(a.precio_m2)}/m²` : ""}
                <br /><small className="dato-fuente">{a.portal} · «{a.fragmento}» · leído el {a.leido}</small>
              </li>
            ))}
          </ul>
        </details>
      )}
      {p.ipv && (
        <p className="nota">
          Tendencia oficial: <a href={p.ipv.url} target="_blank" rel="noopener noreferrer">{p.ipv.fuente}</a>, serie {p.ipv.serie},
          al {p.ipv.periodo.replace("-T", " T")}
          {p.ipv.var_10_anios_pct != null ? ` · ${p.ipv.var_10_anios_pct > 0 ? "+" : ""}${n(p.ipv.var_10_anios_pct, 1)} % en diez años` : ""}.
        </p>
      )}
      {p.referencia && (
        <p className="nota">
          Referencia: <a href={p.referencia.url} target="_blank" rel="noopener noreferrer">{p.referencia.fuente}</a>, datos al {p.referencia.datos_al}.
        </p>
      )}
      {p.advertencias.map((t) => <p key={t} className="nota">{t}</p>)}
    </section>
  );
}
