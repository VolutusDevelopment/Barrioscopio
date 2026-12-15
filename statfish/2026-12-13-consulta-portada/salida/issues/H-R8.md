# El tope de 20 consultas por IP cuenta también las que terminan en aclaración o error

## Qué pasa

En el sitio público cada IP tiene 20 consultas cada 10 minutos (`hif/zona/api.py:145-146`). El cupo se descuenta antes de ubicar el lugar (`hif/zona/publico.py:125`), así que cada reintento tras «No encontramos…» o una aclaración gasta cupo, y quien comparte IP (CGNAT móvil, oficina, universidad) comparte el tope. Comprobado en el navegador: con un 429 no hay reporte.

## Impacto (cifras del modelo, no del mercado)

4,7 de cada 1.000 llegadas se van por esto y 0,8 lo logran después de tropezar.

## Propuesta (para discutir, no implementada)

No descontar las consultas que terminan en aclaración o error, y decir cuántos minutos faltan.

Corrida de Statfish `statfish/2026-12-13-consulta-portada`, 250.000 usuarios sintéticos, commit `ba7bc83`.

## Clase

Confuso.

## Cómo reproducirlo

1. Haz que `/api/investigar` responda con un 429.
2. Abre `/`.
3. Espera a que aparezca `html:not(.cargando) #pregunta`.
4. Escribe «¿Qué proyectos vienen cerca?» en `#pregunta`.
5. Escribe «Mejillones» en `.caja-lugar input`.
6. Haz clic en `button.enviar[aria-label='Investigar']`.

**Debería:** se ve `#titulo-reporte`, o se lee «Puedes volver a consultar en».

**Pasa:** no llega, aunque hizo todos los pasos. No ve ningún aviso. `statfish-comprobar` lo dio por «comprobada»: el flujo normal llegó 3 de 3 veces y con la condición, 0 de 3.

## Listo cuando

- [ ] `statfish-comprobar` da `no_ocurre` para R8, con el mismo guion
- [ ] El flujo normal sigue llegando
