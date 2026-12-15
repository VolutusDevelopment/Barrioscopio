# La pantalla de carga tapa la caja de consulta hasta 15 s mientras carga el globo

## Qué pasa

La pantalla de carga cubre toda la portada, caja incluida, hasta que el globo trae su primera vista o pasan 15 s (`dashboard/src/carga.ts:26`). Con una red lenta, la persona mira «Cargando el mapa de Chile…» sin poder escribir, y nada le dice cuánto falta.

## Impacto (cifras del modelo, no del mercado)

59,7 de cada 1.000 llegadas se van por esto y 27,1 lo logran después de tropezar. Con el arreglo, la pérdida total por el código bajaría de 41,7 % a 38,0 %, y quienes obtienen el reporte subirían de 51,0 % a 54,2 %.

## Propuesta (para discutir, no implementada)

Mostrar la caja de consulta apenas carga la app y dejar que el globo termine detrás.

Corrida de Statfish `statfish/2026-12-13-consulta-portada`, 250.000 usuarios sintéticos, commit `ba7bc83`.

## Clase

Confuso.

## Comprobación

No se puede comprobar con un flujo: depende de cuánto tardan las teselas del globo, que vienen de otro sitio: el comprobador bloquea esos pedidos
