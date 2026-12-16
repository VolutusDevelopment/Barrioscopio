import { useId, useMemo, useState } from "react";
import { comunaDe, comunasDe, sugerir } from "../lugares";
import type { Salud } from "../tipos";

interface Props {
  salud?: Salud;
  value: string;
  onChange: (v: string) => void;
  placeholder: string;
  id?: string;
  autoFocus?: boolean;
  /** Elegir una sugerencia con Enter o un toque. Si no está, elegir solo llena el campo. */
  onElegir?: (v: string) => void;
  onEscape?: () => void;
  /** Debajo del campo, si la comuna escrita tiene datos completos o básicos. */
  conAviso?: boolean;
}

/** El lugar, con sugerencias de las 345 comunas: las de datos completos primero y marcadas (#149). Se puede escribir
 *  una dirección igual: las sugerencias son una ayuda, no una lista cerrada. */
export function CampoLugar({ salud, value, onChange, placeholder, id, autoFocus, onElegir, onEscape, conAviso }: Props) {
  const comunas = useMemo(() => comunasDe(salud), [salud]);
  const [abierto, setAbierto] = useState(false);
  const [activa, setActiva] = useState(-1);
  const lista = useId();
  const opciones = abierto && comunas.length ? sugerir(comunas, value, 7) : [];
  // no sugerir lo que ya está escrito entero
  const visibles = opciones.length === 1 && opciones[0].comuna.toLowerCase() === value.trim().toLowerCase() ? [] : opciones;
  const elegida = conAviso ? comunaDe(comunas, value) : undefined;

  const elegir = (comuna: string) => {
    // con una dirección escrita («Av. Grecia 1200, Ñu…»), la comuna reemplaza solo lo de después de la última coma
    const coma = value.lastIndexOf(",");
    const v = coma >= 0 ? `${value.slice(0, coma + 1)} ${comuna}` : comuna;
    onChange(v);
    setAbierto(false);
    setActiva(-1);
    onElegir?.(v);
  };

  return (
    <span className="campo-lugar">
      <input id={id} value={value} maxLength={200} autoFocus={autoFocus} placeholder={placeholder} autoComplete="off"
             role="combobox" aria-expanded={visibles.length > 0} aria-controls={lista} aria-autocomplete="list"
             aria-activedescendant={activa >= 0 && visibles[activa] ? `${lista}-${activa}` : undefined}
             onFocus={() => setAbierto(true)}
             onBlur={() => setAbierto(false)}
             onChange={(e) => { onChange(e.target.value); setAbierto(true); setActiva(-1); }}
             onKeyDown={(e) => {
               if (e.key === "ArrowDown" && visibles.length) { e.preventDefault(); setActiva((a) => (a + 1) % visibles.length); }
               else if (e.key === "ArrowUp" && visibles.length) { e.preventDefault(); setActiva((a) => (a <= 0 ? visibles.length - 1 : a - 1)); }
               else if (e.key === "Enter" && activa >= 0 && visibles[activa]) { e.preventDefault(); elegir(visibles[activa].comuna); }
               else if (e.key === "Escape") {
                 if (visibles.length) { e.stopPropagation(); setAbierto(false); } else if (onEscape) { e.stopPropagation(); onEscape(); }
               }
             }} />
      {visibles.length > 0 && (
        <ul id={lista} role="listbox" className="lugar-sugerencias" aria-label="Comunas">
          {visibles.map((c, i) => (
            <li key={c.slug} id={`${lista}-${i}`} role="option" aria-selected={i === activa}
                className={i === activa ? "activa" : undefined}
                // mousedown y no click: el blur del campo cerraría la lista antes del click
                onMouseDown={(e) => { e.preventDefault(); elegir(c.comuna); }}>
              <span>{c.comuna}</span>
              <small>{c.completa ? "datos completos" : "datos básicos"}</small>
            </li>
          ))}
        </ul>
      )}
      {elegida && !abierto && (
        <small className={elegida.completa ? "lugar-nivel lugar-completo" : "lugar-nivel"}
               title={elegida.completa ? `${elegida.comuna} tiene datos completos: proyectos, fiscalización, lente e indicadores`
                 : `${elegida.comuna} tiene los datos básicos de las 345 comunas`}>
          {elegida.completa ? "datos completos" : "datos básicos"}
        </small>
      )}
    </span>
  );
}
