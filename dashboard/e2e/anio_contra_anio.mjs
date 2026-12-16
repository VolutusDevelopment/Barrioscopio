// La tabla «año contra año» de «Antes y después» (#167, punto 2): personas del censo más cercano a cada año,
// proyectos acumulados, luz nocturna, inscritos en consultorios, matrícula, vacantes del SAE y casos policiales
// (#237, #238, #239), iguales a la API, con el aviso de los censos. Si la API cae, la comparación sigue sin tabla.
import { abrir, BASE, estado, mirarA, revisar, resultado } from "./comun.mjs";

const ALGARROBO = { lat: -33.3587, lon: -71.6525, cut: "05602" };
const { b, p, errores } = await abrir();
await mirarA(p, ALGARROBO.lat, ALGARROBO.lon, 9000); await p.waitForTimeout(800);
await p.getByRole("button", { name: /Antes y después/ }).click();
const panel = p.locator("#panel-division");
const tabla = panel.locator(".anio-contra-anio");
revisar(!(await tabla.isVisible()), "antes de comparar no hay tabla");
await panel.getByRole("button", { name: "Comparar" }).click();
await tabla.waitFor({ timeout: 8000 }).catch(() => undefined);
revisar(await tabla.isVisible(), "al comparar aparece la tabla");

const num = (t) => (t.includes("sin dato") ? null : Number.parseFloat(t.split("\n")[0].replace(/\./g, "").replace(",", ".")));
async function comprobar(antes, despues) {
  const api = await (await fetch(`${BASE}api/comunas/anios?cut=${ALGARROBO.cut}&antes=${antes}&despues=${despues}`)).json();
  await p.waitForFunction(([a, d]) => document.querySelector(".anio-contra-anio h4")?.textContent?.endsWith(`${a} contra ${d}`),
    [antes, despues], { timeout: 8000 }).catch(() => undefined);
  revisar((await tabla.locator("h4").innerText()) === `Algarrobo: ${antes} contra ${despues}`, `el título dice Algarrobo, ${antes} contra ${despues}`);
  for (const f of api.filas) {
    const celdas = await tabla.locator(`tr[data-fila="${f.id}"] td`).allInnerTexts();
    revisar(celdas.length === 2 && celdas.every((c, i) => num(c) === f.valores[i]), `${f.nombre}: ${celdas.map((c) => c.split("\n")[0]).join(" / ")} igual a la API`);
  }
  return api;
}

let api = await comprobar(2018, 2024);
const personas = await tabla.locator('tr[data-fila="personas"] td').allInnerTexts();
revisar(personas[0].includes("Censo 2017") && personas[1].includes("Censo 2024"), "2018 usa el Censo 2017 y 2024 el Censo 2024");
revisar(api.filas.find((f) => f.id === "proyectos").valores[0] <= api.filas.find((f) => f.id === "proyectos").valores[1],
  "los proyectos se acumulan: nunca bajan de un año al siguiente");
revisar((await tabla.locator('tr[data-fila="luz"] th').innerText()).startsWith("≈"), "la luz va marcada como aproximada (≈)");
for (const [id, nombre] of [["inscritos", "Inscritos en consultorios de la comuna"], ["matricula", "Matrícula escolar"],
  ["vacantes_sae", "Vacantes SAE"], ["casos_policiales", "Casos policiales por 100 mil hab."]]) {
  revisar((await tabla.locator(`tr[data-fila="${id}"] th`).innerText()).startsWith(nombre), `hay fila «${nombre}» (#237, #238, #239)`);
}
revisar((await tabla.innerText()).includes("Lo que no se denuncia no aparece"), "los casos policiales llevan la advertencia de las denuncias");
revisar((await tabla.innerText()).includes("Los censos son de 2017 y 2024, no del año de cada foto."), "avisa que los censos no son del año de las fotos");

await panel.getByLabel("Izquierda").selectOption("2019");
await panel.getByLabel("Derecha").selectOption("2020");
await comprobar(2019, 2020);
revisar((await tabla.innerText()).includes("mismo censo"), "si los dos años usan el mismo censo, lo dice");

// la API cae: la comparación sigue, sin tabla
await p.route("**/api/comunas/anios?*", (r) => r.fulfill({ status: 500, json: { error: "x" } }));
await panel.getByLabel("Derecha").selectOption("2023");
await p.waitForTimeout(1500);
revisar(!(await tabla.isVisible()), "con la API caída no hay tabla");
const e = await estado(p);
revisar(e.capas.filter((c) => c !== 0).length === 2, "y las dos fotos se siguen comparando");

revisar(errores.length === 0, `sin errores en la página${errores.length ? ": " + errores.join(" | ") : ""}`);
await b.close();
resultado();
