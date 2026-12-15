# Con solo la comuna escrita, «Investigar» queda apagado sin explicar que falta la pregunta

## Qué pasa

El campo del lugar dice «(opcional)» (`dashboard/src/componentes/Inicio.tsx:144`) y el botón solo se enciende con una pregunta (`Inicio.tsx:116`). Quien escribe solo su comuna ve el botón apagado y nada le dice por qué. Comprobado en el navegador.

## Impacto (cifras del modelo, no del mercado)

26,7 de cada 1.000 llegadas se van por esto y 5,8 lo logran después de tropezar. Con el arreglo, la pérdida total por el código bajaría de 41,7 % a 39,7 %, y quienes obtienen el reporte subirían de 51,0 % a 52,5 %.

## Propuesta (para discutir, no implementada)

Aceptar la consulta con solo el lugar, con una pregunta por defecto («¿Qué viene cerca?»), o decir junto al botón que falta la pregunta.

Corrida de Statfish `statfish/2026-12-13-consulta-portada`, 250.000 usuarios sintéticos, commit `ba7bc83`.

## Clase

Confuso.

## Cómo reproducirlo

1. Abre `/`.
2. Espera a que aparezca `html:not(.cargando) #pregunta`.
3. Escribe «» en `#pregunta`.
4. Escribe «Mejillones» en `.caja-lugar input`.
5. Haz clic en `button.enviar[aria-label='Investigar']`.

**Debería:** se ve `#titulo-reporte`.

**Pasa:** no se puede hacer clic en button.enviar[aria-label='Investigar']: está desactivado. No ve ningún aviso. `statfish-comprobar` lo dio por «comprobada»: el flujo normal llegó 3 de 3 veces y con la condición, 0 de 3.

## Listo cuando

- [ ] `statfish-comprobar` da `no_ocurre` para R4, con el mismo guion
- [ ] El flujo normal sigue llegando
