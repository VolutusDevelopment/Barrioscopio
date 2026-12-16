// «Antes y después» con la luz nocturna por año (#167, punto 1): dos imágenes, una a cada lado de la línea, la luz
// de hoy apagada mientras se compara, y un aviso (sin comparar a ciegas) si falta un año.
import { abrir, BASE, estado, mirarA, revisar, resultado } from "./comun.mjs";

const ALGARROBO = { lat: -33.3587, lon: -71.6525, cut: "05602" };
const IZQ = -1, DER = 1;
const { b, p, errores } = await abrir();

// el reporte de Algarrobo (precargado, sin IA) trae la capa de luz de hoy
await mirarA(p, ALGARROBO.lat, ALGARROBO.lon, 200000); await p.waitForTimeout(2000);
await p.getByText("Algarrobo ›", { exact: true }).first().click({ force: true });
const capasDeImagen = () => p.evaluate(() => { const v = window.__globo; const o = [];
  for (let i = 0; i < v.imageryLayers.length; i++) { const c = v.imageryLayers.get(i);
    o.push({ tipo: c.imageryProvider.constructor.name, lado: c.splitDirection, show: c.show }); } return o; });
await p.waitForFunction(() => { const v = window.__globo;
  for (let i = 0; i < v.imageryLayers.length; i++) if (v.imageryLayers.get(i).imageryProvider.constructor.name === "SingleTileImageryProvider") return true;
  return false; }, null, { timeout: 30000 });
await p.getByRole("button", { name: /^Capas/ }).click();
await p.getByLabel(/Luz nocturna/).first().check();
await p.getByRole("button", { name: /^Capas/ }).click();
await p.waitForTimeout(500);
const luzHoy = (await capasDeImagen()).filter((c) => c.tipo === "SingleTileImageryProvider");
revisar(luzHoy.length === 1 && luzHoy[0].show, "la luz de hoy está prendida antes de comparar");

await mirarA(p, ALGARROBO.lat, ALGARROBO.lon, 9000); await p.waitForTimeout(800);
await p.getByRole("button", { name: /Antes y después/ }).click();
const panel = p.locator("#panel-division");
await panel.getByLabel(/Luz nocturna/).check();
const opciones = await panel.getByLabel("Izquierda").locator("option").allInnerTexts();
revisar(opciones[0] === "2012" && opciones.at(-1) === "2025" && opciones.length === 14, "con luz, los años van de 2012 a 2025");
await panel.getByLabel("Izquierda").selectOption("2012");
await panel.getByLabel("Derecha").selectOption("2025");
revisar((await panel.innerText()).includes("La calibración del satélite cambió entre años"), "avisa que la calibración cambió (≈)");

await panel.getByRole("button", { name: "Comparar" }).click();
await p.waitForFunction(() => { const v = window.__globo; let n = 0;
  for (let i = 0; i < v.imageryLayers.length; i++) if (v.imageryLayers.get(i).splitDirection !== 0) n++; return n === 2; }, null, { timeout: 15000 })
  .catch(() => undefined);
let capas = await capasDeImagen();
const lados = capas.filter((c) => c.lado !== 0);
revisar(lados.length === 2 && lados.every((c) => c.tipo === "SingleTileImageryProvider")
  && lados.some((c) => c.lado === IZQ) && lados.some((c) => c.lado === DER), "una imagen de luz a cada lado de la línea");
revisar(capas.filter((c) => c.lado === 0 && c.tipo === "SingleTileImageryProvider").every((c) => !c.show),
  "mientras se compara, la luz de hoy se apaga");
revisar((await p.locator(".division-anio-izq").innerText()) === "2012", "la línea dice 2012 a la izquierda");

// la tabla trae la luz de esos dos años, igual que la API
const api = await (await fetch(`${BASE}api/comunas/luz?cut=${ALGARROBO.cut}`)).json();
const fila = panel.locator('tr[data-fila="luz"] td');
await fila.first().waitFor({ timeout: 8000 }).catch(() => undefined);
const celdas = await fila.allInnerTexts();
const num = (t) => Number.parseFloat(t.replace(/\./g, "").replace(",", "."));
revisar(celdas.length === 2 && num(celdas[0]) === api.anios["2012"].comuna && num(celdas[1]) === api.anios["2025"].comuna,
  `la tabla trae la luz de 2012 y 2025 de la API (${celdas.join(" / ")})`);

await panel.getByRole("button", { name: "Quitar la comparación" }).click();
await p.waitForTimeout(800);
capas = await capasDeImagen();
revisar(capas.every((c) => c.lado === 0), "al quitar la comparación se van las dos imágenes");
revisar(capas.filter((c) => c.tipo === "SingleTileImageryProvider").every((c) => c.show), "y la luz de hoy vuelve a prenderse");

// un año que no está: se avisa y no se dibuja nada
await p.route("**/api/comunas/luz?*", async (r) => {
  const u = new URL(r.request().url());
  if (u.searchParams.get("anio") === "2013")
    return r.fulfill({ json: { ...api, imagen: null, motivo: "No hay luz nocturna de 2013 para Algarrobo." } });
  return r.continue();
});
await panel.getByLabel("Izquierda").selectOption("2013");
await panel.getByRole("button", { name: "Comparar" }).click();
await p.waitForTimeout(1500);
revisar(await panel.getByText("No hay luz nocturna de 2013 para Algarrobo.").isVisible(), "si falta un año, lo avisa");
revisar((await capasDeImagen()).every((c) => c.lado === 0), "y no compara a ciegas: no dibuja imágenes");

revisar(errores.length === 0, `sin errores en la página${errores.length ? ": " + errores.join(" | ") : ""}`);
await p.screenshot({ path: `${process.env.SALIDA ?? "/tmp"}/luz_por_anio.png` });
await b.close();
resultado();
