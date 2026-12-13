import { Component, useEffect, type ErrorInfo, type ReactNode } from "react";
import { quitarCarga } from "../carga";

type Props = {
  /** Lo que se muestra en lugar de lo que falló. */
  respaldo: ReactNode;
  /** Se llama una vez, con el error que tiró lo de adentro. */
  alFallar?: (err: Error) => void;
  children: ReactNode;
};

/**
 * Un ErrorBoundary: si lo de adentro tira un error al dibujarse (o su código, cargado con `lazy()`, no baja),
 * muestra `respaldo` en vez de dejar que el error suba y React desmonte toda la app (#206).
 */
export class Resguardo extends Component<Props, { fallo: boolean }> {
  state = { fallo: false };

  static getDerivedStateFromError() {
    return { fallo: true };
  }

  componentDidCatch(err: Error, info: ErrorInfo) {
    console.error(err, info.componentStack);
    this.props.alFallar?.(err);
  }

  render() {
    return this.state.fallo ? this.props.respaldo : this.props.children;
  }
}

/** Lo que se ve si la app entera no pudo dibujarse: un aviso y «Recargar», en vez de la página en blanco. */
export function FalloApp() {
  // la pantalla de carga (index.html) taparía el aviso hasta su tope
  useEffect(() => quitarCarga(), []);
  return (
    <main className="fallo-app" role="alert">
      <h1>Algo falló al abrir Barrioscopio</h1>
      <p>Puede ser la conexión o un bloqueador de anuncios. Recarga la página para intentarlo de nuevo.</p>
      <button type="button" className="fallo-app-boton" onClick={() => window.location.reload()}>Recargar</button>
    </main>
  );
}
