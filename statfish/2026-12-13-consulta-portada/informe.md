# Statfish · Barrioscopio: quién no logra obtener el reporte de su comuna o dirección

| | |
|---|---|
| Pregunta | ¿Quién no logra obtener el reporte de su comuna o dirección, en qué paso y por qué? |
| Repositorio | `VolutusDevelopment/Barrioscopio` @ `ba7bc83` |
| Fecha | 2026-12-13 |
| País y público | CL · personas en Chile que quieren saber qué proyectos vienen cerca de su casa: vecinos, dirigentes, pescadores, periodistas |
| Semilla y motor | 20261213 · statfish 0.2.0 |
| Población | 250.000 usuarios con desenlace exacto; 33 usuarios con traza |

Todas las cifras **describen el modelo, no el mercado**: salen del código, de anclas públicas y de priors con rango. Su valor está en el orden y en la evidencia de cada fricción, no en el nivel exacto.

> Las cifras describen el modelo con sus priors, no el tráfico real de barrioscopio.volutus.cl. 250.000 usuarios sintéticos con desenlace exacto.

## Lectura

**De cada 100 personas que llegan a la portada de Barrioscopio, 51,0 obtienen el reporte de su comuna o dirección** (de 36,9 a 66,3 en los sorteos de los supuestos). **41,7 de cada 100 se van por una fricción del código** (de 26,9 a 60,0), y 24,1 lo obtienen después de tropezar con una. Otras 13,3 reciben un reporte incompleto o sin «En simple».

### Dónde se pierden

**1. La portada con AnIA no siempre investiga (R5).** En el sitio público, mientras quedan conversaciones del día, lo que la persona escribe va a AnIA y no a la investigación: el reporte depende de que AnIA decida llamar a su herramienta. Es la fricción que más resta: 70,4 de cada 1.000 llegadas, y queda primera en el 33 % de los sorteos. No se pudo comprobar en el navegador porque necesita ElevenLabs. Si la caja investigara directo, la pérdida bajaría de 41,7 % a 36,6 %.

**2. La pantalla de carga tapa la caja hasta 15 segundos (R2).** Hasta que el globo trae su primera vista no se puede escribir. Con una red lenta, parte de las personas se va mirando el logo: 59,7 de cada 1.000 llegadas. Está entre las tres que más restan en el 55 % de los sorteos. Con la caja usable antes del globo, la pérdida bajaría a 38,0 %.

**3. La espera no tiene tope (R16).** Una fuente lenta deja la pantalla esperando: 45,3 de cada 1.000 se van esperando y 119,8 esperan y lo obtienen igual.

**4. El lugar y la pregunta (R10, R11, R12, R14).** Una pregunta clasificada fuera de alcance no trae el reporte del lugar (R14, 44,7 de cada 1.000). Un lugar relativo como «cerca del aeropuerto» no se ubica (R11, 43,4), y una dirección que OpenStreetMap no encuentra termina sin sugerencias (R12, 38,1). La aclaración «¿Dónde?» resta 22,0.

**5. Escribir solo la comuna (R4).** El campo del lugar dice «(opcional)», pero la pregunta es obligatoria y nada lo dice: el botón queda apagado. Entre quienes escriben solo su comuna (perfil P2), 248 de cada 1.000 se van por esto, y es el perfil al que peor le va: lo logra el 38 %. Aceptar una consulta con solo el lugar bajaría la pérdida a 39,7 %.

**La flecha de «Investigar» es chica.** Medida en el render, la encuentra el 7 % de quienes recorren la portada del celular y el 5 % en un computador de 1366×768: compite con las tarjetas de ejemplo. Enter y la cercanía con lo que se escribió lo compensan, pero el 7,3 % de las llegadas se va sin lograrlo y sin una fricción atribuible.

**Once fricciones se comprobaron en un navegador** (R1, R3, R4, R8, R9, R10, R15, R18, R21, R24 y R25; el resultado de cada una está en la tabla de reglas): el flujo normal llega siempre y, con la condición, nunca. Las que dependen de servicios externos (Nominatim, la IA, ElevenLabs) o de WebGL no se pueden comprobar así y quedan como priors.

**Seis fricciones se sumaron en una segunda pasada (R22 a R27)**, al revisar lo que los exploradores habían encontrado y no había entrado al modelo. Dos tumban la app entera sin aviso y se comprobaron en el navegador: sin ErrorBoundary, si el código del globo no baja la página queda en blanco (R24, 5,5 de cada 1.000), y con localStorage bloqueado «Toma acción» la hace caer justo cuando llega el reporte (R25, 5,1). Las otras cuatro: el nombre de comuna que no calza con la precarga (R22, 1,2), lo escrito que se pierde cuando la portada cambia a AnIA (R23, 3,2), el zoom de iPhone en el campo del lugar (R26, 1,0) y el contexto WebGL perdido en el celular (R27). **Sus supuestos de frecuencia son una sola estimación, no las cinco independientes**: se agregaron sin gastar créditos en subagentes, y valen menos que los demás.

### Qué conviene medir

El supuesto que más mueve la pérdida es **cuántas visitas ven la portada con AnIA** (portada_agente): depende del tráfico del día frente al tope de 40 conversaciones. Le siguen agente_investiga y abandona_espera. Con la bitácora de consultas se pueden contar: cuántas sesiones abre AnIA al día, cuántas terminan en `investigar` y cuánto tarda cada consulta.

### Lo que el código no ve

Quién llega y cuántos, qué parte del día ve la portada con AnIA, cuánto tardan y fallan Nominatim, las fuentes del Estado, la IA y ElevenLabs, y cuántas consultas agotan el cupo diario de IA. Son priors elicitados cinco veces, de forma independiente: lo que sostiene el modelo es qué fricciones existen y cuánto cambia al arreglarlas, no el nivel exacto. La portada con AnIA no se pudo renderizar en local (sin llave de ElevenLabs).

## Desenlaces

| Desenlace | De cada 100 llegadas |
|---|---|
| Obtiene el reporte sin fricción | 9,16 |
| Obtiene el reporte después de una fricción | 17,52 |
| Obtiene un reporte incompleto o sin «En simple» | 9,57 |
| Ve el reporte y su lugar en el globo 3D | 3,85 |
| Ve el reporte en el globo 3D después de una fricción | 6,58 |
| Ve en el globo un reporte incompleto o sin «En simple» | 3,74 |
| Obtiene el reporte, pero el globo 3D no abre | 0,57 |
| Se va por una fricción del código | 41,68 |
| Se va sin lograrlo, sin una fricción del código | 7,33 |

## Métricas con intervalo

p5, p50 y p95 de 200 sorteos de todos los parámetros sobre 3.000 usuarios, con números aleatorios comunes.

| Métrica | Modelo (p50) | p5 | p50 | p95 |
|---|---|---|---|---|
| Obtiene el reporte de su comuna o dirección | 50,99 % | 36,87 % | 51,59 % | 66,35 % |
| Se va por una fricción del código | 41,68 % | 26,90 % | 40,27 % | 59,97 % |
| Lo obtiene después de una fricción | 24,10 % | 14,97 % | 23,87 % | 34,93 % |
| Obtiene un reporte incompleto o sin «En simple» | 13,30 % | 3,19 % | 12,60 % | 24,82 % |

## Perfiles

| Perfil | Quién | P(perfil) | p5–p95 | Obtiene el reporte de su comuna o dirección | Se va por una fricción del código | Lo obtiene después de una fricción | Regla que más pesa (por cada 1.000 del perfil) |
|---|---|---|---|---|---|---|---|
| P1 | Viene por el mapa 3D | 27,9 % | 10,6 % – 50,1 % | 52,83 % | 40,23 % | 23,58 % | R16: 47,1 perdidos, 120,6 con fricción |
| P2 | Escribe solo su comuna | 8,0 % | 0,8 % – 17,1 % | 38,36 % | 57,52 % | 21,45 % | R4: 248,1 perdidos, 52,3 con fricción |
| P3 | Pregunta por una dirección | 25,0 % | 8,4 % – 47,7 % | 52,89 % | 39,20 % | 24,28 % | R16: 47,0 perdidos, 125,6 con fricción |
| P4 | Celular | 24,7 % | 11,4 % – 41,5 % | 50,02 % | 42,27 % | 25,62 % | R16: 44,4 perdidos, 118,8 con fricción |
| P5 | Computador | 14,4 % | 5,7 % – 24,4 % | 52,75 % | 39,00 % | 23,64 % | R16: 46,9 perdidos, 125,3 con fricción |

## Personas: la ficha de cada perfil

La ficha es la moda secuencial: en el orden de la red, el valor más común de cada dimensión entre quienes ya tienen los valores anteriores. Siempre es una persona que existe en la población. «Peso» es la parte del perfil con exactamente esa combinación.

| Perfil | Quién | Género | Edad | Nivel socioeconómico | Nivel tecnológico | Ubicación | Objetivo | Necesidad | Dispositivo | Pantalla | Peso |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P1 | Viene por el mapa 3D | mujer | 30-44 | C3 | medio | regiones_urbana | ver_reporte_en_mapa | informarse | escritorio | 1920x1080 | 0,2 % |
| P2 | Escribe solo su comuna | mujer | 30-44 | D | bajo | regiones_urbana | obtener_reporte | informarse | movil | 360x800 | 0,3 % |
| P3 | Pregunta por una dirección | mujer | 30-44 | C3 | alto | regiones_urbana | obtener_reporte | informarse | movil | 360x800 | 0,1 % |
| P4 | Celular | mujer | 30-44 | D | medio | regiones_urbana | obtener_reporte | informarse | movil | 412x915 | 0,3 % |
| P5 | Computador | mujer | 30-44 | C3 | alto | regiones_urbana | obtener_reporte | informarse | escritorio | 1920x1080 | 0,3 % |

## Objetivos: logra, otra ruta, otro objetivo u omite

Cada persona se clasifica según su propio objetivo (`[cadena.cumple]`): **logra** si llega por la ruta prevista, **otra ruta** si llega por otro camino, **otro objetivo** si termina en el desenlace de otro objetivo y **omite** si no logra nada. Entre paréntesis, p5–p95 de los sorteos.

| Perfil | Logra su objetivo | Lo logra por otra ruta | Termina en otro objetivo | No logra nada (omite) |
|---|---|---|---|---|
| Todas las llegadas | 50,4 % (36,6–64,7 %) | 0,0 % (0,0–0,0 %) | 0,6 % (0,1–1,4 %) | 49,0 % (33,7–63,1 %) |
| P1 · Viene por el mapa 3D | 50,8 % (36,4–66,0 %) | 0,0 % (0,0–0,0 %) | 2,1 % (0,6–4,5 %) | 47,2 % (31,9–61,8 %) |
| P2 · Escribe solo su comuna | 38,4 % (20,0–55,9 %) | 0,0 % (0,0–0,0 %) | 0,0 % (0,0–0,0 %) | 61,6 % (44,1–80,0 %) |
| P3 · Pregunta por una dirección | 52,9 % (37,3–68,9 %) | 0,0 % (0,0–0,0 %) | 0,0 % (0,0–0,0 %) | 47,1 % (31,1–62,7 %) |
| P4 · Celular | 50,0 % (34,6–66,1 %) | 0,0 % (0,0–0,0 %) | 0,0 % (0,0–0,0 %) | 50,0 % (33,9–65,4 %) |
| P5 · Computador | 52,8 % (35,6–67,6 %) | 0,0 % (0,0–0,0 %) | 0,0 % (0,0–0,0 %) | 47,2 % (32,4–64,4 %) |

| Objetivo | De cada 100 llegadas | Logra su objetivo | Lo logra por otra ruta | Termina en otro objetivo | No logra nada (omite) |
|---|---|---|---|---|---|
| obtener_reporte | 72,11 | 50,3 % | 0,0 % | 0,0 % | 49,7 % |
| ver_reporte_en_mapa | 27,89 | 50,8 % | 0,0 % | 2,1 % | 47,2 % |

## Dónde se mira: la probabilidad de encontrar cada elemento

F16 en p50 (r = 0,66, β = 0,40, γ = 0,48, ρ = 0,64). Cada celda dice, de cada 100 personas que buscan ese elemento en esa ventana, cuántas lo encuentran; entre paréntesis, la primera mirada: la parte de la atención que se lleva entre todos los elementos interactivos a la vista. La ventana de cada usuario es el tamaño renderizado más cercano de su dispositivo.

| Pantalla | Elemento | 360x800 (movil) | 768x1024 (tablet) | 1366x768 (escritorio) | 1920x1080 (escritorio) |
|---|---|---|---|---|---|
| inicio | pregunta | 25,8 % (11,1 %) | 25,8 % (11,1 %) | 24,7 % (10,6 %) | 24,7 % (10,6 %) |
| inicio | lugar | 15,1 % (6,0 %) | 12,8 % (5,0 %) | 11,7 % (4,6 %) | 11,5 % (4,5 %) |
| inicio | investigar | 6,7 % (2,5 %) | 4,7 % (1,7 %) | 5,0 % (1,8 %) | 5,1 % (1,9 %) |

La ficha de cada perfil cae en: P1, P5 en 1920x1080; P4, P3, P2 en 360x800. Cada campo está en `salida/visual/<pantalla>/<ventana>`: en JSON y en una imagen PNG con la captura, la primera mirada encima, P(encuentra) de cada elemento del guion y una línea por cada pantalla de scroll. En `informe.html` están sobre cada captura, con un tooltip por elemento.

## Reglas

| Regla | Qué pasa | Se pierden (de cada 1.000 llegadas) | Llegan con fricción (de cada 1.000) | Evidencia | ¿Ocurre? |
|---|---|---|---|---|---|
| R16 | La investigación no tiene tiempo máximo global: una fuente lenta mantiene la pantalla esperando | 45,34 | 119,75 | `hif/zona/investigar.py:355-358`, `hif/zona/llm.py:148` … | no se puede comprobar |
| R5 | Con AnIA en la portada, la caja no investiga: la investigación solo parte si AnIA llama a su herramienta | 70,43 | 0,00 | `dashboard/src/App.tsx:229`, `dashboard/src/App.tsx:447` … | no se puede comprobar |
| R2 | La pantalla de carga tapa la portada, con la caja de consulta, hasta que el globo trae su primera vista: hasta 15 s | 59,68 | 27,11 | `dashboard/src/carga.ts:6-8`, `dashboard/src/carga.ts:19-23` … | no se puede comprobar |
| R11 | Un lugar relativo («cerca del aeropuerto») sin comuna no se ubica y la consulta termina en error | 43,39 | 17,22 | `hif/zona/recolectar.py:336-338` | no se puede comprobar |
| R14 | Una pregunta clasificada fuera de alcance termina en la tarjeta «Fuera de alcance», sin reporte del lugar | 44,70 | 6,73 | `hif/zona/investigar.py:310-313`, `hif/zona/investigar.py:47-49` … | no se puede comprobar |
| R12 | Si OpenStreetMap no encuentra la dirección o la comuna en Chile, la consulta termina sin reporte y sin sugerencias | 38,13 | 15,18 | `hif/zona/recolectar.py:197-198`, `hif/zona/investigar.py:326-330` | no se puede comprobar |
| R4 | Con solo el lugar escrito, «Investigar» queda apagado sin explicar que falta la pregunta (el lugar es el opcional) | 26,65 | 5,81 | `dashboard/src/componentes/Inicio.tsx:116`, `dashboard/src/componentes/Inicio.tsx:146` … | comprobada |
| R10 | Sin lugar o con un lugar ambiguo, la investigación se detiene con una aclaración bloqueante y hay que volver a enviar o elegir una opción | 21,95 | 17,78 | `hif/zona/investigar.py:314-319`, `hif/zona/clasificar.py:68` … | comprobada |
| R17 | Si una fuente falla, el reporte sale con menos datos (la fuente queda «no respondió») | 0,00 | 75,62 | `hif/zona/investigar.py:361-366`, `dashboard/src/componentes/Recorrido.tsx:40` … | no se puede comprobar |
| R18 | Sin IA disponible (tope diario, falla o citas sin verificar), el reporte sale sin la explicación «En simple» | 0,00 | 57,42 | `hif/zona/investigar.py:239-242`, `hif/zona/investigar.py:235-236` … | comprobada |
| R15 | Si el flujo de la investigación se corta o el motor da error antes de la ficha, queda el aviso de error sin reporte | 9,40 | 12,93 | `dashboard/src/api.ts:76-80`, `dashboard/src/investigaciones.ts:99` … | comprobada |
| R6 | Si la conversación con AnIA no se abre, queda en error y hay que tocar «Buscar sin el agente», que busca con el lugar vacío | 7,66 | 1,85 | `dashboard/src/api.ts:83-86`, `dashboard/src/api.ts:89-92` … | no se puede comprobar |
| R1 | Sin JavaScript la portada queda en la pantalla de carga y un #raiz vacío: no hay caja ni aviso | 7,00 | 0,00 | `dashboard/index.html:91-92` | comprobada |
| R3 | Si /api/salud falla, «Investigar» queda apagado hasta recargar y el aviso es para quien desarrolla («Corre pnpm dev») | 5,57 | 0,51 | `dashboard/src/App.tsx:138`, `dashboard/src/componentes/Inicio.tsx:154-157` … | comprobada |
| R24 | El globo se carga aparte y no hay ningún ErrorBoundary: si su código no baja, la app entera queda en blanco | 5,53 | 0,62 | `dashboard/src/App.tsx:46`, `dashboard/src/App.tsx:404` | comprobada |
| R9 | Si la API no responde, POST /api/investigar devuelve 502: la persona pierde el intento y solo puede reintentar | 4,99 | 2,34 | `dashboard/worker/index.js:31-35`, `api-rust/src/proxy.rs:62-69` … | comprobada |
| R25 | «Toma acción» lee localStorage sin try/catch: con el almacenamiento bloqueado, la pantalla se cae al llegar el reporte | 5,10 | 0,00 | `dashboard/src/componentes/Actuar.tsx:35`, `dashboard/src/componentes/Guia.tsx:6` | comprobada |
| R8 | En el sitio público cada IP tiene 20 consultas cada 10 minutos; cuentan también las que terminan en aclaración o error, y quien comparte IP comparte el cupo | 4,66 | 0,76 | `hif/zona/api.py:145-146`, `hif/zona/api.py:121-122` … | comprobada |
| R13 | Si OpenStreetMap (Nominatim) no responde, la consulta termina con «No pudimos ubicar el lugar» y sin reporte | 3,96 | 3,16 | `hif/zona/investigar.py:331-333`, `hif/zona/recolectar.py:32` … | no se puede comprobar |
| R7 | Para hablarle a AnIA hace falta micrófono: sin https, sin permiso o con otra app usándolo, la voz no abre | 4,29 | 1,22 | `dashboard/src/agente.ts:86-88`, `dashboard/src/agente.ts:90` … | no se puede comprobar |
| R23 | Si /api/salud llega con la voz encendida cuando la persona ya escribía, la caja se reemplaza por AnIA y se pierde lo escrito | 3,24 | 0,81 | `dashboard/src/App.tsx:229`, `dashboard/src/App.tsx:447` … | no se puede comprobar |
| R20 | Sin WebGL, un enlace con #v= o #p= deja la portada en modo mapa: el chat queda oculto e inerte y no hay «Volver al chat» | 2,96 | 0,16 | `dashboard/src/App.tsx:116`, `dashboard/src/App.tsx:209` … | no se puede comprobar |
| R26 | En el celular el campo del lugar usa 14 px: en iPhone, Safari hace zoom al tocarlo y la página queda ampliada | 1,02 | 5,86 | `dashboard/src/estilos.css:191`, `dashboard/src/estilos.css:905` … | no se puede comprobar |
| R22 | En el sitio público, si el nombre de comuna que da OpenStreetMap no calza con la precarga y el punto queda a más de 25 km de toda comuna precargada, no hay reporte | 1,16 | 0,46 | `hif/zona/investigar.py:334-338`, `hif/zona/lentes.py:44` … | no se puede comprobar |
| R19 | Sin WebGL el globo 3D no abre: queda un mapa plano y un aviso con el motivo técnico | 0,00 | 3,83 | `dashboard/src/globo/Globo.tsx:219`, `dashboard/src/App.tsx:415` … | no se puede comprobar |
| R27 | Si el celular pierde el contexto WebGL, Cesium muestra su error y el globo se detiene: nada lo maneja | 0,00 | 1,90 | `dashboard/src/globo/Globo.tsx:209` | no se puede comprobar |
| R21 | Un enlace ?lugar=…&pregunta=… corre solo si trae los dos; con uno solo, la portada con AnIA lo ignora | 0,00 | 0,70 | `dashboard/src/App.tsx:119-123`, `dashboard/src/App.tsx:316-321` … | comprobada |

«¿Ocurre?» sale de `statfish-comprobar`: el flujo normal y el flujo con la condición, 3 veces cada uno en un navegador. Confirma que el mecanismo existe, no con qué frecuencia.

## Robustez del orden

En 200 sorteos de los parámetros: con qué frecuencia cada regla queda primera o entre las tres primeras.

| Regla | 1.ª en pérdida | Entre las 3 primeras en pérdida | Entre las 3 primeras en fricción total |
|---|---|---|---|
| R5 | 33,0 % | 56,5 % | 35,5 % |
| R2 | 20,5 % | 55,0 % | 44,0 % |
| R16 | 16,0 % | 42,0 % | 78,5 % |
| R14 | 13,5 % | 40,5 % | 19,0 % |
| R11 | 9,0 % | 36,0 % | 25,0 % |
| R12 | 3,0 % | 33,5 % | 18,0 % |
| R4 | 4,5 % | 18,0 % | 7,0 % |
| R10 | 0,5 % | 8,0 % | 7,0 % |
| R24 | 0,0 % | 3,0 % | 0,0 % |
| R15 | 0,0 % | 2,5 % | 4,0 % |
| R6 | 0,0 % | 2,0 % | 1,0 % |
| R7 | 0,0 % | 2,0 % | 0,5 % |
| R23 | 0,0 % | 0,5 % | 0,0 % |
| R25 | 0,0 % | 0,5 % | 0,0 % |
| R17 | 0,0 % | 0,0 % | 40,5 % |
| R18 | 0,0 % | 0,0 % | 20,0 % |

## Sensibilidad (Morris)

10 trayectorias y 4 niveles, cada supuesto entre su p10 y su p90. μ* es el efecto medio, en puntos, de recorrer el rango completo; σ mide cuánto depende de los demás supuestos.

| Supuesto | Rango probado | μ* sobre se va por una fricción del código (pp) | σ | μ* sobre obtiene el reporte de su comuna o dirección (pp) |
|---|---|---|---|---|
| `portada_agente` | 1,7467–82,624 % | 13,49 | 5,59 | 5,80 |
| `agente_investiga` | 51,055–89,8576 % | 7,86 | 4,54 | 7,86 |
| `abandona_espera` | 8,1649–39,4873 % | 6,91 | 3,01 | 6,91 |
| `espera_larga` | 13,8108–66,5361 % | 6,41 | 3,24 | 6,41 |
| `reformula` | 34,7491–74,7475 % | 5,38 | 1,08 | 5,38 |
| `abandona_carga` | 9,8032–45,9443 % | 4,85 | 1,67 | 4,37 |
| `no_encuentra_dir` | 6,966–39,5086 % | 3,41 | 1,17 | 3,41 |
| `red_lenta_movil` | 10,4937–53,6194 % | 3,34 | 1,67 | 3,13 |
| `agrega_pregunta` | 37,0276–81,6076 % | 1,14 | 0,56 | 0,88 |
| `resuelve_aclaracion` | 55,0487–88,5283 % | 0,95 | 0,60 | 0,95 |
| `tope_ip` | 0,0051–3,0288 % | 0,95 | 0,10 | 0,95 |
| `mult_tec_bajo` | 42,2993–83,3104 % | 0,76 | 0,26 | 1,86 |
| `deduce_lugar` | 78,5614–97,4666 % | 0,58 | 0,37 | 0,58 |
| `falla_sesion_agente` | 0,8373–13,7249 % | 0,54 | 0,72 | 0,54 |
| `visual_persistencia` | 42,5425–83,7866 % | 0,19 | 0,13 | 0,36 |
| `sin_explicacion` | 0,8378–32,645 % | 0,00 | 0,00 | 0,00 |
| `fuente_falla` | 3,762–29,1781 % | 0,00 | 0,00 | 0,00 |

## Hipótesis: qué cambia si se arregla

Cada arreglo sobre la misma población de 20.000 usuarios.

| Escenario | Obtiene el reporte de su comuna o dirección | Se va por una fricción del código | Lo obtiene después de una fricción | Logra su objetivo |
|---|---|---|---|---|
| Hoy (modelo) | 50,96 % | 41,70 % | 24,02 % | 50,36 % |
| R2: la caja de consulta se puede usar antes de que el globo termine de cargar | 54,17 % | 38,04 % | 22,71 % | 53,53 % |
| R3: si /api/salud falla, la portada reintenta sola en vez de dejar «Investigar» apagado | 51,27 % | 41,35 % | 24,12 % | 50,66 % |
| R4: la caja acepta una consulta con solo el lugar | 52,45 % | 39,73 % | 24,32 % | 51,83 % |
| R5: con AnIA en la portada, la caja investiga directo en vez de depender de que AnIA decida | 56,02 % | 36,65 % | 26,31 % | 55,36 % |
| R18: más cupo diario de IA, para que casi todos los reportes traigan «En simple» | 50,96 % | 41,70 % | 26,35 % | 50,36 % |

## Cobertura

| Medida | Resultado | Cómo |
|---|---|---|
| Pares de valores de 8 factores | **267 de 267** | 12 representativos + 20 de cobertura |
| Arcos de la cadena de uso | 48 de 81 con las trazas sorteadas; **81 de 81** con las forzadas | Camino más probable por cada arco que faltaba |
| Superficies (rutas, formularios, endpoints y reglas) | 24 de 35 en el sorteo; **35 de 35** en total; 33 de 33 clases | Las que faltan, con su clase de equivalencia, abajo |

## Fidelidad del generador

¿Reproduce la red lo que se declaró? No dice si los pesos son correctos: dice que el generador hace lo que el modelo declara (F12: |declarada − muestra| ≤ 3σ).

Revisión automática de cada caso de la red: 97 valores, 2 fuera de 3σ.
- **edad**, caso 1, «60+»: declarada 19,40 %, muestra 19,15 % (n = 250.000).
- **nivel_tec**, caso 2, «medio»: declarada 50,80 %, muestra 51,47 % (n = 62.069).

Restricciones duras: 2 revisadas sobre los 33 usuarios, 0 violaciones.

## Coherencia de las personas

Revisión de coherencia: 3 jueces revisaron una muestra de las personas. Con el consenso de al menos 2 de 3, quedaron 4 marcas: 1 cota, 3 dependencias nuevas.

Cada cota acota P(expr | dado) sobre la población grande. F18: se viola si la muestra pasa la cota por más de 3·√(p(1−p)/n).

| Id | Qué dice | Cota | En la población | n | Dentro |
|---|---|---|---|---|---|
| K1 | Con nivel tecnológico bajo, pocos vienen a ver el reporte en el globo 3D | ≤ 20,0 % | 13,9 % | 50.404 | sí |
| K2 | Con 60 años o más, pocos tienen nivel tecnológico alto | ≤ 25,0 % | 17,4 % | 47.884 | sí |
| K3 | Quien viene a ver su lugar en el globo 3D casi nunca consulta sin escribir ningún lugar | ≤ 6,0 % | 3,7 % | 69.718 | sí |

## Evidencia

602 citas (364 distintas) verificadas contra `ba7bc83`: 602 vigentes. Precisión automática: 100,0 %.

## Fuentes de los pesos

Parámetros y distribuciones por fuente: 71 priors elicitados, 2 anclas públicas.

Elicitación: K = 5. Divergencia de Jensen-Shannon máxima entre elicitaciones: 0,017 (umbral 0,05).

| Ancla | Fuente | Consultada | Vence | Uso |
|---|---|---|---|---|
| `statcounter-CL-plataforma-2026-10` | [Plataforma (escritorio, celular, tablet), Chile, oct-2026](https://gs.statcounter.com/platform-market-share/desktop-mobile-tablet/chile) | 2026-11-20 | 2027-05-20 (vigente) | ancla de disp_base |
| `statcounter-CL-sistema-movil-2026-10` | [Sistema del celular, Chile, oct-2026](https://gs.statcounter.com/os-market-share/mobile/chile) | 2026-11-20 | 2027-05-20 (vigente) | ancla de sistema_movil |

## Hallazgos

| Hallazgo | Regla | Estado | Perfiles | Resumen |
|---|---|---|---|---|
| H-R5 | R5 | issue #169 | P1, P2, P3, P4, P5 | 70,4 de cada 1.000 llegadas se van por esto y 0,0 lo logran después de tropezar. |
| H-R2 | R2 | issue #170 | P1, P2, P3, P4, P5 | 59,7 de cada 1.000 llegadas se van por esto y 27,1 lo logran después de tropezar. |
| H-R16 | R16 | issue #171 | P1, P2, P3, P4, P5 | 45,3 de cada 1.000 llegadas se van por esto y 119,8 lo logran después de tropezar. |
| H-R14 | R14 | issue #172 | P1, P2, P3, P4, P5 | 44,7 de cada 1.000 llegadas se van por esto y 6,7 lo logran después de tropezar. |
| H-R11 | R11 | issue #173 | P1, P2, P3, P4, P5 | 43,4 de cada 1.000 llegadas se van por esto y 17,2 lo logran después de tropezar. |
| H-R12 | R12 | issue #174 | P3 | 38,1 de cada 1.000 llegadas se van por esto y 15,2 lo logran después de tropezar. |
| H-R4 | R4 | issue #175 | P2 | 26,7 de cada 1.000 llegadas se van por esto y 5,8 lo logran después de tropezar. |
| H-R10 | R10 | issue #176 | P1, P2, P3, P4, P5 | 22,0 de cada 1.000 llegadas se van por esto y 17,8 lo logran después de tropezar. |
| H-R3 | R3 | issue #177 | P1, P2, P3, P4, P5 | 5,6 de cada 1.000 llegadas se van por esto y 0,5 lo logran después de tropezar. |
| H-R8 | R8 | issue #178 | P1, P2, P3, P4, P5 | 4,7 de cada 1.000 llegadas se van por esto y 0,8 lo logran después de tropezar. |
| H-R9 | R9 | issue #179 | P1, P2, P3, P4, P5 | 5,0 de cada 1.000 llegadas se van por esto y 2,3 lo logran después de tropezar. |
| H-R15 | R15 | issue #180 | P1, P2, P3, P4, P5 | 9,4 de cada 1.000 llegadas se van por esto y 12,9 lo logran después de tropezar. |
| H-R18 | R18 | issue #181 | P1, P2, P3, P4, P5 | 0,0 de cada 1.000 llegadas se van por esto y 57,4 lo logran después de tropezar. |
| H-R21 | R21 | issue #182 | P1, P2, P3, P4, P5 | 0,0 de cada 1.000 llegadas se van por esto y 0,7 lo logran después de tropezar. |
| H-R20 | R20 | issue #183 | P1 | 3,0 de cada 1.000 llegadas se van por esto y 0,2 lo logran después de tropezar. |
| H-R6 | R6 | issue #184 | P1, P2, P3, P4, P5 | 7,7 de cada 1.000 llegadas se van por esto y 1,8 lo logran después de tropezar. |
| H-R1 | R1 | issue #185 | P1, P2, P3, P4, P5 | 7,0 de cada 1.000 llegadas se van por esto y 0,0 lo logran después de tropezar. |
| H-R22 | R22 | nuevo | P1, P2, P3, P4, P5 | 1,2 de cada 1.000 llegadas se van por esto y 0,5 lo logran después de tropezar. |
| H-R23 | R23 | nuevo | P4 | 3,2 de cada 1.000 llegadas se van por esto y 0,8 lo logran después de tropezar. |
| H-R24 | R24 | nuevo | P1, P2, P3, P4, P5 | 5,5 de cada 1.000 llegadas se van por esto y 0,6 lo logran después de tropezar. |
| H-R25 | R25 | nuevo | P1, P2, P3, P4, P5 | 5,1 de cada 1.000 llegadas se van por esto y 0,0 lo logran después de tropezar. |
| H-R26 | R26 | nuevo | P4 | 1,0 de cada 1.000 llegadas se van por esto y 5,9 lo logran después de tropezar. |
| H-R27 | R27 | nuevo | P1, P4 | 0,0 de cada 1.000 llegadas se van por esto y 1,9 lo logran después de tropezar. |
| H-R17 | R17 | nuevo | — | Tiene salida: 75,6 de cada 1.000 llegadas pasan por aquí. |
| H-R19 | R19 | nuevo | — | Tiene salida: 3,8 de cada 1.000 llegadas pasan por aquí. |
| H-R13 | R13 | nuevo | — | Tiene salida: 3,2 de cada 1.000 llegadas pasan por aquí. |
| H-R7 | R7 | nuevo | — | Tiene salida: 1,2 de cada 1.000 llegadas pasan por aquí. |

## Anexo A: usuarios

Los atributos los sortea el motor con la semilla; los nombres son sintéticos y el relato, si lo hay, se escribió después, solo con esos atributos.

| Id | Cómo se creó | Peso p/q | Perfil | Nombre (sintético) | Lo distinto (factores) | Desenlace sorteado | Obtiene el reporte de su comuna o dirección esperado | Relato |
|---|---|---|---|---|---|---|---|---|
| U01 | representativo | — | P4 | Sebastián Silva | portada=caja, como_escribe=lugar_en_pregunta, entorno=red_lenta | Obtiene un reporte incompleto o sin «En simple» | 49,7 % | — |
| U02 | representativo | — | P2 | Constanza Araya | nivel_tec=bajo, portada=caja, como_escribe=solo_lugar, entorno=falla_trozo | Obtiene el reporte después de una fricción | 8,9 % | — |
| U03 | representativo | — | P3 | José Luis Silva | nivel_tec=bajo, portada=caja, como_escribe=lugar_en_pregunta, tipo_lugar=direccion | Se va por una fricción del código | 50,1 % | — |
| U04 | representativo | — | P5 | Felipe Vergara | ventana=>=761, nivel_tec=medio | Se va por una fricción del código | 30,1 % | — |
| U05 | representativo | — | P5 | Nicolás González | ventana=>=761, portada=caja | Obtiene el reporte sin fricción | 73,9 % | — |
| U06 | representativo | — | P5 | Matías Silva | ventana=>=761, nivel_tec=bajo, como_escribe=lugar_en_pregunta | Obtiene el reporte sin fricción | 53,3 % | — |
| U07 | representativo | — | P4 | Nicolás Vergara | — | Se va por una fricción del código | 55,2 % | — |
| U08 | representativo | — | P4 | Carolina Soto | nivel_tec=bajo, portada=caja | Obtiene el reporte después de una fricción | 58,7 % | — |
| U09 | representativo | — | P1 | Matías Contreras | ventana=>=761, portada=caja, como_escribe=lugar_en_pregunta, tipo_lugar=relativo, objetivo=ver_reporte_en_mapa | Se va por una fricción del código | 39,0 % | — |
| U10 | representativo | — | P5 | Rodrigo Rojas | ventana=>=761, tipo_lugar=relativo, entorno=red_lenta | Se va por una fricción del código | 23,3 % | — |
| U11 | representativo | — | P1 | Tomás Rojas | nivel_tec=medio, como_escribe=lugar_en_pregunta, tipo_lugar=direccion, objetivo=ver_reporte_en_mapa, entorno=red_lenta | Se va por una fricción del código | 37,3 % | — |
| U12 | representativo | — | P3 | Francisca Silva | ventana=>=761, como_escribe=lugar_en_pregunta, tipo_lugar=direccion, entrada=enlace_consulta, entorno=sin_webgl | Obtiene el reporte sin fricción | 72,6 % | — |
| U13 | cobertura | 1,2e−02 | P1 | José Luis Díaz | nivel_tec=bajo, portada=caja, como_escribe=sin_lugar, tipo_lugar=relativo, entrada=enlace_mapa, objetivo=ver_reporte_en_mapa, entorno=sin_js | Se va por una fricción del código | 0,0 % | — |
| U14 | cobertura | 8,7e−03 | P1 | Carolina González | ventana=>=761, nivel_tec=medio, portada=caja, como_escribe=solo_lugar, tipo_lugar=relativo, entrada=enlace_consulta, objetivo=ver_reporte_en_mapa, entorno=sin_almacenamiento | Se va por una fricción del código | 0,0 % | — |
| U15 | cobertura | 3,7e−02 | P3 | Sebastián Muñoz | ventana=>=761, como_escribe=sin_lugar, tipo_lugar=direccion, entrada=enlace_mapa, entorno=sin_almacenamiento | Se va por una fricción del código | 0,0 % | — |
| U16 | cobertura | 6,5e−02 | P1 | María José Díaz | nivel_tec=medio, portada=caja, como_escribe=solo_lugar, entrada=enlace_mapa, objetivo=ver_reporte_en_mapa, entorno=sin_webgl | Se va por una fricción del código | 11,8 % | — |
| U17 | cobertura | 1,2e−03 | P2 | Cristóbal Araya | como_escribe=solo_lugar, tipo_lugar=direccion, entrada=enlace_consulta, entorno=sin_js | Se va por una fricción del código | 0,0 % | — |
| U18 | cobertura | 1,2e−03 | P1 | Rodrigo Muñoz | ventana=>=761, nivel_tec=bajo, entrada=enlace_consulta, objetivo=ver_reporte_en_mapa, entorno=falla_trozo | Se va por una fricción del código | 12,7 % | — |
| U19 | cobertura | 1,6e−02 | P5 | Tomás González | ventana=>=761, nivel_tec=medio, portada=caja, como_escribe=sin_lugar, entrada=enlace_consulta, entorno=sin_js | Se va por una fricción del código | 0,0 % | — |
| U20 | cobertura | 9,0e−02 | P4 | Matías Vergara | ventana=>=761, portada=caja, como_escribe=lugar_en_pregunta, tipo_lugar=relativo, entrada=enlace_mapa, entorno=falla_trozo | Se va por una fricción del código | 15,6 % | — |
| U21 | cobertura | 4,3e−03 | P1 | Camila Silva | nivel_tec=bajo, portada=caja, como_escribe=sin_lugar, tipo_lugar=relativo, objetivo=ver_reporte_en_mapa, entorno=sin_webgl | Se va por una fricción del código | 4,0 % | — |
| U22 | cobertura | 3,4e−02 | P3 | Francisca Pérez | nivel_tec=bajo, portada=caja, tipo_lugar=direccion, entrada=enlace_consulta, entorno=sin_almacenamiento | Se va por una fricción del código | 0,0 % | — |
| U23 | cobertura | 4,5e−02 | P3 | Daniela Rojas | ventana=>=761, nivel_tec=bajo, como_escribe=sin_lugar, tipo_lugar=direccion, entrada=enlace_mapa, entorno=red_lenta | Se va por una fricción del código | 20,9 % | — |
| U24 | cobertura | 2,1e−01 | P3 | Camila Soto | nivel_tec=medio, como_escribe=sin_lugar, tipo_lugar=direccion, entorno=falla_trozo | Se va por una fricción del código | 20,0 % | — |
| U25 | cobertura | 2,0e−05 | P1 | Francisca Rojas | nivel_tec=medio, como_escribe=lugar_en_pregunta, objetivo=ver_reporte_en_mapa, entorno=sin_almacenamiento | Se va por una fricción del código | 0,0 % | — |
| U26 | cobertura | 2,7e−01 | P5 | Carolina Silva | ventana=>=761, nivel_tec=bajo, portada=caja, tipo_lugar=relativo, entrada=enlace_mapa | Obtiene el reporte después de una fricción | 21,7 % | — |
| U27 | cobertura | 1,1e−01 | P1 | Felipe Silva | ventana=>=761, nivel_tec=medio, como_escribe=lugar_en_pregunta, tipo_lugar=relativo, objetivo=ver_reporte_en_mapa, entorno=sin_js | Se va por una fricción del código | 0,0 % | — |
| U28 | cobertura | 5,1e−01 | P1 | Rodrigo Araya | nivel_tec=medio, portada=caja, como_escribe=solo_lugar, entrada=enlace_consulta, objetivo=ver_reporte_en_mapa, entorno=red_lenta | Ve el reporte en el globo 3D después de una fricción | 58,9 % | — |
| U29 | cobertura | 1,7e+00 | P4 | Camila Muñoz | como_escribe=sin_lugar, entrada=enlace_consulta | Obtiene un reporte incompleto o sin «En simple» | 77,2 % | — |
| U30 | cobertura | 3,4e−04 | P3 | Felipe Díaz | ventana=>=761, tipo_lugar=direccion, entrada=enlace_mapa, entorno=sin_webgl | Se va por una fricción del código | 4,2 % | — |
| U31 | cobertura | 5,1e−02 | P1 | Valentina Silva | ventana=>=761, nivel_tec=medio, portada=caja, como_escribe=solo_lugar, tipo_lugar=relativo, entrada=enlace_mapa, objetivo=ver_reporte_en_mapa | Ve el reporte en el globo 3D después de una fricción | 18,5 % | — |
| U32 | cobertura | 5,8e−02 | P4 | Felipe Soto | tipo_lugar=relativo, entrada=enlace_consulta, entorno=sin_js | Se va por una fricción del código | 0,0 % | — |
| U33 | cobertura de arcos | 1,3e−02 | P1 | Cristóbal Vergara | nivel_tec=medio, como_escribe=solo_lugar, tipo_lugar=relativo, entrada=enlace_mapa, objetivo=ver_reporte_en_mapa | Obtiene el reporte, pero el globo 3D no abre | 28,3 % | — |

## Anexo B: trazas sorteadas

Cada paso separa la acción (sorteada), la consecuencia (la regla del código) y la percepción (las cuatro preguntas del recorrido cognitivo; «—» quiere decir que las cuatro dan «sí»).

#### U01 · Obtiene un reporte incompleto o sin «En simple» · P(camino) = 0,0369

| # | Estado | Sorteo | P | Acción | Regla y evidencia | CW |
|---|---|---|---|---|---|---|
| 1 | Llegada | 0,216 | 1 | abre la portada |  | — |
| 2 | Pantalla de carga | 0,849 | 0,734 | espera la pantalla de carga ↳ *Solo ve el logo; nada dice cuánto falta ni que puede esperar.* | R2: `dashboard/src/carga.ts:6-8`, `dashboard/src/carga.ts:19-23` | sí/no/en parte/no |
| 3 | El código del globo | 0,268 | 1 | el globo carga |  | — |
| 4 | La portada consulta /api/salud | 0,734 | 0,991 | la API responde |  | — |
| 5 | Por dónde entra | 0,632 | 1 | llega a la portada |  | — |
| 6 | Portada | 0,751 | 1 | ve la caja de consulta |  | — |
| 7 | Caja de consulta | 0,695 | 1 | escribe su consulta |  | — |
| 8 | Enviar la consulta | 0,855 | 0,884 | toca «Investigar» o envía con Enter |  | — |
| 9 | POST /api/investigar | 0,827 | 0,97 | la API acepta la consulta |  | — |
| 10 | Clasificar la pregunta | 0,374 | 0,904 | la pregunta está dentro del alcance |  | — |
| 11 | ¿Viene el lugar? | 0,291 | 0,892 | la clasificación saca el lugar del texto |  | — |
| 12 | Ubicar el lugar (Nominatim) | 0,631 | 0,844 | ubica la comuna |  | — |
| 13 | ¿Hay precarga para el lugar? | 0,756 | 1 | hay precarga para su comuna |  | — |
| 14 | La investigación | 0,291 | 0,581 | la investigación termina |  | — |
| 15 | El reporte | 0,823 | 0,15 | una fuente no respondió y el reporte sale incompleto ↳ *El recorrido lo dice, pero el reporte queda incompleto.* | R17: `hif/zona/investigar.py:361-366`, `dashboard/src/componentes/Recorrido.tsx:40` | sí/sí/sí/en parte |

#### U02 · Obtiene el reporte después de una fricción · P(camino) = 0,036

| # | Estado | Sorteo | P | Acción | Regla y evidencia | CW |
|---|---|---|---|---|---|---|
| 1 | Llegada | 0,409 | 1 | abre la portada |  | — |
| 2 | Pantalla de carga | 0,117 | 1 | la portada aparece |  | — |
| 3 | El código del globo | 0,232 | 0,4 | la página queda en blanco y recarga ↳ *La página queda en blanco, sin mensaje.* | R24: `dashboard/src/App.tsx:46`, `dashboard/src/App.tsx:404` | sí/no/no/no |
| 4 | La portada consulta /api/salud | 0,182 | 0,991 | la API responde |  | — |
| 5 | Por dónde entra | 0,835 | 1 | llega a la portada |  | — |
| 6 | Portada | 0,032 | 1 | ve la caja de consulta |  | — |
| 7 | Caja de consulta | 0,092 | 0,382 | escribe solo su comuna, ve el botón apagado y agrega una pregunta ↳ *El campo del lugar dice «(opcional)» pero nada dice que la pregunta es obligatoria.* | R4: `dashboard/src/componentes/Inicio.tsx:116`, `dashboard/src/componentes/Inicio.tsx:146` | sí/en parte/no/no |
| 8 | Enviar la consulta | 0,604 | 0,753 | toca «Investigar» o envía con Enter |  | — |
| 9 | POST /api/investigar | 0,256 | 0,97 | la API acepta la consulta |  | — |
| 10 | Clasificar la pregunta | 0,388 | 0,904 | la pregunta está dentro del alcance |  | — |
| 11 | ¿Viene el lugar? | 0,514 | 1 | el lugar viene en su campo |  | — |
| 12 | Ubicar el lugar (Nominatim) | 0,308 | 0,844 | ubica la comuna |  | — |
| 13 | ¿Hay precarga para el lugar? | 0,901 | 1 | hay precarga para su comuna |  | — |
| 14 | La investigación | 0,22 | 0,581 | la investigación termina |  | — |
| 15 | El reporte | 0,266 | 0,736 | ve el reporte |  | — |

#### U03 · Se va por una fricción del código · P(camino) = 0,0379

| # | Estado | Sorteo | P | Acción | Regla y evidencia | CW |
|---|---|---|---|---|---|---|
| 1 | Llegada | 0,098 | 1 | abre la portada |  | — |
| 2 | Pantalla de carga | 0,685 | 1 | la portada aparece |  | — |
| 3 | El código del globo | 0,133 | 1 | el globo carga |  | — |
| 4 | La portada consulta /api/salud | 0,369 | 0,991 | la API responde |  | — |
| 5 | Por dónde entra | 0,913 | 1 | llega a la portada |  | — |
| 6 | Portada | 0,131 | 1 | ve la caja de consulta |  | — |
| 7 | Caja de consulta | 0,703 | 1 | escribe su consulta |  | — |
| 8 | Enviar la consulta | 0,343 | 0,753 | toca «Investigar» o envía con Enter |  | — |
| 9 | POST /api/investigar | 0,934 | 0,97 | la API acepta la consulta |  | — |
| 10 | Clasificar la pregunta | 0,419 | 0,904 | la pregunta está dentro del alcance |  | — |
| 11 | ¿Viene el lugar? | 0,922 | 0,108 | la clasificación no saca el lugar del texto: «¿Dónde?» ↳ *Pregunta «¿Dónde?» o da opciones cerradas; quien no calza con ninguna opción no tiene dónde escribir otra.* | R10: `hif/zona/investigar.py:314-319`, `hif/zona/clasificar.py:68` | sí/sí/en parte/en parte |
| 12 | Aclaración: «¿Dónde?» | 0,469 | 0,537 | no vuelve a enviar ↳ *Pregunta «¿Dónde?» o da opciones cerradas; quien no calza con ninguna opción no tiene dónde escribir otra.* | R10: `hif/zona/investigar.py:314-319`, `hif/zona/clasificar.py:68` | sí/sí/en parte/en parte |

#### U04 · Se va por una fricción del código · P(camino) = 0,24

| # | Estado | Sorteo | P | Acción | Regla y evidencia | CW |
|---|---|---|---|---|---|---|
| 1 | Llegada | 0,458 | 1 | abre la portada |  | — |
| 2 | Pantalla de carga | 0,783 | 1 | la portada aparece |  | — |
| 3 | El código del globo | 0,832 | 1 | el globo carga |  | — |
| 4 | La portada consulta /api/salud | 0,821 | 0,991 | la API responde |  | — |
| 5 | Por dónde entra | 0,947 | 1 | llega a la portada |  | — |
| 6 | Portada | 0,316 | 1 | ve la portada con AnIA |  | — |
| 7 | Portada con AnIA | 0,127 | 0,958 | le escribe (o le habla) a AnIA |  | — |
| 8 | Conversación con AnIA | 0,282 | 0,673 | AnIA lanza la investigación |  | — |
| 9 | POST /api/investigar | 0,709 | 0,97 | la API acepta la consulta |  | — |
| 10 | Clasificar la pregunta | 0,401 | 0,904 | la pregunta está dentro del alcance |  | — |
| 11 | ¿Viene el lugar? | 0,856 | 1 | el lugar viene en su campo |  | — |
| 12 | Ubicar el lugar (Nominatim) | 0,369 | 0,844 | ubica la comuna |  | — |
| 13 | ¿Hay precarga para el lugar? | 0,167 | 1 | «Este sitio responde solo sobre las comunas que ya tenemos cargadas» ↳ *Le dicen que el sitio solo responde sobre las comunas cargadas, aunque su comuna sí lo está.* | R22: `hif/zona/investigar.py:334-338`, `hif/zona/lentes.py:44` | sí/sí/en parte/no |
| 14 | Reescribir el lugar | 0,694 | 0,507 | no reescribe el lugar ↳ *Le dicen que el sitio solo responde sobre las comunas cargadas, aunque su comuna sí lo está.* | R22: `hif/zona/investigar.py:334-338`, `hif/zona/lentes.py:44` | sí/sí/en parte/no |

#### U05 · Obtiene el reporte sin fricción · P(camino) = 0,276

| # | Estado | Sorteo | P | Acción | Regla y evidencia | CW |
|---|---|---|---|---|---|---|
| 1 | Llegada | 0,288 | 1 | abre la portada |  | — |
| 2 | Pantalla de carga | 0,406 | 1 | la portada aparece |  | — |
| 3 | El código del globo | 0,907 | 1 | el globo carga |  | — |
| 4 | La portada consulta /api/salud | 0,022 | 0,991 | la API responde |  | — |
| 5 | Por dónde entra | 0,312 | 1 | llega a la portada |  | — |
| 6 | Portada | 0,022 | 1 | ve la caja de consulta |  | — |
| 7 | Caja de consulta | 0,209 | 1 | escribe su consulta |  | — |
| 8 | Enviar la consulta | 0,843 | 0,882 | toca «Investigar» o envía con Enter |  | — |
| 9 | POST /api/investigar | 0,554 | 0,97 | la API acepta la consulta |  | — |
| 10 | Clasificar la pregunta | 0,844 | 0,904 | la pregunta está dentro del alcance |  | — |
| 11 | ¿Viene el lugar? | 0,856 | 1 | el lugar viene en su campo |  | — |
| 12 | Ubicar el lugar (Nominatim) | 0,655 | 0,844 | ubica la comuna |  | — |
| 13 | ¿Hay precarga para el lugar? | 0,031 | 1 | hay precarga para su comuna |  | — |
| 14 | La investigación | 0,432 | 0,581 | la investigación termina |  | — |
| 15 | El reporte | 0,416 | 0,736 | ve el reporte |  | — |

#### U06 · Obtiene el reporte sin fricción · P(camino) = 0,202

| # | Estado | Sorteo | P | Acción | Regla y evidencia | CW |
|---|---|---|---|---|---|---|
| 1 | Llegada | 0,62 | 1 | abre la portada |  | — |
| 2 | Pantalla de carga | 0,637 | 1 | la portada aparece |  | — |
| 3 | El código del globo | 0,046 | 1 | el globo carga |  | — |
| 4 | La portada consulta /api/salud | 0,361 | 0,991 | la API responde |  | — |
| 5 | Por dónde entra | 0,133 | 1 | llega a la portada |  | — |
| 6 | Portada | 0,934 | 1 | ve la portada con AnIA |  | — |
| 7 | Portada con AnIA | 0,365 | 0,958 | le escribe (o le habla) a AnIA |  | — |
| 8 | Conversación con AnIA | 0,157 | 0,673 | AnIA lanza la investigación |  | — |
| 9 | POST /api/investigar | 0,475 | 0,97 | la API acepta la consulta |  | — |
| 10 | Clasificar la pregunta | 0,255 | 0,904 | la pregunta está dentro del alcance |  | — |
| 11 | ¿Viene el lugar? | 0,382 | 1 | el lugar viene en su campo |  | — |
| 12 | Ubicar el lugar (Nominatim) | 0,348 | 0,844 | ubica la comuna |  | — |
| 13 | ¿Hay precarga para el lugar? | 0,479 | 1 | hay precarga para su comuna |  | — |
| 14 | La investigación | 0,408 | 0,581 | la investigación termina |  | — |
| 15 | El reporte | 0,415 | 0,736 | ve el reporte |  | — |

#### U07 · Se va por una fricción del código · P(camino) = 0,251

| # | Estado | Sorteo | P | Acción | Regla y evidencia | CW |
|---|---|---|---|---|---|---|
| 1 | Llegada | 0,356 | 1 | abre la portada |  | — |
| 2 | Pantalla de carga | 0,134 | 1 | la portada aparece |  | — |
| 3 | El código del globo | 0,566 | 1 | el globo carga |  | — |
| 4 | La portada consulta /api/salud | 0,603 | 0,991 | la API responde |  | — |
| 5 | Por dónde entra | 0,191 | 1 | llega a la portada |  | — |
| 6 | Portada | 0,258 | 1 | ve la portada con AnIA |  | — |
| 7 | Portada con AnIA | 0,611 | 0,958 | le escribe (o le habla) a AnIA |  | — |
| 8 | Conversación con AnIA | 0,911 | 0,265 | AnIA conversa pero no lanza la investigación, y se va ↳ *Escribe su pregunta y recibe una conversación; el reporte depende de que AnIA decida investigar.* | R5: `dashboard/src/App.tsx:229`, `dashboard/src/App.tsx:447` | sí/sí/en parte/no |

#### U08 · Obtiene el reporte después de una fricción · P(camino) = 0,00893

| # | Estado | Sorteo | P | Acción | Regla y evidencia | CW |
|---|---|---|---|---|---|---|
| 1 | Llegada | 0,963 | 1 | abre la portada |  | — |
| 2 | Pantalla de carga | 0,166 | 1 | la portada aparece |  | — |
| 3 | El código del globo | 0,96 | 1 | el globo carga |  | — |
| 4 | La portada consulta /api/salud | 0,236 | 0,991 | la API responde |  | — |
| 5 | Por dónde entra | 0,114 | 1 | llega a la portada |  | — |
| 6 | Portada | 0,85 | 1 | ve la caja de consulta |  | — |
| 7 | Caja de consulta | 0,491 | 1 | escribe su consulta |  | — |
| 8 | Enviar la consulta | 0,028 | 0,753 | toca «Investigar» o envía con Enter |  | — |
| 9 | POST /api/investigar | 0,263 | 0,97 | la API acepta la consulta |  | — |
| 10 | Clasificar la pregunta | 0,293 | 0,904 | la pregunta está dentro del alcance |  | — |
| 11 | ¿Viene el lugar? | 0,423 | 1 | el lugar viene en su campo |  | — |
| 12 | Ubicar el lugar (Nominatim) | 0,948 | 0,0754 | el lugar es ambiguo: aclaración con opciones ↳ *Pregunta «¿Dónde?» o da opciones cerradas; quien no calza con ninguna opción no tiene dónde escribir otra.* | R10: `hif/zona/investigar.py:314-319`, `hif/zona/clasificar.py:68` | sí/sí/en parte/en parte |
| 13 | Aclaración con opciones | 0,47 | 0,856 | elige una opción ↳ *Pregunta «¿Dónde?» o da opciones cerradas; quien no calza con ninguna opción no tiene dónde escribir otra.* | R10: `hif/zona/investigar.py:314-319`, `hif/zona/clasificar.py:68` | sí/sí/en parte/en parte |
| 14 | La investigación | 0,764 | 0,287 | espera más de 40 s y llega el reporte ↳ *Ve los pasos avanzar, pero no cuánto falta.* | R16: `hif/zona/investigar.py:355-358`, `hif/zona/llm.py:148` | sí/en parte/sí/en parte |
| 15 | El reporte | 0,008 | 0,736 | ve el reporte |  | — |

#### U09 · Se va por una fricción del código · P(camino) = 0,307

| # | Estado | Sorteo | P | Acción | Regla y evidencia | CW |
|---|---|---|---|---|---|---|
| 1 | Llegada | 0,189 | 1 | abre la portada |  | — |
| 2 | Pantalla de carga | 0,699 | 1 | la portada aparece |  | — |
| 3 | El código del globo | 0,333 | 1 | el globo carga |  | — |
| 4 | La portada consulta /api/salud | 0,805 | 0,991 | la API responde |  | — |
| 5 | Por dónde entra | 0,382 | 1 | llega a la portada |  | — |
| 6 | Portada | 0,167 | 1 | ve la caja de consulta |  | — |
| 7 | Caja de consulta | 0,173 | 1 | escribe su consulta |  | — |
| 8 | Enviar la consulta | 0,807 | 0,882 | toca «Investigar» o envía con Enter |  | — |
| 9 | POST /api/investigar | 0,81 | 0,97 | la API acepta la consulta |  | — |
| 10 | Clasificar la pregunta | 0,419 | 0,904 | la pregunta está dentro del alcance |  | — |
| 11 | ¿Viene el lugar? | 0,296 | 0,892 | la clasificación saca el lugar del texto |  | — |
| 12 | Ubicar el lugar (Nominatim) | 0,484 | 1 | «puede estar en cualquier parte de Chile» ↳ *El error da un ejemplo de cómo escribirlo, pero hay que reescribir y enviar de nuevo.* | R11: `hif/zona/recolectar.py:336-338` | sí/sí/sí/en parte |
| 13 | Reescribir el lugar | 0,622 | 0,45 | no reescribe el lugar ↳ *El error da un ejemplo de cómo escribirlo, pero hay que reescribir y enviar de nuevo.* | R11: `hif/zona/recolectar.py:336-338` | sí/sí/sí/en parte |

#### U10 · Se va por una fricción del código · P(camino) = 0,00158

| # | Estado | Sorteo | P | Acción | Regla y evidencia | CW |
|---|---|---|---|---|---|---|
| 1 | Llegada | 0,855 | 1 | abre la portada |  | — |
| 2 | Pantalla de carga | 0,765 | 0,734 | espera la pantalla de carga ↳ *Solo ve el logo; nada dice cuánto falta ni que puede esperar.* | R2: `dashboard/src/carga.ts:6-8`, `dashboard/src/carga.ts:19-23` | sí/no/en parte/no |
| 3 | El código del globo | 0,952 | 1 | el globo carga |  | — |
| 4 | La portada consulta /api/salud | 0,916 | 0,991 | la API responde |  | — |
| 5 | Por dónde entra | 0,12 | 1 | llega a la portada |  | — |
| 6 | Portada | 0,625 | 1 | ve la portada con AnIA |  | — |
| 7 | Portada con AnIA | 0,213 | 0,958 | le escribe (o le habla) a AnIA |  | — |
| 8 | Conversación con AnIA | 0,958 | 0,062 | la conversación con AnIA no se abre ↳ *Hay salida, pero no dice por qué falló y la búsqueda directa pierde el lugar si no va en el texto.* | R6: `dashboard/src/api.ts:83-86`, `dashboard/src/api.ts:89-92` | sí/sí/en parte/en parte |
| 9 | AnIA en error | 0,378 | 0,61 | toca «Buscar sin el agente» ↳ *Hay salida, pero no dice por qué falló y la búsqueda directa pierde el lugar si no va en el texto.* | R6: `dashboard/src/api.ts:83-86`, `dashboard/src/api.ts:89-92` | sí/sí/en parte/en parte |
| 10 | POST /api/investigar | 0,569 | 0,97 | la API acepta la consulta |  | — |
| 11 | Clasificar la pregunta | 0,984 | 0,0618 | «Fuera de alcance»: se va ↳ *No recibe el reporte de su comuna aunque el lugar estaba bien escrito.* | R14: `hif/zona/investigar.py:310-313`, `hif/zona/investigar.py:47-49` | sí/sí/en parte/no |

#### U11 · Se va por una fricción del código · P(camino) = 0,266

| # | Estado | Sorteo | P | Acción | Regla y evidencia | CW |
|---|---|---|---|---|---|---|
| 1 | Llegada | 0,602 | 1 | abre la portada |  | — |
| 2 | Pantalla de carga | 0,164 | 0,266 | mira el logo hasta 15 s y se va ↳ *Solo ve el logo; nada dice cuánto falta ni que puede esperar.* | R2: `dashboard/src/carga.ts:6-8`, `dashboard/src/carga.ts:19-23` | sí/no/en parte/no |

#### U12 · Obtiene el reporte sin fricción · P(camino) = 0,265

| # | Estado | Sorteo | P | Acción | Regla y evidencia | CW |
|---|---|---|---|---|---|---|
| 1 | Llegada | 0,714 | 1 | abre la portada |  | — |
| 2 | Pantalla de carga | 0,558 | 1 | la portada aparece |  | — |
| 3 | El código del globo | 0,874 | 1 | el globo carga |  | — |
| 4 | La portada consulta /api/salud | 0,176 | 0,991 | la API responde |  | — |
| 5 | Por dónde entra | 0,126 | 0,93 | el enlace con lugar y pregunta corre la consulta solo |  | — |
| 6 | POST /api/investigar | 0,458 | 0,97 | la API acepta la consulta |  | — |
| 7 | Clasificar la pregunta | 0,219 | 0,904 | la pregunta está dentro del alcance |  | — |
| 8 | ¿Viene el lugar? | 0,277 | 1 | el lugar viene en su campo |  | — |
| 9 | Ubicar el lugar (Nominatim) | 0,535 | 0,766 | ubica la dirección |  | — |
| 10 | ¿Hay precarga para el lugar? | 0,985 | 1 | hay precarga para su comuna |  | — |
| 11 | La investigación | 0,312 | 0,581 | la investigación termina |  | — |
| 12 | El reporte | 0,098 | 0,736 | ve el reporte |  | — |

#### U13 · Se va por una fricción del código · P(camino) = 1

| # | Estado | Sorteo | P | Acción | Regla y evidencia | CW |
|---|---|---|---|---|---|---|
| 1 | Llegada | 0,291 | 1 | sin JavaScript solo ve la pantalla de carga ↳ *No ve ninguna caja ni texto que le diga qué pasa.* | R1: `dashboard/index.html:91-92` | no/no/no/no |

#### U14 · Se va por una fricción del código · P(camino) = 0,0079

| # | Estado | Sorteo | P | Acción | Regla y evidencia | CW |
|---|---|---|---|---|---|---|
| 1 | Llegada | 0,792 | 1 | abre la portada |  | — |
| 2 | Pantalla de carga | 0,526 | 1 | la portada aparece |  | — |
| 3 | El código del globo | 0,089 | 1 | el globo carga |  | — |
| 4 | La portada consulta /api/salud | 0,671 | 0,991 | la API responde |  | — |
| 5 | Por dónde entra | 0,961 | 0,07 | el enlace trae solo una parte y queda escrita en la caja |  | — |
| 6 | Caja de consulta | 0,162 | 0,538 | escribe solo su comuna, ve el botón apagado y agrega una pregunta ↳ *El campo del lugar dice «(opcional)» pero nada dice que la pregunta es obligatoria.* | R4: `dashboard/src/componentes/Inicio.tsx:116`, `dashboard/src/componentes/Inicio.tsx:146` | sí/en parte/no/no |
| 7 | Enviar la consulta | 0,32 | 0,844 | toca «Investigar» o envía con Enter |  | — |
| 8 | POST /api/investigar | 0,011 | 0,97 | la API acepta la consulta |  | — |
| 9 | Clasificar la pregunta | 0,565 | 0,904 | la pregunta está dentro del alcance |  | — |
| 10 | ¿Viene el lugar? | 0,558 | 1 | el lugar viene en su campo |  | — |
| 11 | Ubicar el lugar (Nominatim) | 0,875 | 1 | «puede estar en cualquier parte de Chile» ↳ *El error da un ejemplo de cómo escribirlo, pero hay que reescribir y enviar de nuevo.* | R11: `hif/zona/recolectar.py:336-338` | sí/sí/sí/en parte |
| 12 | Reescribir el lugar | 0,279 | 0,493 | reescribe el lugar y envía ↳ *El error da un ejemplo de cómo escribirlo, pero hay que reescribir y enviar de nuevo.* | R11: `hif/zona/recolectar.py:336-338` | sí/sí/sí/en parte |
| 13 | La investigación | 0,073 | 0,581 | la investigación termina |  | — |
| 14 | El reporte | 0,851 | 1 | la pantalla se cae al montar «Toma acción» y no ve el reporte ↳ *El reporte no llega a verse: la app se cae al montarlo.* | R25: `dashboard/src/componentes/Actuar.tsx:35`, `dashboard/src/componentes/Guia.tsx:6` | sí/no/no/no |

#### U15 · Se va por una fricción del código · P(camino) = 0,0382

| # | Estado | Sorteo | P | Acción | Regla y evidencia | CW |
|---|---|---|---|---|---|---|
| 1 | Llegada | 0,654 | 1 | abre la portada |  | — |
| 2 | Pantalla de carga | 0,735 | 1 | la portada aparece |  | — |
| 3 | El código del globo | 0,914 | 1 | el globo carga |  | — |
| 4 | La portada consulta /api/salud | 0,182 | 0,991 | la API responde |  | — |
| 5 | Por dónde entra | 0,857 | 1 | toca «Volver al chat» |  | — |
| 6 | Portada | 0,301 | 1 | ve la portada con AnIA |  | — |
| 7 | Portada con AnIA | 0,385 | 0,958 | le escribe (o le habla) a AnIA |  | — |
| 8 | Conversación con AnIA | 0,064 | 0,673 | AnIA lanza la investigación |  | — |
| 9 | POST /api/investigar | 0,644 | 0,97 | la API acepta la consulta |  | — |
| 10 | Clasificar la pregunta | 0,182 | 0,904 | la pregunta está dentro del alcance |  | — |
| 11 | ¿Viene el lugar? | 0,401 | 1 | el lugar viene en su campo |  | — |
| 12 | Ubicar el lugar (Nominatim) | 0,832 | 0,214 | «No encontramos la dirección en Chile» ↳ *Sugiere «calle y número, o la comuna», sin proponer lugares parecidos.* | R12: `hif/zona/recolectar.py:197-198`, `hif/zona/investigar.py:326-330` | sí/sí/en parte/en parte |
| 13 | Reescribir el lugar | 0,085 | 0,55 | reescribe el lugar y envía ↳ *Sugiere «calle y número, o la comuna», sin proponer lugares parecidos.* | R12: `hif/zona/recolectar.py:197-198`, `hif/zona/investigar.py:326-330` | sí/sí/en parte/en parte |
| 14 | La investigación | 0,131 | 0,581 | la investigación termina |  | — |
| 15 | El reporte | 0,383 | 1 | la pantalla se cae al montar «Toma acción» y no ve el reporte ↳ *El reporte no llega a verse: la app se cae al montarlo.* | R25: `dashboard/src/componentes/Actuar.tsx:35`, `dashboard/src/componentes/Guia.tsx:6` | sí/no/no/no |

#### U16 · Se va por una fricción del código · P(camino) = 0,151

| # | Estado | Sorteo | P | Acción | Regla y evidencia | CW |
|---|---|---|---|---|---|---|
| 1 | Llegada | 0,222 | 1 | abre la portada |  | — |
| 2 | Pantalla de carga | 0,916 | 1 | la portada aparece |  | — |
| 3 | El código del globo | 0,141 | 1 | el globo carga |  | — |
| 4 | La portada consulta /api/salud | 0,276 | 0,991 | la API responde |  | — |
| 5 | Por dónde entra | 0,247 | 0,33 | queda en modo mapa sin caja ni «Volver al chat», y logra volver ↳ *No ve la caja ni un botón para volver a ella.* | R20: `dashboard/src/App.tsx:116`, `dashboard/src/App.tsx:209` | sí/no/no/no |
| 6 | Portada | 0,848 | 1 | ve la caja de consulta |  | — |
| 7 | Caja de consulta | 0,888 | 0,462 | escribe solo su comuna, ve el botón apagado y se va ↳ *El campo del lugar dice «(opcional)» pero nada dice que la pregunta es obligatoria.* | R4: `dashboard/src/componentes/Inicio.tsx:116`, `dashboard/src/componentes/Inicio.tsx:146` | sí/en parte/no/no |

#### U17 · Se va por una fricción del código · P(camino) = 1

| # | Estado | Sorteo | P | Acción | Regla y evidencia | CW |
|---|---|---|---|---|---|---|
| 1 | Llegada | 0,107 | 1 | sin JavaScript solo ve la pantalla de carga ↳ *No ve ninguna caja ni texto que le diga qué pasa.* | R1: `dashboard/index.html:91-92` | no/no/no/no |

#### U18 · Se va por una fricción del código · P(camino) = 0,177

| # | Estado | Sorteo | P | Acción | Regla y evidencia | CW |
|---|---|---|---|---|---|---|
| 1 | Llegada | 0,726 | 1 | abre la portada |  | — |
| 2 | Pantalla de carga | 0,206 | 1 | la portada aparece |  | — |
| 3 | El código del globo | 0,042 | 0,4 | la página queda en blanco y recarga ↳ *La página queda en blanco, sin mensaje.* | R24: `dashboard/src/App.tsx:46`, `dashboard/src/App.tsx:404` | sí/no/no/no |
| 4 | La portada consulta /api/salud | 0,836 | 0,991 | la API responde |  | — |
| 5 | Por dónde entra | 0,256 | 0,93 | el enlace con lugar y pregunta corre la consulta solo |  | — |
| 6 | POST /api/investigar | 0,452 | 0,97 | la API acepta la consulta |  | — |
| 7 | Clasificar la pregunta | 0,703 | 0,904 | la pregunta está dentro del alcance |  | — |
| 8 | ¿Viene el lugar? | 0,93 | 1 | el lugar viene en su campo |  | — |
| 9 | Ubicar el lugar (Nominatim) | 0,576 | 0,844 | ubica la comuna |  | — |
| 10 | ¿Hay precarga para el lugar? | 0,109 | 1 | «Este sitio responde solo sobre las comunas que ya tenemos cargadas» ↳ *Le dicen que el sitio solo responde sobre las comunas cargadas, aunque su comuna sí lo está.* | R22: `hif/zona/investigar.py:334-338`, `hif/zona/lentes.py:44` | sí/sí/en parte/no |
| 11 | Reescribir el lugar | 0,477 | 0,65 | no reescribe el lugar ↳ *Le dicen que el sitio solo responde sobre las comunas cargadas, aunque su comuna sí lo está.* | R22: `hif/zona/investigar.py:334-338`, `hif/zona/lentes.py:44` | sí/sí/en parte/no |

#### U19 · Se va por una fricción del código · P(camino) = 1

| # | Estado | Sorteo | P | Acción | Regla y evidencia | CW |
|---|---|---|---|---|---|---|
| 1 | Llegada | 0,271 | 1 | sin JavaScript solo ve la pantalla de carga ↳ *No ve ninguna caja ni texto que le diga qué pasa.* | R1: `dashboard/index.html:91-92` | no/no/no/no |

#### U20 · Se va por una fricción del código · P(camino) = 0,6

| # | Estado | Sorteo | P | Acción | Regla y evidencia | CW |
|---|---|---|---|---|---|---|
| 1 | Llegada | 0,937 | 1 | abre la portada |  | — |
| 2 | Pantalla de carga | 0,44 | 1 | la portada aparece |  | — |
| 3 | El código del globo | 0,922 | 0,6 | la página queda en blanco y se va ↳ *La página queda en blanco, sin mensaje.* | R24: `dashboard/src/App.tsx:46`, `dashboard/src/App.tsx:404` | sí/no/no/no |

#### U21 · Se va por una fricción del código · P(camino) = 0,6

| # | Estado | Sorteo | P | Acción | Regla y evidencia | CW |
|---|---|---|---|---|---|---|
| 1 | Llegada | 0,263 | 1 | abre la portada |  | — |
| 2 | Pantalla de carga | 0,767 | 1 | la portada aparece |  | — |
| 3 | El código del globo | 0,464 | 0,6 | la página queda en blanco y se va ↳ *La página queda en blanco, sin mensaje.* | R24: `dashboard/src/App.tsx:46`, `dashboard/src/App.tsx:404` | sí/no/no/no |

#### U22 · Se va por una fricción del código · P(camino) = 0,359

| # | Estado | Sorteo | P | Acción | Regla y evidencia | CW |
|---|---|---|---|---|---|---|
| 1 | Llegada | 0,951 | 1 | abre la portada |  | — |
| 2 | Pantalla de carga | 0,748 | 1 | la portada aparece |  | — |
| 3 | El código del globo | 0,848 | 1 | el globo carga |  | — |
| 4 | La portada consulta /api/salud | 0,33 | 0,991 | la API responde |  | — |
| 5 | Por dónde entra | 0,24 | 0,93 | el enlace con lugar y pregunta corre la consulta solo |  | — |
| 6 | POST /api/investigar | 0,696 | 0,97 | la API acepta la consulta |  | — |
| 7 | Clasificar la pregunta | 0,342 | 0,904 | la pregunta está dentro del alcance |  | — |
| 8 | ¿Viene el lugar? | 0,793 | 1 | el lugar viene en su campo |  | — |
| 9 | Ubicar el lugar (Nominatim) | 0,326 | 0,766 | ubica la dirección |  | — |
| 10 | ¿Hay precarga para el lugar? | 0,864 | 1 | hay precarga para su comuna |  | — |
| 11 | La investigación | 0,418 | 0,581 | la investigación termina |  | — |
| 12 | El reporte | 0,761 | 1 | la pantalla se cae al montar «Toma acción» y no ve el reporte ↳ *El reporte no llega a verse: la app se cae al montarlo.* | R25: `dashboard/src/componentes/Actuar.tsx:35`, `dashboard/src/componentes/Guia.tsx:6` | sí/no/no/no |

#### U23 · Se va por una fricción del código · P(camino) = 0,266

| # | Estado | Sorteo | P | Acción | Regla y evidencia | CW |
|---|---|---|---|---|---|---|
| 1 | Llegada | 0,515 | 1 | abre la portada |  | — |
| 2 | Pantalla de carga | 0,161 | 0,266 | mira el logo hasta 15 s y se va ↳ *Solo ve el logo; nada dice cuánto falta ni que puede esperar.* | R2: `dashboard/src/carga.ts:6-8`, `dashboard/src/carga.ts:19-23` | sí/no/en parte/no |

#### U24 · Se va por una fricción del código · P(camino) = 0,6

| # | Estado | Sorteo | P | Acción | Regla y evidencia | CW |
|---|---|---|---|---|---|---|
| 1 | Llegada | 0,007 | 1 | abre la portada |  | — |
| 2 | Pantalla de carga | 0,982 | 1 | la portada aparece |  | — |
| 3 | El código del globo | 0,445 | 0,6 | la página queda en blanco y se va ↳ *La página queda en blanco, sin mensaje.* | R24: `dashboard/src/App.tsx:46`, `dashboard/src/App.tsx:404` | sí/no/no/no |

#### U25 · Se va por una fricción del código · P(camino) = 0,6

| # | Estado | Sorteo | P | Acción | Regla y evidencia | CW |
|---|---|---|---|---|---|---|
| 1 | Llegada | 0,029 | 1 | abre la portada |  | — |
| 2 | Pantalla de carga | 0,051 | 1 | la portada aparece |  | — |
| 3 | El código del globo | 0,493 | 0,6 | la página queda en blanco y se va ↳ *La página queda en blanco, sin mensaje.* | R24: `dashboard/src/App.tsx:46`, `dashboard/src/App.tsx:404` | sí/no/no/no |

#### U26 · Obtiene el reporte después de una fricción · P(camino) = 0,0975

| # | Estado | Sorteo | P | Acción | Regla y evidencia | CW |
|---|---|---|---|---|---|---|
| 1 | Llegada | 0,547 | 1 | abre la portada |  | — |
| 2 | Pantalla de carga | 0,559 | 1 | la portada aparece |  | — |
| 3 | El código del globo | 0,801 | 1 | el globo carga |  | — |
| 4 | La portada consulta /api/salud | 0,477 | 0,991 | la API responde |  | — |
| 5 | Por dónde entra | 0,077 | 1 | toca «Volver al chat» |  | — |
| 6 | Portada | 0,971 | 1 | ve la caja de consulta |  | — |
| 7 | Caja de consulta | 0,66 | 1 | escribe su consulta |  | — |
| 8 | Enviar la consulta | 0,35 | 0,751 | toca «Investigar» o envía con Enter |  | — |
| 9 | POST /api/investigar | 0,746 | 0,97 | la API acepta la consulta |  | — |
| 10 | Clasificar la pregunta | 0,666 | 0,904 | la pregunta está dentro del alcance |  | — |
| 11 | ¿Viene el lugar? | 0,302 | 1 | el lugar viene en su campo |  | — |
| 12 | Ubicar el lugar (Nominatim) | 0,687 | 1 | «puede estar en cualquier parte de Chile» ↳ *El error da un ejemplo de cómo escribirlo, pero hay que reescribir y enviar de nuevo.* | R11: `hif/zona/recolectar.py:336-338` | sí/sí/sí/en parte |
| 13 | Reescribir el lugar | 0,167 | 0,35 | reescribe el lugar y envía ↳ *El error da un ejemplo de cómo escribirlo, pero hay que reescribir y enviar de nuevo.* | R11: `hif/zona/recolectar.py:336-338` | sí/sí/sí/en parte |
| 14 | La investigación | 0,051 | 0,581 | la investigación termina |  | — |
| 15 | El reporte | 0,578 | 0,736 | ve el reporte |  | — |

#### U27 · Se va por una fricción del código · P(camino) = 1

| # | Estado | Sorteo | P | Acción | Regla y evidencia | CW |
|---|---|---|---|---|---|---|
| 1 | Llegada | 0,039 | 1 | sin JavaScript solo ve la pantalla de carga ↳ *No ve ninguna caja ni texto que le diga qué pasa.* | R1: `dashboard/index.html:91-92` | no/no/no/no |

#### U28 · Ve el reporte en el globo 3D después de una fricción · P(camino) = 0,214

| # | Estado | Sorteo | P | Acción | Regla y evidencia | CW |
|---|---|---|---|---|---|---|
| 1 | Llegada | 0,169 | 1 | abre la portada |  | — |
| 2 | Pantalla de carga | 0,736 | 0,734 | espera la pantalla de carga ↳ *Solo ve el logo; nada dice cuánto falta ni que puede esperar.* | R2: `dashboard/src/carga.ts:6-8`, `dashboard/src/carga.ts:19-23` | sí/no/en parte/no |
| 3 | El código del globo | 0,198 | 1 | el globo carga |  | — |
| 4 | La portada consulta /api/salud | 0,873 | 0,991 | la API responde |  | — |
| 5 | Por dónde entra | 0,922 | 0,93 | el enlace con lugar y pregunta corre la consulta solo |  | — |
| 6 | POST /api/investigar | 0,471 | 0,97 | la API acepta la consulta |  | — |
| 7 | Clasificar la pregunta | 0,23 | 0,904 | la pregunta está dentro del alcance |  | — |
| 8 | ¿Viene el lugar? | 0,509 | 1 | el lugar viene en su campo |  | — |
| 9 | Ubicar el lugar (Nominatim) | 0,792 | 0,844 | ubica la comuna |  | — |
| 10 | ¿Hay precarga para el lugar? | 0,734 | 1 | hay precarga para su comuna |  | — |
| 11 | La investigación | 0,474 | 0,581 | la investigación termina |  | — |
| 12 | El reporte | 0,418 | 0,736 | ve el reporte y el lugar en el globo |  | — |

#### U29 · Obtiene un reporte incompleto o sin «En simple» · P(camino) = 0,00225

| # | Estado | Sorteo | P | Acción | Regla y evidencia | CW |
|---|---|---|---|---|---|---|
| 1 | Llegada | 0,193 | 1 | abre la portada |  | — |
| 2 | Pantalla de carga | 0,748 | 1 | la portada aparece |  | — |
| 3 | El código del globo | 0,938 | 1 | el globo carga |  | — |
| 4 | La portada consulta /api/salud | 0,155 | 0,991 | la API responde |  | — |
| 5 | Por dónde entra | 0,772 | 0,93 | el enlace con lugar y pregunta corre la consulta solo |  | — |
| 6 | POST /api/investigar | 0,241 | 0,97 | la API acepta la consulta |  | — |
| 7 | Clasificar la pregunta | 0,358 | 0,904 | la pregunta está dentro del alcance |  | — |
| 8 | ¿Viene el lugar? | 0,893 | 1 | el lugar viene en su campo |  | — |
| 9 | Ubicar el lugar (Nominatim) | 0,953 | 0,0754 | el lugar es ambiguo: aclaración con opciones ↳ *Pregunta «¿Dónde?» o da opciones cerradas; quien no calza con ninguna opción no tiene dónde escribir otra.* | R10: `hif/zona/investigar.py:314-319`, `hif/zona/clasificar.py:68` | sí/sí/en parte/en parte |
| 10 | Aclaración con opciones | 0,808 | 0,856 | elige una opción ↳ *Pregunta «¿Dónde?» o da opciones cerradas; quien no calza con ninguna opción no tiene dónde escribir otra.* | R10: `hif/zona/investigar.py:314-319`, `hif/zona/clasificar.py:68` | sí/sí/en parte/en parte |
| 11 | La investigación | 0,705 | 0,287 | espera más de 40 s y llega el reporte ↳ *Ve los pasos avanzar, pero no cuánto falta.* | R16: `hif/zona/investigar.py:355-358`, `hif/zona/llm.py:148` | sí/en parte/sí/en parte |
| 12 | El reporte | 0,827 | 0,15 | una fuente no respondió y el reporte sale incompleto ↳ *El recorrido lo dice, pero el reporte queda incompleto.* | R17: `hif/zona/investigar.py:361-366`, `dashboard/src/componentes/Recorrido.tsx:40` | sí/sí/sí/en parte |

#### U30 · Se va por una fricción del código · P(camino) = 0,6

| # | Estado | Sorteo | P | Acción | Regla y evidencia | CW |
|---|---|---|---|---|---|---|
| 1 | Llegada | 0,331 | 1 | abre la portada |  | — |
| 2 | Pantalla de carga | 0,797 | 1 | la portada aparece |  | — |
| 3 | El código del globo | 0,693 | 0,6 | la página queda en blanco y se va ↳ *La página queda en blanco, sin mensaje.* | R24: `dashboard/src/App.tsx:46`, `dashboard/src/App.tsx:404` | sí/no/no/no |

#### U31 · Ve el reporte en el globo 3D después de una fricción · P(camino) = 0,0831

| # | Estado | Sorteo | P | Acción | Regla y evidencia | CW |
|---|---|---|---|---|---|---|
| 1 | Llegada | 0,286 | 1 | abre la portada |  | — |
| 2 | Pantalla de carga | 0,699 | 1 | la portada aparece |  | — |
| 3 | El código del globo | 0,054 | 1 | el globo carga |  | — |
| 4 | La portada consulta /api/salud | 0,516 | 0,991 | la API responde |  | — |
| 5 | Por dónde entra | 0,495 | 1 | toca «Volver al chat» |  | — |
| 6 | Portada | 0,593 | 1 | ve la caja de consulta |  | — |
| 7 | Caja de consulta | 0,414 | 0,538 | escribe solo su comuna, ve el botón apagado y agrega una pregunta ↳ *El campo del lugar dice «(opcional)» pero nada dice que la pregunta es obligatoria.* | R4: `dashboard/src/componentes/Inicio.tsx:116`, `dashboard/src/componentes/Inicio.tsx:146` | sí/en parte/no/no |
| 8 | Enviar la consulta | 0,246 | 0,845 | toca «Investigar» o envía con Enter |  | — |
| 9 | POST /api/investigar | 0,044 | 0,97 | la API acepta la consulta |  | — |
| 10 | Clasificar la pregunta | 0,218 | 0,904 | la pregunta está dentro del alcance |  | — |
| 11 | ¿Viene el lugar? | 0,54 | 1 | el lugar viene en su campo |  | — |
| 12 | Ubicar el lugar (Nominatim) | 0,074 | 1 | «puede estar en cualquier parte de Chile» ↳ *El error da un ejemplo de cómo escribirlo, pero hay que reescribir y enviar de nuevo.* | R11: `hif/zona/recolectar.py:336-338` | sí/sí/sí/en parte |
| 13 | Reescribir el lugar | 0,182 | 0,493 | reescribe el lugar y envía ↳ *El error da un ejemplo de cómo escribirlo, pero hay que reescribir y enviar de nuevo.* | R11: `hif/zona/recolectar.py:336-338` | sí/sí/sí/en parte |
| 14 | La investigación | 0,235 | 0,581 | la investigación termina |  | — |
| 15 | El reporte | 0,003 | 0,736 | ve el reporte y el lugar en el globo |  | — |

#### U32 · Se va por una fricción del código · P(camino) = 1

| # | Estado | Sorteo | P | Acción | Regla y evidencia | CW |
|---|---|---|---|---|---|---|
| 1 | Llegada | 0,491 | 1 | sin JavaScript solo ve la pantalla de carga ↳ *No ve ninguna caja ni texto que le diga qué pasa.* | R1: `dashboard/index.html:91-92` | no/no/no/no |

#### U33 · Obtiene el reporte, pero el globo 3D no abre · P(camino) = 0,16

| # | Estado | Sorteo | P | Acción | Regla y evidencia | CW |
|---|---|---|---|---|---|---|
| 1 | Llegada | 0,907 | 1 | abre la portada |  | — |
| 2 | Pantalla de carga | 0,775 | 1 | la portada aparece |  | — |
| 3 | El código del globo | 0,788 | 1 | el globo carga |  | — |
| 4 | La portada consulta /api/salud | 0,227 | 0,991 | la API responde |  | — |
| 5 | Por dónde entra | 0,314 | 1 | toca «Volver al chat» |  | — |
| 6 | Portada | 0,495 | 1 | ve la portada con AnIA |  | — |
| 7 | Portada con AnIA | 0,949 | 0,958 | le escribe (o le habla) a AnIA |  | — |
| 8 | Conversación con AnIA | 0,427 | 0,673 | AnIA lanza la investigación |  | — |
| 9 | POST /api/investigar | 0,862 | 0,97 | la API acepta la consulta |  | — |
| 10 | Clasificar la pregunta | 0,882 | 0,904 | la pregunta está dentro del alcance |  | — |
| 11 | ¿Viene el lugar? | 0,442 | 1 | el lugar viene en su campo |  | — |
| 12 | Ubicar el lugar (Nominatim) | 0,462 | 1 | «puede estar en cualquier parte de Chile» ↳ *El error da un ejemplo de cómo escribirlo, pero hay que reescribir y enviar de nuevo.* | R11: `hif/zona/recolectar.py:336-338` | sí/sí/sí/en parte |
| 13 | Reescribir el lugar | 0,067 | 0,493 | reescribe el lugar y envía ↳ *El error da un ejemplo de cómo escribirlo, pero hay que reescribir y enviar de nuevo.* | R11: `hif/zona/recolectar.py:336-338` | sí/sí/sí/en parte |
| 14 | La investigación | 0,168 | 0,581 | la investigación termina |  | — |
| 15 | El reporte | 0,251 | 1 | ve el reporte, pero el globo se detiene con un error de WebGL ↳ *Ve un cuadro de error técnico sobre el mapa.* | R27: `dashboard/src/globo/Globo.tsx:209` | sí/sí/no/no |

## Anexo C: trazas forzadas

Por cada arco que las trazas sorteadas no recorrieron, el camino más probable que pasa por él (F15).

| Arco que faltaba | Usuario | P(camino) | Desenlace | Camino |
|---|---|---|---|---|
| aclaracion: vuelve a enviar con el lugar | U21 | 0,079 | Se va por una fricción del código | la portada aparece → la página queda en blanco y recarga → la API responde → llega a la portada → ve la caja de consulta → escribe su consulta → toca «Investigar» o envía con Enter → la API acepta la consulta → la pregunta está dentro del alcance → no escribió ningún lugar: «¿Dónde?» → vuelve a enviar con el lugar → «puede estar en cualquier parte de Chile» → no reescribe el lugar |
| agente: el micrófono no abre y le escribe | U04 | 0,0068 | Se va por una fricción del código | la portada aparece → el globo carga → la API responde → llega a la portada → ve la portada con AnIA → el micrófono no abre y le escribe → AnIA conversa pero no lanza la investigación, y se va |
| agente: el micrófono no abre y se va | U04 | 0,016 | Se va por una fricción del código | la portada aparece → el globo carga → la API responde → llega a la portada → ve la portada con AnIA → el micrófono no abre y se va |
| alcance: «Fuera de alcance»: reformula la pregunta | U26 | 0,016 | Se va por una fricción del código | la portada aparece → el globo carga → la API responde → toca «Volver al chat» → ve la caja de consulta → escribe su consulta → toca «Investigar» o envía con Enter → la API acepta la consulta → «Fuera de alcance»: reformula la pregunta → el lugar viene en su campo → «puede estar en cualquier parte de Chile» → no reescribe el lugar |
| boton: no da con cómo enviar y se va | U26 | 0,25 | Se va sin lograrlo, sin una fricción del código | la portada aparece → el globo carga → la API responde → toca «Volver al chat» → ve la caja de consulta → escribe su consulta → no da con cómo enviar y se va |
| caja: toca el campo del lugar, la página se amplía y la achica | U28 | 0,023 | Se va por una fricción del código | espera la pantalla de carga → el globo carga → la API responde → el enlace trae solo una parte y queda escrita en la caja → toca el campo del lugar, la página se amplía y la achica → escribe solo su comuna, ve el botón apagado y se va |
| caja: toca el campo del lugar, la página se amplía y se va | U28 | 0,0015 | Se va por una fricción del código | espera la pantalla de carga → el globo carga → la API responde → el enlace trae solo una parte y queda escrita en la caja → toca el campo del lugar, la página se amplía y se va |
| directo_agente: no ve cómo seguir y se va | U06 | 0,036 | Se va por una fricción del código | la portada aparece → el globo carga → la API responde → llega a la portada → ve la portada con AnIA → le escribe (o le habla) a AnIA → la conversación con AnIA no se abre → no ve cómo seguir y se va |
| entrada: el enlace trae solo una parte y la portada con AnIA lo ignora | U12 | 0,018 | Se va por una fricción del código | la portada aparece → el globo carga → la API responde → el enlace trae solo una parte y la portada con AnIA lo ignora → le escribe (o le habla) a AnIA → AnIA conversa pero no lanza la investigación, y se va |
| entrada: queda en modo mapa sin caja ni «Volver al chat», y se va | U16 | 0,66 | Se va por una fricción del código | la portada aparece → el globo carga → la API responde → queda en modo mapa sin caja ni «Volver al chat», y se va |
| envio: 429: «Hiciste muchas consultas seguidas» | U12 | 0,0059 | Se va por una fricción del código | la portada aparece → el globo carga → la API responde → el enlace con lugar y pregunta corre la consulta solo → 429: «Hiciste muchas consultas seguidas» → no espera y se va |
| envio: 502: «El servidor no respondió» | U12 | 0,0066 | Se va por una fricción del código | la portada aparece → el globo carga → la API responde → el enlace con lugar y pregunta corre la consulta solo → 502: «El servidor no respondió» → no vuelve a intentar |
| geocodifica: OpenStreetMap no responde | U22 | 0,006 | Se va por una fricción del código | la portada aparece → el globo carga → la API responde → el enlace con lugar y pregunta corre la consulta solo → la API acepta la consulta → la pregunta está dentro del alcance → el lugar viene en su campo → OpenStreetMap no responde → vuelve a enviar → la investigación termina → la pantalla se cae al montar «Toma acción» y no ve el reporte |
| geocodifica: «No encontramos la comuna en Chile» | U08 | 0,026 | Se va por una fricción del código | la portada aparece → el globo carga → la API responde → llega a la portada → ve la caja de consulta → escribe su consulta → toca «Investigar» o envía con Enter → la API acepta la consulta → la pregunta está dentro del alcance → el lugar viene en su campo → «No encontramos la comuna en Chile» → no reescribe el lugar |
| investiga: espera más de 40 s y se va | U29 | 0,057 | Se va por una fricción del código | la portada aparece → el globo carga → la API responde → el enlace con lugar y pregunta corre la consulta solo → la API acepta la consulta → la pregunta está dentro del alcance → el lugar viene en su campo → ubica la comuna → hay precarga para su comuna → espera más de 40 s y se va |
| investiga: la investigación se corta antes de la ficha | U22 | 0,019 | Se va por una fricción del código | la portada aparece → el globo carga → la API responde → el enlace con lugar y pregunta corre la consulta solo → la API acepta la consulta → la pregunta está dentro del alcance → el lugar viene en su campo → ubica la dirección → hay precarga para su comuna → la investigación se corta antes de la ficha → vuelve a enviar y llega el reporte → la pantalla se cae al montar «Toma acción» y no ve el reporte |
| lugar: no escribió ningún lugar: «¿Dónde?» | U21 | 0,14 | Se va por una fricción del código | la portada aparece → la página queda en blanco y recarga → la API responde → llega a la portada → ve la caja de consulta → escribe su consulta → toca «Investigar» o envía con Enter → la API acepta la consulta → la pregunta está dentro del alcance → no escribió ningún lugar: «¿Dónde?» → no vuelve a enviar |
| nominatim_cae: no vuelve a intentar | U12 | 0,0058 | Se va por una fricción del código | la portada aparece → el globo carga → la API responde → el enlace con lugar y pregunta corre la consulta solo → la API acepta la consulta → la pregunta está dentro del alcance → el lugar viene en su campo → OpenStreetMap no responde → no vuelve a intentar |
| nominatim_cae: vuelve a enviar | U22 | 0,006 | Se va por una fricción del código | la portada aparece → el globo carga → la API responde → el enlace con lugar y pregunta corre la consulta solo → la API acepta la consulta → la pregunta está dentro del alcance → el lugar viene en su campo → OpenStreetMap no responde → vuelve a enviar → la investigación termina → la pantalla se cae al montar «Toma acción» y no ve el reporte |
| opciones: su lugar no está entre las opciones y se va | U29 | 0,0088 | Se va por una fricción del código | la portada aparece → el globo carga → la API responde → el enlace con lugar y pregunta corre la consulta solo → la API acepta la consulta → la pregunta está dentro del alcance → el lugar viene en su campo → el lugar es ambiguo: aclaración con opciones → su lugar no está entre las opciones y se va |
| portada: empezó a escribir en la caja, cambia a AnIA y lo vuelve a escribir | U23 | 0,11 | Se va por una fricción del código | espera la pantalla de carga → el globo carga → la API responde → toca «Volver al chat» → empezó a escribir en la caja, cambia a AnIA y lo vuelve a escribir → le escribe (o le habla) a AnIA → AnIA conversa pero no lanza la investigación, y se va |
| portada: empezó a escribir en la caja, cambia a AnIA y se va | U23 | 0,29 | Se va por una fricción del código | espera la pantalla de carga → el globo carga → la API responde → toca «Volver al chat» → empezó a escribir en la caja, cambia a AnIA y se va |
| reporte: el reporte sale sin «En simple» | U29 | 0,045 | Obtiene un reporte incompleto o sin «En simple» | la portada aparece → el globo carga → la API responde → el enlace con lugar y pregunta corre la consulta solo → la API acepta la consulta → la pregunta está dentro del alcance → el lugar viene en su campo → ubica la comuna → hay precarga para su comuna → la investigación termina → el reporte sale sin «En simple» |
| reporte: ve el reporte, pero el globo 3D no abre | U16 | 0,064 | Obtiene el reporte, pero el globo 3D no abre | la portada aparece → el globo carga → la API responde → queda en modo mapa sin caja ni «Volver al chat», y logra volver → ve la caja de consulta → escribe solo su comuna, ve el botón apagado y agrega una pregunta → toca «Investigar» o envía con Enter → la API acepta la consulta → la pregunta está dentro del alcance → el lugar viene en su campo → ubica la comuna → hay precarga para su comuna → la investigación termina → ve el reporte, pero el globo 3D no abre |
| salud: salud no responde | U03 | 0,0069 | Se va por una fricción del código | la portada aparece → el globo carga → /api/salud no responde → ve el botón apagado y «Corre pnpm dev», y se va |
| sin_api: ve el botón apagado y «Corre pnpm dev», y recarga | U16 | 0,0022 | Se va por una fricción del código | la portada aparece → el globo carga → /api/salud no responde → ve el botón apagado y «Corre pnpm dev», y recarga → queda en modo mapa sin caja ni «Volver al chat», y se va |
| sin_api: ve el botón apagado y «Corre pnpm dev», y se va | U03 | 0,0069 | Se va por una fricción del código | la portada aparece → el globo carga → /api/salud no responde → ve el botón apagado y «Corre pnpm dev», y se va |
| tras_502: no vuelve a intentar | U12 | 0,0066 | Se va por una fricción del código | la portada aparece → el globo carga → la API responde → el enlace con lugar y pregunta corre la consulta solo → 502: «El servidor no respondió» → no vuelve a intentar |
| tras_502: vuelve a enviar | U26 | 0,0055 | Se va por una fricción del código | la portada aparece → el globo carga → la API responde → toca «Volver al chat» → ve la caja de consulta → escribe su consulta → toca «Investigar» o envía con Enter → 502: «El servidor no respondió» → vuelve a enviar → la pregunta está dentro del alcance → el lugar viene en su campo → «puede estar en cualquier parte de Chile» → no reescribe el lugar |
| tras_corte: no vuelve a intentar | U29 | 0,012 | Se va por una fricción del código | la portada aparece → el globo carga → la API responde → el enlace con lugar y pregunta corre la consulta solo → la API acepta la consulta → la pregunta está dentro del alcance → el lugar viene en su campo → ubica la comuna → hay precarga para su comuna → la investigación se corta antes de la ficha → no vuelve a intentar |
| tras_corte: vuelve a enviar y llega el reporte | U22 | 0,019 | Se va por una fricción del código | la portada aparece → el globo carga → la API responde → el enlace con lugar y pregunta corre la consulta solo → la API acepta la consulta → la pregunta está dentro del alcance → el lugar viene en su campo → ubica la dirección → hay precarga para su comuna → la investigación se corta antes de la ficha → vuelve a enviar y llega el reporte → la pantalla se cae al montar «Toma acción» y no ve el reporte |
| tras_tope: espera unos minutos y vuelve a enviar | U26 | 0,0019 | Se va por una fricción del código | la portada aparece → el globo carga → la API responde → toca «Volver al chat» → ve la caja de consulta → escribe su consulta → toca «Investigar» o envía con Enter → 429: «Hiciste muchas consultas seguidas» → espera unos minutos y vuelve a enviar → la pregunta está dentro del alcance → el lugar viene en su campo → «puede estar en cualquier parte de Chile» → no reescribe el lugar |
| tras_tope: no espera y se va | U12 | 0,0059 | Se va por una fricción del código | la portada aparece → el globo carga → la API responde → el enlace con lugar y pregunta corre la consulta solo → 429: «Hiciste muchas consultas seguidas» → no espera y se va |
