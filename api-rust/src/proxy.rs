//! Lo que Rust todavía no responde va a la API de Python, tal cual: método, ruta, cabeceras y cuerpo, y la respuesta
//! vuelve en streaming (el NDJSON de /api/investigar y el MCP no esperan a terminar). Python sigue anotando esas
//! solicitudes en su bitácora como siempre.

use std::net::SocketAddr;

use axum::body::Body;
use axum::extract::{ConnectInfo, Request, State};
use axum::http::header::CONTENT_TYPE;
use axum::http::{HeaderMap, HeaderName, HeaderValue, StatusCode};
use axum::response::{IntoResponse, Response};
use axum::Json;
use bytes::Bytes;
use futures_util::{future, Stream, StreamExt};
use serde_json::json;

use crate::Estado;

/// Marca las respuestas que vinieron de Python: la bitácora de Rust no las anota (ya las anotó Python).
#[derive(Clone, Copy)]
pub struct Delegada;

/// Lo que se agrega si Python corta un NDJSON a mitad (se cayó, o se cumplió el `read_timeout` de main.rs): la
/// pantalla lo lee como un corte y reintenta (#180), en vez de recibir una conexión rota. Empieza con un salto de línea
/// por si el corte dejó una línea a medias.
const CORTE_NDJSON: &str =
    "\n{\"evento\":\"error\",\"cortada\":true,\"mensaje\":\"Se cortó la conexión con el servidor antes de terminar.\"}\n";

/// El cuerpo de un NDJSON tal cual llega; si el flujo de Python falla, una última línea `CORTE_NDJSON` y fin.
fn cerrar_ndjson<S, E>(flujo: S, ruta: String) -> impl Stream<Item = Result<Bytes, std::io::Error>> + Send + 'static
where
    S: Stream<Item = Result<Bytes, E>> + Send + 'static,
    E: std::fmt::Display,
{
    flujo.scan(false, move |cortado, trozo| {
        if *cortado {
            return future::ready(None);
        }
        future::ready(Some(match trozo {
            Ok(b) => Ok(b),
            Err(error) => {
                tracing::warn!(%error, ruta = %ruta, "la API de Python cortó el NDJSON a mitad");
                *cortado = true;
                Ok(Bytes::from_static(CORTE_NDJSON.as_bytes()))
            }
        }))
    })
}

/// Cabeceras de un solo salto (RFC 9110 §7.6.1): no se reenvían.
fn de_un_salto(nombre: &HeaderName) -> bool {
    matches!(
        nombre.as_str(),
        "connection" | "keep-alive" | "proxy-authenticate" | "proxy-authorization" | "te" | "trailer"
            | "transfer-encoding" | "upgrade" | "proxy-connection"
    )
}

pub fn copiar(origen: &HeaderMap) -> HeaderMap {
    let mut salida = HeaderMap::with_capacity(origen.len());
    for (k, v) in origen {
        if !de_un_salto(k) {
            salida.append(k.clone(), v.clone());
        }
    }
    salida
}

pub async fn reenviar(
    State(e): State<Estado>,
    ConnectInfo(par): ConnectInfo<SocketAddr>,
    req: Request,
) -> Response {
    let (partes, cuerpo) = req.into_parts();
    let ruta = partes.uri.path_and_query().map(|p| p.as_str()).unwrap_or("/");
    let url = format!("{}{}", e.origen, ruta);

    let mut cabeceras = copiar(&partes.headers);
    // El Worker de Cloudflare ya pone la IP real; si no viene (local), la de quien se conectó.
    if !cabeceras.contains_key("x-forwarded-for") {
        if let Ok(v) = HeaderValue::from_str(&par.ip().to_string()) {
            cabeceras.insert("x-forwarded-for", v);
        }
    }

    let pedido = e
        .cliente
        .request(partes.method, url)
        .headers(cabeceras)
        .body(reqwest::Body::wrap_stream(cuerpo.into_data_stream()));

    let respuesta = match pedido.send().await {
        Ok(r) => r,
        Err(error) => {
            tracing::warn!(%error, ruta, "la API de Python no respondió");
            let mut r = (
                StatusCode::BAD_GATEWAY,
                Json(json!({"error": "El servidor no respondió. Intenta de nuevo en unos segundos."})),
            )
                .into_response();
            r.extensions_mut().insert(Delegada);
            return r;
        }
    };

    let estado = respuesta.status();
    let cabeceras = copiar(respuesta.headers());
    let ndjson = respuesta
        .headers()
        .get(CONTENT_TYPE)
        .and_then(|v| v.to_str().ok())
        .is_some_and(|v| v.starts_with("application/x-ndjson"));
    let cuerpo = if ndjson {
        Body::from_stream(cerrar_ndjson(respuesta.bytes_stream(), ruta.to_string()))
    } else {
        Body::from_stream(respuesta.bytes_stream())
    };
    let mut salida = Response::new(cuerpo);
    *salida.status_mut() = estado;
    *salida.headers_mut() = cabeceras;
    salida.extensions_mut().insert(Delegada);
    salida
}

#[cfg(test)]
mod pruebas {
    use super::{cerrar_ndjson, CORTE_NDJSON};
    use bytes::Bytes;
    use futures_util::{stream, StreamExt};

    #[tokio::test]
    async fn un_ndjson_cortado_termina_con_una_linea_de_error() {
        let trozos: Vec<Result<Bytes, std::io::Error>> = vec![
            Ok(Bytes::from_static(b"{\"evento\":\"etapa\",\"etapa\":1}\n{\"evento\":\"eta")),
            Err(std::io::Error::other("Python se cayó")),
            Ok(Bytes::from_static(b"esto ya no pasa")),
        ];
        let salida: Vec<Bytes> = cerrar_ndjson(stream::iter(trozos), "/api/investigar".into())
            .map(|t| t.expect("nunca es error"))
            .collect()
            .await;
        let texto = String::from_utf8(salida.concat()).unwrap();
        assert!(texto.ends_with(CORTE_NDJSON) && !texto.contains("esto ya no pasa"));
        let ultima = texto.lines().last().unwrap();
        let e: serde_json::Value = serde_json::from_str(ultima).unwrap();
        assert_eq!((e["evento"].as_str(), e["cortada"].as_bool()), (Some("error"), Some(true)));
    }

    #[tokio::test]
    async fn un_ndjson_completo_pasa_tal_cual() {
        let trozos: Vec<Result<Bytes, std::io::Error>> = vec![Ok(Bytes::from_static(b"{\"evento\":\"fin\"}\n"))];
        let salida: Vec<Bytes> = cerrar_ndjson(stream::iter(trozos), "/api/investigar".into())
            .map(|t| t.unwrap())
            .collect()
            .await;
        assert_eq!(salida.concat(), b"{\"evento\":\"fin\"}\n");
    }
}
