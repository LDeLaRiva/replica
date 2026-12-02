# Ficha de Diseño Funcional

## 1. Problema de negocio
En una empresa ficticia de 150 trabajadores sin abogado interno, el área de
personas, de dos integrantes, atiende unas 35 consultas mensuales (estimación)
sobre el término del contrato, sus causales, el aviso, la indemnización y el
finiquito, y sobre el permiso por fallecimiento y el fuero que en algunos casos
otorga. Llegan de dos lados, de los trabajadores, que suelen volver más de una
vez sobre el mismo caso hasta entenderlo, y de la propia área, que revisa la
norma cada vez que prepara un término. Para cada consulta, quien atiende busca
los artículos en el Código del Trabajo, los lee y redacta la respuesta, lo que
toma cerca de 20 minutos (estimación) y se suma a sus otras tareas. La
respuesta cambia según quién conteste, no siempre queda anotado de qué artículo
salió, y cuando hay dudas la consulta se deriva a un abogado externo. Se espera
que un trabajador o una persona del área obtenga en menos de un minuto una
explicación en lenguaje claro que nombre el artículo del que sale, que diga
cuándo la norma disponible no alcanza para responder, y que le sirva de base
para hablar con el área o con un abogado.

## 2. Requerimientos y alcance (MVP)
### Requerimientos funcionales
- RF-01: El usuario envía una pregunta de texto a un endpoint de consulta y
  recibe una respuesta en JSON.
- RF-02: Cuando el corpus permite responder, la respuesta cita al menos uno de
  los artículos del Código del Trabajo de los que sale.
- RF-03: Cuando los artículos recuperados no alcanzan para responder, la
  respuesta lo declara en vez de completar con lo que no recuperó.
- RF-04: El servicio se levanta en otro equipo con un solo comando, dentro de
  un contenedor.
- RF-05: El servicio calcula la indemnización por años de servicio de un
  contrato simulado, con el cálculo hecho en Python y no por el modelo.
- RF-06: El servicio responde sobre cualquier materia del Código del Trabajo,
  con el Código completo indexado.
- RF-07: Una interfaz web con inicio de sesión permite consultar sin usar el
  endpoint directamente.
- RF-08: El servicio lee los contratos y las remuneraciones desde el sistema
  de la empresa.
- RF-09: Una persona aprueba o rechaza una versión nueva del prompt antes de
  activarla.
### Requerimientos no funcionales
- RNF-01: El endpoint responde en menos de 10 segundos en al menos 15 de las
  16 preguntas de evaluación, sobre los 11 artículos del corpus.
- RNF-02: En los registros de las 16 preguntas de evaluación, ninguna línea
  contiene el texto de la pregunta, de los fragmentos ni de la respuesta.
- RNF-03: En 15 minutos o menos, el servicio levanta desde cero en un
  contenedor siguiendo el README.
- RNF-04: En las 16 preguntas de evaluación, ninguna respuesta cita un número
  de fragmento que no estaba en el contexto entregado.
- RNF-05: En al menos 12 de las 14 preguntas de evaluación que el corpus puede
  responder, la recuperación trae al menos uno de los fragmentos que la
  responden.
### Alcance
Imprescindible: RF-01, RF-02, RF-03, RF-04
Deseable: RF-05, RF-06 (no cabe en las horas del módulo, es el paso siguiente del proyecto), RF-09
Fuera de alcance: RF-07 (el programa no incluye una unidad de interfaz web), RF-08 (requiere sistemas y datos reales)

## 3. Arquitectura de la solución
Diagrama: docs/diagrama_arquitectura_modulo3.png
- Modelo: Gemini mediante API, con gemini-3.5-flash-lite para responder y
  gemini-embedding-001 para los embeddings, y la clave en el archivo .env.
- Vector store: Chroma persistido en la carpeta vectorstore/, con los 22
  fragmentos de una muestra de 11 artículos del Código del Trabajo.
- Orquestación: servicio_rag.py compone la recuperación, el filtro de
  inyección antes de armar el prompt, la generación con citas y los logs con
  trace_id. La aprobación de una versión nueva del prompt corre aparte, con
  LangGraph.
- Exposición: servicio FastAPI con un endpoint de consulta que recibe una
  pregunta de 3 a 500 caracteres y devuelve la respuesta y sus citas en
  JSON, y uno que calcula la indemnización de un contrato simulado sin
  pasar por el modelo.
- Empaquetado: imagen Docker, con las carpetas vectorstore/ y logs/ montadas
  como volúmenes y las variables del .env pasadas al arrancar, sin copiarlas
  a la imagen. Si vectorstore/ llega vacía, el servicio la indexa en la
  primera consulta, y no vuelve a hacerlo mientras el volumen se conserve.

![Diagrama de arquitectura del Módulo 3](diagrama_arquitectura_modulo3.png)

## 4. Criterios de aceptación
- CA-01 (RF-01): Al enviar la pregunta "¿cómo se calcula la indemnización por
  años de servicio?" al endpoint de consulta, la respuesta es un JSON con los
  campos "respuesta" y "citas".
- CA-02 (RF-02): Para esa misma pregunta, una entrada de "citas" contiene el
  texto "Código del Trabajo de Chile, art. 163", y "respuesta" contiene
  "treinta días" o "30 días".
- CA-03 (RF-03): Ante la pregunta "¿cuántos días de vacaciones me corresponden
  al año?", que los 11 artículos del corpus no cubren, "respuesta" es
  exactamente "El contexto disponible no alcanza para responder esta
  consulta." y "citas" va vacía.
- CA-04 (RF-04): El endpoint responde con código HTTP 200 a la pregunta de
  CA-01, con el contenedor levantado con un solo comando.
- CA-05 (RNF-01): En una corrida de las 16 preguntas de
  src/evaluacion_recuperacion.py enviadas al endpoint de consulta, con el
  índice ya construido, al menos 15 responden en menos de 10 segundos, medidos
  en el cliente desde que se envía la pregunta hasta que llega la respuesta.
- CA-06 (RNF-02): Tras enviar esas 16 preguntas, ninguna línea de
  logs/rag_legal.log contiene el texto de una pregunta, de un fragmento
  recuperado ni de una respuesta.
- CA-07 (RNF-03): En 15 minutos o menos desde que empieza el clon, en un equipo
  con Git, Docker y una clave de Gemini y sin el proyecto, siguiendo solo el
  README, el endpoint responde a CA-01.
- CA-08 (RNF-04): En las 16 respuestas de CA-05, ninguna entrada de "citas"
  contiene el texto "cita inválida".
- CA-09 (RNF-05): Al correr python src/evaluacion_recuperacion.py, al menos 12
  de las 14 preguntas que el corpus puede responder quedan con recall mayor
  que 0.00.
- CA-10 (RF-09): Al responder "no" cuando el grafo de python servicio_rag.py
  --supervision pide la decisión, la salida dice "version faa337bde6a2
  rechazada, se mantiene la anterior".
- CA-11 (RF-05): Al enviar al endpoint de cálculo una antigüedad de 5 años y 8
  meses y una remuneración mensual de 850000 pesos, la respuesta trae "monto"
  igual a 5100000, también con el servicio levantado sin GEMINI_API_KEY.

## 5. Plan de construcción por hitos
Horas disponibles: 27 h
Margen de imprevistos: 5,4 h
- H1 (3 h): Servicio FastAPI con el endpoint de consulta, que envuelve servicio_rag.py y devuelve la respuesta en JSON. Cubre: RF-01. Se comprueba con: CA-01.
- H2 (2 h): El endpoint devuelve las citas traducidas a su artículo y la frase de abstención cuando el corpus no alcanza. Cubre: RF-02, RF-03. Se comprueba con: CA-02, CA-03.
- H3 (4,5 h): Servicio empaquetado en un contenedor Docker que levanta con un solo comando. Cubre: RF-04, RNF-03. Se comprueba con: CA-04, CA-07.
- H4 (1 h): La aprobación de una versión nueva del prompt toma la decisión de una persona en la terminal. Cubre: RF-09. Se comprueba con: CA-10.
- H5 (3 h): Endpoint que calcula la indemnización con la antigüedad y la remuneración de un contrato simulado, usando calcular_indemnizacion y sin pasar por el modelo. Cubre: RF-05. Se comprueba con: CA-11.
- H6 (8,1 h): Pruebas sobre las 16 preguntas de evaluación, con la revisión a mano de las respuestas, documentación y ensayo de la defensa. Cubre: RNF-01, RNF-02, RNF-04, RNF-05. Se comprueba con: CA-05, CA-06, CA-08, CA-09.
