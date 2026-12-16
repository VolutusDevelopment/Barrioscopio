// Las 345 comunas que trae /api/salud (precargas, con su centroide) sirven para dos cosas (#149):
// sugerir el lugar mientras se escribe, con las de datos completos primero, y llevar el globo a la comuna apenas se
// lanza la consulta, sin esperar a que el motor la ubique.
import { sinTildes } from "./comunas";
import type { Salud } from "./tipos";

export interface Comuna { slug: string; comuna: string; completa: boolean; lat?: number; lon?: number }

export function comunasDe(salud?: Salud): Comuna[] {
  const completas = new Set(salud?.completas ?? []);
  return Object.values(salud?.precargas ?? {})
    .map((p) => ({ slug: p.slug, comuna: p.comuna, completa: completas.has(p.slug), lat: p.centroide?.[0], lon: p.centroide?.[1] }))
    .sort((a, b) => Number(b.completa) - Number(a.completa) || a.comuna.localeCompare(b.comuna, "es"));
}

/** Las comunas que calzan con lo escrito: primero las que empiezan así, y entre ellas las de datos completos. Con una
 *  dirección («Av. Grecia 1200, Ñuñoa») se mira lo que va después de la última coma. */
export function sugerir(comunas: Comuna[], texto: string, max = 8): Comuna[] {
  const t = sinTildes(texto.split(",").pop() ?? "").trim();
  if (!t) return comunas.filter((c) => c.completa).slice(0, max);
  const empieza = comunas.filter((c) => sinTildes(c.comuna).startsWith(t));
  const contiene = comunas.filter((c) => !empieza.includes(c) && sinTildes(c.comuna).includes(t));
  return [...empieza, ...contiene].slice(0, max);
}

/** La comuna que nombra el lugar escrito: la que es igual, la de después de la última coma o la de nombre más largo
 *  que aparece como palabra entera («Plaza Ñuñoa» ▶ Ñuñoa). */
export function comunaDe(comunas: Comuna[], texto: string): Comuna | undefined {
  const t = sinTildes(texto).trim();
  if (!t) return undefined;
  const ultima = sinTildes(texto.split(",").pop() ?? "").trim();
  const igual = comunas.find((c) => sinTildes(c.comuna) === t) ?? comunas.find((c) => sinTildes(c.comuna) === ultima);
  if (igual) return igual;
  const palabra = (n: string) => new RegExp(`(^|[^\\p{L}])${n.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}($|[^\\p{L}])`, "u");
  return comunas.filter((c) => palabra(sinTildes(c.comuna)).test(t))
    .sort((a, b) => b.comuna.length - a.comuna.length)[0];
}
