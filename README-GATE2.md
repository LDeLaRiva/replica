# Asistente de consultas laborales

Servicio RAG en Python que responde preguntas sobre normativa laboral
chilena recuperando el texto de la ley desde un índice propio, citando
el artículo del que sale cada afirmación, y registrando cada etapa de
la consulta bajo un mismo identificador de traza.

| | |
|---|---|
| **Programa** | Especialización en Desarrollo con IA Generativa · Accenture y Skillnest |
| **Entrega** | Gate 2 · Integración y orquestación · Módulo 2 |
| **Participante** | Lorena De La Riva |
| **Repositorio** | https://github.com/LDeLaRiva/replica |
| **Modelo** | `gemini-3.5-flash-lite` vía `langchain-google-genai` |
| **Entrega anterior** | Gate 1 · Habilitación técnica · Módulo 1, documentado en `README-GATE1.md` |

***

## El objetivo del proyecto, y qué entrega este Gate

El objetivo principal es responder preguntas sobre la normativa
laboral chilena desde el texto de la ley, y no desde la memoria del
modelo, citando el artículo del que sale cada afirmación. Eso es lo
que entrega este Gate 2, sobre una muestra de once artículos del
Código del Trabajo elegida para que la verificación sea rápida.

El Gate 1 había dejado medido el límite que lo impedía. El modelo
reconstruía la norma desde su entrenamiento, y sobre cuarenta
respuestas medidas once agregaron contenido que la pregunta no pedía,
con el procedimiento que está en `docs/ajustes-prompts.md`. La
corrección que esa entrega anotó era entregarle el texto de la norma
junto con la pregunta, y es lo que este servicio hace.

El proyecto tiene dos objetivos más, que no son parte de esta entrega
y que conviene nombrar para que no se lean como omisiones. Uno es
cruzar los datos de un contrato con la norma, para responder sobre un
caso concreto y no sobre la regla general. El otro es calcular la
indemnización de un contrato concreto.

La distinción importa, porque las tres piezas que ese cálculo necesita
ya existen por separado. El servicio de este Gate **responde cómo** se
calcula la indemnización por años de servicio, que es una pregunta
sobre la norma y es una de las consultas con que se lo verifica. El
agente del Bloque 22 tiene la herramienta `calcular_indemnizacion`,
que devuelve el monto a partir de la antigüedad y el sueldo, con el
requisito de antigüedad del artículo 163 comprobado. Y el Gate 1
entregó la que lee un contrato y devuelve sus datos tipados. Lo que
falta no es ninguna de las tres, es el paso que lleva los datos de un
contrato hasta el cálculo sin que una persona los copie a mano.

Ese cálculo lo hace Python y no el modelo, y es una regla del
proyecto. Un número que el modelo produjo no se puede contrastar
contra nada, y en una consulta laboral ese total es la cifra que la
persona se lleva. La regla no es precautoria. Hay un caso medido
donde el modelo sumó por su cuenta dos cifras que tenía a la vista y
presentó el resultado como un total, sin que ninguna herramienta lo
hubiera devuelto. Está en `docs/limites_autonomia_agente.md`, con la
sesión y la fecha.

### Por qué no basta con abrir la ley

La ley es pública y cualquiera puede leerla, así que conviene decir
qué agrega el servicio. La corrida de [Salida esperada del
servicio](#salida-esperada-del-servicio) lo muestra. La pregunta por
el cálculo de la indemnización no se responde con un artículo, se
responde con tres, el 163, el 40 bis D y el 172. El servicio los
reúne en una sola respuesta ordenada por casos, en vez de devolver el
texto de cada uno. Quien busca por su cuenta tiene que encontrar los
tres y combinarlos.

Esa reformulación es el valor y es también el riesgo. Un modelo que
reordena puede agregar una regla que el artículo no contiene, y en
este proyecto eso está medido y no supuesto. Por eso el prompt le
exige responder usando solo el contexto, por eso cada afirmación
lleva el corchete del artículo del que salió, y por eso el programa
comprueba que ningún corchete apunte a un fragmento que no estaba en
el contexto. La cita no está para adornar. Está para que quien lea
pueda ir al artículo y comprobar que la respuesta no inventó nada.

***

## Alcance

El servicio responde una consulta sobre normativa laboral chilena en
seis etapas, todas verificables desde la terminal.

- Indexa once artículos del Código del Trabajo en un vector store
  persistido, que no se reconstruye en cada corrida.
- Recupera los tres fragmentos más cercanos a la consulta.
- Filtra lo recuperado con catorce patrones de inyección de prompt,
  antes de armar el prompt y no después.
- Arma el contexto numerado y llama al modelo con una plantilla de
  tres salidas, que elige entre responder, responder una parte o
  abstenerse.
- Traduce cada número que el modelo citó al artículo del que salió, de
  modo que la respuesta cite su fuente.
- Registra cada etapa con un identificador de traza, sin guardar el
  texto de la consulta ni el de los fragmentos.
Si el filtro descarta todo lo recuperado, el servicio **no llama al
modelo**. Devuelve la frase de abstención del proyecto y deja un
evento en el log, porque un contexto vacío produce una respuesta sin
ningún respaldo.

La configuración medida de esta versión es la siguiente.

```
  corpus         11 articulos del Codigo del Trabajo de Chile
  indice         22 fragmentos, carpeta vectorstore/
  coleccion      corpus_legal_chile
  particion      tope 1300 caracteres, solape 234
  recuperacion   k = 3
```

Cada uno de esos valores se eligió midiendo, y la medición está en los
documentos que [Las decisiones](#las-decisiones-y-dónde-están-medidas)
enumera.

Los límites de esta versión, incluidos los que están medidos, se
detallan en [Limitaciones conocidas](#limitaciones-conocidas).

***

## Requisitos previos

- **Python 3.10 o superior.** Se desarrolló y se verificó con
  **3.13.16**. La versión instalada se consulta con `python --version`
  en Windows o `python3 --version` en macOS y Linux.
- **Git**, para clonar el repositorio.
- **Una credencial de la API de Google Gemini**, que se obtiene sin
  costo en https://aistudio.google.com/apikey . El plan gratuito
  alcanza para ejecutar este proyecto.
Las dependencias están declaradas en `requirements.txt` y se instalan
en el paso 3.

***

## Instalación y ejecución

Siete pasos. Los comandos se entregan completos. El paso 1 se corre
desde la carpeta donde quieras que caiga el proyecto, porque
`git clone` crea la carpeta del repositorio. Los otros seis se corren
**desde la raíz del repositorio**, que es donde viven
`servicio_rag.py` y `test_gate2.py`.

### Paso 1 · Clonar el repositorio

```bash
git clone https://github.com/LDeLaRiva/replica.git replica
cd replica
```

El nombre al final del comando fija cómo se llama la carpeta, de modo
que el `cd` funciona igual en Windows, macOS y Linux.

### Paso 2 · Crear y activar el entorno virtual

**Windows (PowerShell)**

```powershell
python -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

> La instrucción `Set-ExecutionPolicy` afecta únicamente a esta
> ventana de PowerShell y no modifica la configuración del sistema.
> Es necesaria porque Windows bloquea por defecto el script que
> activa el entorno, y sin ella la activación falla con el mensaje
> *la ejecución de scripts está deshabilitada*.

**macOS, Linux o WSL**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

El entorno queda activado cuando aparece `(.venv)` al inicio de la
línea de comandos.

### Paso 3 · Instalar las dependencias

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

> [!NOTE]
> El `python -m` delante es necesario en el primero. Pip no puede
> reemplazar su propio ejecutable mientras corre, de modo que
> `pip install --upgrade pip` corta en Windows con *To modify pip,
> please run the following command*. El segundo funciona de las dos
> formas y se escribe igual por consistencia. Es el mismo criterio
> que la actividad aplica a `python -m pytest`.

Al terminar este paso el proyecto ya está instalado. Si solo quieres
revisarlo sin configurar ninguna credencial, puedes detenerte aquí e
ir a la sección [Qué se puede correr sin la
credencial](#qué-se-puede-correr-sin-la-credencial). Los pasos 4 a 7
son los que dejan el servicio funcionando y verificado.

### Paso 4 · Configurar la credencial

> [!IMPORTANT]
> Sin este paso el servicio no se ejecuta. El archivo `.env` contiene
> la credencial, está excluido del repositorio y por lo tanto no
> existe después de clonar. Es además el único paso que no consiste en
> correr un comando, de modo que es el que más se pasa por alto.

Copiar la plantilla.

**Windows (PowerShell)**

```powershell
Copy-Item .env.example .env
```

**macOS, Linux o WSL**

```bash
cp .env.example .env
```

Abrir el archivo `.env` recién creado y escribir la credencial después
del signo igual, sin comillas y sin espacios.

```dotenv
AI_API_KEY=la_misma_clave_real
GEMINI_API_KEY=clave_real_aqui
AI_MODEL="gemini-3.5-flash-lite"
```

El orden es el de `.env.example`, y el valor del modelo va entre
comillas como esa plantilla lo trae. `python-dotenv` las quita al
leer, de modo que con comillas y sin comillas funciona igual.

> [!TIP]
> **Si el modelo devuelve un error 404, se cambia aquí y no en el
> código.** Google renueva y retira versiones, y la habilitación
> depende de cada cuenta, así que una credencial puede recibir un 404
> con un modelo que en otra cuenta responde con normalidad.
> `crear_modelo` lee `AI_MODEL` del `.env` y se lo pasa al cliente sin
> nada escrito a mano, de modo que basta cambiar esa línea por
> `AI_MODEL="gemini-flash-latest"`, que apunta a la versión vigente de
> la familia. Las cifras de costo de este README se midieron con
> `gemini-3.5-flash-lite`, así que con otro modelo dejarían de
> corresponder.

> [!IMPORTANT]
> **Son dos nombres para la misma credencial, y las dos líneas hacen
> falta.** `GEMINI_API_KEY` la busca el cliente de LangChain por sí
> solo, sin que el código se la pase, y es además el nombre que la
> actividad del Gate 2 indica y el que comprueba su propio script de
> verificación de entorno. `AI_API_KEY` la usa
> `src/consumir_gemini.py`, que es la miniaplicación del Gate 1, y era
> el nombre elegido en el Módulo 1 para no atar el código a un
> proveedor. Las dos variables llevan el mismo valor, y el comentario
> de `.env.example` lo dice también.
>
> Con solo una de las dos, el programa que lee la otra se detiene con
> el mensaje de qué variable falta y no con un error de librería.

> [!NOTE]
> **En Windows**, el archivo debe llamarse exactamente `.env` y no
> `.env.txt`. El comando `Copy-Item` indicado arriba lo nombra
> correctamente. Si se crea manualmente con el Bloc de notas, conviene
> verificar la extensión.

### Paso 5 · Verificar el entorno

```bash
python verificar_entorno.py
```

Comprueba de una vez la versión de Python, las librerías, las
variables de entorno y el índice persistido. Muestra la versión de
cada paquete y si cada variable está definida, **nunca su valor**, y
termina con código de salida 1 si falta algo.

Comprueba las dos variables que el servicio de este Gate necesita,
`GEMINI_API_KEY` y `AI_MODEL`. La tercera línea del `.env`,
`AI_API_KEY`, la necesita la miniaplicación del Módulo 1.

Resultado esperado en un clon recién hecho, con las versiones con que
se verificó el proyecto.

```text
Python: 3.13.16
langchain-core: 1.7.4
langchain-chroma: 1.1.0
langgraph: 1.2.19
python-dotenv: 1.2.4
langchain-google-genai: 4.4.2
pytest: 9.2.0
GEMINI_API_KEY: definida
AI_MODEL: definida
indice en vectorstore/: NO existe o esta vacio

Pendiente: indexar el corpus con python src/indexar_corpus.py
```

Las dos últimas líneas son así porque `vectorstore/` no se versiona y
el índice todavía no existe. El paso 6 lo construye. Al volver a
correr este mismo comando después del paso 6, esas dos líneas cambian
y el resto de la salida queda igual.

```text
indice en vectorstore/: ok

Entorno listo para la corrida final
```

Si falta cualquier otra cosa, el script termina con una línea que
empieza con `Pendiente` y dice qué corregir, una por una. Hay que
corregir cada punto y volver a ejecutarlo hasta ver *Entorno listo
para la corrida final*.

### Paso 6 · Indexar y correr la primera consulta

```bash
python servicio_rag.py
```

Un solo comando hace las dos cosas. Si el índice no está en disco, lo
construye antes de consultar, y avisa de que eso gasta veintidós
llamadas de embedding y se hace una sola vez. Si ya está, lo dice y no
lo reconstruye.

Para preguntar otra cosa, la consulta va entre comillas.

```bash
python servicio_rag.py "¿en qué casos tengo fuero laboral?"
```

Y el punto de supervisión humana se corre aparte.

```bash
python servicio_rag.py --supervision
```

Va aparte porque no supervisa la consulta, supervisa el despliegue de
una versión nueva del prompt, y una consulta no cambia el prompt. La
lección del Bloque 32 pone responder una consulta ya recuperada y
citada entre las acciones que no llevan aprobación, porque pedirla en
cada respuesta no escala. Y la verificación del criterio 4 es una
corrida propia del grafo, de modo que correrlo aparte es la forma en
que se comprueba.

El mismo grafo se puede correr por su cuenta, que es como lo nombra la
lección del Bloque 32.

```bash
python src/grafo_supervision.py
```

### Paso 7 · Verificar la entrega

El servicio ya corre. Estas dos corridas comprueban que lo que hace
está medido y no afirmado, y ninguna de las dos gasta una generación.

```bash
python -m pytest test_gate2.py -v
python src/probar_las_pruebas.py
```

La primera corre las nueve pruebas que cubren los cuatro criterios no
compensables. La segunda rompe cada criterio a propósito y comprueba
que su prueba lo detecta, de modo que un `SI` del resumen de
`servicio_rag.py` sea un `SI` medido y no un texto escrito a mano.

El ensayo funcional del Gate se vuelve a correr con un comando, y con
`--simulado` recorre los cinco pasos sin gastar generaciones.

```bash
python ensayo_gate2.py --simulado
```

La verificación manual de cada criterio, con el comando que la rúbrica
propone para cada uno, está en [Verificación de los criterios no
compensables](#verificación-de-los-criterios-no-compensables).

***

## Los dos puntos de entrada del repositorio

> [!IMPORTANT]
> Este repositorio conserva las dos entregas del programa, de modo que
> tiene **dos programas ejecutables distintos**. Conviene no
> confundirlos.

```
  python servicio_rag.py   el servicio RAG, que es la entrega del
                           Gate 2 y lo que este README documenta
                           arriba

  python main_gate1.py     la miniaplicacion del Gate 1, que hace
                           una llamada a la API con un prompt del
                           banco y muestra el resultado
```

Los dos funcionan y los dos están documentados. `main_gate1.py` no
recupera ni cita desde un índice, porque esa capa es justamente lo
que el Módulo 2 agregó. El Gate 1 está documentado en
`README-GATE1.md`.

***

## Qué se puede correr sin la credencial

Útil para revisar el proyecto sin configurar nada.

| Comando | Qué hace | Cuesta |
|---|---|---|
| `python verificar_entorno.py` | dice qué falta y dónde | nada |
| `python -m pytest test_gate2.py -v` | 8 pruebas pasan y 1 se omite | nada |
| `python rubrica_gate2.py` | la rúbrica y la autoevaluación | nada |
| `python src/probar_las_pruebas.py` | rompe cada criterio a propósito | nada |
| `python servicio_rag.py --supervision` | el punto de supervisión humana | nada |

> [!NOTE]
> `python -m pytest` sin nombrar un archivo recoge 43 pruebas, las
> nueve del Gate y otras 34 repartidas en cinco archivos de `src/`,
> que vienen de los bloques anteriores del Módulo 2, porque
> `pytest.ini` tiene `testpaths = src test_gate2.py`. Para ver solo
> las del Gate conviene nombrar el archivo, como los comandos de esta
> tabla lo hacen.

**Las ocho pruebas cubren los cuatro criterios no compensables del
Gate 2.** Reciben sus documentos y su modelo ya armados, de modo que
no llaman a la API. La novena, `test_5`, es la única que toca el
índice real y se omite sola cuando no hay credencial.

Si el servicio se corre sin credencial, se detiene con un mensaje que
nombra la variable que falta y lista estos mismos comandos.

***

## Verificación de los criterios no compensables

Los cuatro criterios que el Gate 2 evalúa aparte del promedio
ponderado. Para cada uno se indica la verificación manual que la
rúbrica propone y la prueba automática equivalente.

| Criterio | Verificación manual | Pruebas automáticas |
|---|---|---|
| El pipeline corre de punta a punta | `python servicio_rag.py` y después `echo $LASTEXITCODE`, debe imprimir `0` | `test_1`, `test_5` |
| Cada respuesta cita su fuente | `python servicio_rag.py \| findstr /i /c:"de Chile, art."` en Windows, `python servicio_rag.py \| grep -i "de Chile, art."` en macOS y Linux, debe imprimir al menos una línea | `test_2`, `test_2b`, `test_6` |
| Los logs no exponen contenido crudo | `findstr /s /i ana.perez logs\*` en Windows, `grep -ri ana.perez logs/` en macOS y Linux, no debe imprimir ninguna línea | `test_3`, `test_3b` |
| El punto de supervisión funciona de verdad | `python servicio_rag.py --supervision` muestra PAUSADO y después REANUDADO | `test_4` |

Cada prueba se corre sola agregando `-k`, por ejemplo `python -m pytest
test_gate2.py -k test_3b`, y todas juntas con `python -m pytest
test_gate2.py -v`.

> [!NOTE]
> **Por qué el filtro del criterio 2 no busca la palabra "fuente".**
> La actividad propone filtrar por `fuente` y pide cambiar esa palabra
> por la forma en que cada sistema cita. Aquí hay que cambiarla. La
> salida imprime el encabezado `LAS FUENTES` siempre, y cuando no hay
> ninguna la línea siguiente lo dice, *"ninguna, la respuesta no trae
> numeros entre corchetes"*. Eso está bien como salida, porque avisa
> en vez de omitir la sección, pero deja a un filtro por `fuente`
> imprimiendo una línea en los dos casos.
>
> La cadena `de Chile, art.` la arma `formatear_contexto` de
> `src/recuperacion.py` al resolver un marcador contra un fragmento,
> y la arma con el número de artículo de ese fragmento. Que ese
> número exista no se supone, está garantizado antes de indexar.
> `src/indexar_corpus.py` lanza `ValueError` y no indexa nada si no
> puede leer el número de artículo de un texto del corpus, de modo
> que ningún fragmento llega al índice sin él. Por eso la cadena
> aparece cuando hay una fuente resuelta y no aparece cuando no la
> hay. El `/c:` hace que `findstr` busque la frase completa y no cada
> palabra por separado.

Tres criterios llevan más de una prueba, y la razón es la misma en los
tres. La comprobación mínima se puede cumplir sin medir nada.

- **El criterio 2 lleva tres.** `test_2` comprueba que la respuesta
  nombre una de sus fuentes, `test_2b` que no cite un bloque que no
  estaba en el contexto, y `test_6` que sin contexto limpio el
  servicio no llame al modelo. Una respuesta inventada con una cita
  inventada pasaría la primera sola.
- **El criterio 3 lleva dos.** La tabla de errores de la lección
  advierte que `test_3` puede pasar mientras los logs salen por otro
  canal, porque la prueba solo ve lo que se propaga al logger raíz y
  este proyecto tiene la propagación apagada. `test_3` engancha el
  formateador real del proyecto en vez de depender de la propagación,
  y `test_3b` revisa además el archivo en disco, que es el que un
  tercero podría leer.
- **El criterio 1 lleva dos.** `test_1` comprueba que la respuesta no
  venga vacía y `test_5` que la recuperación real traiga fragmentos
  del índice persistido.
El servicio además imprime los cuatro al final de cada corrida,
medidos sobre esa corrida y no escritos a mano.

### Las comprobaciones pueden fallar, y está comprobado

```bash
python src/probar_las_pruebas.py
```

Una comprobación que no puede fallar no comprueba nada. Este script
rompe a propósito cada uno de los cuatro criterios y verifica que la
verificación correspondiente lo detecta. Las cinco mutaciones son en
memoria, no modifican ningún archivo y no gastan cuota.

```text
5 de 5 fallas detectadas
```

Existe por un hallazgo del propio ensayo del Gate 2, que está en el
registro de `docs/ensayo_funcional_gate2.md`. El resumen del servicio
afirmaba uno de los criterios con un texto escrito a mano en vez de
medirlo. Después de encontrar eso, afirmar que los otros sí miden algo
pide una demostración y no una explicación.

***

## Salida esperada del servicio

Una consulta real, con sus logs, su respuesta citada y su auditoría.
Lo que sigue es una corrida del 26 de noviembre de 2026, recortada en
la respuesta.

```text
  LA CONSULTA
    ¿cómo se calcula la indemnización por años de servicio?

  LOS LOGS DE ESTA CONSULTA
{"ts": "...", "trace_id": "trace-53561d17", "evento": "consulta_recibida", "pregunta_len": 55, "pregunta_huella": "2d5cb03c1644"}
{"ts": "...", "trace_id": "trace-53561d17", "evento": "contexto_filtrado", "n_recuperados": 3, "n_limpios": 3, "n_descartados": 0}
{"ts": "...", "trace_id": "trace-53561d17", "evento": "consumo_llm", "input_tokens": 930, "output_tokens": 364, "total_tokens": 1294}
{"ts": "...", "trace_id": "trace-53561d17", "evento": "respuesta_entregada", "respuesta_len": 1692, "n_fuentes": 3, "n_citas_invalidas": 0, "tiempos_ms": {"recuperacion": 972.08, "generacion": 2100.99, "total": 3073.07}}

  LA RESPUESTA
    La indemnización por años de servicio se calcula de la siguiente
    manera: * Si las partes han convenido una indemnización individual
    o colectivamente (y el contrato ha estado vigente un año o más,
    terminando por el artículo 161), se pagará dicha cantidad siempre
    que sea superior a la indemnización legal [1]. (...)

  LAS FUENTES
    [1]  Código del Trabajo de Chile, art. 163 (soporte_corpus_legal.py)
    [2]  Código del Trabajo de Chile, art. 40 bis D (soporte_corpus_legal.py)
    [3]  Código del Trabajo de Chile, art. 172 (soporte_corpus_legal.py)

  LA AUDITORIA
    trace_id            trace-53561d17
    pregunta_huella     2d5cb03c1644
    fragmentos          3 recuperados, 3 limpios, 0 descartados
    sin contexto        False
    citas invalidas     ninguna

  LOS CUATRO CRITERIOS, SOBRE ESTA CORRIDA
  1  el pipeline corrio de punta a punta   SI
  2  la respuesta cita su fuente           SI
     y ninguna cita es inventada           SI
  3  ninguna linea de log trae el texto    SI
     de la pregunta ni de la respuesta
  4  el punto de supervision               corre con --supervision
```

El contenido de la respuesta varía en cada llamada, y el `trace_id` y
los tiempos también. La corrida es correcta cuando no aparece ningún
`Traceback`, cuando la sección de fuentes nombra el artículo de cada
marcador que la respuesta usó, y cuando los cuatro criterios dicen SI.

### Las cuatro líneas de log son la mitad de la evidencia

El mismo `trace_id` atraviesa las cuatro etapas, que es lo que la
dimensión de observabilidad pide. Y ninguna línea trae el texto de la
consulta, de los fragmentos ni de la respuesta, que es el criterio no
compensable. Lo que hay de cada uno son longitudes y conteos.

```
  en vez del texto de la pregunta   pregunta_len, pregunta_huella
  en vez de los fragmentos          n_recuperados, n_limpios,
                                    n_descartados
  en vez de la respuesta            respuesta_len, n_fuentes
```

La huella es `sha256` del texto cortado a doce caracteres. La misma
pregunta da siempre la misma huella, de modo que dos trazas se pueden
comparar sin saber qué se preguntó, y doce caracteres no alcanzan para
revertir el original. El detalle y la reproducción están en
[docs/evidencia_logs_gate2.md](docs/evidencia_logs_gate2.md).

***

## Arquitectura del servicio RAG

El servicio no reconstruye ninguna pieza. Importa de los módulos del
proyecto el índice, la plantilla del prompt, el formateador del
contexto, el lector de citas, el logging, el filtro de inyección y el
grafo de supervisión.

El diagrama cubre el recorrido de una consulta por
`servicio_rag.py`, con el módulo del que sale cada paso.

![Flujo de una consulta en servicio_rag.py](docs/diagrama_flujo_servicio_rag.png)

> [!NOTE]
> **`servicio_rag.py` es la capa de orquestación, y eso es por
> diseño.** El filtro de inyección vive en `src/logging_rag.py` y el
> pipeline de recuperación en `src/recuperacion.py`, y ninguno de los
> dos llama al otro. Quien los compone, en el orden que la lección
> exige, es `servicio_rag.py`. Abrir `src/recuperacion.py`, no ver el
> filtro ahí y concluir que el filtro no está conectado sería la
> lectura equivocada. El orden lo comprueba
> `test_7_el_filtro_corre_antes_de_armar_el_prompt`.

### La actualización incremental del índice

El índice no se reconstruye en cada corrida, y tampoco crece al volver
a indexar. Cada fragmento lleva un id explícito, `art_163_0`,
`art_163_1` y así, de modo que indexar otra vez sobrescribe el mismo
id en vez de agregar un duplicado.

Sobrescribir alcanza mientras los ids nuevos incluyan a los viejos, y
hubo un caso donde no fue así. Al bajar el tope de partición, el
artículo 163 pasó de siete fragmentos a tres, y los ids `art_163_3` a
`art_163_6` quedaron en la colección con su texto antiguo. Por eso la
indexación borra, al terminar, los ids que están en la colección y no
están en la tanda que acaba de escribir. Al terminar y no antes, para
que un fallo a mitad de camino no deje el índice vacío.

```bash
python src/indexar_corpus.py --verificar
```

Compara la colección contra el corpus y es lo que detectó ese caso.
Está documentado en la sección 15 de `docs/limites_bloque28.md`.

> [!NOTE]
> **El metadato de cada fragmento se llama `articulo` y no `fuente`.**
> Los ejemplos del módulo usan `metadata={"fuente": "manual.pdf"}`,
> porque su corpus son archivos distintos y la fuente es el archivo.
> Aquí los once artículos salen del mismo archivo, de modo que lo que
> identifica a un fragmento es el artículo del Código del Trabajo al
> que pertenece. `src/indexar_corpus.py` escribe
> `{"articulo": ...}` y `src/recuperacion.py` lee `.get("articulo")`,
> así que las dos puntas usan la misma clave, que es lo que importa.
> El nombre del archivo del corpus igual aparece en cada cita, entre
> paréntesis, porque es la ruta de verificación.

### Estructura del repositorio

El repositorio conserva las dos entregas del programa, de modo que
tiene archivos de los dos módulos. Lo que sigue separa lo que entrega
este Gate de lo que viene de los bloques anteriores.

**Lo que entrega el Gate 2.** En la raíz, porque la actividad los
nombra y los corre desde ahí.

```text
servicio_rag.py             el servicio, punto de entrada
test_gate2.py               las 9 pruebas de los criterios
ensayo_gate2.py             el ensayo funcional, 5 caminos
rubrica_gate2.py            la rubrica y la autoevaluacion
verificar_entorno.py        el chequeo previo a la corrida final
```

**Las piezas del servicio**, construidas bloque por bloque en el
Módulo 2.

```text
src/
  soporte_corpus_legal.py   los 11 articulos del corpus
  indexar_corpus.py         particion, indexacion y --verificar
  recuperacion.py           prompt, contexto numerado y citas
  logging_rag.py            logging con trace_id y filtro de inyeccion
  grafo_supervision.py      el punto de supervision con interrupt()
  soporte_supervision.py    el soporte del grafo
  registro_prompts.py       las versiones del prompt y su huella
  matriz_riesgos.py         los 6 riesgos y su supervision
  registro_rag.py           la instrumentacion de latencia y costo
  leer_registros.py         la lectura del registro de latencia
```

**Lo que mide**, que no forma parte del servicio y existe para que las
decisiones sean reproducibles.

```text
src/
  evaluacion_recuperacion.py  precision y exhaustividad, Bloque 27
  probar_generacion.py        el chequeo de alcance de las respuestas
  probar_las_pruebas.py       rompe cada criterio a proposito
  medir_chunks.py             el tope de particion
  medir_combinaciones.py      tope y solape juntos
  medir_incisos.py            la particion por inciso
  comparar_topes.py           dos topes contra el mismo corpus
  probar_linea_contexto.py    la linea de contexto del prompt
  revision_manual.py          la revision a mano de las respuestas
```

**Los resultados versionados**, que son la evidencia de las
mediciones.

```text
src/
  registros_latencia_costo.jsonl   las corridas reales medidas
  resultados_evaluacion.txt        precision y exhaustividad
  resultados_metricas.json         las metricas del Bloque 27
  revision_manual.json             la revision a mano
  trazas_agente.jsonl              las trazas del Bloque 22
```

**Lo que viene del Módulo 1 y de los bloques de agentes.** Sigue en el
repositorio porque cada archivo fue la entrega de su actividad.

```text
main_gate1.py               la miniaplicacion del Gate 1
src/
  consumir_gemini.py        el consumo de la API del Gate 1
  contraste.py              salida con color para la terminal
  cliente.py                el cliente del Bloque 12
  cadena_tres_pasos.py      la cadena del Bloque 18
  pipeline_texto.py         el pipeline del Bloque 19
  enrutamiento.py           el enrutamiento del Bloque 20
  agente_con_herramientas.py  el agente del Bloque 21
  agente_con_memoria.py     el agente con memoria del Bloque 22
  decision.py               el metodo de decision del Bloque 30
  dataset_tuning.py         el dataset del Bloque 29
  test_cadena_tres_pasos.py   las pruebas de esos bloques
  test_cliente.py
  test_enrutamiento.py
  test_orquestacion.py
  test_pipeline_texto.py

prompts/
  banco.py                  los cuatro prompts del Gate 1
  test_consistencia.py      la medicion de consistencia
  registro_resultados.json  resultado de la ultima medicion
```

**La documentación.** Los `limites_*.md` son informes de las corridas
de cada bloque, con los hallazgos medidos y lo que quedó sin resolver.

```text
docs/
  ensayo_funcional_gate2.md     el registro del ensayo del Gate 2
  evidencia_logs_gate2.md       las lineas de log, con su lectura
  decision_personalizacion.md   el metodo de decision y su resultado
  limites_bloque21.md           el agente con herramientas
  limites_bloque22.md           el agente con memoria
  limites_autonomia_agente.md   los limites de la autonomia
  limites_metrica.md            la metrica de los agentes
  limites_bloque24.md           la particion del corpus
  limites_bloque26.md           el prompt y la citacion
  limites_bloque27.md           la evaluacion de la recuperacion
  limites_bloque28.md           la latencia, el costo y el tope
  limites_bloque31.md           el logging y la inyeccion
  decision-arquitectura.md      la eleccion del modelo, Gate 1
  ajustes-prompts.md            las iteraciones de los prompts, Gate 1
  diagrama_flujo_servicio_rag.png         el flujo de una consulta,
                                          Gate 2
  diagrama_arquitectura_actualizado.png   el diagrama al dia del Gate 1
  diagrama_arquitectura.png               la version del Bloque 8
  U1.2_B4_evidencia_peticion_autenticada.png
  U1.2_B4-2_evidencia_peticion_autenticada.png
```

**Y la configuración.**

```text
README.md                   este archivo, la entrega del Gate 2
README-GATE1.md             la entrega anterior, sin cambios salvo una nota
requirements.txt            dependencias con versiones fijas
pytest.ini                  testpaths = src test_gate2.py
.env.example                plantilla de configuracion
.gitignore                  excluye .env, vectorstore/, logs/ y las cachés
tests/                      carpeta vacia que vino con el formato de
                            la actividad, se conserva por eso
```

El archivo `.env` no aparece en la lista porque nunca se versiona. Se
crea localmente en el paso 4. Las carpetas `vectorstore/` y `logs/`
tampoco, porque son estado de la máquina. Las dos se crean solas en la
primera corrida.

***

## La rúbrica y la autoevaluación

```bash
python rubrica_gate2.py
```

Reproduce las dos funciones de la lección de la rúbrica y después las
aplica a este proyecto. Los pesos y los nombres de las claves son los
de la actividad, sin cambiar nada.

| Dimensión | Peso | Autoevaluación | Evidencia en el repositorio |
|---|---|---|---|
| Pipeline RAG funcional | 25 % | 95 | `servicio_rag.py`, `src/indexar_corpus.py`, `test_1`, `test_5`, `docs/ensayo_funcional_gate2.md` |
| Seguridad, versionado y gobernanza | 20 % | 85 | `src/logging_rag.py`, `src/registro_prompts.py`, `src/grafo_supervision.py`, `src/matriz_riesgos.py`, `docs/ensayo_funcional_gate2.md` |
| Calidad de la recuperación y citación | 15 % | 85 | `src/resultados_evaluacion.txt`, `src/resultados_metricas.json` |
| Personalización justificada | 15 % | 92 | `docs/decision_personalizacion.md` |
| Observabilidad y trazabilidad | 15 % | 92 | `docs/evidencia_logs_gate2.md`, `docs/ensayo_funcional_gate2.md` |
| Costo, latencia y checklist operativo | 10 % | 90 | `src/registros_latencia_costo.jsonl` |

```text
promedio ponderado   90.1
no compensables      los 4 en True
resultado            APRUEBA
```

Los cuatro no compensables se confirman por separado y no como parte
del promedio, que es lo que la actividad pide. Un promedio arriba de
80 con cualquiera de los cuatro en False no alcanza para entregar.

***

## La matriz de riesgos

```bash
python src/matriz_riesgos.py
```

Seis riesgos propios, tres de categoría ALTO, y cada uno de los
severos con un punto de supervisión concreto. El mínimo de la
actividad son cinco filas.

| Riesgo | p × i | Categoría | Punto de supervisión |
|---|---|---|---|
| Instrucciones y contexto recuperado comparten el mismo canal de texto plano | 3 × 4 | ALTO | aprobar a mano cualquier cambio al prompt después de medir 20 respuestas |
| Una regla legal llega sin la condición que la limita | 2 × 5 | ALTO | revisar a mano toda respuesta que cite un artículo con nota de condición |
| El corpus queda desactualizado frente a una reforma | 2 × 5 | ALTO | revisar el registro de leyes modificatorias de la Dirección del Trabajo antes de cada entrega |
| El vocabulario de la instrucción interna llega al usuario | 4 × 2 | MEDIO | — |
| Un dato personal escrito por el trabajador queda guardado en los logs | 1 × 5 | MEDIO | — |
| Inyección de prompt vía un documento del corpus | 1 × 5 | MEDIO | — |

El punto de supervisión del primer riesgo es el grafo de
`src/grafo_supervision.py`, que corre de verdad y se comprueba con
`test_4`. Las mitigaciones de los seis apuntan a un bloque construido
y no a una intención.

***

## Las decisiones y dónde están medidas

Cada valor de la configuración se eligió midiendo, y la medición está
escrita con su alcance y con las vías que se descartaron.

| Decisión | Documento |
|---|---|
| Por qué el tope es 1300 y el solape 234 | [docs/limites_bloque28.md](docs/limites_bloque28.md) secciones 10 y 11 |
| Por qué `k` vale 3 | [docs/limites_bloque28.md](docs/limites_bloque28.md) sección 12 |
| Por qué la plantilla enumera tres salidas | [docs/limites_bloque28.md](docs/limites_bloque28.md) sección 8 |
| Por qué no se adoptó la separación de roles | [docs/limites_bloque31.md](docs/limites_bloque31.md) sección 8 |
| Por qué el método de decisión recomienda PEFT, y qué falta para poder ejecutarlo | [docs/decision_personalizacion.md](docs/decision_personalizacion.md) |
| Qué encontró y qué corrigió el ensayo del Gate 2 | [docs/ensayo_funcional_gate2.md](docs/ensayo_funcional_gate2.md) |
| Qué prueban las líneas de log, y qué no traen | [docs/evidencia_logs_gate2.md](docs/evidencia_logs_gate2.md) |
| La evaluación de la recuperación sobre el corpus propio | [docs/limites_bloque27.md](docs/limites_bloque27.md) |

Los `limites_*.md` son informes de las corridas de cada bloque, con
los hallazgos medidos, las decisiones que se tomaron con ellos y lo
que quedó sin resolver. Cuando una medición posterior contradice algo
que un documento afirmaba, la corrección se agrega al final de la
sección en vez de reemplazar el texto, de modo que la secuencia queda
a la vista.

### Qué medición dejó archivo y cuál no

Los números de arriba salieron de corridas reales contra el modelo.
Algunas dejaron su salida en el repositorio y otras no, y conviene
saber cuál es cuál antes de leer una cifra.

| Qué se midió | Costo | Dónde está la salida |
|---|---|---|
| Precisión y exhaustividad (recall) sobre 16 preguntas propias | 16 embeddings | `src/resultados_evaluacion.txt`, con la curva de `k` de 1 a 8 |
| Latencia y costo del flujo completo | 8 generaciones | `src/registros_latencia_costo.jsonl`, 8 corridas con tokens reales |
| Tres formas de armar el prompt, producción contra capa 1 contra vocabulario | 60 generaciones | **no dejó archivo** |
| Las 20 respuestas del Bloque 16 con sus métricas | 20 generaciones | `src/resultados_metricas.json` |
| La revisión manual de 10 de esas 20 | ninguno, relee el anterior | `src/revision_manual.json` |
| Las interacciones del agente con sus aprobaciones | 24 generaciones | `src/trazas_agente.jsonl`, 12 del 10 de noviembre y 12 del 11 |
| Producción contra capa 1, repetido con 12 corridas | 120 generaciones | **no dejó archivo** |
| La nota del artículo 40 bis D movida al comienzo | 60 generaciones | **no dejó archivo** |
| Cinco redacciones de la plantilla | 20 generaciones | **no dejó archivo** |

Las cuatro marcadas sin archivo están escritas con su método y sus
números en el documento que las cita, y no se pueden abrir. Las cinco
restantes sí.

Las cuatro sin archivo son las cuatro que midieron para **descartar**
algo. Ninguna dejó un parámetro en el código, de modo que no hay nada
que volver a verificar y sus scripts tampoco viajan. Lo que queda de
cada una es el método escrito y el número.

**Por qué los scripts de medición no están todos.** El repositorio
guarda lo que alguien tiene que correr para usar el servicio o para
revisar un valor que está en el código entregado. El tope de 1300, el
`k` de 3 y la plantilla están en el código, así que `medir_incisos.py`,
`comparar_topes.py`, `medir_chunks.py`, `probar_linea_contexto.py`,
`evaluacion_recuperacion.py` y `probar_generacion.py` están también.
La separación de roles **no** está en el código, porque se midió para
descartarla, de modo que no hay ningún parámetro que revisar y el
script que lo midió no viaja. Lo que viaja es su resultado.

***

## La decisión de personalización, y por qué no es RAG

Esta entrega es un servicio RAG, y el método de decisión del Bloque 30
**no recomienda RAG**. No es una contradicción y conviene decir por
qué, porque es lo primero que se puede malinterpretar al leer el
repositorio.

RAG se construyó para resolver el límite que el Gate 1 dejó anotado,
que el modelo reconstruía la ley desde su entrenamiento en vez de
consultarla. Ese problema quedó resuelto.

El problema que queda es de otro tipo. En 4 de 20 respuestas medidas,
el modelo le entrega al usuario vocabulario de su instrucción
interna, texto que habla de *"el contexto"* a una persona que no
tiene forma de saber qué es eso. En esos cuatro casos la recuperación
funcionó, el fragmento correcto llegó al modelo y la cita salió bien.
Lo que falló fue la forma de la respuesta.

Y agregar documentos no arregla la forma de una respuesta, porque no
hay ningún documento faltante.

El método de decisión, corrido sobre cinco criterios con la evidencia
de cada uno, da este puntaje.

```
  PEFT                      3 puntos
  RAG                       2 puntos
  Fine-tuning completo      1 punto
```

**La técnica elegida es PEFT, y hoy no se puede ejecutar.** Faltan 178
ejemplos etiquetados de los 200 que el umbral pide, y falta un
conjunto de prueba aparte de la línea base. Las dos cosas están
cuantificadas en el documento, con las horas de trabajo que implican.

Que el método recomiende algo que todavía no se puede hacer también es
parte de la respuesta. La alternativa habría sido elegir la técnica
primero y usar el documento para justificarla después, que es el
primer error frecuente que la actividad del Bloque 30 nombra.

El margen es de un solo punto, así que el documento corre el método
cinco veces más, cambiando una respuesta cada vez. Dos de los cinco
cambios mueven la recomendación y los dos se la entregan a RAG, y las
dos son justamente las respuestas que están medidas y no las que son
un conteo. Eso queda escrito en vez de omitido.

***

## Limitaciones conocidas

Los límites de esta versión, separados en lo que el servicio RAG dejó
abierto y lo que viene del Gate 1 y sigue en pie.

### Del servicio RAG

**Una consulta de las dieciséis de la evaluación no recupera ningún
fragmento, y dos más recuperan la mitad.** La pregunta 11 queda en
exhaustividad 0.00 y la causa está identificada, la referencia
cruzada entre artículos. El artículo 163 dice *"en conformidad al
artículo 161"* y el embedding no puede seguir esa referencia. Se
descartaron cuatro vías midiendo, el tope, el solape, el `k` y la
línea de contexto. La siguiente con respaldo publicado es el
re-ranking, y está anotada en el pendiente 1 de
`docs/limites_bloque28.md`.

**La respuesta de una consulta no es estable.** La consulta sobre
acoso responde en 10 de 12 corridas y se abstiene en 2, medido sobre
la configuración entregada. Las dos fallas son abstenciones y no
respuestas equivocadas, de modo que el error legal que esa consulta
tenía antes no reaparece. Lo que queda abierto es la variabilidad.

**Una regla llega sin la condición que la limita, en una consulta de
cinco.** El artículo 40 bis D aparece sin su condición en 5 de 12
corridas de la pregunta compuesta, y en ninguna de la consulta del
cálculo. Se midió una vía para corregirlo, mover la nota de condición
al comienzo del artículo, y bajó la falla de 5 a 3 pero rompió la
abstención de esa misma consulta, de modo que no se adoptó. El
criterio de decisión estaba escrito antes de medir.

**La segunda capa de defensa no está medida.** De las tres capas que
el Bloque 31 describe, la tercera está construida y es la que la
rúbrica exige. La primera se midió con 120 generaciones y empeoró
cuatro medidas, así que no se adoptó. La segunda, delimitar el
contexto con una etiqueta de apertura y de cierre, sigue abierta,
porque el experimento del Gate 2 no la midió por separado. El método
y los números están en la sección 8 de `docs/limites_bloque31.md`.

**El corpus vive en un archivo `.py` y no en archivos `.md`.** Son
once artículos que todavía se leen uno por uno al revisar una
respuesta. El umbral para migrar es el día que eso deje de hacerse, y
está anotado en el pendiente 10 de `docs/limites_bloque28.md` con la
referencia del trabajo que lo sugiere.

### Lo que el Módulo 2 cerró del Gate 1

El Gate 1 anotaba como su límite principal que el modelo no consultaba
la ley sino que la reconstruía desde su entrenamiento, y que eso se
corregía entregándole el texto de la norma junto con la pregunta. Ese
es justamente el servicio RAG de esta entrega, de modo que ese límite
quedó cerrado. Los demás del Gate 1 siguen tal como estaban escritos y
se conservan en `README-GATE1.md`, sin modificar.

***

## El ensayo de instalación limpia

Verificación de que el proyecto se instala y ejecuta desde cero, en
una carpeta nueva, siguiendo únicamente este documento.

El del Gate 1, de octubre de 2026, está en `README-GATE1.md` sin
modificar, con sus dos hallazgos y su corrección. Este repite el
mismo procedimiento sobre un sistema con más piezas.

### La primera corrida, sobre el documento entregado

- **Fecha** · 29 de noviembre de 2026
- **Procedimiento** · clonado en limpio del repositorio remoto en una
  carpeta vacía, entorno virtual nuevo, instalación exclusivamente
  desde `requirements.txt`, `.env` creado a partir de la plantilla, y
  ejecución de los seis pasos que el documento tenía entonces, en
  Windows con PowerShell.
- **Hallazgos** · cinco, todos de documentación, y ninguno bloqueó la
  instalación ni la ejecución.
  1. El encabezado decía que todos los comandos se corren desde la
     raíz del repositorio, y para el paso 1 eso es imposible, porque
     esa raíz no existe hasta que el clon termina.
  2. `pip install --upgrade pip` corta en Windows, porque pip no
     puede reemplazar su propio ejecutable mientras corre. En octubre
     funcionaba, de modo que lo que cambió es el comportamiento de
     pip y no el documento.
  3. El resultado esperado del paso 5 mostraba el estado posterior al
     paso 6. Un clon recién hecho da otras dos líneas finales, y el
     párrafo que seguía explicaba solo una de las dos.
  4. La sección sin credencial quedaba anunciada después de los seis
     pasos, cuando el lector ya configuró la credencial.
  5. La guía terminaba en el paso 6 sin indicar que había que
     verificar ni con qué comandos.
- **Corrección aplicada** · el encabezado dice desde dónde se corre
  cada paso, los dos comandos del paso 3 llevan `python -m`, el
  resultado esperado del paso 5 pasó a ser el del clon recién hecho
  con las dos líneas que cambian mostradas aparte, el paso 3 termina
  ofreciendo el desvío sin credencial, y se agregó un paso 7 de
  verificación. Los pasos pasaron de seis a siete.
### La segunda corrida, sobre el documento corregido

No es la misma prueba repetida. La primera midió el documento tal
como estaba y encontró cinco defectos. Esta mide el documento ya
corregido, sobre un clon nuevo del repositorio remoto, con carpeta
vacía, entorno virtual nuevo e instalación desde cero.

- **Fecha** · 29 de noviembre de 2026
- **Procedimiento** · los siete pasos corregidos, completos y en
  orden, más `main.py` del Gate 1, los cinco comandos de la sección
  sin credencial con el `.env` y el índice apartados, y `git status`
  dentro del clon.
- **Las correcciones, comprobadas** · `python -m pip install
  --upgrade pip` terminó en *Successfully installed pip-26.3*, donde
  el comando sin `python -m` cortaba. El paso 5 dio las dos líneas
  del clon recién hecho, y al repetirlo después del paso 6 dio las
  dos del estado final, que son los dos bloques que el documento
  muestra ahora en ese orden.
- **La instalación** · completó sin errores con los ciento diecisiete
  paquetes declarados, que en el Gate 1 eran veintiséis. `main.py`
  del Gate 1 respondió contra ese entorno nuevo, de modo que el salto
  de dependencias no rompió la entrega anterior.
- **El servicio** · el paso 6 construyó el índice desde cero,
  veintidós fragmentos, con 20496 caracteres en los fragmentos y
  20518 en el corpus, idénticos a los de la sección 10 de
  `docs/limites_bloque28.md`. Respondió citando los artículos 163,
  40 bis D y 172, con tres fuentes y ninguna cita inválida. La huella
  de la pregunta, los conteos de fragmentos y los 930 tokens de
  entrada salieron iguales a los de la corrida que este README
  documenta en *Salida esperada del servicio*, medida tres días
  antes sobre la copia de trabajo.
- **Una consulta escrita a mano** · se corrió además
  `python servicio_rag.py "¿en qué casos tengo fuero laboral?"`, que
  no es la consulta por defecto del archivo. Respondió con el
  artículo 66, una fuente y ninguna cita inválida, y cerró diciendo
  *"el contexto no responde qué otros casos o situaciones otorgan
  fuero laboral más allá del mencionado por fallecimiento"*. Es la
  salida intermedia de la plantilla de tres salidas del Bloque 28,
  responder la parte que el contexto cubre y nombrar la que no, sobre
  una pregunta que el ensayo no tenía preparada.
- **Las verificaciones** · las nueve pruebas pasaron con credencial y
  ocho pasaron con una omitida sin ella, que es lo que declara la
  tabla de la sección sin credencial. Las cinco fallas provocadas de
  `src/probar_las_pruebas.py` se detectaron, y el ensayo funcional
  recorrió sus cinco pasos.
- **Las exclusiones** · `git status` dentro del clon quedó limpio con
  el índice construido en su carpeta, de modo que `.env`, el entorno
  virtual, `vectorstore/`, `logs/` y las cachés de pytest y de Python
  quedan todos fuera del repositorio.
***

## Errores frecuentes

### Del servicio RAG

| Mensaje | Causa |
|---|---|
| `can't open file '...servicio_rag.py'` | el comando se corrió desde otra carpeta, hay que entrar a la raíz del repositorio con `cd` |
| `ERROR: file or directory not found: test_gate2.py` | la misma causa, `pytest` se corrió desde otra carpeta |
| `Falta GEMINI_API_KEY en tu archivo ".env"` | falta el paso 4, o el `.env` tiene solo `AI_API_KEY` |
| `Falta AI_MODEL en tu archivo ".env"` | falta la línea del modelo en el `.env` |
| `ModuleNotFoundError` dentro de una prueba, con la librería instalada | se usó un `pytest` de otro entorno, hay que correr siempre `python -m pytest` |
| `pytest: command not found` | la misma causa, `python -m pytest` usa el Python del entorno activo |
| `la recuperacion no trajo ningun fragmento` | el índice está vacío o la colección no es la esperada, comprobar con `python src/indexar_corpus.py --verificar` |
| `No pude leer la coleccion` | falta la credencial que el cliente de embeddings necesita para construirse |
| `AssertionError: la respuesta no menciona su fuente` | el modelo respondió sin poner ningún corchete, o lo puso en una forma que la expresión `CITA` de `src/recuperacion.py` no reconoce |
| `AssertionError: hay citas inventadas` | el modelo citó un número que no estaba en el contexto, lo informa `citas_invalidas` de la auditoría |
| `AssertionError: un dato sensible aparece en los logs` | algún evento escribe la pregunta o el fragmento completos en vez de su longitud y su huella, revisar `src/logging_rag.py` |

El servicio no se detiene de forma abrupta con ninguno de estos. Dice
qué falta y termina.

### De la miniaplicación del Gate 1

| Mensaje | Causa |
|---|---|
| `la ejecución de scripts está deshabilitada` | falta la instrucción `Set-ExecutionPolicy` del paso 2 |
| `ModuleNotFoundError` | falta el paso 3, o el entorno virtual no está activado |
| `Falta AI_API_KEY en el .env` | el archivo `.env` no existe o la línea está vacía |
| `Falta AI_MODEL en el .env` | el archivo `.env` no existe o la línea del modelo está vacía |
| `El servicio respondió 400` | la credencial no es válida |
| `El servicio respondió 404` | la cuenta no tiene habilitado ese modelo, ver el paso 4 |
| `El servicio respondió 429` | se agotó la cuota por minuto, reintentar en unos segundos |
| `No hay conexión` | no hay acceso a internet |

Ninguno de estos detiene el programa de forma abrupta. La aplicación
muestra el mensaje y termina.

***

## Criterios de diseño

Los primeros vienen del Gate 1 y no se modificaron, salvo el nombre
de `main.py`, que hoy es `main_gate1.py`. Lo que el Módulo 2 agregó
está en el último apartado de esta sección.

### Los mensajes de error tienen dos destinatarios

Los errores que el módulo lanza llevan dos líneas. La marcada con
`[usuario]` es para quien usa el programa y la marcada con
`[técnico]` para quien lo mantiene.

```text
[usuario] No pudimos completar tu consulta. Intenta nuevamente en
unos minutos.
[técnico] El servicio respondió 429: RESOURCE_EXHAUSTED quota
```

El criterio distingue tres situaciones. Cuando la persona puede
resolver el problema, la línea de usuario le indica cómo. Cuando no
puede resolverlo pero reintentar es razonable, recibe el mensaje
genérico. Cuando el error solo puede originarse en el código, no
lleva línea de usuario, porque no hay usuario capaz de resolverlo.

Esa tercera situación no corresponde a ningún `raise` del módulo,
sino al `except Exception` del borde, que informa el tipo de la
excepción y nada más.

Por ahora las dos líneas se imprimen juntas, dado que la aplicación
corre en terminal y todavía no existe una interfaz que las separe.


### El manejo de errores reside en el borde, no en las funciones

Ninguna función de `src/consumir_gemini.py` imprime. Lanzan la
excepción y se detienen ahí. Quien imprime es siempre el archivo
desde el que se ejecuta, y hay tres, `main_gate1.py`, la prueba del
propio `src/consumir_gemini.py` y la medición de
`prompts/test_consistencia.py`. Cada uno tiene su `try` en el borde y
decide ahí cómo mostrar lo que le llegó.

Esa separación es el punto. Una función no sabe quién la llama ni
dónde va a terminar su mensaje, de modo que no le corresponde decidir
cómo se le presenta a una persona. Y capturar `Exception` dentro de
una función ocultaría errores de programación precisamente donde
deben verse.

### El módulo de color es propio y sin dependencias

`src/contraste.py` genera los colores en RGB exacto, sin librerías
externas. Es una decisión de accesibilidad. Los contrastes de alta
luminancia, como el texto blanco o los colores saturados sobre fondo
oscuro, dificultan la lectura cuando se padece de fotosensibilidad. Por
eso los tonos usan texto oscuro sobre fondos suaves, definidos para
una terminal de fondo claro.

Los atajos siguen un patrón de familia y terminación. Por ejemplo
`exitobn` es verde con barra y negrita, y `notat` presenta una tabla
de clave y valor en el tono reservado a las notas.

### El banco de prompts está escrito y medido

Cada prompt reúne en un solo lugar su nombre, su instrucción
completa, un ejemplo de entrada, las claves que espera y el esquema
JSON que la API debe cumplir. De esa forma ninguna parte del código
construye instrucciones por su cuenta.

Las instrucciones siguen la estructura RTCF, es decir rol, tarea,
contexto y formato. Mantener el mismo orden en las cuatro evita que
cada tarea adopte un criterio distinto.

La actividad establecía un mínimo de tres prompts y tres
repeticiones. Este banco contiene cuatro prompts y mide cinco
repeticiones.

### La salida estructurada se fuerza en la API

Solicitar al modelo que responda en JSON es una sugerencia. Además
de solicitarlo, cada petición viaja con `responseMimeType` y
`responseSchema` dentro de `generationConfig`, que es una
restricción aplicada por la API al generar la respuesta. Aun así el
código limpia, interpreta y valida, porque ninguno de los dos
mecanismos constituye una garantía.

### Los datos de ejemplo son ficticios

El contrato que utilizan dos de los prompts es inventado y no
contiene información de ninguna empresa ni de ninguna persona real.
El corpus normativo del proyecto es público, el Código del Trabajo y
los dictámenes de la Dirección del Trabajo.

### Lo que se agregó en el Módulo 2

**El servicio no reconstruye ninguna pieza.** Cada módulo del
proyecto tiene una responsabilidad y `servicio_rag.py` las compone.
Un servicio que rearmara el prompt o el formateador del contexto
dejaría dos versiones que se pueden desincronizar sin que nada avise.
Eso ya pasó una vez en el Módulo 2, con el valor de `k`, que vivía
escrito en dos archivos, y está documentado en la sección 16 de
`docs/limites_bloque28.md`.

**El prompt tiene versiones con huella.** `src/registro_prompts.py`
guarda cada versión de la plantilla con su `sha256` cortado a doce
caracteres, su fecha y el modelo contra el que se validó, y comprueba
que la huella de la última coincida con la del prompt que corre hoy.
Si alguien cambia la plantilla sin registrar la versión, ese archivo
falla.

**El despliegue de una versión nueva del prompt pasa por aprobación
humana.** El grafo de `src/grafo_supervision.py` propone la versión,
se detiene con `interrupt()` antes de aplicarla y espera un
`Command(resume=True)` para aprobarla o un rechazo para descartarla.
Es el punto de supervisión del riesgo más severo de la matriz, y
corre de verdad, lo recorren `python -m pytest test_gate2.py -k
test_4` y `python servicio_rag.py --supervision`.

Los dos controles anteriores son de registro y de procedimiento, no
de bloqueo. El servicio no comprueba la huella de la plantilla antes
de responder, así que editar el archivo y correrlo es posible. Lo que
dan los dos juntos es que el cambio se detecte al correr
`python src/registro_prompts.py`, y que activar una versión nueva
tenga un paso donde una persona aprueba o rechaza.

**El filtro de inyección corre antes de armar el prompt.** Invertir el
orden vuelve inútil al filtro, porque el contenido sospechoso ya llegó
al prompt. El orden está comprobado por una prueba que espía el
momento en que el filtro corrió.

**La cita se traduce en el programa y no en el modelo.** El modelo cita
por número, `[1]`, y el programa traduce ese número al artículo. Así
el nombre del archivo del corpus nunca entra al prompt, y una cita a
un bloque que no estaba en el contexto se detecta en vez de pasar como
válida.

***

## El Gate 1, la miniaplicación del Módulo 1

La entrega anterior se conserva completa en `README-GATE1.md`, en la
raíz de este repositorio. Ahí está su alcance, sus pasos de
instalación, su arquitectura, sus límites medidos y su propio
registro de instalación limpia.

La miniaplicación sigue funcionando, ahora con
`python main_gate1.py`. Hasta el Gate 2 su archivo se llamó
`main.py`, y cambió de nombre al empezar el Módulo 3, para que
`main.py` quede como punto de entrada del servicio, en
`servicio/main.py`. En el programa solo cambió la cabecera, que ahora
trae el comando con el nombre nuevo y el motivo del cambio.

`README-GATE1.md` lleva una nota al comienzo que explica el cambio, y
el resto quedó como se entregó. Los registros de instalación limpia,
el de ese README y el de este, siguen diciendo `main.py`, porque
cuentan lo que se ejecutó ese día, cuando el archivo se llamaba así.
