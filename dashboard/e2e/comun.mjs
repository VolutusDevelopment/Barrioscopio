// Pruebas de punta a punta del globo, contra la app de verdad (vite + la API en Python). Sin dependencias nuevas,
// como scripts/capturar_pantallas.mjs: la ruta de playwright-core va por variable.
//
//   ZONA_API_PORT=8871 pnpm dev            (o la API y vite por separado)
//   PLAYWRIGHT_CORE=/ruta/a/node_modules/playwright-core BASE=http://localhost:5173/ node dashboard/e2e/antes_despues.mjs
//
// NAVEGADOR: un Chromium o chrome-headless-shell; sin ella usa el que trae playwright-core. El globo necesita WebGL:
// en una máquina sin GPU corre con SwiftShader (los argumentos de abajo). Solo en modo dev existe window.__globo.
import { createRequire } from "node:module";

if (!process.env.PLAYWRIGHT_CORE) { console.error("Falta PLAYWRIGHT_CORE: la ruta a node_modules/playwright-core."); process.exit(2); }
const { chromium } = createRequire(import.meta.url)(process.env.PLAYWRIGHT_CORE);
export const BASE = process.env.BASE ?? "http://localhost:5173/";
const NAV = process.env.NAVEGADOR || undefined;

/** Un tileset 3D vacío pero válido: lo que Cesium ion entregaría como «OSM Buildings» (asset 96188). */
const TILESET = { asset: { version: "1.0" }, geometricError: 100,
  root: { boundingVolume: { region: [-1.3, -0.6, -1.2, -0.5, 0, 100] }, geometricError: 0, refine: "ADD" } };

export async function abrir({ ion = false, ancho = 1400, alto = 900 } = {}) {
  const b = await chromium.launch({ executablePath: NAV, args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
  const p = await b.newPage({ viewport: { width: ancho, height: alto } });
  const errores = [];
  p.on("pageerror", (e) => errores.push(e.message));
  if (ion) {
    await p.route("**/api/mapa/config", async (r) => {
      const real = await (await r.fetch()).json();
      await r.fulfill({ json: { ...real, proveedor: "ion", cesium_token: "token-de-prueba" } });
    });
    await p.route("https://api.cesium.com/**", (r) => {
      const u = r.request().url();
      if (u.includes("/assets/96188/endpoint"))
        return r.fulfill({ json: { type: "3DTILES", url: "https://falso.test/osm/tileset.json", accessToken: "x", attributions: [] } });
      return r.abort();
    });
    await p.route("https://falso.test/osm/tileset.json**", (r) => r.fulfill({ json: TILESET }));
    await p.route("https://*.virtualearth.net/**", (r) => r.abort());
  }
  await p.goto(BASE);
  await p.getByRole("button", { name: "Ver el mapa" }).first().click();
  const entendido = p.getByRole("button", { name: "Entendido" });
  await entendido.waitFor({ timeout: 15000 }).then(() => entendido.click()).catch(() => undefined);
  await p.waitForFunction(() => !!window.__globo, null, { timeout: 20000 });
  return { b, p, errores };
}

/** El estado del globo que importa a las pruebas: tilesets 3D (los edificios) y capas de imagen. */
export const estado = (p) => p.evaluate(() => {
  const v = window.__globo; const ps = v.scene.primitives; const tilesets = [];
  for (let i = 0; i < ps.length; i++) { const x = ps.get(i); if ("maximumScreenSpaceError" in x) tilesets.push(x.show); }
  const capas = []; for (let i = 0; i < v.imageryLayers.length; i++) capas.push(v.imageryLayers.get(i).splitDirection);
  return { tilesets, capas, split: v.scene.splitPosition };
});

let fallas = 0;
export function revisar(cond, texto) { console.log(`${cond ? "✔" : "✘"} ${texto}`); if (!cond) fallas++; }
export const resultado = () => { console.log(fallas ? `\n${fallas} falla(s)` : "\nTodo bien"); process.exitCode = fallas ? 1 : 0; };

/** Espera a que la cámara deje de moverse (vuelos de la app). */
export async function quieta(p) {
  let antes = "";
  for (let i = 0; i < 40; i++) {
    const ahora = await p.evaluate(() => { const c = window.__globo.camera.positionWC; return `${c.x.toFixed(0)},${c.y.toFixed(0)},${c.z.toFixed(0)}`; });
    if (ahora === antes) return;
    antes = ahora; await p.waitForTimeout(400);
  }
}

/** Un píxel del canvas donde el globo pinta la comuna `cut` y nada lo tapa (ni marcadores ni nombres HTML). Prueba
 *  puntos entre el centro del polígono y sus vértices, y confirma cada uno con scene.pick (que es lento: pocos). */
export const pixelDeComuna = (p, cut) => p.evaluate((cut) => {
  const v = window.__globo; const t = v.clock.currentTime; const caja = v.scene.canvas.getBoundingClientRect();
  const info = (e) => e?.properties?.getValue?.(t)?.info;
  let ent = null;
  for (const ds of [...Array(v.dataSources.length).keys()].map((i) => v.dataSources.get(i)))
    ent ??= ds.entities.values.find((e) => e.polygon && info(e)?.tipo === "comuna" && info(e).cut === cut);
  if (!ent) return null;
  const pos = ent.polygon.hierarchy.getValue(t).positions;
  const c = pos.reduce((a, q) => ({ x: a.x + q.x / pos.length, y: a.y + q.y / pos.length, z: a.z + q.z / pos.length }), { x: 0, y: 0, z: 0 });
  const paso = Math.max(1, Math.floor(pos.length / 10));
  const candidatos = [c];
  for (const f of [0.3, 0.6]) for (let i = 0; i < pos.length; i += paso)
    candidatos.push({ x: c.x + (pos[i].x - c.x) * f, y: c.y + (pos[i].y - c.y) * f, z: c.z + (pos[i].z - c.z) * f });
  for (const k of candidatos) {
    const s = v.scene.cartesianToCanvasCoordinates(v.scene.globe.ellipsoid.scaleToGeodeticSurface(k));
    if (!s || s.x < 400 || s.y < 60 || s.x > caja.width - 80 || s.y > caja.height - 120) continue;
    if (document.elementFromPoint(caja.left + s.x, caja.top + s.y) !== v.scene.canvas) continue;
    const hit = v.scene.pick(s);
    if (info(hit?.id)?.tipo === "comuna" && info(hit.id).cut === cut) return { x: caja.left + s.x, y: caja.top + s.y };
  }
  return null;
}, cut);

/** Pone la cámara sobre un punto, mirando hacia abajo desde `alto` metros. */
export const mirarA = (p, lat, lon, alto = 30000) => p.evaluate(([lat, lon, alto]) => {
  const v = window.__globo; const g = Math.PI / 180;
  v.camera.setView({ destination: v.scene.globe.ellipsoid.cartographicToCartesian({ longitude: lon * g, latitude: lat * g, height: alto }),
                     orientation: { heading: 0, pitch: -Math.PI / 2, roll: 0 } });
  v.scene.requestRender();
}, [lat, lon, alto]);
