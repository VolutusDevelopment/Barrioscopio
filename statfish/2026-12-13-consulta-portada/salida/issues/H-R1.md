# Sin JavaScript la portada queda en la pantalla de carga, sin aviso

## Qué pasa

La portada es una app de React: sin JavaScript solo queda la pantalla de carga y un `#raiz` vacío, sin `<noscript>` (`dashboard/index.html:91-92`). Comprobado en el navegador.

## Impacto (cifras del modelo, no del mercado)

7,0 de cada 1.000 llegadas se van por esto y 0,0 lo logran después de tropezar.

## Propuesta (para discutir, no implementada)

Un `<noscript>` que explique que hace falta JavaScript y ofrezca la API o el MCP.

Corrida de Statfish `statfish/2026-12-13-consulta-portada`, 250.000 usuarios sintéticos, commit `ba7bc83`.

## Clase

Función que falta.

## Cómo reproducirlo

1. Desactiva el JavaScript del navegador antes de abrir la página.
2. Abre `/`.
3. Espera a que aparezca `html:not(.cargando) #pregunta`.
4. Escribe «¿Qué proyectos vienen cerca?» en `#pregunta`.
5. Escribe «Mejillones» en `.caja-lugar input`.
6. Haz clic en `button.enviar[aria-label='Investigar']`.

**Debería:** se ve `#titulo-reporte`, o se lee «JavaScript».

**Pasa:** no se puede ver en html:not(.cargando) #pregunta: no está en la página. Ve «Cargando el mapa de Chile…». `statfish-comprobar` lo dio por «comprobada»: el flujo normal llegó 3 de 3 veces y con la condición, 0 de 3.

## Listo cuando

- [ ] `statfish-comprobar` da `no_ocurre` para R1, con el mismo guion
- [ ] El flujo normal sigue llegando
