# Un 502 al enviar la consulta pierde el intento sin reintento automático

## Qué pasa

Si la API no responde, `POST /api/investigar` devuelve 502 (`api-rust/src/proxy.rs:62-69`, `dashboard/worker/index.js:31-35`) y la persona tiene que volver a enviar. Comprobado en el navegador.

## Impacto (cifras del modelo, no del mercado)

5,0 de cada 1.000 llegadas se van por esto y 2,3 lo logran después de tropezar.

## Propuesta (para discutir, no implementada)

Un reintento automático con espera corta, o un botón «Reintentar» junto al aviso.

Corrida de Statfish `statfish/2026-12-13-consulta-portada`, 250.000 usuarios sintéticos, commit `ba7bc83`.

## Clase

Confuso.

## Cómo reproducirlo

1. Haz que `/api/investigar` responda con un 502.
2. Abre `/`.
3. Espera a que aparezca `html:not(.cargando) #pregunta`.
4. Escribe «¿Qué proyectos vienen cerca?» en `#pregunta`.
5. Escribe «Mejillones» en `.caja-lugar input`.
6. Haz clic en `button.enviar[aria-label='Investigar']`.

**Debería:** se ve `#titulo-reporte`, o se ve `button` con «Reintentar».

**Pasa:** no llega, aunque hizo todos los pasos. No ve ningún aviso. `statfish-comprobar` lo dio por «comprobada»: el flujo normal llegó 3 de 3 veces y con la condición, 0 de 3.

## Listo cuando

- [ ] `statfish-comprobar` da `no_ocurre` para R9, con el mismo guion
- [ ] El flujo normal sigue llegando
