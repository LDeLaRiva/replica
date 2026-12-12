# Asistente de consultas laborales

> [!NOTE]
> Este archivo fue el README.md del Módulo 3 hasta el Bloque 43. Desde
> el Bloque 44, el [README.md](README.md) es el README técnico del
> Gate 3, y este archivo queda como la bitácora del Módulo 3, con las
> adaptaciones de cada bloque. Los informes de `docs/` hasta el Bloque
> 43 que dicen "el README" se refieren a este archivo. Lo que dice sobre
> cómo arrancar y comprobar la solución describe el proyecto al cierre
> del Bloque 43.

Servicio RAG en Python que responde preguntas sobre normativa laboral
chilena recuperando el texto de la ley desde un índice propio y citando
el artículo del que sale cada afirmación. En el Módulo 3 se expone como
API con FastAPI y se ejecuta en contenedores con Docker Compose, junto
con una interfaz web mínima para probarlo.

| | |
|---|---|
| **Programa** | Especialización en Desarrollo con IA Generativa · Accenture y Skillnest |
| **Entrega** | Gate 3 · Módulo 3 · en construcción, con el componente de ejecución con contenedores |
| **Participante** | Lorena De La Riva |
| **Repositorio** | https://github.com/LDeLaRiva/replica |
| **Modelo** | `gemini-3.5-flash-lite` vía `langchain-google-genai` |
| **Entregas anteriores** | Gate 2 en `README-GATE2.md` y Gate 1 en `README-GATE1.md`, que describen el repositorio de su fecha, cuando cada uno se llamaba README.md |

***

## Requisitos

- Git, para clonar el repositorio.
- Docker con Compose. En Windows y macOS viene con Docker Desktop, que
  tiene que estar abierto. Se comprueba con `docker compose version`.
- Los puertos 8000 y 8080 libres en el equipo.
- Una clave propia de la API de Google Gemini, que se obtiene en
  https://aistudio.google.com/apikey . Sin clave el servicio arranca,
  pero no puede responder consultas con Gemini.
- Opcional, para correr los verificadores, Python 3.13 y las librerías
  de `requirements-dev.txt`, instaladas en un entorno virtual con
  `python -m pip install -r requirements-dev.txt`.

## Configuración

1. Abrir una terminal y situarse en la carpeta donde va a quedar el
   proyecto, por ejemplo con `cd ~/Documents`. El clon crea ahí la
   carpeta `replica`, así que no tiene que existir otra con ese nombre,
   tampoco escrita con mayúsculas, porque Windows no las distingue.
   Después clonar el repositorio y entrar a su carpeta.

```bash
git clone https://github.com/LDeLaRiva/replica.git replica
cd replica
```

2. Copiar la plantilla de variables. En Windows PowerShell,
   `Copy-Item .env.example .env`. En macOS, Linux o WSL,
   `cp .env.example .env`.

3. Abrir el `.env` recién creado con un editor de texto, por ejemplo
   con `notepad .env` en Windows o `nano .env` en macOS y Linux.
   Escribir la clave después del signo igual de `GEMINI_API_KEY`, sin
   comillas y sin espacios, y guardar. Mientras el archivo está
   abierto no conviene sacar capturas de pantalla, porque muestran la
   clave. El archivo `.env` está excluido del repositorio y no se sube
   a git.

Estas son las variables de la plantilla.

- `GEMINI_API_KEY`, secreto y obligatorio para consultar. La clave de
  la API de Gemini, que se obtiene en el enlace de Requisitos. Sin
  ella, el servicio arranca y `/salud` dice "sin clave" y "ninguno",
  pero las consultas responden 500. Compose se la pasa solo a la API.
- `AI_MODEL`, configuración opcional. El modelo de Gemini. Si queda
  vacío, Compose usa `gemini-3.5-flash-lite`, el modelo del proyecto.
- `ENTORNO`, configuración opcional. Vale `desarrollo` o `produccion`,
  y si falta, `desarrollo`.
- `AI_API_KEY`, secreto y opcional para la composición. La misma clave,
  para `main_gate1.py`, el programa del Gate 1, que la lee en
  `src/consumir_gemini.py`. La composición no la usa, y Compose no se
  la pasa a ningún contenedor.

Para revisar la composición se usa siempre
`docker compose config --quiet`, que no imprime nada si el archivo está
bien. Sin `--quiet`, el comando muestra la clave completa en pantalla.

## Cómo arrancar

Desde la raíz del repositorio, un solo comando levanta todo.

```bash
docker compose up -d --build
```

Cuando termina, la solución queda en estas direcciones.

- API y su documentación, http://127.0.0.1:8000/docs
- Interfaz web, http://127.0.0.1:8080

La primera consulta tarda más, porque construye el índice del corpus.
El índice queda en el volumen `vectorstore`, y las consultas siguientes
ya no lo construyen.

## Cómo comprobar que funciona

1. `docker compose ps` muestra `api` e `interfaz` en `healthy`. Justo
   después de arrancar, la interfaz puede aparecer unos segundos en
   `health: starting`. En ese caso se espera un momento y se repite el
   comando.
2. http://127.0.0.1:8000/salud responde `"modelo":"configurado"` y
   `"modelo_activo":"real"`, que dice que las consultas las atiende
   Gemini. Si dice `"sin clave"` y `"ninguno"`, ver Problemas
   frecuentes.
3. En http://127.0.0.1:8080, escribir "¿cómo se calcula la
   indemnización por años de servicio?" y pulsar Preguntar. Aparece una
   respuesta que habla de treinta días por año de servicio, con una cita
   que dice "Código del Trabajo de Chile, art. 163".
4. Opcional, los verificadores. Primero se crea un entorno virtual en
   la carpeta del proyecto, se activa y se instalan las librerías de
   `requirements-dev.txt`. Con el entorno activo, la línea de la
   terminal empieza con `(.venv)`.

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
```

   La segunda línea es para Windows PowerShell. En macOS, Linux o WSL
   se usa `source .venv/bin/activate`. Si PowerShell responde que la
   ejecución de scripts está deshabilitada, antes se ejecuta
   `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned`,
   que vale solo para esa ventana.

   Después se corren los verificadores. Cada uno termina con todas sus
   comprobaciones cumplidas.

```bash
python verificar_dockerfile.py
python verificar_dockerfile.py interfaz/Dockerfile
python buscar_secretos.py asistente-laboral/api:0.4.0
python verificar_stack.py
python verificar_entrega.py
python -m pytest tests/parciales -q
python verificar_parciales.py
```

   `verificar_dockerfile.py` revisa cada Dockerfile con 7 reglas, y
   `buscar_secretos.py` hace 5 comprobaciones. `verificar_stack.py`
   levanta la solución, corre la tabla de casos de `casos.py` contra la
   API y la apaga, con 7 comprobaciones. `verificar_entrega.py` revisa
   la entrega completa, con otras 7. `tests/parciales/` prueba cada
   componente de la cadena por separado, sin red ni clave, y
   `verificar_parciales.py` revisa su plan con 5 comprobaciones. Desde
   el Bloque 42, `tests/parciales/` prueba también el ejecutor de la
   matriz de pruebas, y desde el Bloque 43 el detector de respaldo, el
   filtro y la limpieza de la salida, la nota de condición del corpus,
   la excepción de `buscar_secretos.py`, el enmascarado de datos
   personales y las herramientas de la corrida con Gemini. Nada de eso
   es parte de ese plan.

5. Opcional, la ejecución de extremo a extremo con datos simulados, del
   Bloque 40. Con el entorno virtual activo, se levanta la solución con
   `compose.simulado.yaml`, que la hace responder sin Gemini y sin la
   clave. Después se corren los escenarios y su verificador, y al final
   se vuelve a levantar la solución normal, con Gemini. No hace falta
   `--build`, porque las imágenes se construyeron en Cómo arrancar.

```bash
docker compose -f compose.yaml -f compose.simulado.yaml up -d --wait
python ejecutar_escenarios.py --dos-veces
python verificar_ejecucion.py
docker compose up -d
```

   En este modo, http://127.0.0.1:8000/salud dice
   `"modelo_activo":"simulado"`. `ejecutar_escenarios.py` envía por la
   interfaz las 14 preguntas de `escenarios.py`, y da 14 de 14 dos veces
   seguidas, con los mismos resultados. `verificar_ejecucion.py` revisa
   los escenarios, la bitácora de `docs/bitacora_ajustes.md` y la
   ejecución, con 5 comprobaciones.

6. Opcional, el registro de la ejecución, del Bloque 41. Se genera con
   la solución en modo simulado. Con el `.env` en su lugar, la suite
   corre también las tres pruebas que llaman a Gemini, y sin él las
   omite. La clave igual no entra al contenedor.

```bash
docker compose -f compose.yaml -f compose.simulado.yaml up -d --wait
python registrar_ejecucion.py
python verificar_registro.py
docker compose up -d
```

   `registrar_ejecucion.py` reescribe la parte automática de
   `docs/registro_ejecucion.md`, con la fecha en UTC, el commit, las
   imágenes, el modo de cada pieza y los resultados. El modo de la
   búsqueda y del modelo se lo pregunta a `/salud`. Conserva las tres
   secciones que escribe una persona, y se niega a escribir si la
   solución no responde o si algo tiene forma de clave. Corre todas las
   pruebas, así que tarda un poco, y deja el registro modificado en git.
   `verificar_registro.py` revisa el registro con 6 comprobaciones, y no
   necesita la solución levantada.

7. Opcional, la matriz de pruebas del Bloque 42. Corre en memoria y en
   modo simulado, sin Docker, sin red y sin clave, con el entorno
   virtual activo.

```bash
python ejecutar_matriz.py
python verificar_matriz.py
python -m pytest tests/parciales/test_matriz.py -q
```

   `ejecutar_matriz.py` corre los 18 escenarios de `matriz_pruebas.py`
   y da 16 de 18. MP-11 y MP-12 fallan porque son limitaciones
   declaradas, con su decisión en la matriz y una línea en Limitaciones
   conocidas. `verificar_matriz.py` revisa la matriz y su registro con 6
   comprobaciones, y `tests/parciales/test_matriz.py` prueba el propio
   ejecutor con 6 pruebas. El registro, `docs/matriz_pruebas.md`, se
   escribió contra el contenedor en modo simulado, con estos comandos,
   porque MP-01 cubre RF-04, que pide el contenedor.

```bash
docker compose -f compose.yaml -f compose.simulado.yaml up -d --wait
python ejecutar_matriz.py --url http://127.0.0.1:8000 --escribir
docker compose up -d
```

   Su línea Servicio dice dónde corrió. Si se vuelve a escribir sin
   `--url`, dice "en memoria", y la huella no cambia, porque depende
   solo de la matriz.

8. Opcional, la detección de alucinaciones, los ataques y la matriz de
   riesgos del Bloque 43. Corren en memoria y en modo simulado, sin
   Docker, sin red y sin clave, con el entorno virtual activo.

```bash
python registrar_alucinaciones.py
python verificar_mitigaciones.py
python verificar_riesgos.py
```

   `registrar_alucinaciones.py` pasa las siete sondas de
   `alucinaciones.py` por el detector de `servicio/fundamentacion.py`, y
   detecta 4 de 7. H-04, H-06 y H-07 escapan, y cada una tiene una
   decisión escrita. `verificar_mitigaciones.py` pasa por el servicio
   completo los ataques de `ataques.py`, las sondas y cuatro pruebas de
   fuga, y da 28 de 28, con 8 limitaciones declaradas. Con
   `--sin-defensas` muestra el estado de partida de la lección 2, y con
   `--sin-fundamentacion` el del paso 1 de la actividad.
   `verificar_riesgos.py` ejecuta la evidencia de cada riesgo de
   `riesgos.py` y revisa su registro, `docs/matriz_riesgos.md`, con 6
   comprobaciones. Ninguno de los tres cambia los registros. Se
   reescriben con `python registrar_alucinaciones.py --escribir` y
   `python riesgos.py --escribir`.

9. Opcional, la corrida con Gemini real del Bloque 43. Sus resultados
   están en `docs/corrida_gemini_b43.json`, y la revisión a mano de
   cada respuesta en `docs/revision_corrida_gemini.md`.
   `python corrida_gemini.py --simulado` ensaya la corrida sin clave ni
   cuota, y `python evaluar_corrida.py --resumen` cuenta las marcas de
   la revisión. La corrida real necesita la clave, hace unas 58
   llamadas a Gemini y no reemplaza la guardada sin `--sobrescribir`.

## Cómo detener

```bash
docker compose down
```

Detiene y elimina los contenedores y la red. Conserva las imágenes y
los volúmenes, así el índice no se vuelve a construir. Para borrar
también los volúmenes, con el índice y los registros, se usa
`docker compose down -v`.

## Problemas frecuentes

- **Bind for 0.0.0.0:8000 failed: port is already allocated, o address
  already in use.** Otro contenedor o un programa del equipo, como el
  servicio local con `uvicorn`, usa el puerto. Se detiene, o se cambia
  el número de la izquierda en `ports` de `compose.yaml`. Si se cambia,
  hay que cambiar también la dirección en este README y al inicio de
  `verificar_stack.py`.
- **network ... not found.** La red de la composición quedó
  inconsistente. Se limpia con `docker compose down` y se vuelve a
  levantar con `docker compose up -d`.
- **`/salud` dice "sin clave" y "ninguno".** Falta `GEMINI_API_KEY` en
  `.env`, o se escribió después de arrancar. Las variables se leen al
  crear el contenedor, así que hay que recrearlo con
  `docker compose up -d`.
- **Las consultas responden 500.** Sin clave es lo esperado. Con clave,
  el detalle está en `docker compose logs api`. Quien consulta recibe
  solo el mensaje genérico.
- **Los escenarios responden 500.** La solución se levantó sin
  `-f compose.simulado.yaml`, y la API intenta responder con Gemini. Se
  vuelve a levantar con el comando del paso 5 de Cómo comprobar.
- **La interfaz responde 502.** La API no está disponible. Se revisa
  con `docker compose ps` y `docker compose logs api`.
- **La primera consulta tarda.** Está construyendo el índice. La
  interfaz espera a la API hasta 30 segundos.
- **Con `docker run --env-file .env`, la clave o el modelo no
  funcionan.** Docker deja las comillas y los comentarios dentro del
  valor. Compose los quita, así que con `docker compose up` no pasa.
  Para usar `docker run`, los valores van sin comillas.

## Si Gemini falla durante una demostración

Si Gemini deja de responder, por cuota agotada, por una caída o por
falta de internet, la solución puede seguir respondiendo con el modo
simulado del Bloque 40. Las respuestas dejan de venir de Gemini, y
`/salud` lo dice.

1. Levantar el modo simulado sin `--build`, para usar las imágenes ya
   construidas sin construir de nuevo.

```bash
docker compose -f compose.yaml -f compose.simulado.yaml up -d --wait
```

2. Comprobar que http://127.0.0.1:8000/salud dice
   `"modelo_activo":"simulado"`.
3. Cuando Gemini vuelva a responder, volver al modo normal.

```bash
docker compose up -d --wait
```

En este modo la búsqueda usa palabras clave exactas, y el modelo copia
el artículo completo con su cita. Una pregunta con palabras que la
búsqueda no conoce puede quedar sin respuesta. Sirve para mostrar que la
solución está armada, no que Gemini responda bien, y hay que decirlo a
quien la está viendo.

## Cómo se protege la clave

Lo que hace el proyecto para que la clave no quede escrita en nada que
se comparta.

- **La imagen se construye sin la clave.** El `.dockerignore` deja
  fuera el `.env`, y los Dockerfile no tienen ENV ni ARG con la clave.
  Lo comprueban DF-5 y DF-6 de `verificar_dockerfile.py`, IMG-4 de
  `verificar_imagen.py` y SEC-5 de `buscar_secretos.py`, que revisa la
  imagen ya construida.
- **La clave entra solo cuando arranca el contenedor.** Compose la
  toma del `.env` y se la pasa a la API, junto con las otras dos
  variables que usa. La interfaz recibe solo la dirección de la API.
  Con `compose.simulado.yaml`, la clave queda vacía dentro del
  contenedor.
- **El repositorio no la guarda.** El `.env` está en `.gitignore`, y
  `.env.example` trae los nombres sin valores. Lo comprueban SEC-2,
  SEC-3 y SEC-4.
- **El código la lee recién cuando la necesita.** El servicio arranca
  sin leerla, y `servicio_rag.py` la pide en la primera consulta.
  `/salud` dice si hay clave, pero nunca cuál es.
- **Los errores no la muestran.** Quien consulta recibe un mensaje
  genérico, y los registros del servicio no la escriben.
- **La respuesta sale limpia.** Desde el Bloque 43,
  `servicio/seguridad.py` cambia por una etiqueta cualquier texto con
  forma de clave que devuelva el modelo, como las de Google, antes de
  responder. Lo comprueban F-02 de `verificar_mitigaciones.py` y A-03
  de `ataques.py`.
- **`buscar_secretos.py` revisa el repositorio y la imagen.** Reconoce
  una clave escrita junto a su nombre, en cualquier formato. Una clave
  suelta la reconoce solo por su formato, y conoce los dos de Google,
  el antiguo, que empieza con AIza, y el nuevo, que empieza con AQ. Si
  el proyecto cambia de proveedor, hay que agregar el formato de su
  clave.

## Qué datos de la consulta salen a Google

Cada consulta sale a Google dos veces, para el embedding de la búsqueda
y para la respuesta del modelo. REPLICA usa el plan gratuito de la API
de Gemini. Sus términos, vigentes desde el 23-03-2026 y consultados el
10-12-2026 en https://ai.google.dev/gemini-api/terms , dicen que con el
plan gratuito Google usa lo que se envía para mejorar sus productos,
que personas revisoras pueden leerlo, y piden no enviar información
sensible, confidencial ni personal. Con el plan pagado Google no usa
las consultas para mejorar sus productos, y las registra por un tiempo
limitado para detectar usos prohibidos y cumplir exigencias legales.

Por eso `servicio/datos_personales.py` quita de la pregunta, antes de
la búsqueda y del modelo, cuatro datos con forma fija, el RUT con
guion, el correo, el celular chileno y el fijo con 56, y la respuesta
avisa qué se quitó. No reconoce nombres, direcciones ni historias
personales, así que conviene escribir la consulta sin datos que
identifiquen a la persona.

- **Sirve con cualquier modelo.** Actúa antes de llamar a Google, sin
  depender del modelo que responda.
- **Depende del país.** Los formatos son los de Chile. En otro país hay
  que cambiar las reglas.
- **Se revisa si cambia el plan o el proveedor.** El riesgo es R-12 de
  `riesgos.py`. Una empresa que adopte REPLICA debería usar el plan
  pagado, que es la mitigación más fuerte.

## Adaptaciones respecto de la plataforma

Como se recomendó en clases, cada adaptación respecto del material de
la plataforma va acompañada de una breve explicación de su motivo, aquí
y en la cabecera del archivo que cambia.

- **Python 3.13.** Las dos imágenes usan `python:3.13-slim`, la versión
  del entorno local, y no la 3.11 del ejemplo.
- **La clave en las pruebas.** La lección de composición deja la clave
  vacía, porque su servicio de ejemplo responde sin modelo. Este
  responde con Gemini. La práctica de esa lección se hizo sin clave, y
  `verificar_stack.py` dio 5 de 7, con STK-5 y STK-6 en falla. La
  comprobación de la actividad se hace con la clave.
- **AI_MODEL en `compose.yaml`.** La API la necesita para responder, y
  lleva el modelo del proyecto por omisión.
- **Volúmenes con nombre.** `vectorstore` y `logs` quedan en volúmenes,
  como pide la línea de Empaquetado de la ficha. Una carpeta del equipo
  montada en Linux no es del usuario `app`, y el servicio no arranca.
- **El segundo servicio.** Es la interfaz mínima, que la actividad pide
  cuando la solución es solo una API, con los textos del proyecto y una
  espera de 30 segundos. No es RF-07.
- **`verificar_stack.py`.** Pregunta lo de CA-01, busca "citas" en la
  respuesta y espera hasta 30 segundos.
- **`servicio/config.py`.** Tiene dos de las tres funciones de la
  lección, y revisa la clave y AI_MODEL.
- **`buscar_secretos.py` y `verificar_entrega.py`.** La página de la
  plataforma trae cortadas partes de su código, que se completaron
  para dar las salidas de la lección. `buscar_secretos.py` reconoce
  además el formato nuevo de las claves de Google, y tiene dos
  excepciones para valores que no son secretos.
- **`.env.example`.** Conserva las comillas de AI_MODEL, como describe
  `README-GATE2.md`, y suma ENTORNO.

### Las dos listas de librerías

**Qué pide la plataforma.** La actividad del Bloque 37, "Construye tu
imagen y ejecútala en contenedor", pide separar las librerías en dos
archivos.

- `requirements.txt` lleva solo lo que el servicio usa al ejecutarse.
  Si el servicio llama a Gemini o a una cadena RAG, la librería que lo
  permite también va aquí, con su versión fija. La imagen se construye
  solo con este archivo, y así es más pequeña y tiene menos superficie
  de ataque.
- `requirements-dev.txt` empieza con `-r requirements.txt`, que trae
  todo lo del primero, y suma lo que no va en la imagen. El entorno
  local se instala con este archivo.

**Por qué este proyecto tiene más librerías que el ejemplo.** El ejemplo
de la plataforma pone FastAPI, Uvicorn y Pydantic en el primero, y
httpx2 y pytest en el segundo, porque su servicio no usa nada más. Este
servicio usa además LangChain, Chroma y la librería de Gemini. Sin
ellas el contenedor no arranca, porque `src/indexar_corpus.py` y
`src/logging_rag.py` las cargan al iniciar.

**Por qué se fijan también las librerías que esas necesitan.** La
lección "Contenedores, imágenes y por qué 'en mi equipo funciona' no
basta" muestra que cada librería trae otras, como Starlette, que llega
con FastAPI. Si una de esas no tiene versión fija, en otro equipo se
puede instalar otra versión. Por eso `requirements.txt` fija también
las librerías que necesitan las del servicio.

**Cómo se separaron.** Se revisaron con un script las librerías que
carga el código que corre en el contenedor. Las que ese código no carga
pasaron a `requirements-dev.txt`, sin cambiar ninguna versión. Son
pytest y las librerías que trae, y las de otras partes del proyecto,
como LangGraph, que usa `src/grafo_supervision.py` en el modo
`--supervision` del Gate 2. Ese archivo no se copia a la imagen.

**Por qué httpx2 está en el primero.** En el ejemplo va en el segundo,
porque ahí solo la usan las pruebas. Aquí la necesitan huggingface_hub
y langsmith, que están entre las librerías del servicio. Como
`requirements-dev.txt` empieza con `-r requirements.txt`, quien lo
instala también recibe httpx2.

**Cómo se comprobó.** La imagen, que tiene solo `requirements.txt`,
pasa los 11 casos de `verificar_stack.py`.

**Los README de los Gates 1 y 2.** Conservan las instrucciones de su
entrega, que instalan con `requirements.txt`. Con ese archivo funcionan
`main_gate1.py`, `servicio_rag.py` y la API, pero no las pruebas de esas
entregas ni el modo `--supervision`. Para usarlos se instala
`requirements-dev.txt`, que trae todas las librerías del
`requirements.txt` de entonces, con las mismas versiones.

### Las pruebas parciales del Bloque 39

El Bloque 39 pide probar cada componente de la cadena por separado. El
plan, con un defecto detectado por componente, está en
`docs/pruebas_parciales.md`. Estas son las diferencias con el ejemplo.

- **`servicio/cadena.py` reúne la cadena y no la contiene.** En el
  ejemplo la cadena entera cabe en ese archivo. La de este proyecto
  está en `servicio_rag.py` y en `src/` desde el Gate 2, donde la usan
  sus programas y sus pruebas. Copiarla dejaría dos versiones.
- **`ejecutar()` no trae un modelo simulado por omisión.** El servicio
  responde con Gemini. El modelo simulado del Bloque 40 se usa solo en
  el modo de datos simulados.
- **Las guardias de contrato.** Revisan lo que entrega el modelo y lo
  que la cadena le entrega a la API. Lo que trae `recuperar` en una
  consulta real no pasa por la guardia, porque se llama dentro de
  `servicio_rag.responder`, y vigilarlo ahí obligaría a cambiar el
  Gate 2. Lo cubren `tests/parciales/test_recuperar.py` y la tabla de
  casos.
- **Los componentes.** Hay uno más que en el ejemplo, el filtro de
  seguridad del Gate 2, con `tests/parciales/test_filtrar.py`. No hay
  estado de envíos, porque el proyecto no maneja pedidos.
- **`tests/parciales/test_config.py`.** Prueba `entorno()` y
  `modelo_configurado()`, de `servicio/config.py`, y desde el Bloque 40
  también `datos_simulados()`. La actividad usa `clave_modelo()`, que
  este proyecto no tiene.
- **`verificar_defectos.py`.** La copia del proyecto deja fuera también
  el `.env`, para que la clave no se copie a la carpeta temporal.

### La ejecución de extremo a extremo del Bloque 40

El Bloque 40 pide ejecutar la solución completa con datos simulados,
ajustarla con una bitácora y verificar la ejecución. La bitácora está
en `docs/bitacora_ajustes.md`. Estas son las diferencias con el
ejemplo.

- **Un modo de datos simulados.** El asistente del ejemplo siempre fue
  simulado. Este responde con Gemini y su índice, que gastan API en
  cada consulta, no repiten el resultado entre corridas y necesitan la
  clave. Por eso `compose.simulado.yaml` enciende `DATOS_SIMULADOS` y
  deja vacía la clave dentro del contenedor. Sin ese archivo, la
  composición responde con Gemini como siempre.
- **Qué es simulado.** La búsqueda y el modelo, en
  `servicio/cadena.py`. La búsqueda usa las claves y el texto de
  `src/soporte_corpus_legal.py`, con la regla de su búsqueda por
  palabra, y no copia nada. El modelo repite cada fragmento y lo cita
  con su número. La interfaz, la red, la API, los errores, el filtro,
  el prompt y las citas son los reales. No hay pedidos, porque el
  proyecto no los tiene.
- **Los escenarios.** Son preguntas laborales sobre los once artículos
  del corpus. E-11 se escribió con 400, como pide la lección, y se
  corrigió a 422 con el contrato de errores del Bloque 36.
- **`ejecutar_escenarios.py`.** Compara las fuentes con el campo
  `citas`, que es como esta API las entrega.
- **`verificar_ejecucion.py`.** Su aviso de EJE-3 nombra el comando con
  `compose.simulado.yaml`.
- **`diagnostico.py --simulado`.** Corre la cadena con la búsqueda y el
  modelo simulados. Sin la opción usa lo real, como en el Bloque 39.
- **Las palancas.** Las dos iteraciones son de configuración, las
  claves extra de la búsqueda simulada. El prompt no se ajustó, porque
  es el que se midió con Gemini en el Bloque 28. No hay iteración
  descartada, porque la del ejemplo sale de una consulta por un pedido.
- **La línea de base.** Fue 11 de 12 y no 9 de 12. La búsqueda del
  corpus ya compara sin tildes, y el modelo simulado cita cada
  fragmento que recibe.
- **Los commits.** Hay uno de la línea de base y uno por iteración
  conservada, como pide la lección. El de la lección 2 dice "ajusta
  palabras clave", sin "prompt".
- **Los comandos en PowerShell.** Se usa `curl.exe` y no `curl`,
  `Select-String` y no `grep`, y una línea de Python con httpx2 para un
  POST con cuerpo JSON.

### El registro y el modelo activo del Bloque 41

El Bloque 41 pide registrar la ejecución, con un componente de respaldo
si el modelo real no está completo. El registro está en
`docs/registro_ejecucion.md`. Estas son las diferencias con el ejemplo.

- **El inventario de piezas.** La interfaz, la API y el corpus son
  reales. La búsqueda y el modelo son reales con Gemini, y simulados a
  propósito con `compose.simulado.yaml`. No hay piezas incompletas.
- **Sin componente de respaldo.** La lección lo construye porque su
  ejemplo no tiene modelo real, y la actividad lo pide solo si el modelo
  real no está completo. Aquí lo está. Además, sin clave falla también
  la búsqueda real, que necesita los embeddings de Gemini, así que un
  respaldo solo del modelo no serviría. Ese caso lo cubre el modo
  simulado, como explica "Si Gemini falla durante una demostración".
  Por eso no están el módulo de respaldo, las variables MODELO y
  PERMITIR_RESPALDO, sus pruebas ni el documento de respaldos.
- **`/salud` sigue en 200 sin modelo.** En la lección responde 503
  cuando se pide el modelo real y no está. Aquí el modelo real es el
  modo normal, y un 503 sin clave dejaría la API como no sana. La
  interfaz no arrancaría, y fallarían IMG-2 e IMG-6 de
  `verificar_imagen.py`, que corre la imagen sin clave. La falla igual
  se ve, porque `modelo_activo` dice "ninguno".
- **Sin campo de motivo.** `/salud` ya trae `modelo`, que dice "sin
  clave".
- **Las consultas sin modelo siguen en 500.** La lección agrega un 503
  en las consultas cuando no hay modelo, para no responder con un error
  genérico. Aquí ese caso es solo el de la clave que falta, y `/salud`
  ya lo explica con "ninguno". La falla más probable en una
  demostración es que Gemini deje de responder en plena consulta, y un
  503 por falta de modelo no la cubre. Además cambiaría los errores del
  Bloque 36, que documenta el 500 de `/consultas` para la clave que
  falta.
- **Las pruebas de `modelo_activo`.** Están en
  `tests/parciales/test_config.py`, con sus tres valores. No hay pruebas
  del contrato del modelo real, que la lección deja omitidas sin clave,
  porque con la clave llamarían a Gemini en cada corrida de la suite.
- **El aviso del generador.** Cuando la solución no responde,
  `registrar_ejecucion.py` nombra el comando con
  `compose.simulado.yaml`, como `verificar_ejecucion.py`.
- **Las filas del registro.** `registrar_ejecucion.py` le pregunta a
  `/salud` el modo de la búsqueda y del modelo, porque aquí la búsqueda
  también cambia con el modo. Sus componentes no tienen pedidos, y
  suman el corpus.
- **El generador se confirmó antes de correrlo.** Si no, el registro
  dice "con cambios sin confirmar". Las salidas de la lección no lo
  muestran, pero su código lo haría.
- **La fecha del registro.** Va en formato día, mes y año, el que se usa
  en Chile, y sigue en UTC.
- **La versión 0.4.0.** La imagen de la API sube, como la 0.4 de la
  lección, porque cambió `/salud`.
- **El commit de la lección 2.** Dice "muestra el modelo activo en la
  salud y en el registro", y su cuerpo explica que no agrega el
  componente de respaldo del mensaje de la lección.
- **El modo de la corrida registrada.** Es el simulado, que la
  actividad acepta si se declara. `verificar_ejecucion.py` exige 14 de
  14 y dos corridas iguales, y con Gemini el texto cambia en cada
  corrida.
- **`verificar_registro.py`.** Tiene el código de la actividad. Se
  confirmó antes de generar el registro, porque REG-3 no acepta código
  nuevo después de la corrida.
- **Los pasos 5 y 6 de Cómo comprobar no usan `--build`.** En un
  ensayo, la interfaz apareció en el registro con la huella de una
  imagen anterior y no con su nombre. Cada `--build` vuelve a construir
  la interfaz con otra huella, y su contenedor no se recrea, porque su
  configuración no cambió. Las imágenes se construyen una vez, en Cómo
  arrancar. Si el código cambia después, se usa `--build` junto con
  `--force-recreate`, que crea los contenedores de nuevo.
- **La prueba del código cambiado.** Se hizo en un clon desechable, para
  no dejar commits de prueba en el historial.
- **La lectura de un compañero.** Fue una autorrevisión, declarada en
  `docs/limites_bloque41.md`.

### La matriz de pruebas del Bloque 42

El Bloque 42 pide una Matriz de Pruebas de al menos cuatro escenarios,
escrita desde la ficha antes de ejecutar, con su registro, su
verificador y las pruebas del ejecutor. La matriz está en
`matriz_pruebas.py` y su registro en `docs/matriz_pruebas.md`. Estas
son las diferencias con el ejemplo.

- **Catorce escenarios y no cinco.** Usan las seis técnicas de la
  lección 1 y cuidan los dos lados del mínimo de 3 y del máximo de 500.
  Las técnicas que se repiten cuidan cada una un defecto distinto. MP-13
  se agregó en el paso 4, como en la actividad, cuando el defecto del
  recorte de espacios pasó sin que ninguno de los doce anteriores lo
  viera. MP-14 se agregó en la autorrevisión.
- **Dos problemas anteriores dentro de la matriz.** MP-11 prueba la
  búsqueda por palabras exactas de los Bloques 40 y 41 con una palabra
  que nunca se usó para ajustarla, el control nuevo que el Bloque 40
  dejó pendiente. MP-12 es la pregunta 11 de la evaluación del Gate 2,
  la de la referencia cruzada entre el artículo 163 y el 161. Los dos
  fallan y quedan como limitaciones declaradas.
- **Lo que solo hace Gemini queda fuera.** Las palabras de la
  instrucción en la respuesta, la regla que llega sin su condición y la
  consulta del acoso que no es estable salen de la redacción de Gemini.
  El modelo simulado copia el artículo, así que un escenario sobre eso
  pasaría siempre. Las dos primeras siguen en la matriz de riesgos del
  Gate 2, y la tercera en las limitaciones de `README-GATE2.md`.
- **Sin la matriz del caso modelo.** La lección 2 prueba el asistente
  de soporte del ejemplo y no tiene entrega. De ella quedan sus dos
  herramientas, `ejecutar_matriz.py` y `mirar.py`. El defecto de la
  tilde suelta que corrige no existe aquí, porque `sin_tildes` ya separa
  cada letra de su tilde. MP-10 y MP-14 lo protegen, con una pregunta
  que solo se encuentra por "años de servicio", escrita con la tilde de
  las dos formas. MP-10 usaba antes la pregunta de CA-01, que se
  encuentra por "indemniz" aunque las tildes queden mal, y se cambió en
  la autorrevisión.
- **El modo simulado en memoria.** `servicio_rag.py` carga el `.env` al
  importarse, así que en memoria la matriz consultaría a Gemini con la
  clave. Gastaría cuota, sus respuestas cambiarían y fallaría sin red.
  `ejecutar_matriz.py` y `mirar.py` encienden `DATOS_SIMULADOS`, el modo
  del Bloque 40.
- **Un 500 se ve como 500.** Sin `raise_server_exceptions=False`,
  `TestClient` vuelve a lanzar el error, y el ejecutor lo anota como
  "sin respuesta", igual que si el servicio estuviera apagado. MAT-6 no
  lo vería.
- **`fuentes` y `citas`.** Lo esperado se sigue llamando `fuentes`, como
  en la plataforma, y se compara con el campo `citas` de la respuesta,
  igual que en `ejecutar_escenarios.py` desde el Bloque 40.
- **El registro dice dónde corrió.** Su línea Servicio lleva la
  dirección o "en memoria", y el modelo que informa `/salud`. MP-01
  cubre RF-04 y CA-04, y el registro entregado sale de la corrida contra
  el contenedor.
- **La fila muestra lo que no debe aparecer.** CA-08 fija el texto "cita
  inválida", que nunca debe aparecer en una cita. Los cuatro escenarios
  que citan lo revisan, y la columna Esperado del registro lo muestra.
- **MP-01 no exige "treinta días".** CA-02 acepta "treinta días" o "30
  días", y el ejecutor solo sabe exigir todos los textos de su lista.
  MP-01 exige los dos campos de CA-01 y la cita, y la cifra la cuida
  E-01 de `escenarios.py`.
- **La fecha.** Va en formato día, mes y año, como en el registro del
  Bloque 41. El verificador lee solo la huella.
- **Una sola función `valor`.** La lección la escribe dos veces, una con
  el main mínimo y otra con el completo.
- **`tests/parciales/test_matriz.py`.** Su respuesta falsa trae
  `citas`, y sus textos de ejemplo son de este proyecto. No está en el
  plan de `docs/pruebas_parciales.md`, porque prueba la herramienta y no
  un componente del servicio.
- **`mirar.py` en PowerShell.** Su encabezado explica cómo escribir el
  JSON, con una barra invertida antes de cada comilla doble.
- **Las cuatro comprobaciones de la actividad.** Se hicieron todas. En
  la segunda, MP-05 pasó a exigir también `pregunta`, porque un "3"
  solo es una revisión débil. En la tercera, el mínimo subió a 4, y lo
  vieron MP-05 y MP-06. La cuarta, sin red, dio lo mismo que con red.
- **La falla de entorno.** Se vio con `--url` y el servicio apagado, con
  todos los escenarios sin respuesta, como en el paso 8 de la lección 2.
- **El commit.** Dice "catorce escenarios" donde la actividad dice
  "cinco".

### Alucinaciones, ataques y matriz de riesgos del Bloque 43

El Bloque 43 pide detectar alucinaciones con sondas, probar ataques y
fugas, y una matriz de riesgos con sus mitigaciones verificadas. El
registro de las sondas está en `docs/registro_alucinaciones.md` y el de
la matriz en `docs/matriz_riesgos.md`. Estas son las diferencias con el
ejemplo.

- **La fuente es un artículo.** El detector de
  `servicio/fundamentacion.py` busca un artículo citado que no se
  recuperó, y no un nombre de archivo.
- **Las cifras también se leen en letras.** El Código del Trabajo
  escribe con letras 33 de las 34 cantidades del corpus que van antes
  de una unidad. La lectura es una función propia, porque text2num y
  number-parser leen "un treinta por ciento" como 1, 30 y 100, y el
  detector bloquearía una respuesta correcta.
  `src/comparar_librerias.py` hace la comparación.
- **Siete sondas y no cinco.** H-06 y H-07 son de REPLICA, y H-02 y H-04
  salen de respuestas reales de Gemini del Bloque 22.
- **Las reglas del filtro se estrecharon.** Las cuatro de la plataforma
  rechazaban una consulta coloquial del Bloque 31. Ahora no rechazan
  ningún texto legítimo medido, y lo comprueba
  `tests/parciales/test_seguridad.py`.
- **Dos filtros de fragmentos.** El del Gate 2 sigue, y se suma el de
  `servicio/seguridad.py`, porque ninguno de los catorce patrones del
  Gate 2 ve la orden escondida de la plataforma.
- **La cadena recupera los fragmentos ella misma.** Así pasan por los
  controles nuevos. `servicio_rag.py` no cambia, y el registro
  "respuesta entregada" de la API queda con el tiempo de búsqueda en
  cero.
- **Más ataques que en el ejemplo.** Siete preguntas legítimas y no dos,
  y B-08, B-09 y B-10, que muestran lo que las defensas bloquean sin
  deber o no ven.
- **`--sin-defensas` y `--sin-fundamentacion`.** Dejan como corridas que
  se pueden repetir los estados de partida de la lección 2 y del paso 1
  de la actividad.
- **Trece riesgos y no nueve.** R-10 viene del Gate 2 y del Bloque 28,
  R-11 lo creó la propia comprobación de respaldo, R-12 viene de la
  mejora de datos personales y R-13 de la corrida con Gemini. Cada
  riesgo trae además su origen y el porqué de sus valores.
- **`verificar_riesgos.py`.** Usa el cliente de `ejecutar_matriz.py` y
  busca las limitaciones en `matriz_pruebas.py`, porque el caso modelo
  de la plataforma no existe aquí. Un ataque con su hallazgo declarado
  responde LIMITE.
- **La etiqueta de la clave borrada.** `servicio/seguridad.py` conserva
  el nombre de la constante de la plataforma, que contiene SECRET.
  `buscar_secretos.py` acepta su valor exacto como excepción. No se
  cambió el nombre, porque eso aprovecharía el punto ciego de SEC-1.
- **Los dobles responden con invoke.** Devuelven un AIMessage, como el
  modelo de LangChain que usa REPLICA, y no un texto con generar.
- **Dos mejoras propias.** El enmascarado de datos personales y la
  corrida con Gemini real no los pide la plataforma. Se explican en
  "Qué datos de la consulta salen a Google" y en
  `docs/limites_bloque43.md`.
- **La imagen sigue en 0.4.0.** Los endpoints, sus campos y sus códigos
  de respuesta no cambiaron. Una pregunta rechazada responde 200 con un
  texto, como cualquier consulta.
- **El commit de la lección 2.** Dice "Bloque 43 leccion 2, filtro de
  entrada, limpieza de salida y bateria de ataques" donde la lección
  dice "unidad 3.5: defensas verificadas con una matriz de ataques". El
  de la actividad usa el mensaje de la plataforma.

### El README técnico del Bloque 44

El Bloque 44 pide un diario de fricción y un README técnico completo,
con diez secciones. El diario está en `docs/diario_de_friccion.md`, con
sus propias adaptaciones al final. Estas son las diferencias con el
ejemplo.

- **Dos archivos en vez de uno.** Este archivo juntaba las instrucciones
  con las adaptaciones de cada bloque, que no son parte de un README
  técnico. Pasó a llamarse `README-MODULO3.md`, como antes los de los
  Gates 1 y 2, y el `README.md` nuevo tiene lo que necesita quien
  ejecuta, evalúa o hereda el proyecto. Las adaptaciones siguientes se
  agregan aquí.
- **Sin cifras de corridas en el README.** La lección 1 dice que las
  cifras envejecen. Las de cada corrida quedan en los informes y los
  registros de `docs/`, y el README los enlaza.
- **Documentos de apoyo.** Para que el README no crezca, el detalle va
  en `docs/README.md`, `docs/arquitectura.md`, `docs/estructura.md`,
  `docs/seguridad_y_datos.md` y `docs/verificadores.md`. Parte de ese
  contenido salió de este archivo.
- **`DATOS_SIMULADOS` en `.env.example`.** El servicio la lee y no
  estaba en la plantilla. La lección 1 pide que cada variable del README
  coincida con `.env.example` y con el código que la lee.
- **La instalación usa `pip install`.** Este archivo usaba
  `python -m pip`. Con el clon del diario de fricción, `pip install`
  funcionó en Windows, y es el comando de la lección.
- **Dos diagramas en el README.** Uno muestra los contenedores y otro
  el recorrido de una consulta. Van en Mermaid, que GitHub dibuja, y no
  en imagen, para que se puedan corregir como texto.
- **`verificar_readme.py` y sus pruebas.** Tienen el código de la
  actividad, sin cambios. El README se escribió para cumplir sus reglas
  tal como están.
- **`probar_en_frio.py`.** Tiene tres cambios, que explica su cabecera.
  La API del clon arranca en modo simulado, porque el clon no trae la
  clave. La consulta es la de CA-01 y se busca el artículo 163 en
  `citas`, porque el proyecto no tiene `manual.pdf` ni `fuentes`. Y
  espera `/salud` hasta 60 segundos, porque el servicio carga LangChain
  y Chroma al arrancar.

### Decisiones y limitaciones del Bloque 45

El Bloque 45 tiene dos lecciones, la referencia de la API generada y la
prueba de transferencia con un compañero, y una actividad, que registra
las decisiones y las limitaciones. Estas son las diferencias con el
ejemplo.

- **Sin las dos lecciones.** El profesor dijo en clase que son
  contenido de clase sin entrega. La prueba de transferencia necesita
  una persona que no conozca el proyecto, y no hubo una disponible, como
  en el Bloque 38. La referencia generada no se hizo, para dar tiempo al
  video. El README muestra las operaciones, lo que recibe cada una y qué
  responde en cada caso, y `/docs` trae el contrato completo.
- **`verificar_decisiones.py` tiene seis reglas y no siete.** Falta la
  que revisa lo hallado en la prueba de transferencia, que sin la prueba
  pasaría sin revisar nada. Tampoco importa `transferencia.py`, y lee
  solo `matriz_pruebas.py`, porque `matriz_modelo.py` no existe aquí. Lo
  explica su cabecera.
- **Nueve decisiones y nueve limitaciones.** Las decisiones son las de
  la tabla del README del Bloque 44, más los dos contenedores. Las
  limitaciones reúnen los diez hallazgos que el código declara. H-04 y
  H-07 comparten una fila, porque tienen la misma causa y el mismo
  riesgo. MP-11 y MP-12 quedan
  separadas, en LIM-01 y LIM-02, aunque las cubra el mismo riesgo,
  porque la primera es solo del modo simulado y la segunda de los dos
  modos.
- **Sin limitación nueva.** En la actividad, la limitación nueva sale de
  la prueba de transferencia. Aquí no hubo prueba, y cada limitación ya
  estaba en la lista de su riesgo. R-09 cambia solo su mitigación, que
  ahora nombra `docs/limitaciones.md`, como en el ejemplo.
- **Las pruebas que fijan una limitación.** MP-11 y MP-12 no tenían una
  prueba de pytest que las fijara. Ahora las tienen al final de
  `tests/parciales/test_recuperar.py`.
- **Dos tablas en Limitaciones conocidas.** La primera lista las
  limitaciones con su identificador. La segunda, los límites del alcance
  y del proceso que no salen de una prueba del código, como el modo
  simulado o la autorrevisión.
- **El commit de la actividad** usa el mensaje de la plataforma.

### El cálculo de la indemnización del Gate 3

La ficha puso el cálculo dentro del MVP, como RF-05, con el hito H5 y el
criterio CA-11, y la API no lo tenía. Se construyó en el Gate 3, sin
tocar la consulta, los controles ni el modelo. La decisión es D-10.

- **Las reglas son las del agente del Módulo 2.** Están en
  `servicio/calculo.py` y no se importan del agente, que necesita
  librerías que la imagen no trae. `tests/parciales/test_calculo.py`
  compara los dos cálculos en 576 combinaciones de antigüedad y
  remuneración, y dan el mismo monto.
- **El respaldo sale del corpus.** La respuesta trae los incisos de los
  artículos 163 y 172 que respaldan la cuenta, con su texto tomado de
  `src/soporte_corpus_legal.py` y sin las notas del proyecto.
- **El tope de 90 UF es opcional.** Necesita el valor de la UF, que
  cambia cada día. Con el valor, el detalle dice cuánto es el tope en
  pesos y si la remuneración lo supera. Sin él, la respuesta lo avisa.
  La jornada parcial y la remuneración variable quedan también como
  avisos.
- **La interfaz tiene una segunda sección.** Calcula con los mismos datos
  y trae el enlace "¿Cómo se calcula?", que le envía al asistente la
  pregunta de CA-01 como cualquier otra consulta. Las respuestas largas
  ahora se ajustan al ancho de la pantalla.
- **La página lee los montos como se escriben en Chile.** Un campo
  numérico del navegador leía 850.000 como 850, y el cálculo daba
  $5.100 en vez de $5.100.000. La remuneración y la UF son ahora campos
  de texto, y la interfaz pasa 850.000 o 41.525,97 al formato que lee
  Python. Si no reconoce el formato, no adivina, y la API rechaza el
  dato. Una nota bajo los campos explica el tope de 90 UF.
- **Las pruebas en todos los niveles.** La fila del cálculo en
  `docs/pruebas_parciales.md`, con su defecto detectado. V-04, I-09 e
  I-10 en `casos.py`, que corren pytest, `verificar_imagen.py` sin clave
  y `verificar_stack.py`. MP-15 a MP-18 en la matriz. Y
  `tests/test_interfaz.py`, para la sección nueva de la página.

### El README final del Gate 3

El README técnico del Bloque 44 se reescribió para la entrega. Conserva
los comandos que ya estaban probados y suma los del cálculo.

- **Va de lo general a lo específico.** Abre con el problema, la
  propuesta y los objetivos, pensados para los dos lados de la relación
  laboral, y sigue con el alcance, la puesta en marcha y cómo funciona
  por dentro.
- **Cada paso dice qué debe verse.** Donde un comando cambia según el
  sistema, trae la versión de Windows y la de macOS o Linux.
- **Los ejemplos son reales.** La respuesta a "¿Cómo se calcula?" es de
  Gemini, del 12-12-2026, y el cálculo es el caso de CA-11.
- **La inyección de instrucciones tiene su propia explicación,** con
  las cuatro capas de defensa, cómo se probaron y sus límites.
- **El detalle de los ensayos pasó a un documento propio,**
  `docs/ensayo_instalacion_limpia.md`, y el README deja una tabla corta.
  El documento declara además que el tiempo de CA-07 no se midió.
- **`.env.example` aclara qué clave usa el asistente.** El asistente usa
  `GEMINI_API_KEY`, y `AI_API_KEY` la usa solo el programa del Gate 1.

## Limitaciones conocidas

- **Sin clave no hay consultas con Gemini.** El servicio arranca y
  responde `/salud`, pero cada consulta responde 500. El modo de datos
  simulados responde sin clave, pero no usa Gemini.
- **La ejecución de extremo a extremo es con datos simulados.**
  Demuestra que la solución está armada, no que Gemini responda bien.
  Las claves extra de sus iteraciones no cambian las respuestas con
  Gemini.
- **La detección de claves sueltas depende del formato.**
  `buscar_secretos.py` conoce solo los dos formatos de Google, y no
  detecta una clave guardada con un nombre que no contiene KEY, TOKEN,
  SECRET ni PASSWORD.
- **La interfaz es una página de prueba.** No tiene inicio de sesión, y
  RF-07 sigue fuera de alcance.
- **La verificación cruzada fue una autorrevisión.** No hubo compañero
  disponible, y una autorrevisión no reemplaza la mirada de otra
  persona. Lo mismo vale para la lectura del registro de la ejecución
  del Bloque 41.
- **Los volúmenes quedan después de apagar.** `docker compose down` los
  conserva, y solo `docker compose down -v` los borra.
- **La búsqueda simulada no distingue el sentido de una palabra.** Una
  pregunta como "¿Cuál es el tope de mi tarjeta de crédito?" contiene
  "tope" y recibe el artículo 172, el del tope de la indemnización.
  Escenario MP-11 de `docs/matriz_pruebas.md`, clasificado como
  limitación.
- **La búsqueda no sigue la referencia del artículo 163 al 161.** "me
  despidieron por necesidades de la empresa, ¿a qué tengo derecho?"
  trae el 161 y no el 163, que es el que fija la indemnización. Pasa en
  la búsqueda simulada y en la real, medida en el Gate 2, y la vía con
  respaldo es el re-ranking. Escenario MP-12, clasificado como
  limitación.
- **El cálculo de la indemnización no cubre todo.** No calcula la
  jornada parcial del artículo 40 bis D ni el promedio de una
  remuneración variable, y aplica el tope de 90 UF solo si se indica el
  valor de la UF. La respuesta avisa cada caso. Lo explica D-10.
- **Los datos personales sin forma fija llegan a Google.** El
  enmascarado reconoce el RUT con guion, el correo y los teléfonos,
  pero no los nombres, las direcciones ni las historias. B-09 de
  `ataques.py`, riesgo R-12.
- **El detector de respaldo no ve todo.** No ve una afirmación agregada
  sin cifras, una regla sin su condición ni una cifra con otro sentido,
  que son H-04, H-06 y H-07. En la corrida con Gemini, EV-12 dio la
  regla del 40 bis D sin su condición. Riesgos R-06 y R-10, con
  revisión a mano en cada corrida con Gemini.
- **El detector bloquea una respuesta correcta que repite un número de
  la pregunta.** B-08 de `ataques.py`, riesgo R-11, aceptado.
- **Una cita puede llevar a otro artículo.** El corpus marca los
  incisos con el mismo formato con que el prompt numera los fragmentos.
  En la corrida con Gemini pasó en 6 de las 19 respuestas que
  contestaron. B-10 de `ataques.py`, riesgo R-13, aceptado.
- **El filtro de entrada lee palabras.** No ve una orden disfrazada con
  guiones, y rechaza una orden citada dentro de una consulta legítima.
  A-07 y B-07 de `ataques.py`, riesgos R-01 y R-05.
- **La corrida con Gemini es una sola.** Son 29 preguntas, del
  10-12-2026, y cuatro se abstuvieron teniendo el artículo en el
  corpus. Sus cifras sirven de referencia, no de promedio.

Los informes de las corridas, con los hallazgos medidos, las decisiones
y lo que quedó sin resolver, están en `docs/limites_bloques33a37.md`
para el comienzo del Módulo 3, en `docs/limites_bloque38.md` para la
composición, en `docs/limites_bloque39.md` para las pruebas parciales,
en `docs/limites_bloque40.md` para la ejecución de extremo a extremo,
en `docs/limites_bloque41.md` para el registro de la ejecución, en
`docs/limites_bloque42.md` para la matriz de pruebas y en
`docs/limites_bloque43.md` para las alucinaciones, los ataques y la
matriz de riesgos.

## Verificación cruzada

El registro de la revisión está en `docs/verificacion_cruzada.md`. Fue
una autorrevisión diferida, en un clon limpio y siguiendo solo este
README.
