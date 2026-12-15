// La pantalla de carga (dashboard/index.html, #carga) se ve desde que se abre el enlace y se quita aquí.
// En la portada dura hasta que el globo trajo las imágenes de su primera vista (lo avisa globo/Globo.tsx) o, si el
// globo tarda, hasta ESPERA_GLOBO_MS después de que la caja de consulta está lista (portadaLista): la caja no queda
// tapada mientras llegan las teselas, que terminan de cargar detrás del velo de la portada (#170). Un enlace que abre
// directo en el mapa sí espera al globo. En las páginas sin globo, hasta que la página se dibuja. Nunca menos de
// MINIMO_MS, para que no parpadee, ni más de MAXIMO_MS, para que una red lenta no deje a la persona mirando el logo.

const MINIMO_MS = 1200;
const MAXIMO_MS = 15000;
const ESPERA_GLOBO_MS = 2000;
const SALIDA_MS = 500; // lo que dura el fundido de index.html (.carga-fuera)

let pedida = false;

/** Quita la pantalla de carga. Se puede llamar varias veces: solo cuenta la primera. */
export function quitarCarga(): void {
  if (pedida) return;
  pedida = true;
  const pantalla = document.getElementById("carga");
  if (!pantalla) { document.documentElement.classList.remove("cargando"); return; }
  const falta = Math.max(0, MINIMO_MS - performance.now()); // performance.now() cuenta desde que se abrió la página
  window.setTimeout(() => {
    document.documentElement.classList.remove("cargando"); // las animaciones de entrada de la app parten ahora
    pantalla.classList.add("carga-fuera");
    window.setTimeout(() => pantalla.remove(), SALIDA_MS);
  }, falta);
}

/** La caja de consulta de la portada ya se puede usar: el globo tiene ESPERA_GLOBO_MS más para su primera vista. */
export function portadaLista(): void {
  window.setTimeout(quitarCarga, ESPERA_GLOBO_MS);
}

window.setTimeout(quitarCarga, MAXIMO_MS);
