import {
  BoundingSphere, Cartographic, Credit, HeadingPitchRange, type ImageryLayer, Math as CMath, Rectangle,
  SingleTileImageryProvider, SplitDirection, UrlTemplateImageryProvider, type Viewer,
} from "cesium";
import { useEffect, useRef, useState } from "react";
import { createPortal } from "react-dom";
import type { MapaConfig } from "../tipos";
import { luzComuna } from "../api";
import { AnioContraAnio } from "./AnioContraAnio";
import { centro, duracion } from "./camara";import { AsaHoja } from "../componentes/AsaHoja";

/**
 * «Antes y después»: el mapa partido por una línea que se arrastra. A la izquierda, el mosaico de un año; a la
 * derecha, el de otro. Son los mosaicos anuales sin nubes de Sentinel-2 que publica EOX (s2maps.eu), de 2018 a 2024,
 * sin llave. Cada píxel mide 10 m: se distinguen barrios nuevos, loteos, tranques, canteras y grandes obras, no un
 * edificio aislado. Un mosaico junta las mejores imágenes del año: no es la foto de un día.
 *
 * Licencia: CC BY-NC-SA 4.0 (uso no comercial, con atribución). La capa «Cielo» (docs/CIELO.md) sigue siendo la que
 * mide el cambio de un sitio con fechas exactas.
 */
// Desde 2018: el mosaico de 2017 no cubre Chile (el servidor responde una imagen vacía y el mapa quedaba en blanco).
// Comprobado el 7-dic-2026 de Arica a Punta Arenas y en Rapa Nui, año por año.
const ANIOS_FOTOS = [2018, 2019, 2020, 2021, 2022, 2023, 2024];
/** La luz nocturna por año (NASA Black Marble, VIIRS) está precargada desde 2012: scripts/precargar_luz.py --anios. */
const ANIOS_LUZ = Array.from({ length: 2025 - 2012 + 1 }, (_, i) => 2012 + i);
type Que = "fotos" | "luz";
const ANIOS: Record<Que, number[]> = { fotos: ANIOS_FOTOS, luz: ANIOS_LUZ };
const dentro = (anio: number, lista: number[]) => Math.min(lista[lista.length - 1], Math.max(lista[0], anio));
const URL_EOX = "https://s2maps.eu";
/** Con píxeles de 10 m, más cerca que esto la imagen es una mancha: al comparar, la cámara se aleja hasta aquí. */
const DISTANCIA_UTIL = 9000; // m

function proveedor(anio: number): UrlTemplateImageryProvider {
  return new UrlTemplateImageryProvider({
    url: `https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless-${anio}_3857/default/g/{z}/{y}/{x}.jpg`,
    maximumLevel: 15,
    credit: new Credit(`<a href="${URL_EOX}" target="_blank" rel="noreferrer">Sentinel-2 cloudless ${anio}</a> de EOX `
      + `(contiene datos Copernicus Sentinel modificados ${anio}), CC BY-NC-SA 4.0`),
  });
}

interface Props {
  viewer: Viewer;
  modo: MapaConfig["proveedor"];
  ranura: HTMLElement | null;
  abierto: boolean;
  onAbrir: (abierto: boolean) => void;
  /** Avisa cuando empieza y termina la comparación, para esconder los edificios 3D de OpenStreetMap mientras dura. */
  onComparando: (comparando: boolean) => void;
}

export function Division({ viewer, modo, ranura, abierto, onAbrir, onComparando }: Props) {
  const [activa, setActiva] = useState(false);
  const [que, setQue] = useState<Que>("fotos");
  /** Dónde mira la cámara al empezar a comparar: de ahí salen la comuna de la luz y la tabla de cifras. */
  const [punto, setPunto] = useState<{ lat: number; lon: number } | null>(null);
  const [aviso, setAviso] = useState("");
  const [antes, setAntes] = useState(2018);
  const [despues, setDespues] = useState(2024);
  const [posicion, setPosicion] = useState(0.4);
  const arrastrando = useRef(false);
  const puede = !!viewer.scene.globe; // en el modo Google 3D no hay superficie donde pegar las imágenes

  useEffect(() => {
    if (!activa || !puede) return;
    let vivo = true;
    const corte = new AbortController();
    const capas: ImageryLayer[] = [];
    const poner = (proveedor: SingleTileImageryProvider | UrlTemplateImageryProvider, lado: SplitDirection) => {
      const capa = viewer.imageryLayers.addImageryProvider(proveedor);
      capa.splitDirection = lado;
      capas.push(capa);
    };
    onComparando(true);
    setAviso("");
    if (que === "fotos") {
      poner(proveedor(antes), SplitDirection.LEFT);
      poner(proveedor(despues), SplitDirection.RIGHT);
      viewer.scene.requestRender();
    } else if (punto) {
      // la luz es de una comuna: la que mira la cámara. Si falta un año, se avisa en vez de comparar a ciegas.
      Promise.all([antes, despues].map((a) => luzComuna(punto, a, corte.signal)))
        .then(async (rs) => {
          const falta = rs.find((r) => !r.disponible || !r.imagen);
          if (falta) { if (vivo) setAviso(falta.motivo ?? "No hay luz nocturna de esos años en esta comuna."); return; }
          const provs = await Promise.all(rs.map((r) => SingleTileImageryProvider.fromUrl(r.imagen!.url, {
            rectangle: Rectangle.fromDegrees(r.imagen!.oeste, r.imagen!.sur, r.imagen!.este, r.imagen!.norte) })));
          if (!vivo || viewer.isDestroyed()) return;
          poner(provs[0], SplitDirection.LEFT);
          poner(provs[1], SplitDirection.RIGHT);
          capas.forEach((c) => { c.alpha = 0.85; });
          viewer.scene.requestRender();
        })
        .catch(() => { if (vivo) setAviso("No se pudo traer la luz nocturna. Prueba de nuevo en un rato."); });
    }
    return () => {
      vivo = false;
      corte.abort();
      onComparando(false);
      if (viewer.isDestroyed()) return;
      capas.forEach((c) => viewer.imageryLayers.remove(c, true));
      viewer.scene.requestRender();
    };
  }, [viewer, activa, antes, despues, puede, que, punto]); // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    if (!activa || viewer.isDestroyed()) return;
    viewer.scene.splitPosition = posicion;
    viewer.scene.requestRender();
  }, [viewer, activa, posicion]);

  /** El punto del centro del mapa, en grados. */
  const dondeMira = () => {
    const c = centro(viewer);
    if (!c) return null;
    const g = Cartographic.fromCartesian(c);
    return { lat: CMath.toDegrees(g.latitude), lon: CMath.toDegrees(g.longitude) };
  };

  /** Si la persona está mirando una cuadra, se aleja lo justo para que la imagen de satélite se entienda. */
  const alejar = () => {
    const c = centro(viewer);
    if (!c || viewer.camera.positionCartographic.height >= DISTANCIA_UTIL * 0.6) return;
    viewer.camera.flyToBoundingSphere(new BoundingSphere(c, 0), {
      offset: new HeadingPitchRange(viewer.camera.heading, viewer.camera.pitch, DISTANCIA_UTIL), duration: duracion(1.2),
    });
  };

  const mover = (clienteX: number) => {
    const caja = viewer.scene.canvas.getBoundingClientRect();
    setPosicion(Math.min(0.97, Math.max(0.03, (clienteX - caja.left) / caja.width)));
  };

  const boton = (
    <section className="control-capas control-division" aria-label="Antes y después">
      <button type="button" className={activa ? "control-capas-asa activa" : "control-capas-asa"} aria-expanded={abierto}
              aria-controls="panel-division" onClick={() => onAbrir(!abierto)}>
        <svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true">
          <rect x="3.5" y="5" width="17" height="14" rx="2" fill="none" stroke="currentColor" strokeWidth="1.8" />
          <path d="M12 3v18M8.5 10l-2 2 2 2M15.5 10l2 2-2 2" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" />
        </svg>
        Antes y después {activa && <small>{antes} · {despues}</small>}
      </button>
      {abierto && (
        <div id="panel-division" className="control-capas-lista division-panel">
          <AsaHoja onCerrar={() => onAbrir(false)} />
          {!puede ? (
            <p className="nota">En el modo Google 3D no se puede comparar: el mapa es una foto 3D y no admite otras imágenes encima.</p>
          ) : (
            <>
              <p className="cuadra-titulo">Compara dos años</p>
              <p className="nota">Compara fotos de satélite de dos años, o la luz nocturna. Sirve para ver si aparecieron
                barrios, bodegas o loteos. No cambia las cifras del mapa: siguen siendo las de hoy. Al comparar, una tabla
                muestra las de la comuna en cada año.</p>
              <p className="nota">El mapa se parte en dos. Arrastra la línea blanca: a la izquierda ves un año y a la derecha, otro.</p>
              <fieldset className="division-que">
                <legend>Qué comparar</legend>
                {([["fotos", "Fotos de satélite", "2018–2024"], ["luz", "Luz nocturna", "2012–2025"]] as const).map(([v, t, r]) => (
                  <label key={v}>
                    <input type="radio" name="division-que" value={v} checked={que === v}
                           onChange={() => { setQue(v); setAntes((a) => dentro(a, ANIOS[v])); setDespues((a) => dentro(a, ANIOS[v])); }} />
                    {t} <small>{r}</small>
                  </label>
                ))}
              </fieldset>
              <div className="division-anios">
                <label>Izquierda
                  <select value={antes} onChange={(e) => setAntes(Number(e.target.value))}>
                    {ANIOS[que].map((a) => <option key={a} value={a}>{a}</option>)}
                  </select>
                </label>
                <label>Derecha
                  <select value={despues} onChange={(e) => setDespues(Number(e.target.value))}>
                    {ANIOS[que].map((a) => <option key={a} value={a}>{a}</option>)}
                  </select>
                </label>
              </div>
              <button type="button" className="boton-secundario" onClick={() => {
                if (!activa) { setPunto(dondeMira()); alejar(); }
                setActiva(!activa);
              }}>
                {activa ? "Quitar la comparación" : "Comparar"}
              </button>
              {activa && aviso && <p className="nota division-aviso" role="status">{aviso}</p>}
              {activa && punto && <AnioContraAnio lat={punto.lat} lon={punto.lon} antes={antes} despues={despues} />}
              {que === "luz" ? (
                <>
                  <small className="dato-advertencia">≈ La calibración del satélite cambió entre años: compara la forma,
                    no el número exacto. Es la luz de la comuna que está al centro del mapa, promedio de 12 noches de cada año.</small>
                  <small className="dato-fuente">NASA Black Marble (VNP46A2, VIIRS) vía NASA GIBS · datos abiertos de NASA</small>
                </>
              ) : (<>
              <small className="dato-advertencia">≈ Imágenes de satélite con píxeles de 10 m: se ve un barrio o una obra grande,
                no un edificio solo; por eso el mapa se aleja al comparar. Cada una junta las mejores tomas del año; no es la
                foto de un día.</small>
              <small className="dato-fuente"><a href={URL_EOX} target="_blank" rel="noreferrer">Sentinel-2 cloudless, de EOX</a> ·
                contiene datos Copernicus Sentinel modificados · CC BY-NC-SA 4.0</small>
              </>)}
            </>
          )}
        </div>
      )}
    </section>
  );

  return (
    <>
      {ranura && createPortal(boton, ranura)}
      {activa && puede && (
        <div className="division-linea" style={{ left: `${posicion * 100}%` }}>
          <span className="division-anio division-anio-izq">{antes}</span>
          <span className="division-anio division-anio-der">{despues}</span>
          <button type="button" className="division-asa" role="slider" aria-label="Línea que separa los dos años"
                  aria-orientation="horizontal" aria-valuemin={0} aria-valuemax={100} aria-valuenow={Math.round(posicion * 100)}
                  aria-valuetext={`${antes} a la izquierda, ${despues} a la derecha`}
                  onPointerDown={(e) => { arrastrando.current = true; e.currentTarget.setPointerCapture(e.pointerId); }}
                  onPointerMove={(e) => { if (arrastrando.current) mover(e.clientX); }}
                  onPointerUp={(e) => { arrastrando.current = false; e.currentTarget.releasePointerCapture(e.pointerId); }}
                  onPointerCancel={() => { arrastrando.current = false; }}
                  onKeyDown={(e) => {
                    if (e.key === "ArrowLeft") setPosicion((p) => Math.max(0.03, p - 0.02));
                    if (e.key === "ArrowRight") setPosicion((p) => Math.min(0.97, p + 0.02));
                  }}>
            <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true">
              <path d="M9 7l-4 5 4 5M15 7l4 5-4 5" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
          </button>
        </div>
      )}
    </>
  );
}
