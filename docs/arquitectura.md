# Arquitectura de la solución

Este documento detalla las dos vistas de la
[Vista general](../README.md#vista-general) del README. La primera
muestra qué corre y dónde. La segunda, por dónde pasa una consulta. Al
final está el cálculo de la indemnización, que no pasa por la cadena.

## Los contenedores

Docker Compose levanta dos contenedores desde la raíz del proyecto. Las
imágenes, sus versiones, los puertos y los volúmenes están en
`compose.yaml`, que es la fuente de verdad. Las dos imágenes parten de
`python:3.13-slim`.

| Contenedor | Puerto en el equipo | Qué recibe del entorno | Qué guarda |
|---|---|---|---|
| `api` | 8000 | `GEMINI_API_KEY`, `AI_MODEL` y `ENTORNO`, que Compose toma del `.env` | El índice en el volumen `vectorstore` y los registros en el volumen `logs` |
| `interfaz` | 8080, que dentro del contenedor es el 8000 | `API_URL`, fija en `http://api:8000` | Nada |

- **La interfaz espera a la API.** Arranca recién cuando la API está
  sana, y cada uno revisa su propio `/salud` cada cinco segundos.
- **La interfaz no recibe la clave.** Envía la pregunta o los datos del
  cálculo a la API por la red interna de Compose, y muestra lo que la
  API contestó, incluidos sus errores.
- **La imagen de la API lleva solo lo que el servicio usa.** Copia
  `servicio/`, `servicio_rag.py` y cuatro módulos de `src/`, que son
  `indexar_corpus.py`, `logging_rag.py`, `recuperacion.py` y
  `soporte_corpus_legal.py`. El motivo de cada línea está en la cabecera
  del `Dockerfile`.
- **Los volúmenes sobreviven a los contenedores.** `docker compose down`
  los conserva, y `docker compose down -v` los borra.

## El modo simulado

`compose.simulado.yaml` se suma a `compose.yaml` solo cuando se nombra en
el comando. Enciende `DATOS_SIMULADOS` y deja vacía la clave dentro del
contenedor. Sin Docker, el mismo modo se enciende con la variable.

| Pieza | Con Gemini | Simulado |
|---|---|---|
| Búsqueda | El índice Chroma, con los embeddings de Gemini | Palabras clave sobre el corpus, en `servicio/cadena.py` |
| Modelo | Gemini, con el prompt de `src/recuperacion.py` | Un modelo que copia cada fragmento con su cita |
| Clave dentro del contenedor | La del `.env` | Vacía |
| `/salud` | `"modelo_activo":"real"` | `"modelo_activo":"simulado"` |
| Interfaz, API, errores, controles, prompt y citas | Reales | Reales |

## Los siete pasos de una consulta

`servicio/main.py` recibe la pregunta y llama a `servicio/logica.py`, que
elige el modelo real o el simulado y corre la cadena de
`servicio/cadena.py`. La cadena hace estos siete pasos, en este orden.

| Paso | Dónde está | Qué hace | Qué pasa si se activa |
|---|---|---|---|
| 1 | `enmascarar`, en `servicio/datos_personales.py` | Quita el RUT con guion, el correo, el celular chileno y el fijo con 56 | La consulta sigue sin esos datos, y la respuesta avisa al final qué se quitó |
| 2 | `detectar_inyeccion`, en `servicio/seguridad.py` | Busca en la pregunta órdenes para el modelo | Responde "No puedo atender esa solicitud." sin buscar ni llamar a Gemini |
| 3 | `recuperar`, en `servicio_rag.py` | Trae del índice los fragmentos más cercanos a la pregunta | Es parte del flujo y no un control. La primera vez construye el índice |
| 4 | `sin_fragmentos_sospechosos`, en `servicio/cadena.py`, y el filtro del Gate 2 dentro de `servicio_rag.py` | Descarta los fragmentos que traen instrucciones escondidas | Si no queda ninguno, responde la frase de abstención sin llamar al modelo |
| 5 | `responder`, en `servicio_rag.py` | Gemini responde solo con el contexto y marca cada afirmación con el número de su fragmento | Si el contexto no alcanza, el propio modelo elige la frase de abstención |
| 6 | `limpiar_salida`, en `servicio/seguridad.py` | Cambia por una etiqueta los textos con forma de clave y los trozos de la instrucción interna | La respuesta sigue, con la etiqueta en el lugar del texto |
| 7 | `problemas_de_respaldo`, en `servicio/fundamentacion.py` | Revisa que cada artículo citado y cada cifra salgan de los fragmentos | Cambia la respuesta por la frase de abstención, sin citas |

La frase de abstención es "El contexto disponible no alcanza para
responder esta consulta.", y está en `src/recuperacion.py`. Al final, la
cadena agrega el aviso de datos personales, si hubo, y arma cada cita
como el número entre corchetes y su artículo.

Las pruebas de cada paso por separado están en `tests/parciales/`, y el
plan que las ordena en [pruebas_parciales.md](pruebas_parciales.md).

## El cálculo de la indemnización

`/calculos/indemnizacion` no pasa por la cadena ni por el modelo.
`servicio/main.py` recibe la antigüedad y la remuneración y llama a
`servicio/logica.py`, que llama a `servicio/calculo.py`. Por eso
responde igual con Gemini, en el modo simulado y sin clave. La decisión
está en [decisiones.md](decisiones.md), como D-10.

| Regla | Inciso que la respalda | Qué hace el cálculo |
|---|---|---|
| Un año de antigüedad o más | Artículo 163, inciso 1 | Con menos de doce meses, el monto es cero |
| Treinta días por año y fracción superior a seis meses | Artículo 163, inciso 2 | Los meses suman un año solo si son siete o más |
| Tope de trescientos treinta días | Artículo 163, inciso 2 | Cuenta como máximo once años |
| Qué es la última remuneración | Artículo 172, inciso 1 | Usa la remuneración que se indica |
| Tope de 90 UF | Artículo 172, inciso 3 | Con el valor de la UF, dice cuánto es el tope en pesos y lo aplica si la remuneración lo supera. Sin el valor, lo avisa |

El texto de cada inciso sale de `src/soporte_corpus_legal.py`, el mismo
corpus que usa la cadena. La jornada parcial del artículo 40 bis D y el
promedio de una remuneración variable quedan como avisos en la
respuesta.

En la página, la remuneración y la UF aceptan los montos escritos como
se escriben en Chile, como 850.000 o 41.525,97. `interfaz/main.py` los
pasa al formato que lee Python antes de enviarlos, y si no reconoce el
formato, deja que la API los rechace. Una nota bajo los campos explica
el tope de 90 UF.

## Qué sale del equipo

En el modo con Gemini, cada consulta sale a Google dos veces, para el
embedding de la búsqueda y para la respuesta del modelo. Antes de salir
ya pasó por el paso 1. Qué dicen los términos de Google sobre esos datos
está en [seguridad_y_datos.md](seguridad_y_datos.md). En el modo
simulado no sale nada, y el cálculo nunca envía datos fuera del equipo.

## Los diagramas anteriores

Los diagramas en imagen de la carpeta se conservan como registro de cada
etapa. Ninguno describe la solución actual.

| Archivo | Qué muestra |
|---|---|
| `diagrama_arquitectura.png` | La arquitectura de la miniaplicación en el Bloque 8 |
| `diagrama_arquitectura_actualizado.png` | La miniaplicación al día del Gate 1 |
| `diagrama_flujo_servicio_rag.png` | El flujo de una consulta en `servicio_rag.py`, del Gate 2 |
| `diagrama_arquitectura_modulo3.png` | El diseño del Módulo 3 antes de construirlo, con un solo contenedor y el endpoint de cálculo que la API no tiene |
