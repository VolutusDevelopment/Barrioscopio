# Con AnIA en la portada, la consulta escrita no siempre lanza la investigación

## Qué pasa

Mientras quedan conversaciones de AnIA en el día (`salud.voz`), la portada es la conversación con AnIA (`dashboard/src/App.tsx:229`) y lo que la persona escribe va a AnIA, no a `POST /api/investigar` (`App.tsx:457-458`). El reporte solo llega si AnIA decide llamar a su herramienta `investigar`. Quien vino a escribir su comuna y su pregunta puede quedarse conversando sin reporte.

## Impacto (cifras del modelo, no del mercado)

70,4 de cada 1.000 llegadas se van por esto y 0,0 lo logran después de tropezar. Con el arreglo, la pérdida total por el código bajaría de 41,7 % a 36,6 %, y quienes obtienen el reporte subirían de 51,0 % a 56,0 %.

## Propuesta (para discutir, no implementada)

Que la caja de la portada con AnIA lance la investigación directo con lo escrito, y que AnIA acompañe el reporte en vez de decidir si se hace.

Corrida de Statfish `statfish/2026-12-13-consulta-portada`, 250.000 usuarios sintéticos, commit `ba7bc83`.

## Clase

Falla.

## Comprobación

No se puede comprobar con un flujo: la conversación con AnIA corre por WebSocket con ElevenLabs, que el comprobador no simula
