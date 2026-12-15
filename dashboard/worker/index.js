// Worker de Cloudflare para Barrioscopio (docs/DESPLIEGUE.md). Igual que la landing de Volutus: Cloudflare sirve
// dist/ directamente y solo invoca este Worker para /api, /v1 y /mcp, que reenvía a la API de Python.
//
// La API corre aparte (Docker, en Oracle Cloud detrás de un Cloudflare Tunnel): su dirección va en API_ORIGEN
// (wrangler.jsonc). Las respuestas se pasan tal cual, sin leerlas: /api/investigar manda eventos en vivo (NDJSON) y
// el MCP responde por SSE, y esperar a la API no cuenta como tiempo de CPU del Worker. La excepción es un 5xx que
// no trae JSON (normalizar, abajo).

const RUTAS_API = /^\/(api|v1|mcp)(\/|$)/;

export default {
  async fetch(peticion, env) {
    const url = new URL(peticion.url);
    if (!RUTAS_API.test(url.pathname)) return env.ASSETS.fetch(peticion);

    const destino = new URL(url.pathname + url.search, env.API_ORIGEN);
    const cabeceras = new Headers(peticion.headers);
    // El tope por IP del modo público (hif/zona/publico.py) lee X-Forwarded-For: se reemplaza por la IP que vio
    // Cloudflare, para que nadie se salte el tope inventando la cabecera.
    const ip = peticion.headers.get("cf-connecting-ip");
    if (ip) cabeceras.set("x-forwarded-for", ip);
    cabeceras.set("x-forwarded-host", url.host);
    cabeceras.set("x-forwarded-proto", "https");

    let respuesta;
    try {
      respuesta = await fetch(destino, {
        method: peticion.method,
        headers: cabeceras,
        body: ["GET", "HEAD"].includes(peticion.method) ? undefined : peticion.body,
        redirect: "manual",
      });
    } catch (error) {
      console.error("La API no respondió", destino.pathname, error);
      return Response.json({ error: NO_RESPONDE }, { status: 502 });
    }
    return normalizar(respuesta, destino.pathname);
  },
};

const NO_RESPONDE = "El servidor de datos no responde ahora. Intenta de nuevo en un momento.";

// Un 5xx que no es el JSON de error de la API viene del túnel o de Cloudflare (502, 503, 504, 52x, 530, con una
// página HTML) o de un fallo de la API antes de armar su respuesta. Pasarlo tal cual deja a la pantalla con «La API
// respondió 502» (#179): se cambia por el JSON de error, con un estado que la pantalla sepa reintentar.
function normalizar(respuesta, ruta) {
  if (respuesta.status < 500 || (respuesta.headers.get("content-type") ?? "").includes("application/json")) {
    return respuesta;
  }
  console.error("La API respondió", respuesta.status, "sin JSON", ruta);
  respuesta.body?.cancel();
  const estado = [500, 503, 504].includes(respuesta.status) ? respuesta.status : 502;
  const cabeceras = new Headers();
  const espera = respuesta.headers.get("retry-after");
  if (espera) cabeceras.set("retry-after", espera);
  const error = estado === 500 ? "El servidor tuvo un problema con esta consulta. Intenta de nuevo." : NO_RESPONDE;
  return Response.json({ error }, { status: estado, headers: cabeceras });
}
