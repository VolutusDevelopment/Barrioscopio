// Ficha de la comuna (#167, punto 3): gráfico de proyectos por año de ingreso al SEIA, igual a lo que dice la API.
import { abrir, pixelDeComuna, quieta, revisar, resultado, BASE } from "./comun.mjs";

const CASOS = [{ nombre: "El Tabo", cut: "05605" }, { nombre: "Sierra Gorda", cut: "02103" }];
const { b, p, errores } = await abrir();
const botonComunas = p.getByRole("button", { name: /^Comunas/ });
/** Elige la comuna en la lista del panel (la cámara vuela allá) y cierra el panel: con él abierto la ficha no se ve. */
async function irA(nombre) {
  if (!(await p.locator(".comuna-fila").first().isVisible().catch(() => false))) await botonComunas.click();
  await p.locator(".comuna-fila", { hasText: nombre }).first().click();
  await p.waitForTimeout(500); await quieta(p);
  await botonComunas.click(); await p.waitForTimeout(300);
}
for (const c of CASOS) {
  console.log(`\n— ${c.nombre}`);
  const api = await (await fetch(`${BASE}api/comunas/proyectos?cut=${c.cut}`)).json();
  revisar(api.disponible && api.total > 0, `la API trae sus proyectos (${api.total})`);
  await irA(c.nombre);
  const punto = await pixelDeComuna(p, c.cut);
  revisar(!!punto, "se encuentra un punto del mapa que es la comuna");
  if (!punto) continue;
  await p.mouse.click(punto.x, punto.y);
  const ficha = p.locator(".globo-ficha");
  await ficha.waitFor({ timeout: 5000 });
  revisar((await ficha.locator("h3").innerText()).startsWith(c.nombre), "se abre la ficha de esa comuna");
  const grafico = ficha.locator(".ficha-por-anio");
  await grafico.waitFor({ timeout: 5000 }).catch(() => undefined);
  revisar(await grafico.isVisible(), "la ficha trae el gráfico de proyectos por año");
  if (!(await grafico.isVisible())) continue;
  const barras = await grafico.locator(".por-anio-barras li").evaluateAll((ls) => ls.map((l) => l.getAttribute("aria-label")));
  revisar(barras.length === 15, "dibuja 15 años, uno por barra");
  const pares = barras.map((t) => { const [a, n] = t.split(": "); return [a, Number.parseInt(n.replace(/\./g, ""))]; });
  const anios = pares.map(([a]) => Number(a));
  revisar(anios.every((a, i) => i === 0 || a === anios[i - 1] + 1), "los años son seguidos, sin saltar los que no tienen proyectos");
  revisar(pares.every(([a, n]) => n === (api.por_anio[a] ?? 0)), "cada barra cuenta lo mismo que la API");
  const antes = Object.entries(api.por_anio).reduce((s, [a, n]) => (Number(a) < anios[0] ? s + n : s), 0);
  const texto = await grafico.innerText();
  revisar(antes === 0 || texto.includes(`${antes.toLocaleString("es-CL")} antes de ${anios[0]}`), `dice cuántos hay antes de ${anios[0]} (${antes})`);
  revisar(texto.includes(`${api.total.toLocaleString("es-CL")} en total`), "dice el total de la comuna");
  const alturas = await grafico.locator(".por-anio-barra").evaluateAll((ls) => ls.map((l) => l.getBoundingClientRect().height));
  const max = Math.max(...pares.map(([, n]) => n));
  revisar(pares.every(([, n], i) => n !== max || alturas[i] === Math.max(...alturas)), "la barra más alta es la del año con más proyectos");
  revisar(texto.includes("no en que se construyeron"), "advierte que es el año de presentación");
  await p.screenshot({ path: `${process.env.SALIDA ?? "/tmp"}/ficha_${c.cut}.png` });
  await ficha.getByRole("button", { name: "Cerrar" }).click();
}

// una comuna sin precarga: la ficha sigue abriendo, sin gráfico (la API dice que no hay datos)
console.log("\n— Comuna sin proyectos precargados (respuesta de la API simulada)");
await p.route("**/api/comunas/proyectos?*", (r) => r.fulfill({ json: { disponible: false, motivo: "x" } }));
await irA("Cartagena");
const punto = await pixelDeComuna(p, "05603");
if (punto) {
  await p.mouse.click(punto.x, punto.y);
  await p.locator(".globo-ficha h3").waitFor();
  await p.waitForTimeout(1000);
  revisar(await p.locator(".globo-ficha h3").innerText().then((t) => t.startsWith("Cartagena")), "la ficha abre igual");
  revisar(await p.locator(".ficha-por-anio").count() === 0, "sin datos, no dibuja el gráfico ni un hueco");
} else revisar(false, "se encuentra un punto de Cartagena");

console.log("\n— La API falla");
await p.unroute("**/api/comunas/proyectos?*");
await p.route("**/api/comunas/proyectos?*", (r) => r.fulfill({ status: 500, json: { error: "x" } }));
await p.getByRole("button", { name: "Cerrar" }).click();
await p.mouse.click(punto.x, punto.y);
await p.locator(".globo-ficha h3").waitFor(); await p.waitForTimeout(1000);
revisar(await p.locator(".ficha-por-anio").count() === 0 && await p.locator(".globo-ficha h3").isVisible(), "si la API falla la ficha queda como antes");

revisar(errores.length === 0, `sin errores en la página${errores.length ? ": " + errores.join(" | ") : ""}`);
await b.close();
resultado();
