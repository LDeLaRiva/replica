# Decisiones de arquitectura

Cada decisión dice qué se decidió, por qué, qué se descartó y qué
cuesta. El README las resume, y aquí está el detalle. Cada una lleva un
identificador que no se reutiliza. Si una decisión cambia, se marca como
reemplazada y la nueva recibe otro número.

## D-01 Responder solo con el texto de la ley, citando el artículo

- **Estado:** vigente
- **Contexto:** El modelo no se sabe la ley. Sin el texto, no entregó
  el artículo ni el inciso correctos del artículo 66 en ninguna de las
  corridas del Bloque 21, y con el texto los acertó en todas. En una
  consulta laboral, el detalle decide si a alguien le pagan.
- **Decisión:** El servicio recupera fragmentos de un corpus de once
  artículos del Código del Trabajo. El prompt pide responder solo con
  ellos y marcar cada afirmación con el número de su fragmento, y cada
  número se traduce al artículo en el campo `citas`. Si el contexto no
  alcanza, responde la frase de abstención del proyecto.
- **Alternativas descartadas:** Preguntarle al modelo sin contexto, que
  no se sabe la ley y deja una respuesta que nadie puede contrastar.
  Devolver el texto de los artículos sin reformularlo, que obliga a
  quien pregunta a encontrar y juntar varios artículos por su cuenta.
- **Costo:** Solo responde sobre los once artículos del corpus, y la
  respuesta depende de que la búsqueda traiga el artículo correcto y de
  que la cita lleve al artículo correcto. Lo declaran LIM-02 y LIM-09.
  El registro está en `docs/limites_bloque21.md`.

## D-02 Gemini 3.5 Flash-Lite como modelo

- **Estado:** vigente
- **Contexto:** El servicio atiende consultas reales, con presupuesto
  cero, y necesita un modelo que responda siempre y en un tiempo
  parecido de una consulta a otra.
- **Decisión:** El modelo es `gemini-3.5-flash-lite`, con el plan
  gratuito de la API de Gemini, a través de `langchain-google-genai`.
  `AI_MODEL` permite cambiarlo sin tocar el código.
- **Alternativas descartadas:** Gemini 3.1 Flash-Lite, más lento, con
  una latencia impredecible y que una vez explicó la ley de otro país.
  Gemini 3.6 Flash, con menos respuestas correctas y tokens de
  razonamiento que multiplican el costo real. Gemini 3.8 Flash, que no
  respondió en ningún intento. Gemini 4 Argon y la línea Pro, que no
  están en el plan gratuito.
- **Costo:** Depende de un proveedor externo y de su plan gratuito. Con
  ese plan, Google puede usar lo que recibe para mejorar sus productos,
  y los datos personales sin forma fija llegan a Google. Lo declara
  LIM-08. La comparación está en `docs/decision-arquitectura.md`.

## D-03 Búsqueda por significado, con el índice en un volumen

- **Estado:** vigente
- **Contexto:** Una pregunta laboral rara vez usa las palabras exactas
  del artículo, y construir el índice gasta llamadas a la API de
  Gemini.
- **Decisión:** La búsqueda usa un índice Chroma con los embeddings de
  Gemini, con fragmentos de tope y solape medidos y tres fragmentos por
  consulta. El índice se construye en la primera consulta y queda en el
  volumen `vectorstore`, que sobrevive al contenedor.
- **Alternativas descartadas:** Buscar por palabras clave, como el modo
  simulado, que necesita la palabra exacta y confunde el sentido de una
  palabra. Reconstruir el índice en cada arranque, que gastaría los
  embeddings cada vez. Montar una carpeta del equipo, que en Linux no
  es del usuario del contenedor y deja al servicio sin arrancar.
- **Costo:** La búsqueda necesita la clave, porque calcula el embedding
  de cada pregunta con Gemini, y la primera consulta tarda más. No sigue
  la referencia de un artículo a otro. Lo declara LIM-02. Las
  mediciones están en `docs/limites_bloque28.md`.

## D-04 Siete pasos alrededor del modelo, cinco de ellos controles

- **Estado:** vigente
- **Contexto:** Una instrucción en el prompt no obliga al modelo, y un
  solo filtro se puede evadir. La pregunta, los fragmentos y la
  respuesta pueden traer algo que no debe llegar a quien consulta.
- **Decisión:** Antes del modelo se quitan los datos personales con
  forma fija, un filtro revisa la pregunta y dos filtros revisan los
  fragmentos. Después, la salida se limpia y una revisión de respaldo
  cambia por la frase de abstención la respuesta que cita un artículo o
  una cifra que no está en los fragmentos. Los registros guardan el
  largo y la huella de la pregunta, nunca su texto.
- **Alternativas descartadas:** Confiar solo en las instrucciones del
  prompt, que el modelo no siempre sigue, como mostró la decisión de
  personalización del Bloque 30. Un solo filtro de entrada, que no ve
  una orden escondida en un fragmento del corpus.
- **Costo:** Los filtros leen palabras, y la revisión de respaldo no ve
  todo y puede bloquear una respuesta correcta. Lo declaran LIM-03,
  LIM-04, LIM-05, LIM-06 y LIM-07, con revisión manual en cada corrida
  con Gemini. El detalle está en `docs/limites_bloque43.md`.

## D-05 Un modo simulado en vez de un componente de respaldo

- **Estado:** vigente
- **Contexto:** Con Gemini, cada consulta gasta cuota, el texto cambia
  de una corrida a otra y nada funciona sin red ni clave. La ejecución
  de extremo a extremo y las demostraciones necesitan respuestas que se
  repitan.
- **Decisión:** `compose.simulado.yaml` enciende `DATOS_SIMULADOS` y
  deja vacía la clave dentro del contenedor. La búsqueda pasa a ser por
  palabras clave y el modelo copia cada fragmento con su cita. El resto
  de la solución es el real, y `/salud` dice `"modelo_activo":"simulado"`.
- **Alternativas descartadas:** El componente de respaldo de la
  plataforma, que reemplaza solo al modelo, cuando sin clave falla
  también la búsqueda, que usa los embeddings de Gemini. Responder
  siempre con Gemini en las pruebas, que gasta cuota, cambia entre
  corridas y falla sin red.
- **Costo:** El modo simulado muestra que la solución está armada, no
  que Gemini responda bien, y su búsqueda confunde el sentido de una
  palabra. Lo declara LIM-01. El detalle está en
  `docs/limites_bloque40.md` y `docs/limites_bloque41.md`.

## D-06 Dos contenedores, y la clave solo en la API

- **Estado:** vigente
- **Contexto:** La solución se entrega con una interfaz web de prueba,
  y esa página no debe tener acceso al modelo ni a la clave.
- **Decisión:** `api` e `interfaz` son dos servicios de `compose.yaml`.
  Compose le pasa a la API solo la clave, el modelo y el entorno, y a
  la interfaz solo la dirección de la API, a la que llama por la red
  interna. La interfaz arranca cuando la API está sana.
- **Alternativas descartadas:** Servir la página desde la misma API,
  que la dejaría en el mismo contenedor que la clave. Una interfaz con
  usuarios e inicio de sesión, que es RF-07 y la ficha deja fuera de
  alcance.
- **Costo:** Dos imágenes que mantener, y un arranque que espera a que
  la API esté sana. La interfaz espera a la API hasta 30 segundos por
  consulta. El detalle está en `docs/limites_bloque38.md`.

## D-07 Errores con una sola forma y un mensaje genérico

- **Estado:** vigente
- **Contexto:** Quien usa la API necesita leer los errores siempre de la
  misma manera, y un error no debe mostrar la clave, el texto enviado
  ni detalles internos.
- **Decisión:** Los errores 404, 405, 422 y 500 tienen la misma forma,
  con `codigo` y `mensaje`. El 422 agrega el campo y el problema. El 500
  dice solo "Ocurrio un error inesperado.", y la causa queda en los
  registros del servicio.
- **Alternativas descartadas:** Dejar el error de FastAPI tal como sale,
  que repite lo que se envió y cambia de forma según la ruta. Mostrar la
  causa del 500 a quien consulta, que puede exponer detalles internos.
- **Costo:** Sin los registros del servicio no se sabe la causa de un
  500, como mostró el diario de fricción. Los problemas del 422 llegan
  en inglés, porque son los mensajes de pydantic. El formato está en
  `servicio/errores.py`.

## D-08 La salud responde 200 aunque falte el modelo

- **Estado:** vigente
- **Contexto:** El modelo real es el modo normal, así que la falta de
  clave no es una excepción. La interfaz arranca solo cuando la API está
  sana.
- **Decisión:** `/salud` responde siempre 200, y dice en `modelo` si hay
  clave y en `modelo_activo` quién atiende, con "real", "simulado" o
  "ninguno". Nunca dice cuál es la clave.
- **Alternativas descartadas:** El 503 de la plataforma cuando falta el
  modelo, que dejaría la API como no sana cada vez que falte la clave.
  La interfaz no arrancaría, y fallarían dos comprobaciones de
  `verificar_imagen.py`, que corre la imagen sin clave.
- **Costo:** Un 200 no basta para saber si el servicio puede responder.
  Hay que leer `modelo_activo`, como explica "Cómo comprobar que
  funciona" en el README. El detalle está en `docs/limites_bloque41.md`.

## D-09 Dos listas de librerías

- **Estado:** vigente
- **Contexto:** La imagen debe llevar solo lo que el servicio usa, y el
  proyecto tiene además pruebas y código de las entregas anteriores.
- **Decisión:** `requirements.txt` tiene las librerías que el servicio
  carga, con sus versiones fijas, y la imagen se construye solo con él.
  `requirements-dev.txt` empieza por la primera y suma pytest y lo que
  usan las entregas anteriores.
- **Alternativas descartadas:** Una sola lista, que metería en la imagen
  pytest, LangGraph y otras librerías que el servicio no usa, con más
  superficie de ataque. Dejar sin versión las librerías que traen las
  del servicio, que en otro equipo podrían instalarse distintas.
- **Costo:** Quien instala solo `requirements.txt` no puede correr las
  pruebas, como mostró el diario de fricción. El README dice cuál
  instalar.

## D-10 El cálculo de la indemnización en Python, con su propio endpoint

- **Estado:** vigente
- **Contexto:** La ficha puso el cálculo de la indemnización dentro del
  MVP, como RF-05, con el hito H5 y el criterio CA-11. El agente del
  Módulo 2 ya lo hacía, pero corría en la terminal, con LangChain, y
  Gemini decidía cuándo calcular. Un monto que produce el modelo no se
  puede contrastar con nada, y la revisión de respaldo bloquearía una
  respuesta con el monto, porque esa cifra no está en ningún artículo.
- **Decisión:** `servicio/calculo.py` aplica en Python las reglas del
  artículo 163, las mismas del agente, y el tope de 90 UF del artículo
  172 cuando se indica el valor de la UF. `/calculos/indemnizacion` lo
  expone sin pasar por la cadena ni por el modelo. La respuesta trae el
  monto, cómo se llegó a él, los incisos del corpus que lo respaldan y
  los avisos de lo que no cubre. La interfaz suma una sección para
  calcular y un enlace que le envía al asistente la pregunta de cómo se
  calcula.
- **Alternativas descartadas:** Importar la herramienta del agente, que
  necesita librerías que la imagen no trae y devuelve un texto en vez
  del número. Que Gemini decida cuándo calcular dentro de `/consultas`,
  que haría variar la respuesta y chocaría con la revisión de respaldo.
  Buscar el valor de la UF en internet, que suma una dependencia externa
  y una falla posible.
- **Costo:** Las reglas quedan en dos archivos, el agente y el cálculo,
  y una prueba compara los dos. El cálculo no cubre la jornada parcial
  del artículo 40 bis D ni saca el promedio de una remuneración
  variable, y solo los avisa. Sin el valor de la UF, el tope de 90 UF
  no se aplica.
