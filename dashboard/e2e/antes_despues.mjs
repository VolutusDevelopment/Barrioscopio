// «Antes y después» (#167, punto 5): el texto dice qué hace y los edificios 3D de OSM se esconden mientras se compara.
import { abrir, estado, revisar, resultado } from "./comun.mjs";
const IZQ = -1, DER = 1; // SplitDirection de Cesium

for (const ion of [true, false]) {
  console.log(`\n— Globo en modo ${ion ? "ion (con edificios 3D)" : "osm (sin edificios 3D)"}`);
  const { b, p, errores } = await abrir({ ion });
  if (ion) await p.waitForFunction(() => { const ps = window.__globo.scene.primitives;
    for (let i = 0; i < ps.length; i++) if ("maximumScreenSpaceError" in ps.get(i)) return true; return false; }, null, { timeout: 20000 });
  const antes = await estado(p);
  if (ion) revisar(antes.tilesets.length === 1 && antes.tilesets[0] === true, "los edificios 3D se ven antes de comparar");

  await p.getByRole("button", { name: /Antes y después/ }).click();
  const panel = p.locator("#panel-division");
  await panel.waitFor();
  const texto = await panel.innerText();
  revisar(texto.includes("Compara fotos de satélite de dos años"), "el panel dice que compara fotos de satélite");
  revisar(texto.includes("No cambia las cifras del mapa"), "el panel dice que no cambia las cifras");
  revisar(!texto.includes("¿Cómo cambió este lugar?"), "ya no promete «¿Cómo cambió este lugar?»");

  await panel.getByRole("button", { name: "Comparar" }).click();
  await p.waitForTimeout(800);
  let e = await estado(p);
  revisar(e.capas.filter((c) => c === IZQ).length === 1 && e.capas.filter((c) => c === DER).length === 1,
    "al comparar hay una foto a cada lado de la línea");
  revisar(await p.locator(".division-linea").isVisible(), "se ve la línea que parte el mapa");
  if (ion) revisar(e.tilesets[0] === false, "al comparar, los edificios 3D se esconden");

  await panel.getByLabel("Derecha").selectOption("2021");
  await p.waitForTimeout(800);
  e = await estado(p);
  revisar(e.capas.filter((c) => c !== 0).length === 2, "al cambiar el año siguen siendo dos fotos, no se acumulan");
  revisar((await p.locator(".division-anio-der").innerText()) === "2021", "la línea muestra el año nuevo");
  if (ion) revisar(e.tilesets[0] === false, "al cambiar el año, los edificios siguen escondidos");

  await panel.getByRole("button", { name: "Quitar la comparación" }).click();
  await p.waitForTimeout(800);
  e = await estado(p);
  revisar(e.capas.length === antes.capas.length, "al quitar la comparación se van las dos fotos");
  revisar(!(await p.locator(".division-linea").isVisible()), "al quitar la comparación se va la línea");
  if (ion) revisar(e.tilesets[0] === true, "al quitar la comparación, los edificios 3D vuelven");

  // comparar y cerrar el panel: la comparación sigue (y los edificios siguen escondidos)
  await panel.getByRole("button", { name: "Comparar" }).click();
  await p.getByRole("button", { name: /Antes y después/ }).click();
  await p.waitForTimeout(800);
  e = await estado(p);
  revisar(e.capas.length === antes.capas.length + 2, "con el panel cerrado la comparación sigue");
  if (ion) revisar(e.tilesets[0] === false, "con el panel cerrado los edificios siguen escondidos");

  revisar(errores.length === 0, `sin errores en la página${errores.length ? ": " + errores.join(" | ") : ""}`);
  await p.screenshot({ path: `${process.env.SALIDA ?? "/tmp"}/antes_despues_${ion ? "ion" : "osm"}.png` });
  await b.close();
}
resultado();
