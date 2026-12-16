import { useState } from "react";
import { lugarInverso } from "../api";

const NO_PERMISO = "No nos diste permiso para ver tu ubicación. Escribe tu comuna o tu dirección.";
const NO_SALIO = "No pudimos saber dónde estás. Escribe tu comuna o tu dirección.";

/** En la portada, en vez de casos de ejemplo: lo que importa es tu barrio (#149). Un toque pide la ubicación al
 *  navegador y la deja escrita como «calle número, comuna»; nada se guarda. */
export function MiUbicacion({ onLugar }: { onLugar: (texto: string) => void }) {
  const [estado, setEstado] = useState<"" | "buscando" | string>("");
  if (!("geolocation" in navigator)) return null;
  const ubicar = () => {
    setEstado("buscando");
    navigator.geolocation.getCurrentPosition(
      async ({ coords }) => {
        try {
          const r = await lugarInverso(coords.latitude, coords.longitude);
          setEstado("");
          onLugar(r.texto);
        } catch (e) {
          setEstado(e instanceof Error && e.message ? e.message : NO_SALIO);
        }
      },
      (e) => setEstado(e.code === e.PERMISSION_DENIED ? NO_PERMISO : NO_SALIO),
      { enableHighAccuracy: true, timeout: 12000, maximumAge: 60000 },
    );
  };
  return (
    <div className="mi-ubicacion">
      <button type="button" className="mi-ubicacion-boton" onClick={ubicar} disabled={estado === "buscando"} aria-busy={estado === "buscando"}>
        <svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true">
          <path d="M12 2v3M12 19v3M2 12h3M19 12h3" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" />
          <circle cx="12" cy="12" r="6.5" fill="none" stroke="currentColor" strokeWidth="1.8" />
          <circle cx="12" cy="12" r="2.3" fill="currentColor" />
        </svg>
        <span>
          <strong>{estado === "buscando" ? "Buscando dónde estás…" : "Usar mi ubicación"}</strong>
          <small>Revisa qué pasa en tu barrio: proyectos, riesgos, aire y más</small>
        </span>
      </button>
      {estado && estado !== "buscando" && <p className="caja-ayuda" role="status">{estado}</p>}
      <p className="mi-ubicacion-nota">Usamos tu ubicación solo para esta búsqueda. No la guardamos.</p>
    </div>
  );
}
