# Límites de los Bloques 33 a 37

Módulo 3, desde la ficha de diseño hasta la primera imagen de Docker.
Cada bloque trae lo que se midió, lo que se decidió con eso
y lo que quedó sin resolver. Cuando un
bloque posterior corrige algo, la corrección se agrega al final de la
sección, sin reemplazar el texto.

Los cinco bloques van en un solo informe porque cada uno dejó pocas
corridas. El Bloque 38 tiene el suyo, en `limites_bloque38.md`.

## 1. Bloque 33, la ficha de diseño funcional

**Decisiones.**

- El problema se acotó al término del contrato y al permiso por
  fallecimiento, que es la materia de los once artículos del corpus. La
  escala de la muestra queda declarada en los RNF y en la sección 3 de
  la ficha.
- El RF-06, el Código completo, es deseable, pero no cabe en las 27
  horas disponibles. Lo frena el tiempo y no el programa, a diferencia
  del RF-07 y el RF-08. La cuenta de las horas está en la carpeta
  `presupuesto/`.
- El modelo de embeddings está fijo en `src/indexar_corpus.py`, y el
  de chat se lee del `.env`. Los vectores del índice se calcularon con
  ese modelo, y cambiarlo sin reindexar compararía la pregunta contra
  vectores incompatibles.
- El diagrama se llama `diagrama_arquitectura_modulo3.png` y no lleva
  "gate3" en el nombre, para no dar por hecho un resultado que todavía
  no existía.

**Sin resolver.**

- `--verificar` de `src/indexar_corpus.py` cuenta fragmentos y no
  detectaría un cambio del modelo de embeddings. Queda la idea de
  registrar el modelo en el índice.
- La rotación de los registros y quién puede leer `logs/` en un
  servidor, que la sección 6 de `limites_bloque31.md` deja abiertos, se
  vuelven reales cuando el servicio queda encendido.
- El `trace_id` con dos consultas simultáneas no está medido.
- El RNF-03, levantar el servicio en 15 minutos o menos, se mide con el
  CA-07 en el ensayo de instalación limpia.

**Corrección del Bloque 38.** La inclinación del Bloque 33 era montar
carpetas del equipo para `vectorstore/` y `logs/`, para leer los
registros desde fuera. En el Bloque 38 se probó que una carpeta del
equipo montada en Linux no es del usuario `app`, y el servicio se cae
al arrancar con PermissionError. Se usaron volúmenes con nombre.

## 2. Bloque 34, criterios de aceptación y plan por hitos

**Decisiones.**

- El endpoint devuelve "respuesta" y "citas", y no "fuentes". En este
  corpus la fuente es siempre el Código del Trabajo, y lo que cambia es
  el artículo, que es lo que trae cada cita.
- El RF-02 bajó de "cada afirmación" a "al menos uno de los artículos
  de los que sale", con "Cuando el corpus permite responder" delante,
  para no contradecir al RF-03. Ningún criterio puede decidir qué es una
  afirmación. La regla de citar cada afirmación sigue en la plantilla
  del prompt.
- El RF-05 llama a `calcular_indemnizacion` directo, y no a través del
  agente. El agente trae `enviar_aviso_de_termino`, que no se deshace, y
  exponerlo por HTTP lo dejaría expuesto.
- El RF-05 y el RF-09 son deseables con hito. El plan cierra en 21,6 de
  21,6 horas, y si falta tiempo se dejan primero el H5 y el H4.
- Las 16 preguntas de evaluación se mantienen, aunque todas son del
  lado del trabajador, para no romper la comparación con los Bloques 27
  y 28.
- Las cuatro expresiones que leen criterios, hitos, hallazgos y
  decisiones no son las que imprime la lección, porque al imprimirse
  perdieron caracteres. Está explicado en la cabecera de
  `src/ficha_datos.py` y de `src/verificar_ficha_completa.py`.

**La revisión.** La revisión del alcance fue una autorrevisión,
contrastada con un asistente de IA, y así lo declara la línea Revisor
de su registro. La prueba ciega se hizo con ChatGPT y con Gemini, que
no conocían el proyecto, porque no hubo una persona disponible.

**Sin resolver.**

- El hallazgo 3 del registro quedó aplazado al H4, que decide si la
  versión activa del prompt se guarda en un archivo.
- El CA-05 se mide en el cliente, con el índice construido, y la
  latencia de la API varía entre corridas.
- Quedaron dudas de lectura sobre el alcance exacto de los CA-01, CA-04,
  CA-05, CA-06, CA-08 y CA-09, que se resuelven al medirlos.

## 3. Bloque 35, los primeros endpoints con FastAPI

**Corrida del 2 de diciembre de 2026.** Sin `.env`, el servicio arrancó
y mostró `/docs`, y `verificar_servicio.py` dio 2 de 5, con CA-01 a
CA-03 en falla por la clave que faltaba. Con `.env` dio 5 de 5. Cada
consulta tuvo su propio `trace_id`, ningún registro trajo el texto de
la pregunta, y las tres consultas tardaron entre 1,7 y 3,2 segundos
según el registro. Es una señal para el CA-05, que mide en el cliente,
y no su comprobación.

**Decisiones.**

- `main.py` del Gate 1 pasó a llamarse `main_gate1.py` en un commit
  aparte, para que `servicio/main.py` sea el punto de entrada del
  servicio. `README-GATE1.md` lleva una nota que lo explica.
- Un solo endpoint de consulta más `/salud`, porque el RF-01 es el
  único requisito imprescindible que se expone por HTTP.
- `servicio/logica.py` llama a `servicio_rag.py` sin copiarlo, crea el
  modelo en la primera consulta y convierte la falta de clave en un
  RuntimeError.
- uvicorn, pydantic y httpx2 quedaron en versiones más nuevas que las
  de la lección, 0.54.0, 2.14.3 y 2.16.0, porque otras librerías del
  proyecto dependen de ellas. Se agregaron solo fastapi y starlette.
- `requirements.txt` estaba guardado en UTF-16, y Git lo trataba como
  binario. Pasó a texto en un commit aparte, sin cambiar su contenido.

**Sin resolver.**

- La raíz crece con cada actividad. Con el Gate 2 revisado, conviene
  evaluar mover los archivos de las entregas anteriores a una carpeta
  propia.
- El endpoint de cálculo del H5 no está construido. Cuando se
  construya, se decide si su petición se registra y en qué forma.

## 4. Bloque 36, validación de entradas y pruebas desde un cliente

**Corrida del 2 de diciembre de 2026.** `python -m pytest -q` dio 54
que pasan. `cliente_externo.py` y `registrar_pruebas.py` dieron 11 de
11. `/docs` muestra el 200, el 422 y el 500 de `/consultas`. Un script
temporal, que quedó en `trabajo/`, devolvió el 500 genérico sin la
clave falsa que se le pasó, y el registro del servidor trajo solo el
tipo del error.

**Hallazgo.** Con `min_length` quitado a propósito, la pregunta vacía
llegó al flujo RAG, Gemini la rechazó y el servicio respondió 500 con
el mensaje genérico. pytest marcó I-02 e I-03 en falla, y
`cliente_externo.py` se cortó en I-03 con `httpx2.ReadError`, porque
Uvicorn cierra la conexión después de una excepción y httpx2 intentó
reusarla. Desde dentro no se ve, porque el cliente de pruebas no usa
conexiones reales. Con el servicio sano no ocurre.

**Decisiones.**

- La pregunta va entre 3 y 500 caracteres. La ficha no fijaba un
  tamaño, y las 16 preguntas de evaluación miden entre 30 y 99. El
  límite se agregó también a la línea de Exposición de la ficha, en un
  commit aparte.
- Los archivos nuevos van en la raíz, como en la plataforma.
- `tests/test_api.py` omite V-01 y V-02 sin clave, como `test_5` del
  Gate 2.
- pytest sigue en 9.2.0, que ya estaba fijado.

**Sin resolver.**

- Sin el `.env`, `python -m pytest -q` da 48 que pasan, 3 omitidas y 3
  en falla. Las tres en falla son de `src/test_cliente.py`, del Módulo
  1, porque `armar_peticion` exige AI_API_KEY antes de la llamada falsa.
  No llaman al modelo. Si alguna lección corre pytest sin `.env`, se
  corrigen con `patch.dict` de `os.environ` y un valor de prueba.
- `README-GATE2.md` dice que `python -m pytest` recoge 43 pruebas, y
  desde el Bloque 36 recoge 54.
- Una mejora posible es que `cliente_externo.py` siga con el caso
  siguiente cuando se corta la conexión.

## 5. Bloque 37, la primera imagen de Docker

**Corrida del 3 de diciembre de 2026**, con Docker Desktop 4.101.0,
motor 29.10.1 y WSL 3.0.5. `verificar_dockerfile.py` dio 7 de 7. La
imagen `asistente-laboral:0.2.0` se construyó en 42 segundos, pesa 899
MB en disco y 188 MB comprimida, y su `pip freeze` coincide con
`requirements.txt`. El contenedor quedó en healthy, el proceso corre
con uid 10001 y `/app` no trae `.env` ni `.git`. `verificar_imagen.py`
dio 6 de 6, con 9 de 9 casos y 2 omitidos. Con USER comentado a
propósito, DF-4 e IMG-3 fallaron. Sin clave, una consulta al contenedor
recibió 500 con el mensaje genérico, y el detalle quedó solo en el
registro del servidor.

**Decisiones.**

- La imagen parte de `python:3.13-slim`, la versión del entorno local.
- `requirements.txt` quedó con las 107 librerías que usa el servicio,
  contadas desde sus imports, y `requirements-dev.txt` con
  `-r requirements.txt` y las otras 12. La suma es el archivo anterior.
  httpx2 queda en la imagen, porque la piden huggingface_hub y
  langsmith.
- uvloop se fijó en 0.23.0 con la condición `sys_platform != "win32"`,
  porque chromadb pide `uvicorn[standard]`, y este pide uvloop fuera de
  Windows.
- El Dockerfile copia `servicio/`, `servicio_rag.py` y cuatro módulos de
  `src/`, y crea `logs/` y `vectorstore/` para el usuario `app`. Sin
  eso, el contenedor se cae con PermissionError, comprobado.
- `verificar_imagen.py` omite en IMG-5 los dos casos que llaman al
  modelo, porque la clave llega en el Bloque 38.
- Los commits se hacen en el equipo y no se suben hasta que revisen el
  Gate 2.

**Sin resolver.**

- Los README de los Gates 1 y 2 instalan `requirements.txt`, y sus
  pruebas y `--supervision` necesitan `requirements-dev.txt`. El día
  del envío llevan una nota.
- No se corrió `cliente_externo.py` contra el contenedor, porque V-01 y
  V-02 necesitan la clave.

**Correcciones del Bloque 38.**

- La prueba de caché de la lección "Contenerización en vivo" quedó
  pendiente. Se vio al construir la imagen 0.3.0, con
  `COPY requirements.txt` y `pip install` en CACHED después de cambiar
  `servicio/main.py`.
- `cliente_externo.py` no se corrió contra el contenedor, pero STK-6 de
  `verificar_stack.py` corre la misma tabla de casos, con la misma
  función, contra la API dentro de la composición. Con la clave dio 11
  de 11.
