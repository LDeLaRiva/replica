# Registro del ensayo funcional del Gate 2 (Bloque S1)

Lo que encontré y lo que corregí al poner a correr juntas las piezas
del módulo.

Corrí el ensayo entre el 24 y el 26 de noviembre de 2026, sobre mi
proyecto completo y no sobre un corpus de ejemplo. Las piezas que
puse a correr juntas son `src/recuperacion.py` de los Bloques 24 a
28, `src/logging_rag.py` del 31, `src/indexar_corpus.py` del 24 y
`src/grafo_supervision.py` del 32. El archivo que las une es
`servicio_rag.py` y el que las comprueba es `test_gate2.py`.

Doce hallazgos, ordenados por lo que arriesgaban en la entrega.

---

## 1. El filtro de inyección y el pipeline nunca habían corrido juntos

```
  Fecha        2026-11-24
  Encontrado   src/recuperacion.py no llama a
               filtrar_documentos_sospechosos en ninguna linea
  Corregido    servicio_rag.py une las dos piezas, con el filtro
               antes de armar el prompt
  Resultado    test_7_el_filtro_corre_antes_de_armar_el_prompt pasa
```

Es el desacople que la introducción de la lección describe, aunque no
con la forma de su ejemplo. Escribí el filtro en el Bloque 31 y lo
probé ahí contra un documento armado a mano. El pipeline de
recuperación lo escribí en el Bloque 24. Ninguna ruta de código los
hacía correr sobre los mismos datos, así que el filtro nunca había
visto lo que devuelve mi recuperador real.

La corrección no modifica ninguno de los dos archivos. `servicio_rag.py`
importa el filtro y lo aplica sobre la lista que devuelve el
recuperador, antes de `formatear_contexto`. `test_7` comprueba el
orden con un espía sobre el filtro, que registra si ya había corrido
cuando se armó el prompt.

El orden no se puede comprobar mirando la respuesta. Si el filtro
corre antes o después de armar el prompt, en un caso normal la salida
se ve igual, porque no hay nada sospechoso que descartar. Lo único
que distingue un orden del otro es una anotación de cuándo corrió
cada cosa, y de ahí viene el espía. Es una función que envuelve al
filtro, anota que corrió y deja pasar el resultado sin tocarlo.

---

## 2. La falla que la lección pone primera no me apareció

```
  Fecha        2026-11-24
  Encontrado   nada, y la ausencia es el resultado
  Corregido    no hubo correccion
  Resultado    filtrar_documentos_sospechosos lee doc.page_content,
               que es la interfaz real
```

La lección la provoca en su paso 2, con un `AttributeError` sobre
`d.contenido`, y la pone primera en su lista de fallas frecuentes. No
me pasó.

`src/logging_rag.py` importa `Document` de `langchain_core.documents`
y mi filtro lee `doc.page_content` desde el Bloque 31. Lo escribí
contra el tipo real y no contra una clase propia de ejemplo, que es lo
que la misma lección recomienda al final de su paso 2.

---

## 3. El test de logs de la plataforma pasaría sin mirar ningún log

```
  Fecha        2026-11-24
  Encontrado   logging_rag.py tiene logger.propagate = False en la
               linea 197, y caplog de pytest lee el logger raiz
  Corregido    test_gate2.py engancha un StreamHandler con el
               JsonFormatter real sobre el logger del proyecto
  Resultado    test_3 lee logs de verdad, y test_3b revisa ademas el
               archivo en disco
```

Es el hallazgo más serio, porque toca un criterio no compensable. La
lección de la rúbrica nombra esta falla en su tabla de errores
frecuentes, así que no la descubrí yo. Lo que descubrí es que mi
proyecto estaba en ese caso, y eso lo sé sin haberlo tenido que
buscar, porque la línea que lo causa la escribí yo.

> test_3 pasa, pero tus logs salen por otro canal (un archivo, o
> print). La prueba solo ve los registros del módulo logging que se
> propagan; no ve print ni los de un logger con propagate=False.
> Complementa con la verificación de grep del autochequeo, sobre los
> archivos de log reales.

El test que la actividad propone usa `caplog`, que instala su
manejador en el logger raíz y lee lo que llega hasta ahí por
propagación. Mi logger tiene la propagación apagada desde el Bloque
31, y no por descuido. Le puse dos manejadores propios, pantalla y
archivo, los dos con el mismo formateador JSON. Dejar la propagación
encendida agregaría en el raíz una tercera copia de cada evento, en
texto plano, y apagarla es lo que mantiene un solo formato en los dos
destinos que sí uso.

El efecto no previsto es sobre el test. Nada de lo que mi logger
emite llega al raíz, así que con el test tal como viene `caplog.text`
queda vacío y el assert de que la pregunta no aparece se cumple sobre
una cadena vacía.

El remedio que la lección propone es complementar con el grep. Hice
las dos cosas, porque un grep sobre el archivo no cubre lo que el
logger emite y no escribe.

```python
def capturar_logs(funcion) -> str:
    from logging_rag import JsonFormatter, logger
    memoria = io.StringIO()
    manejador = logging.StreamHandler(memoria)
    manejador.setFormatter(JsonFormatter())
    previos = logger.handlers
    logger.handlers = [manejador]
    try:
        funcion()
    finally:
        logger.handlers = previos
    return memoria.getvalue()
```

Usa el formateador real, así que lo que el test inspecciona es el
mismo JSON que escribo en producción, y restituye los manejadores en
un `finally` para no dejar el logger roto si el test falla. `test_3b`
cubre la otra mitad, el archivo en disco, que es el que un tercero
podría leer.

---

## 4. La respuesta citaba el nombre del archivo y no la ley

```
  Fecha        2026-11-24
  Encontrado   formatear_contexto armaba la cita con ARCHIVO_CORPUS,
               asi que la respuesta citaba soporte_corpus_legal.py
  Corregido    agregue FUENTE_LEGAL y la cita nombra el Codigo del
               Trabajo de Chile, con el archivo entre parentesis
  Resultado    la huella del prompt sigue en faa337bde6a2
```

Para quien lee la respuesta, `soporte_corpus_legal.py` no es una
fuente, es un detalle de mi implementación.

```
  antes    soporte_corpus_legal.py, art. 163
  ahora    Codigo del Trabajo de Chile, art. 163
           (soporte_corpus_legal.py)
```

Dejé el archivo entre paréntesis porque es la ruta de verificación.
Quien quiera comprobar la cita necesita saber de qué archivo del
repositorio salió el texto.

El cambio no toca el prompt. `formatear_contexto` arma el `contexto`
solo con las líneas del fragmento y devuelve el diccionario de citas
aparte, así que ni `ARCHIVO_CORPUS` ni `FUENTE_LEGAL` entran al texto
que recibe el modelo. Comprobé la huella después del cambio y sigue en
`faa337bde6a2`, la misma que afirman `src/registro_prompts.py` y
`src/grafo_supervision.py`.

---

## 5. Las dos versiones del prompt aparecían con la misma fecha

```
  Fecha        2026-11-25
  Encontrado   el campo fecha se calculaba con date.today(), asi que
               las dos versiones aparecian con la fecha del dia en
               que se corria el archivo y no con la suya
  Corregido    fecha paso a ser un parametro, con FECHA_V1 y FECHA_V2
               como constantes
  Resultado    las dos versiones muestran fechas distintas y la
               huella sigue coincidiendo
```

Con la fecha calculada al correr, las dos versiones aparecían con la
fecha de ese día, así que las dos parecían nacidas el mismo día. Un
registro así no sirve para saber cuál prompt corría cuando medí algo,
que es la pregunta por la que el Bloque 32 pide versionar. Y el valor
se movía en cada corrida, así que el mismo archivo daba fechas
distintas en días distintos.

La fecha real de la v1 es el 13 de noviembre y la saqué del `git log`
del commit que trajo `src/recuperacion.py` al repositorio. La de la
v2 la saqué de las corridas del registro de latencia que ya usan la
plantilla enumerada.

---

## 6. Tres claves de la rúbrica estaban mal escritas

```
  Fecha        2026-11-24
  Encontrado   mi diccionario de criterios no compensables usaba
               nombres que no son los de la actividad
  Corregido    respuestas_citan_fuente, logs_sin_contenido_crudo,
               supervision_humana_funciona
  Resultado    rubrica_gate2.py reproduce los tres puntajes de la
               leccion, 88.8, 88.8 y 73.8
```

Las funciones de la lección leen el diccionario por clave, y una clave
mal escrita no lanza error, deja el criterio fuera del chequeo. Mi
archivo habría informado que los cuatro se cumplen mirando uno solo.

Que las funciones reproduzcan los tres casos de ejemplo con sus
puntajes exactos es la comprobación de que las copié bien.

---

## 7. Mi detector de la medición tenía dos puntos ciegos

```
  Fecha        2026-11-24
  Encontrado   dos respuestas pasaban como limpias sin serlo, una
               copiaba la instruccion 2 textual y la otra citaba
               [1[1], 1[2]]
  Corregido    dos detectores nuevos en el script de medicion
  Resultado    la segunda medicion encontro 1 instruccion copiada y
               2 citas malformadas, las dos invisibles antes
```

Salió de leer línea por línea las 498 del informe de la primera
medición, y no de un chequeo automático. Mi detector buscaba una sola
palabra, así que una respuesta que copiaba la instrucción entera sin
usar esa palabra quedaba clasificada como limpia. Y mi chequeo de
citas buscaba corchetes con dígitos, así que no reconocía corchetes
anidados.

Las dos fallas nuevas aparecieron en el brazo de la capa 1, y una de
ellas, las citas malformadas, pesó en mi decisión de no adoptarla.

---

## 8. Un reemplazo en cadena me borraba dos filas del informe

```
  Fecha        2026-11-24
  Encontrado   "la del calculo".replace("la ", "").replace("el ", "")
               da dcalculo, porque "del " contiene "el "
  Corregido    deje de derivar la clave del texto de la etiqueta
  Resultado    el informe muestra las cinco filas
```

Dos de cinco filas no salían en el informe de la medición de la nota.
La causa no era la medición, era la clave con que buscaba los
resultados. Los datos estaban completos y el informe los leía con una
clave inexistente.

---

## 9. Una afirmación de mi Bloque 28 descansaba en una sola corrida

```
  Fecha        2026-11-24
  Encontrado   la seccion 14 de limites_bloque28.md afirmaba que la
               consulta del acoso responde, sobre una corrida por
               estado
  Corregido    la medi doce veces, se abstiene en 2 de 12
  Resultado    la seccion 14 lleva la correccion al final, con el
               numero de corridas al lado
```

No es una falla del sistema, es una de mi documentación. Escribí una
afirmación sostenida por una corrida con la misma seguridad que una
sostenida por doce.

Las doce también confirmaron lo que sí aguanta. El error legal que esa
sección documenta, negar el requisito de prueba del artículo 160, no
reapareció en ninguna de las doce.

---

## 10. Una cadena de mi matriz de riesgos no coincidía con los datos

```
  Fecha        2026-11-25
  Encontrado   la mitigacion del riesgo 3 decia que la capa 1
               empeoro las tres medidas, y mis 120 generaciones
               dicen que empeoro cuatro, mejoro una y empato una
  Corregido    la cadena dice cuatro, una y una, y nombra la razon
               decisiva
  Resultado    ningun numero de la matriz cambio, el riesgo sigue en
               p3 por i4 y en ALTO
```

El resumen era más redondo que los datos. La decisión de no adoptar la
capa 1 no cambia, porque las dos razones de fondo se sostienen. La
consulta del acoso pasa de abstenerse en 2 de 12 a abstenerse en 12 de
12, y aparecen citas de la forma `[3.1]` que mi expresión regular
`CITA` no reconocía, lo cual choca con el criterio que exige que toda
respuesta cite su fuente.

---

## 11. Mi configuración de pytest no alcanzaba al test del Gate

```
  Fecha        2026-11-24
  Encontrado   pytest.ini tenia testpaths = src, y test_gate2.py va
               en la raiz
  Corregido    testpaths = src test_gate2.py
  Resultado    los dos conjuntos de pruebas corren con un comando
```

El archivo va en la raíz porque el comando que la actividad indica se
corre desde ahí. El primer intento lo puso en `src/` y la corrida
terminó así.

```
  ERROR: file or directory not found: test_gate2.py
```

Es el primer síntoma de la tabla de errores de la lección de la
rúbrica, con su causa y su remedio.

---

## 12. La corrida final destapó citas que mi programa no veía

```
  Fecha        2026-11-26
  Encontrado   el modelo escribio [1], [2], [3.1], [3.2] y [3.3], y
               el grupo de caracteres de CITA no admitia el punto,
               asi que los tres ultimos eran invisibles
  Corregido    el punto entro al grupo y cada marcador se resuelve
               al numero entero de antes del punto
  Resultado    la respuesta real pasa de 2 fuentes resueltas a 3, y
               la huella del prompt sigue en faa337bde6a2
```

Salió de una corrida en vivo del proyecto entero, del tipo que la
actividad manda hacer antes de entregar, y no habría salido de
ninguna de mis pruebas. Las nueve usan un modelo falso con una
respuesta fija, así que ninguna puede producir un marcador
subnumerado.

```
  lo que el modelo escribio    [1] [2] [3.1] [3.2] [3.3]
  lo que mi programa veia      [1] [2]
  citas invalidas que reporto   ninguna
```

Mi programa no reportaba un error, reportaba cero citas inválidas,
porque los tres marcadores no llegaban a contarse. Una afirmación
sobre el tope de 90 unidades de fomento quedaba en la respuesta con un
corchete que la lista de fuentes no mencionaba.

El comportamiento ya estaba medido antes de aparecer. El brazo de la
capa 1 produjo marcadores de esta forma en 2 de 12 corridas, y la
sección 8 de `docs/limites_bloque31.md` lo nombra como una de las dos
razones para no adoptar esa capa. Lo que no tenía previsto es que el
brazo de producción también los produjera.

### El arreglo me abrió una segunda falla

```
  Fecha        2026-11-26
  Encontrado   con el marcador resuelto al numero entero, fuentes
               devolvia [3] mientras la respuesta decia [3.1], y la
               comprobacion del criterio 2 busca las cadenas de
               fuentes dentro de la respuesta
  Corregido    fuentes y citas usan el corchete entero tal como el
               modelo lo escribio
  Resultado    toda etiqueta es una subcadena literal de la
               respuesta, comprobado sobre siete formas de cita
```

La comprobación del criterio 2 es `any(f in respuesta for f in
fuentes)`, que es la forma que la tabla de errores de la lección pide.
Con el `[3]` reconstruido, una respuesta que cita `[3.1]` quedaba
informada como una respuesta que no cita su fuente. Mi primer arreglo
resolvía la cita y el segundo problema la volvía a perder.

La etiqueta de un bloque pasó a ser el corchete entero donde apareció,
así que es una subcadena literal de la respuesta por construcción. Eso
cubre también el corchete con varios bloques juntos, que tenía el
mismo problema desde antes y que no había notado.

```
  el modelo escribe      [1, 4]
  etiqueta de hoy        [1, 4] para los dos bloques
  etiqueta anterior      [1] y [4], y ninguna esta en el texto
```

Comprobé las dos formas sobre siete casos, con la invariante de que
ninguna etiqueta puede faltar del texto. `citas` muestra todos los
corchetes de cada bloque, porque es lo que el lector busca, y
`fuentes` lleva uno por bloque, que es lo que la comprobación
necesita.

---

## 13. Las fallas que la lección anticipaba y no aparecieron

La lección lista cinco fallas frecuentes. Estas son las cinco, con lo
que pasó con cada una.

```
  interfaz de Document    no aparecio, hallazgo 2
  trace_id sin resetear   no aparecio, el finally del Bloque 31
                          esta puesto y el paso 5 de
                          ensayo_gate2.py lo comprueba
  indice duplicado        no aparecio, me habia aparecido en el
                          Bloque 28 y esta resuelto
  orden del filtro        aparecio de otra forma, hallazgo 1
  contexto todo           cubierto, ruta sin_contexto_confiable
  descartado
```

El `trace_id` lo compruebo de manera explícita. El paso 5 corre dos
consultas seguidas en el mismo proceso, verifica que cada una tenga su
propio identificador y después verifica que el contextvar haya vuelto
a None.

```python
    assert trace_id_var.get() is None, (
        "el trace_id se filtro fuera de la consulta"
    )
```

El índice duplicado es el caso interesante. Es la falla que la lección
describe como *"el índice crece en cada corrida"*, y me apareció en el
Bloque 28 con una variante peor. Al bajar el tope de partición, el
artículo 163 pasó de siete fragmentos a tres, y los ids `art_163_3` a
`art_163_6` quedaron en la colección porque ya no se generaban y por
lo tanto no se sobrescribían. Veintiséis fragmentos viejos mezclados
con diecinueve nuevos, y lo detectó `--verificar`. Está en la sección
15 de `docs/limites_bloque28.md`. Mi indexación ahora borra los ids
que están en la colección y no están en la tanda que acaba de
escribir, al terminar y no antes, para que un fallo a mitad de camino
no deje el índice vacío.

En el Gate 2 no volvió porque `asegurar_indice` de `servicio_rag.py`
revisa primero si la colección tiene contenido y no reindexa cuando ya
lo tiene.

---

## 14. Cómo reproducir el ensayo

En este orden, desde la raíz del proyecto.

```
  python verificar_entorno.py        no gasta cuota
  python -m pytest test_gate2.py -v  un embedding, ninguna generacion
  python ensayo_gate2.py             cuatro generaciones y cuatro
                                     embeddings, o --simulado
  python rubrica_gate2.py            no gasta cuota
  python servicio_rag.py             una generacion y un embedding
```

Las nueve pruebas usan un modelo falso, así que ninguna gasta una
generación. La única que recupera de verdad es
`test_5_la_recuperacion_real_trae_algo`, y ese es el único embedding
del comando.

La lista no es arbitraria. Salió de recorrer las tres lecciones del
Gate anotando cada nombre de archivo que aparece dentro de un
comando. Un comando que se escribe con el nombre del archivo se
corre desde donde el archivo está, así que esos cinco viven en la
raíz del repositorio y los módulos que ellos importan viven en
`src/`. El único otro `.py` de la raíz es `main.py`, la entrada del
Módulo 1, que quedó donde estaba.

Hacer ese inventario fue también lo que me mostró que todavía no
había escrito `ensayo_gate2.py`, el archivo que la lección del ensayo
manda guardar con ese nombre.

`ensayo_gate2.py` acepta `--simulado` para recorrer los cinco caminos
sin gastar generaciones. No ahorra los embeddings, porque recuperar
exige embeber la consulta, y eso es una llamada real.

Un sexto comando comprueba que esas comprobaciones pueden fallar.

```
  python src/probar_las_pruebas.py   no gasta cuota
```

Rompe a propósito cada uno de los cuatro criterios y comprueba que la
verificación correspondiente lo detecta. Son cinco mutaciones para
cuatro criterios, porque el criterio 2 recibe dos, una respuesta que
no cita nada y una que cita un bloque inexistente. Las cinco son en
memoria y ninguna modifica un archivo. Lo escribí por el hallazgo 3
de este mismo registro. Después de encontrar un criterio afirmado con un
texto escrito a mano, afirmar que los otros sí miden algo pide una
demostración.

La corrida del 26 de noviembre de 2026 dio cinco de cinco fallas
detectadas. La cuarta mutación deja la evidencia a la vista, porque el
log de esa corrida trae la pregunta en texto y la comprobación informa
el criterio 3 en NO.

Los hallazgos 7, 9 y 10 se apoyan en tres mediciones aparte, que
gastan cuota y no hace falta correr para verificar la entrega.

```
  tres brazos   5 casos,  4 corridas,  60 gen   produccion, capa 1
                                                y vocabulario
  dos brazos    5 casos, 12 corridas, 120 gen   produccion contra
                                                capa 1, mas grande
  un brazo      5 casos, 12 corridas,  60 gen   la nota del 40 bis D
                                                movida al comienzo
```

Ninguna de las tres dejó archivo en el repositorio, y eso queda
dicho en vez de omitido. Las tres midieron para descartar algo, de
modo que no dejaron ningún parámetro en el código que haya que
volver a verificar.

Ninguna de las tres modificó un archivo del proyecto ni la colección
de producción. Recuperan una sola vez por pregunta y corren todos los
brazos contra el mismo contexto, así que la única diferencia entre
brazos es el prompt.

Al empezar el Módulo 3 cambié el nombre de `main.py` a
`main_gate1.py`, para que `main.py` quede como punto de entrada del
servicio, en `servicio/main.py`. El inventario de esta sección era
cierto cuando corrí el ensayo, y donde dice `main.py` hoy es
`main_gate1.py`.

---

## 15. Lo que queda abierto

```
  la capa 2 sigue sin medir     el brazo que la prueba quedo
                                escrito y no lo corri
  la consulta del acoso varia   responde 10 de 12 y se abstiene 2
  el 40 bis D sin condicion     5 de 12, solo en la compuesta
  la pregunta 11                recall 0.00, cuatro vias descartadas
```

Los cuatro están anotados en la sección 18 de
`docs/limites_bloque28.md` y la sección 8 de
`docs/limites_bloque31.md`, con sus mediciones y con las vías que
descarté midiendo.
