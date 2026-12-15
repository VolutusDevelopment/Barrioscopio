# Si AnIA no abre, «Buscar sin el agente» busca con el lugar vacío

## Qué pasa

Si la sesión con AnIA no se abre (cupo del día agotado entre que cargó la portada y escribió, ElevenLabs caído), el hilo queda en error y hay que tocar «Buscar sin el agente, con lo que escribiste» (`dashboard/src/api.ts:83-86`). Esa búsqueda va con el lugar vacío, así que depende de que la clasificación saque el lugar del texto.

## Impacto (cifras del modelo, no del mercado)

7,7 de cada 1.000 llegadas se van por esto y 1,8 lo logran después de tropezar.

## Propuesta (para discutir, no implementada)

Volver a la portada con la caja, con lo escrito, cuando AnIA no abre.

Corrida de Statfish `statfish/2026-12-13-consulta-portada`, 250.000 usuarios sintéticos, commit `ba7bc83`.

## Clase

Confuso.

## Comprobación

No se puede comprobar con un flujo: la portada con AnIA necesita la llave de ElevenLabs; en local la voz está apagada
