// Copia los archivos estáticos de CesiumJS (workers, assets, widgets) a public/cesium/, una vez por versión.
// Vite los sirve tal cual en /cesium/ y main.tsx fija window.CESIUM_BASE_URL. public/cesium/ no va al repo.
import { cpSync, existsSync, readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const raiz = join(dirname(fileURLToPath(import.meta.url)), "..");
const paquete = dirname(createRequire(import.meta.url).resolve("cesium/package.json"));
const version = JSON.parse(readFileSync(join(paquete, "package.json"), "utf8")).version;
const destino = join(raiz, "public", "cesium");
const sello = join(destino, ".version");

// globo/etiquetas.ts lee las etiquetas de las entidades en `EntityCluster._labelCollection`, un campo privado de
// Cesium sin acceso público. Si una versión nueva lo renombra, los nombres de las ciudades desaparecen sin error:
// mejor que la compilación se detenga aquí (#219). La versión de Cesium va fija en package.json por lo mismo.
const codigo = readFileSync(join(paquete, "Build", "Cesium", "index.js"), "utf8");
if (!codigo.includes("_labelCollection")) {
  console.error(`Cesium ${version} ya no tiene EntityCluster._labelCollection: revisa globo/etiquetas.ts antes de subir la versión.`);
  process.exit(1);
}

if (existsSync(sello) && readFileSync(sello, "utf8") === version) process.exit(0);
for (const carpeta of ["Workers", "Assets", "ThirdParty", "Widgets"]) {
  cpSync(join(paquete, "Build", "Cesium", carpeta), join(destino, carpeta), { recursive: true });
}
writeFileSync(sello, version);
console.log(`Cesium ${version} copiado a public/cesium/`);
