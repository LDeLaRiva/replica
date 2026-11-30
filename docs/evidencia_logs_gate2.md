# Evidencia de los logs del Gate 2 (Bloque S1)

Las líneas reales de una consulta, con lo que cada una prueba al lado.
El diseño del logging está documentado en la cabecera de
`src/logging_rag.py`. Este archivo existe porque la evidencia de esta
dimensión son líneas de log, y `logs/` no se versiona.

La dimensión y el criterio que estas líneas sostienen son dos, y
piden cosas contrarias.

```
observabilidad, 15%      el trace_id correlaciona cada etapa de
                         una misma consulta
no compensable 3         ninguna linea expone contenido crudo
                         sensible en texto plano
```

Una sola mitad no alcanza. Un archivo de log vacío cumpliría la
segunda y fallaría la primera.

---

## 1. La corrida

```
  comando     python servicio_rag.py
              "¿cómo se calcula la indemnización por años de
              servicio?"
  fecha       2026-11-25, 22:46 hora local
  modelo      gemini-3.5-flash-lite
  indice      vectorstore, coleccion corpus_legal_chile
  k           3
  trace_id    trace-2d09a799
```

El índice ya estaba en disco, de modo que la corrida no gastó ninguna
llamada de embedding por indexar.

---

## 2. Las cuatro líneas, tal como quedaron en el archivo

```json
{"ts": "2026-11-25T22:46:07", "level": "INFO", "msg": "consulta recibida", "trace_id": "trace-2d09a799", "evento": "consulta_recibida", "pregunta_len": 55, "pregunta_huella": "2d5cb03c1644"}
{"ts": "2026-11-25T22:46:08", "level": "INFO", "msg": "contexto filtrado", "trace_id": "trace-2d09a799", "evento": "contexto_filtrado", "n_recuperados": 3, "n_limpios": 3, "n_descartados": 0}
{"ts": "2026-11-25T22:46:16", "level": "INFO", "msg": "consumo registrado", "trace_id": "trace-2d09a799", "evento": "consumo_llm", "input_tokens": 930, "output_tokens": 393, "total_tokens": 1323}
{"ts": "2026-11-25T22:46:16", "level": "INFO", "msg": "respuesta entregada", "trace_id": "trace-2d09a799", "evento": "respuesta_entregada", "respuesta_len": 1819, "n_fuentes": 3, "n_citas_invalidas": 0, "tiempos_ms": {"recuperacion": 994.19, "generacion": 7377.73, "total": 8371.92}}
```

Salen de `logs/rag_legal.log`, con el formateador JSON de
`src/logging_rag.py`. Van sin cortar ni reordenar.

---

## 3. La primera mitad, el trace_id atraviesa las cuatro etapas

El mismo identificador aparece en las cuatro líneas, y cada una
corresponde a una etapa distinta del pipeline.

```
  etapa                 evento                 que aporta
  ---------------------------------------------------------------
  entrada               consulta_recibida      largo y huella
  recuperar y filtrar   contexto_filtrado      3, 3, 0
  llamar al modelo      consumo_llm            930, 393, 1323
  salida                respuesta_entregada    1819, 3 fuentes
```

La traza se puede leer de punta a punta sin saber qué se preguntó. De
`contexto_filtrado` se sabe que el recuperador trajo tres fragmentos,
que el filtro de inyección no descartó ninguno y que los tres entraron
al contexto. De `respuesta_entregada` se sabe que la respuesta citó
tres fuentes y que ninguna cita fue inválida.

Los tiempos cierran entre ellos, que es otra comprobación de que las
cuatro líneas son de la misma consulta.

```
  recuperacion    994.19 ms
  generacion    7 377.73 ms
                -----------
  suma          8 371.92 ms
  total del log 8 371.92 ms
```

En esta traza la recuperación pesa el doce por ciento del tiempo y la
generación el ochenta y ocho. **Ese reparto no es una constante del
sistema.** Las cuatro corridas de la sección 3 del
`docs/limites_bloque28.md`, con esta misma configuración, dan otra
cosa.

```
  corrida            recuperacion   generacion
  --------------------------------------------
  1                        29.2 %       70.8 %
  2                        31.4 %       68.6 %
  3                        52.7 %       47.3 %
  4, con k=6               30.8 %       69.2 %
  promedio                 36.0 %       64.0 %

  esta traza               11.9 %       88.1 %
```

Lo que mueve el reparto es el largo de la respuesta. La recuperación
tarda más o menos lo mismo siempre, entre 1096 y 1257 milisegundos en
las cuatro corridas y 994 en esta traza. La generación es la que
varía, de 1127 milisegundos en la respuesta más corta a 7378 en esta,
que son 1819 caracteres.

De modo que el porcentaje de una traza suelta no describe al sistema.
Describe esa consulta. Lo que sí se sostiene en las cinco mediciones
es que la recuperación tiene un costo de tiempo casi fijo y la
generación uno que depende de cuánto haya que decir.

---

## 4. La segunda mitad, lo que las líneas no tienen

Ninguna de las cuatro contiene el texto de la pregunta, el texto de
los fragmentos recuperados ni el texto de la respuesta. Lo que hay de
cada uno son conteos y longitudes.

```
  en vez del texto de la pregunta    pregunta_len, pregunta_huella
  en vez de los fragmentos           n_recuperados, n_limpios,
                                     n_descartados
  en vez de la respuesta             respuesta_len, n_fuentes
```

La verificación que la actividad indica para este criterio se corrió
sobre la carpeta entera.

```
  findstr /s /i ana.perez logs\*
```

No imprimió ninguna línea. El dato de prueba es
`ana.perez@example.com`, que es el que la lección de la rúbrica
sugiere, y está dentro de `PREGUNTA_CON_PII` de `test_gate2.py`.

Las pruebas `test_3` y `test_3b` cubren lo mismo de forma automática.
`test_3` revisa lo que el logger emite durante una consulta con ese
correo adentro, y `test_3b` revisa el archivo en disco.

### Por qué el correo de la prueba no llegó al archivo

`test_3` corre su consulta a través de `capturar_logs`, que reemplaza
los manejadores del logger por uno de memoria y los restituye en un
`finally`. Mientras esa prueba corre, el `FileHandler` está fuera, de
modo que la consulta con el correo nunca se escribe en
`logs/rag_legal.log`. Por eso la búsqueda queda vacía incluso después
de correr las nueve pruebas.

---

## 5. La huella se puede comprobar sin el texto

Esta es la propiedad que hace útil el campo. La huella es
`sha256` del texto, cortado a doce caracteres, y la misma pregunta da
siempre la misma huella.

```python
import hashlib
pregunta = "¿cómo se calcula la indemnización por años de servicio?"
print(len(pregunta))
print(hashlib.sha256(pregunta.encode("utf-8")).hexdigest()[:12])
```

```
  55
  2d5cb03c1644
```

Coinciden con `pregunta_len` y `pregunta_huella` de la primera línea.

De modo que quien tenga una pregunta puede comprobar si una traza
corresponde a esa pregunta, y quien solo tenga el log no puede
reconstruir ninguna pregunta. Doce caracteres alcanzan para comparar y
no alcanzan para revertir.

Eso es lo que permite notar que dos consultas preguntaron lo mismo sin
saber qué preguntaron.

---

## 6. Dos cosas que un lector del archivo va a notar

**Hay trazas con tiempos de centésimas.** El archivo mezcla las
corridas del servicio con las de las pruebas que no pasan por
`capturar_logs`. Una traza cuyo total son tres centésimas de
milisegundo y cuyos tokens de entrada son 180 viene de `test_2b`, que
corre con un modelo falso para comprobar que una cita inventada se
detecta. Esas líneas son legítimas y conviene saber de dónde salen.

**El archivo no está en el repositorio.** `logs/` está en el
`.gitignore`, porque crece sin tope y es estado de la máquina y no
código. La evidencia es este documento. La carpeta se crea sola, con
`CARPETA_LOGS.mkdir(exist_ok=True)` en `src/logging_rag.py`, de modo
que un clon limpio no necesita crearla a mano.

---

## 7. Cómo reproducir esto

Desde la raíz del proyecto, con la clave definida.

```
  python servicio_rag.py "¿cómo se calcula la indemnizacion por
  años de servicio?"
  Get-Content logs\rag_legal.log -Tail 4
```

El `trace_id` cambia en cada corrida, y los tiempos también. Lo que no
cambia es que las cuatro líneas comparten un identificador, que los
tiempos de las etapas suman el total y que ninguna línea trae texto.

Sin la clave, el mismo criterio se comprueba así.

```
  python -m pytest test_gate2.py -k "test_3"
```
