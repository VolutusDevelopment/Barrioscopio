# Si /api/salud falla una vez, «Investigar» queda apagado hasta recargar, con un aviso para desarrolladores

## Qué pasa

Si la carga de `/api/salud` falla, aunque sea un corte pasajero, `sinApi` queda verdadero y el botón se apaga hasta recargar (`dashboard/src/App.tsx:138-139`). El aviso dice «No hay conexión con la API. Corre pnpm dev en dashboard/», un texto para quien desarrolla. Comprobado en el navegador.

## Impacto (cifras del modelo, no del mercado)

5,6 de cada 1.000 llegadas se van por esto y 0,5 lo logran después de tropezar. Con el arreglo, la pérdida total por el código bajaría de 41,7 % a 41,4 %, y quienes obtienen el reporte subirían de 51,0 % a 51,3 %.

## Propuesta (para discutir, no implementada)

Reintentar `/api/salud` solo y, mientras tanto, mostrar un aviso para el público («Estamos reconectando…»).

Corrida de Statfish `statfish/2026-12-13-consulta-portada`, 250.000 usuarios sintéticos, commit `ba7bc83`.

## Clase

Falla.

## Cómo reproducirlo

1. Haz que `/api/salud` responda con un 503.
2. Abre `/`.
3. Espera a que aparezca `html:not(.cargando) #pregunta`.
4. Escribe «¿Qué proyectos vienen cerca?» en `#pregunta`.
5. Escribe «Mejillones» en `.caja-lugar input`.
6. Haz clic en `button.enviar[aria-label='Investigar']`.

**Debería:** se ve `#titulo-reporte`, o se lee «Recarga la página».

**Pasa:** no se puede hacer clic en button.enviar[aria-label='Investigar']: está desactivado. No ve ningún aviso. `statfish-comprobar` lo dio por «comprobada»: el flujo normal llegó 3 de 3 veces y con la condición, 0 de 3.

## Listo cuando

- [ ] `statfish-comprobar` da `no_ocurre` para R3, con el mismo guion
- [ ] El flujo normal sigue llegando
