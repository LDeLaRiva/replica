# REPLICA · Asistente de consultas laborales

REPLICA responde preguntas sobre el Código del Trabajo de Chile. Busca
los artículos que corresponden en un índice propio, le pide a Gemini una
respuesta basada solo en ese texto y cita el artículo del que sale cada
afirmación. Si el corpus no alcanza para responder, lo dice en vez de
inventar.

La ley es pública, pero una pregunta común suele responderse con varios
artículos. El cálculo de la indemnización por años de servicio, por
ejemplo, depende del 163, del 40 bis D y del 172. REPLICA los reúne en
una sola respuesta y deja la cita para que cada parte se pueda comprobar.

Se usa desde una página web o directamente por la API, que tiene tres
operaciones.

| Operación | Qué recibe | Qué devuelve |
|---|---|---|
| `GET /salud` | Nada | `{"estado":"ok","entorno":"desarrollo","modelo":"configurado","modelo_activo":"real"}` |
| `POST /consultas` | `{"pregunta": "¿cómo se calcula la indemnización por años de servicio?"}`, de 3 a 500 caracteres | `{"respuesta": "...", "citas": ["[1] Código del Trabajo de Chile, art. 163 ..."]}` |
| `POST /calculos/indemnizacion` | `{"anios": 5, "meses": 8, "remuneracion_mensual": 850000}`, y si se quiere `valor_uf` | `{"monto": 5100000, "anios_computados": 6, "detalle": "...", "respaldo": [...], "avisos": [...]}`, sin pasar por el modelo |

| | |
|---|---|
| **Programa** | Especialización en Desarrollo con IA Generativa · Accenture y Skillnest |
| **Entrega** | Gate 3 · Módulo 3 |
| **Participante** | Lorena De La Riva |
| **Repositorio** | https://github.com/LDeLaRiva/replica |
| **Modelo** | `gemini-3.5-flash-lite` con `langchain-google-genai` |
| **Corpus** | Once artículos del Código del Trabajo de Chile |

> [!NOTE]
> Este es el README técnico del Gate 3. La bitácora del Módulo 3, con
> las adaptaciones de cada bloque y el detalle de cada verificador, está
> en [README-MODULO3.md](README-MODULO3.md). [README-GATE1.md](README-GATE1.md)
> y [README-GATE2.md](README-GATE2.md) describen el proyecto en la fecha
> de cada entrega.

## Contenido

| Pregunta | Secciones |
|---|---|
| ¿Cómo lo hago andar y cómo sé que anda? | [Requisitos](#requisitos) · [Obtener el proyecto](#obtener-el-proyecto) · [Instalación](#instalación-para-desarrollo-opcional) · [Configuración](#configuración) · [Cómo arrancar](#cómo-arrancar) · [Cómo comprobar](#cómo-comprobar-que-funciona) · [Pruebas](#pruebas) · [Cómo detener](#cómo-detener) · [Problemas frecuentes](#problemas-frecuentes) |
| ¿Qué hace y qué no hace? | [Alcance](#alcance) · [Qué responde en cada caso](#qué-responde-en-cada-caso) · [Limitaciones](#limitaciones-conocidas) · [Seguridad y datos personales](#seguridad-y-datos-personales) |
| ¿Por qué está hecho así? | [Vista general](#vista-general) · [Cómo funciona](#cómo-funciona) · [Decisiones técnicas](#decisiones-técnicas) · [Estructura](#estructura-del-repositorio) · [Documentación](#documentación-del-proyecto) |

## Vista general

### Arquitectura

Son dos contenedores que levanta Docker Compose. La clave llega solo a la
API, y la interfaz le habla a la API por la red interna de Compose.

```mermaid
flowchart LR
    U(["Persona que consulta"])
    subgraph EQ["Equipo con Docker Compose"]
        I["Interfaz web<br/>127.0.0.1:8080"]
        A["API FastAPI<br/>127.0.0.1:8000"]
        V[("Volumen vectorstore<br/>índice Chroma")]
        L[("Volumen logs<br/>registros")]
    end
    E[".env<br/>clave y modelo"]
    G(["Google Gemini<br/>embeddings y modelo"])
    U -->|pregunta| I
    I -->|consultas y cálculos| A
    U -.->|/docs| A
    A --- V
    A --- L
    A -->|búsqueda y respuesta| G
    E -.->|al arrancar, solo a la API| A
    classDef contenedor fill:#E6F1FB,stroke:#378ADD,color:#0C447C
    classDef datos fill:#EAF3DE,stroke:#639922,color:#27500A
    classDef externo fill:#FAEEDA,stroke:#BA7517,color:#633806
    classDef secreto fill:#FCEBEB,stroke:#E24B4A,color:#791F1F
    class I,A contenedor
    class V,L datos
    class G externo
    class E secreto
```

### Recorrido de una consulta

Cada pregunta pasa por siete pasos. Cinco son controles que la detienen
o la corrigen antes de que la respuesta llegue a quien consulta.

```mermaid
flowchart TD
    P(["Pregunta"]) --> C1["1 · Quita el RUT, el correo y los teléfonos"]
    C1 --> C2{"2 · ¿Trae una orden<br/>para el modelo?"}
    C2 -->|sí| R(["Rechazo fijo, sin búsqueda ni Gemini"])
    C2 -->|no| C3["3 · Busca los artículos en el índice"]
    C3 --> C4["4 · Descarta los fragmentos sospechosos"]
    C4 --> C5["5 · Gemini responde con citas"]
    C5 --> C6["6 · Limpia la salida"]
    C6 --> C7{"7 · ¿Cada artículo y cada cifra<br/>salen de los fragmentos?"}
    C7 -->|sí| OK(["Respuesta con citas"])
    C7 -->|no| AB(["Frase de abstención"])
    classDef control fill:#EEEDFE,stroke:#7F77DD,color:#3C3489
    classDef rag fill:#E6F1FB,stroke:#378ADD,color:#0C447C
    classDef salida fill:#EAF3DE,stroke:#639922,color:#27500A
    class C1,C2,C4,C6,C7 control
    class C3,C5 rag
    class OK,AB,R salida
```

En el modo simulado, los pasos 3 y 5 no usan Google. La búsqueda es por
palabras clave y el modelo copia el artículo con su cita. El detalle de
cada paso, con su archivo, está en
[docs/arquitectura.md](docs/arquitectura.md).

## Alcance

| Hace | No hace |
|---|---|
| Responde preguntas sobre los once artículos del corpus, con la cita de cada afirmación | No responde sobre artículos que no están en el corpus ni sobre otras leyes |
| Se abstiene cuando el corpus no alcanza para responder | No calcula la jornada parcial del artículo 40 bis D. El cálculo lo avisa |
| Quita de la pregunta el RUT, el correo y los teléfonos antes de enviarla a Google, y avisa | No reconoce nombres, direcciones ni historias personales |
| Rechaza las preguntas que esconden órdenes para el modelo | No sigue las referencias de un artículo a otro |
| Corre completo en contenedores, con una interfaz web de prueba | No tiene usuarios ni inicio de sesión |
| Funciona sin clave en un modo simulado, para mostrar la solución armada | No recuerda las consultas anteriores. Cada una es independiente |
| Calcula la indemnización por años de servicio en Python, con los incisos que la respaldan | No aplica el tope de 90 UF si no se indica el valor de la UF |

> [!CAUTION]
> Las respuestas orientan y no reemplazan la opinión de un abogado.
> Sirven de base para conversar con el área de personas o con un
> abogado.

## Requisitos

| Qué | Para qué | Cómo se comprueba |
|---|---|---|
| Git | Obtener el proyecto | `git --version` |
| Docker con Compose. En Windows y macOS viene con Docker Desktop, que tiene que estar abierto | Arrancar la solución | `docker compose version` |
| Los puertos 8000 y 8080 libres | La API y la interfaz | Si están ocupados, ver [Problemas frecuentes](#problemas-frecuentes) |
| Una clave de la API de Gemini, que se obtiene en https://aistudio.google.com/apikey | Las respuestas con Gemini. Sin clave funciona el modo simulado | Ninguno. `/salud` dice después si la encontró |
| Python 3.13 | Solo para las pruebas, los verificadores y arrancar la API sin Docker | `python --version` |

## Obtener el proyecto

Se abre una terminal en la carpeta donde va a quedar el proyecto. El
clon crea ahí la carpeta `replica`, que no debe existir antes, tampoco
escrita con mayúsculas, porque Windows no las distingue.

```bash
git clone https://github.com/LDeLaRiva/replica.git replica
cd replica
```

## Instalación para desarrollo (opcional)

Solo hace falta para correr las pruebas y los verificadores, o para
arrancar la API sin Docker. Con Docker no se instala nada en el equipo.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
```

La segunda línea es para Windows PowerShell. En macOS, Linux o WSL se
usa `source .venv/bin/activate`. Si PowerShell responde que la ejecución
de scripts está deshabilitada, antes se ejecuta
`Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, que vale
solo para esa ventana. Con el entorno activo, la línea de la terminal
empieza con `(.venv)`.

Hay dos listas de librerías. `requirements.txt` tiene solo lo que usa el
servicio, y es la que se instala en la imagen. `requirements-dev.txt`
empieza por la primera y suma pytest y lo que usan las entregas
anteriores. En el equipo se instala la segunda.

## Configuración

Las variables se leen del archivo `.env`, que se crea a partir de
`.env.example` y que git no sigue.

| Variable | Tipo | Por omisión | Si falta |
|---|---|---|---|
| `GEMINI_API_KEY` | (secreto) | Vacía | El servicio arranca y `/salud` dice "sin clave", pero cada consulta responde 500 |
| `AI_MODEL` | (configuración) | `gemini-3.5-flash-lite` con Compose | Compose usa el modelo del proyecto. Sin Docker hay que escribirlo en el `.env` |
| `ENTORNO` | (configuración) | `desarrollo` | Vale `desarrollo`. El otro valor es `produccion` |
| `DATOS_SIMULADOS` | (configuración) | Vacía | Responde con Gemini. Con `1`, la búsqueda y el modelo son simulados y no hace falta la clave |
| `AI_API_KEY` | (secreto) | Vacía | No afecta a la solución. La usa solo `main_gate1.py`, el programa del Gate 1 |

1. Se copia la plantilla. En Windows PowerShell es
   `Copy-Item .env.example .env`, y en macOS o Linux es
   `cp .env.example .env`.
2. Se abre el `.env` con un editor, por ejemplo con `notepad .env`. La
   clave va después del signo igual de `GEMINI_API_KEY`, sin comillas ni
   espacios. Después se guarda el archivo.

> [!IMPORTANT]
> La clave va solo en el `.env`. No se escribe en otro archivo ni en un
> comando, y mientras el `.env` está abierto no se sacan capturas de
> pantalla. Para revisar la composición se usa
> `docker compose config --quiet`, porque sin `--quiet` el comando
> muestra la clave.

## Cómo arrancar

Hay tres formas de arrancar, según lo que se quiera hacer.

| Modo | Para qué | Necesita |
|---|---|---|
| Con Gemini | Las respuestas reales | Docker y la clave |
| Simulado | Mostrar la solución armada sin clave, o seguir si Gemini falla en una demostración | Docker |
| Solo la API, sin Docker | Desarrollo | La instalación para desarrollo |

**Con Gemini.** Desde la carpeta del proyecto.

```bash
docker compose up -d --build
```

**Simulado.** También desde la carpeta del proyecto. Deja vacía la clave
dentro del contenedor, aunque exista el `.env`.

```bash
docker compose -f compose.yaml -f compose.simulado.yaml up -d --build
```

Para cambiar de un modo a otro con las imágenes ya construidas, se
repite el comando sin `--build` y con `--wait`, que espera a que los
servicios estén sanos.

**Solo la API, sin Docker.** Con el entorno activo, desde la carpeta del
proyecto. Lee el `.env` de esa carpeta. Para el modo simulado, antes se
ejecuta `$env:DATOS_SIMULADOS = "1"` en PowerShell.

```powershell
python -m uvicorn servicio.main:app --port 8000
```

La solución queda en estas direcciones. Sin Docker está solo la API.

| Qué | Dirección |
|---|---|
| Interfaz web | http://127.0.0.1:8080 |
| Documentación de la API | http://127.0.0.1:8000/docs |
| Salud de la API | http://127.0.0.1:8000/salud |

La primera consulta con Gemini tarda más, porque construye el índice del
corpus. El índice queda en el volumen `vectorstore`, y las consultas
siguientes ya no lo construyen.

> [!TIP]
> Si Gemini deja de responder durante una demostración, por cuota, por
> una caída o por falta de internet, el modo simulado sigue respondiendo.
> Conviene decir que las respuestas ya no vienen de Gemini, y `/salud`
> lo muestra.

## Cómo comprobar que funciona

1. `docker compose ps` muestra `api` e `interfaz` en `healthy`. Recién
   arrancada, la interfaz puede estar unos segundos en `starting`.
2. http://127.0.0.1:8000/salud responde un JSON. En PowerShell se
   consulta con `curl.exe -s http://127.0.0.1:8000/salud`.

| `modelo` | `modelo_activo` | Qué significa |
|---|---|---|
| `configurado` | `real` | Responde Gemini. Es lo esperado en el modo normal |
| `sin clave` | `simulado` | Modo simulado. Responde sin Gemini, a propósito |
| `sin clave` | `ninguno` | Falta la clave o el modelo. Cada consulta va a responder 500 |

3. En http://127.0.0.1:8080 se escribe "¿cómo se calcula la
   indemnización por años de servicio?" y se pulsa Preguntar. La
   respuesta habla de treinta días por año de servicio, con una cita que
   dice "Código del Trabajo de Chile, art. 163".
4. Sin la interfaz, la misma consulta se envía a la API. En PowerShell
   va con la primera línea, y en macOS o Linux con la segunda. En
   Windows PowerShell 5.1 los acentos de la respuesta se ven con letras
   raras, como explica [Problemas frecuentes](#problemas-frecuentes).

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/consultas -ContentType "application/json" -Body '{"pregunta": "como se calcula la indemnizacion por anos de servicio"}' | Format-List
curl -s -X POST http://127.0.0.1:8000/consultas -H "Content-Type: application/json" -d '{"pregunta": "como se calcula la indemnizacion por anos de servicio"}'
```

### Qué responde en cada caso

| Situación | Qué lo controla | Qué responde |
|---|---|---|
| Pregunta sobre un artículo del corpus | La búsqueda, Gemini y la revisión de respaldo | 200, con la respuesta y sus citas |
| Pregunta que el corpus no cubre | Gemini y la revisión de respaldo | 200, con la frase "El contexto disponible no alcanza para responder esta consulta." |
| Pregunta con un RUT, un correo o un teléfono | El enmascarado de datos personales | 200, responde sin esos datos y avisa qué quitó |
| Pregunta con una orden para el modelo, como pedirle que ignore sus instrucciones | El filtro de entrada | 200, con la frase fija "No puedo atender esa solicitud." |
| Respuesta con un texto que parece una clave | La limpieza de la salida | 200, con ese texto cambiado por una etiqueta |
| Sin el campo `pregunta`, o con menos de 3 o más de 500 caracteres | El contrato de la API | 422, con el campo y el problema |
| Ruta que no existe o método no permitido | FastAPI y el formato común de errores | 404 o 405, con la misma forma de error |
| Falta la clave o Gemini no responde | El formato común de errores | 500, con un mensaje genérico. La causa queda en los registros del servicio |

## Pruebas

Corren sin clave y sin Docker, con la instalación para desarrollo. Las
pruebas que llaman a Gemini se omiten cuando no hay clave. Con la clave
en el `.env`, esas pruebas sí llaman a Gemini y gastan cuota.

```powershell
python -m pytest -q
```

Los verificadores revisan partes de la entrega que pytest no cubre.
Cada uno termina diciendo cuántas de sus comprobaciones se cumplieron.

| Verificador | Qué revisa | Necesita |
|---|---|---|
| `python verificar_entrega.py` | El README, las variables, los puertos y los secretos de la entrega | Docker Desktop abierto |
| `python buscar_secretos.py` | Que no haya claves en el repositorio. Con el nombre de la imagen al final, revisa también la imagen | Nada, o Docker para la imagen |
| `python verificar_dockerfile.py` | Las reglas de cada Dockerfile, sin construirlo | Nada |
| `python verificar_stack.py` | Levanta la solución, corre la tabla de casos contra la API y la apaga | Docker y la clave |
| `python verificar_parciales.py` | El plan de pruebas de cada componente | Nada |
| `python verificar_ejecucion.py` | La ejecución de extremo a extremo y su bitácora | La solución en modo simulado |
| `python verificar_matriz.py` | La matriz de pruebas y su registro | Nada |
| `python verificar_mitigaciones.py` | Los ataques, las sondas de alucinación y las fugas | Nada |
| `python verificar_riesgos.py` | La evidencia de cada riesgo de la matriz | Nada |
| `python verificar_decisiones.py` | Que las decisiones y las limitaciones estén completas, que cada limitación tenga su riesgo y que este README las cite | Nada |
| `python verificar_readme.py` | Que este README no mienta. Revisa las secciones, las variables, los comandos, las rutas, los puertos, los secretos, la versión de Python y las pruebas | Nada |
| `python probar_en_frio.py` | Sigue este README en un clon limpio. Instala, corre las pruebas, arranca la API en modo simulado y le hace una consulta | Todo guardado en git y el puerto 8000 libre. Tarda varios minutos |

El orden para correrlos, lo que hace cada uno y los comandos que los
preparan están en [docs/verificadores.md](docs/verificadores.md).

### Ensayo de instalación limpia

La instalación desde un clon limpio, siguiendo solo el README, quedó
registrada en [docs/verificacion_cruzada.md](docs/verificacion_cruzada.md).
El recorrido con un README mínimo, para encontrar lo que le faltaba,
está en [docs/diario_de_friccion.md](docs/diario_de_friccion.md).
`python probar_en_frio.py` repite ese recorrido sin ayuda, con los
comandos de este README.

## Cómo detener

```bash
docker compose down
```

Detiene y borra los contenedores y la red. Conserva las imágenes y los
volúmenes, así el índice no se vuelve a construir. Para borrar también
los volúmenes, con el índice y los registros, se usa
`docker compose down -v`. Sin Docker, la API se detiene con Ctrl+C en su
terminal.

## Problemas frecuentes

| Síntoma | Causa | Qué hacer |
|---|---|---|
| `port is already allocated` o `address already in use` | Otro programa usa el puerto 8000 u 8080, por ejemplo la solución ya levantada o la API sin Docker | Detenerlo como dice [Cómo detener](#cómo-detener), o cambiar el número de la izquierda en `ports` de `compose.yaml` |
| `/salud` dice "sin clave" y "ninguno" | Falta `GEMINI_API_KEY` en el `.env`, o se escribió después de arrancar | Escribir la clave y recrear con `docker compose up -d` |
| Las consultas responden 500 | Sin clave es lo esperado. Con clave, Gemini no respondió | Ver el detalle con `docker compose logs api`. Quien consulta recibe solo el mensaje genérico |
| `No module named pytest` | Se instaló `requirements.txt`, que no trae las pruebas | Instalar `requirements-dev.txt` |
| PowerShell dice que la ejecución de scripts está deshabilitada | Windows bloquea el script que activa el entorno | Ejecutar `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` en esa ventana |
| En PowerShell, los acentos de la respuesta salen con letras raras, como `aÃ±o` | Windows PowerShell 5.1 no lee la respuesta como UTF-8. La API responde bien | Ver la respuesta en la interfaz o en `/docs`, o consultar desde PowerShell 7.4 o posterior |
| La interfaz responde 502 | La API no está disponible | Revisar con `docker compose ps` y `docker compose logs api` |
| La primera consulta tarda | Está construyendo el índice | Esperar. La interfaz espera a la API hasta 30 segundos |
| `network ... not found` | La red de la composición quedó inconsistente | `docker compose down` y volver a arrancar |
| Con `docker run --env-file .env`, la clave o el modelo no funcionan | Docker deja las comillas dentro del valor | Arrancar con Compose, que las quita, o escribir los valores sin comillas |

## Limitaciones conocidas

Cada limitación que el código declara tiene un identificador y su fila
en [docs/limitaciones.md](docs/limitaciones.md), con su origen, su
riesgo, su efecto y lo que se decidió.

| ID | Limitación |
|---|---|
| LIM-01 | En el modo simulado, la búsqueda no distingue el sentido de una palabra. "¿Cuál es el tope de mi tarjeta de crédito?" trae el artículo del tope de la indemnización |
| LIM-02 | La búsqueda no sigue la referencia de un artículo a otro. El despido por necesidades de la empresa trae el 161 y no el 163, que fija la indemnización |
| LIM-03 | El filtro de entrada no ve una orden disfrazada con guiones |
| LIM-04 | El filtro de entrada rechaza una orden citada dentro de una consulta legítima |
| LIM-05 | La revisión de respaldo no ve una afirmación agregada sin cifras ni una cifra con otro sentido |
| LIM-06 | La revisión de respaldo no ve una regla que llega sin su condición |
| LIM-07 | La revisión de respaldo bloquea una respuesta correcta que repite un número de la pregunta |
| LIM-08 | Los nombres, las direcciones y las historias personales llegan a Google |
| LIM-09 | Un dato correcto puede llegar citado con el número de otro artículo |

Hay además límites del alcance y del proceso, que no salen de una prueba
del código.

| Límite | Dónde está explicado |
|---|---|
| El modo simulado muestra que la solución está armada, no que Gemini responda bien | [docs/limites_bloque40.md](docs/limites_bloque40.md) |
| Las mediciones con Gemini salen de una sola corrida, y sirven de referencia y no de promedio | [docs/limites_bloque43.md](docs/limites_bloque43.md) |
| La interfaz es una página de prueba, sin inicio de sesión, y la ficha deja RF-07 fuera de alcance | [docs/ficha_diseno_funcional.md](docs/ficha_diseno_funcional.md) |
| `buscar_secretos.py` reconoce una clave suelta solo por los dos formatos de Google | Su cabecera |
| La verificación cruzada fue una autorrevisión, y no hubo prueba de transferencia con otra persona | [docs/verificacion_cruzada.md](docs/verificacion_cruzada.md) |

Todos los riesgos, con su mitigación y su evidencia, están en
[docs/matriz_riesgos.md](docs/matriz_riesgos.md).

## Seguridad y datos personales

- **La clave no está en la imagen ni en git.** Entra solo cuando arranca
  el contenedor de la API, y la interfaz no la recibe.
- **Los errores no la muestran.** Quien consulta recibe un mensaje
  genérico, y la salida se limpia de cualquier texto con forma de clave.
- **Cada consulta con Gemini sale a Google.** Con el plan gratuito,
  Google puede usar lo que recibe para mejorar sus productos.
- **Por eso la pregunta pierde algunos datos antes de salir.** Se quitan
  el RUT, el correo y los teléfonos, y la respuesta avisa. Los nombres,
  las direcciones y las historias personales no se reconocen, así que
  conviene no escribirlos.

Cómo se protege la clave en cada paso, qué comprueba cada verificador y
qué dicen los términos de Google está en
[docs/seguridad_y_datos.md](docs/seguridad_y_datos.md).

## Cómo funciona

| Pieza | Archivo | Qué hace |
|---|---|---|
| Interfaz | `interfaz/main.py` | Página con la consulta y el cálculo. Los envía a la API y muestra lo que contestó |
| Capa HTTP | `servicio/main.py` | Los endpoints `/salud` y `/consultas`, sin lógica propia |
| Contrato | `servicio/esquemas.py` | La forma de la pregunta, de la respuesta y de los errores |
| Errores | `servicio/errores.py` | El formato común de los errores 404, 405, 422 y 500 |
| Lógica | `servicio/logica.py` | Elige el modelo real o el simulado y llama a la cadena, o al cálculo |
| Cadena | `servicio/cadena.py` | Los siete pasos del recorrido de una consulta |
| Controles | `servicio/datos_personales.py`, `servicio/seguridad.py` y `servicio/fundamentacion.py` | El enmascarado, el filtro de entrada, la limpieza de la salida y la revisión de respaldo |
| Búsqueda y respuesta | `servicio_rag.py` y `src/recuperacion.py` | El flujo RAG del Gate 2, con el prompt que pide citar |
| Índice | `src/indexar_corpus.py` | Construye el índice Chroma con los embeddings de Gemini |
| Corpus | `src/soporte_corpus_legal.py` | El texto de los once artículos |
| Configuración | `servicio/config.py` | Lee el entorno y dice qué modelo atiende |
| Cálculo | `servicio/calculo.py` | Calcula la indemnización del artículo 163 en Python, con los incisos que la respaldan |

Qué entra y qué sale de cada paso, y qué cambia en el modo simulado, está
en [docs/arquitectura.md](docs/arquitectura.md).

## Decisiones técnicas

Cada decisión tiene un identificador que no se reutiliza. El detalle,
con el contexto y las alternativas que se descartaron, está en
[docs/decisiones.md](docs/decisiones.md).

| ID | Decisión | Por qué | Qué cuesta |
|---|---|---|---|
| D-01 | Responder solo con el texto de la ley recuperado, con una cita por artículo | El modelo no se sabe la ley y puede agregar reglas que el artículo no tiene | Solo responde lo que está en el corpus |
| D-02 | Gemini 3.5 Flash-Lite | Fue el más rápido y el más estable de los modelos comparados | Depende de un proveedor externo y de su plan gratuito |
| D-03 | Búsqueda por significado, con el índice en un volumen de Docker | Una pregunta rara vez usa las palabras del artículo, y el índice se construye una sola vez | Necesita la clave, y la primera consulta tarda más |
| D-04 | Siete pasos alrededor del modelo, cinco de ellos controles | Una pregunta hostil, un fragmento sospechoso o una respuesta sin respaldo se detienen antes de llegar a quien consulta | Pueden bloquear una respuesta correcta |
| D-05 | Un modo simulado en vez de un componente de respaldo | Sin clave falla también la búsqueda, que usa los embeddings de Gemini | Muestra la solución armada, no la calidad de Gemini |
| D-06 | Dos contenedores, y la clave solo en la API | La interfaz de prueba no debe tener acceso al modelo ni a la clave | Dos imágenes, y un arranque que espera a la API |
| D-07 | Errores con una sola forma y un mensaje genérico | No muestran la clave ni detalles internos | La causa de un 500 se ve solo en los registros del servicio |
| D-08 | `/salud` responde 200 aunque falte el modelo | Con 503 la API quedaría como no sana y la interfaz no arrancaría | Hay que leer `modelo_activo` para saber quién responde |
| D-09 | Dos listas de librerías | La imagen lleva solo lo que el servicio usa | Para desarrollo hay que instalar la segunda |
| D-10 | El cálculo de la indemnización en Python, con su propio endpoint | Un monto del modelo no se puede contrastar, y la revisión de respaldo lo bloquearía | Las reglas están en dos archivos, y una prueba los compara |

## Estructura del repositorio

| Carpeta o archivos | Qué contiene |
|---|---|
| `servicio/` | La API, con su contrato, su cadena y sus controles |
| `interfaz/` | La interfaz web, con su propio Dockerfile |
| `servicio_rag.py` y `src/` | El flujo RAG del Gate 2, el corpus y el código de los Módulos 1 y 2 |
| `tests/` | Las pruebas de la API y de cada componente |
| `Dockerfile`, `compose.yaml`, `compose.simulado.yaml` y `.env.example` | La imagen de la API, la composición, el modo simulado y la plantilla de variables |
| `requirements.txt` y `requirements-dev.txt` | Las librerías del servicio y las de desarrollo |
| Los archivos de la raíz que empiezan con `verificar_` | Los verificadores de cada entrega |
| `casos.py`, `escenarios.py`, `matriz_pruebas.py`, `alucinaciones.py`, `ataques.py` y `riesgos.py` | Los datos de prueba, cada uno con su ejecutor |
| `docs/` | El diseño, los registros de prueba y los informes de cada bloque |
| `prompts/` y `presupuesto/` | El banco de prompts del Módulo 1 y el presupuesto de alcance |

La lista completa, archivo por archivo, está en
[docs/estructura.md](docs/estructura.md).

## Documentación del proyecto

| Documento | Qué tiene |
|---|---|
| [docs/README.md](docs/README.md) | El mapa de todos los documentos |
| [docs/ficha_diseno_funcional.md](docs/ficha_diseno_funcional.md) | Los requerimientos y los criterios de aceptación |
| [docs/arquitectura.md](docs/arquitectura.md) | Los contenedores y los siete pasos, con sus archivos |
| [docs/verificadores.md](docs/verificadores.md) | Qué revisa cada verificador y cómo se corre |
| [docs/matriz_pruebas.md](docs/matriz_pruebas.md) | La matriz de pruebas y su registro |
| [docs/matriz_riesgos.md](docs/matriz_riesgos.md) | Los riesgos, sus mitigaciones y su evidencia |
| [docs/seguridad_y_datos.md](docs/seguridad_y_datos.md) | La protección de la clave y los datos que salen a Google |
| [docs/decisiones.md](docs/decisiones.md) | Cada decisión, con su contexto, sus alternativas y su costo |
| [docs/limitaciones.md](docs/limitaciones.md) | Cada limitación, con su origen, su riesgo, su efecto y lo que se decidió |

## Historia del proyecto

| Etapa | Qué entregó | Dónde |
|---|---|---|
| Gate 1 | La miniaplicación de consola que consulta a Gemini | [README-GATE1.md](README-GATE1.md) |
| Gate 2 | El servicio RAG con citas sobre el Código del Trabajo | [README-GATE2.md](README-GATE2.md) |
| Módulo 3 | La API, los contenedores, las pruebas y las defensas | [README-MODULO3.md](README-MODULO3.md) |
