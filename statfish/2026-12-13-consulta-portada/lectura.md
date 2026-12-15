## Lectura

**De cada 100 personas que llegan a la portada de Barrioscopio, {{metricas.obtiene_reporte|pp:1}} obtienen el reporte de su comuna o dirección** (de {{intervalos.obtiene_reporte.p5|pp:1}} a {{intervalos.obtiene_reporte.p95|pp:1}} en los sorteos de los supuestos). **{{metricas.perdida|pp:1}} de cada 100 se van por una fricción del código** (de {{intervalos.perdida.p5|pp:1}} a {{intervalos.perdida.p95|pp:1}}), y {{metricas.con_friccion|pp:1}} lo obtienen después de tropezar con una. Otras {{metricas.parcial|pp:1}} reciben un reporte incompleto o sin «En simple».

### Dónde se pierden

**1. La portada con AnIA no siempre investiga (R5).** En el sitio público, mientras quedan conversaciones del día, lo que la persona escribe va a AnIA y no a la investigación: el reporte depende de que AnIA decida llamar a su herramienta. Es la fricción que más resta: {{reglas.R5.perdida|mil:1}} de cada 1.000 llegadas, y queda primera en el {{robustez.top1_perdida.R5|pct:0}} de los sorteos. No se pudo comprobar en el navegador porque necesita ElevenLabs. Si la caja investigara directo, la pérdida bajaría de {{hipotesis.base.perdida|pct}} a {{hipotesis.h_agente_directo.perdida|pct}}.

**2. La pantalla de carga tapa la caja hasta 15 segundos (R2).** Hasta que el globo trae su primera vista no se puede escribir. Con una red lenta, parte de las personas se va mirando el logo: {{reglas.R2.perdida|mil:1}} de cada 1.000 llegadas. Está entre las tres que más restan en el {{robustez.top3_perdida.R2|pct:0}} de los sorteos. Con la caja usable antes del globo, la pérdida bajaría a {{hipotesis.h_carga.perdida|pct}}.

**3. La espera no tiene tope (R16).** Una fuente lenta deja la pantalla esperando: {{reglas.R16.perdida|mil:1}} de cada 1.000 se van esperando y {{reglas.R16.friccion|mil:1}} esperan y lo obtienen igual.

**4. El lugar y la pregunta (R10, R11, R12, R14).** Una pregunta clasificada fuera de alcance no trae el reporte del lugar (R14, {{reglas.R14.perdida|mil:1}} de cada 1.000). Un lugar relativo como «cerca del aeropuerto» no se ubica (R11, {{reglas.R11.perdida|mil:1}}), y una dirección que OpenStreetMap no encuentra termina sin sugerencias (R12, {{reglas.R12.perdida|mil:1}}). La aclaración «¿Dónde?» resta {{reglas.R10.perdida|mil:1}}.

**5. Escribir solo la comuna (R4).** El campo del lugar dice «(opcional)», pero la pregunta es obligatoria y nada lo dice: el botón queda apagado. Entre quienes escriben solo su comuna (perfil P2), {{perfiles.P2.reglas.R4.perdida|mil:0}} de cada 1.000 se van por esto, y es el perfil al que peor le va: lo logra el {{perfiles.P2.objetivos.logra.valor|pct:0}}. Aceptar una consulta con solo el lugar bajaría la pérdida a {{hipotesis.h_solo_lugar.perdida|pct}}.

**La flecha de «Investigar» es chica.** Medida en el render, la encuentra el {{visual.pantallas.inicio.360x800.investigar.encuentra|pct:0}} de quienes recorren la portada del celular y el {{visual.pantallas.inicio.1366x768.investigar.encuentra|pct:0}} en un computador de 1366×768: compite con las tarjetas de ejemplo. Enter y la cercanía con lo que se escribió lo compensan, pero el {{desenlaces.abandono|pct}} de las llegadas se va sin lograrlo y sin una fricción atribuible.

**Once fricciones se comprobaron en un navegador** (R1, R3, R4, R8, R9, R10, R15, R18, R21, R24 y R25; el resultado de cada una está en la tabla de reglas): el flujo normal llega siempre y, con la condición, nunca. Las que dependen de servicios externos (Nominatim, la IA, ElevenLabs) o de WebGL no se pueden comprobar así y quedan como priors.

**Seis fricciones se sumaron en una segunda pasada (R22 a R27)**, al revisar lo que los exploradores habían encontrado y no había entrado al modelo. Dos tumban la app entera sin aviso y se comprobaron en el navegador: sin ErrorBoundary, si el código del globo no baja la página queda en blanco (R24, {{reglas.R24.perdida|mil:1}} de cada 1.000), y con localStorage bloqueado «Toma acción» la hace caer justo cuando llega el reporte (R25, {{reglas.R25.perdida|mil:1}}). Las otras cuatro: el nombre de comuna que no calza con la precarga (R22, {{reglas.R22.perdida|mil:1}}), lo escrito que se pierde cuando la portada cambia a AnIA (R23, {{reglas.R23.perdida|mil:1}}), el zoom de iPhone en el campo del lugar (R26, {{reglas.R26.perdida|mil:1}}) y el contexto WebGL perdido en el celular (R27). **Sus supuestos de frecuencia son una sola estimación, no las cinco independientes**: se agregaron sin gastar créditos en subagentes, y valen menos que los demás.

### Qué conviene medir

El supuesto que más mueve la pérdida es **cuántas visitas ven la portada con AnIA** ({{morris.0.parametro|texto}}): depende del tráfico del día frente al tope de 40 conversaciones. Le siguen {{morris.1.parametro|texto}} y {{morris.2.parametro|texto}}. Con la bitácora de consultas se pueden contar: cuántas sesiones abre AnIA al día, cuántas terminan en `investigar` y cuánto tarda cada consulta.

### Lo que el código no ve

Quién llega y cuántos, qué parte del día ve la portada con AnIA, cuánto tardan y fallan Nominatim, las fuentes del Estado, la IA y ElevenLabs, y cuántas consultas agotan el cupo diario de IA. Son priors elicitados cinco veces, de forma independiente: lo que sostiene el modelo es qué fricciones existen y cuánto cambia al arreglarlas, no el nivel exacto. La portada con AnIA no se pudo renderizar en local (sin llave de ElevenLabs).
