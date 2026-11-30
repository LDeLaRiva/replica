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
explicación en lenguaje claro que nombre el artículo de cada afirmación, que
diga cuándo la norma disponible no alcanza para responder, y que le sirva de
base para hablar con el área o con un abogado.

## 2. Requerimientos y alcance (MVP)
### Requerimientos funcionales
- RF-01: El usuario envía una pregunta de texto a un endpoint de consulta y
  recibe una respuesta en JSON.
- RF-02: Cada respuesta cita el artículo del Código del Trabajo del que sale
  cada afirmación.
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
- RNF-03: En menos de 15 minutos, el servicio levanta desde cero en un
  contenedor siguiendo el README.
- RNF-04: En las 16 preguntas de evaluación, ninguna respuesta cita un número
  de fuente que no estaba en el contexto entregado.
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
- Exposición: servicio FastAPI con un endpoint de consulta que devuelve la
  respuesta y sus fuentes en JSON.
- Empaquetado: imagen Docker, con las carpetas vectorstore/ y logs/ montadas
  como volúmenes y las variables del .env pasadas al arrancar, sin copiarlas
  a la imagen. Si vectorstore/ llega vacía, el servicio la indexa al
  arrancar, y no vuelve a hacerlo mientras el volumen se conserve.

  ![Diagrama de arquitectura del Módulo 3](diagrama_arquitectura_modulo3.png)

## 4. Criterios de aceptación
[PENDIENTE: se completa en el Bloque 34]

## 5. Plan de construcción por hitos
[PENDIENTE: se completa en el Bloque 34]
