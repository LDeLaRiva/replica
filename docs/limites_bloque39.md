# Límites del Bloque 39

Informe de las corridas y las decisiones del Bloque 39, las pruebas
parciales antes de la integración completa, del 7 de diciembre de
2026. Sigue la forma de los informes anteriores, con lo que se midió,
lo que se decidió con eso y lo que quedó sin resolver. Desde este
bloque las cabeceras de los archivos son cortas, y los resultados
quedan aquí.

## 1. La cadena en componentes

**Corridas.**

- `python -m pytest tests/parciales -q` dio 31 passed con las seis
  pruebas de la lección.
- `tests/test_api.py` dio 11 de 11 después de que `servicio/logica.py`
  pasó a delegar en `servicio/cadena.py`. La API responde igual que
  antes.
- La suite completa, `python -m pytest -q`, dio 85 passed.

**Decisiones.**

- `servicio/cadena.py` reúne los componentes que ya existían en
  `servicio_rag.py` y en `src/`, y no copia su código. La lección pone
  la cadena entera en ese archivo, porque en su ejemplo estaba en una
  sola función. Aquí estaba separada desde el Gate 2, y copiarla
  dejaría dos versiones del flujo.
- `ejecutar()` recibe el modelo sin uno simulado por omisión, porque el
  servicio responde con Gemini. Los modelos falsos van en las pruebas.
- Los componentes son los de este proyecto, como permite la actividad.
  Se suma el filtro de seguridad del Gate 2, y no hay estado de envíos.

## 2. Las guardias de contrato y el diagnóstico

**Corridas.**

- Las pruebas parciales dieron 38 passed con `test_contratos.py`.
- `tests/test_api.py` dio 11 de 11.
- `python diagnostico.py` mostró los seis pasos en ok, de recuperar a
  empaquetar, con la clave y el índice reales.
- La suite completa falló dos veces seguidas en V-01, a las 14:05 y a
  las 14:08, con 500. El registro del servidor dijo `GoogleAPIError`
  después de "contexto filtrado", en la llamada a Gemini para
  redactar. La suite tardó un minuto, cuando antes tardaba 14
  segundos. V-01 solo, unos minutos después, pasó.

**Hallazgos.**

- El fallo de V-01 no es del código. Con el mismo código pasaron
  `tests/test_api.py` completo, V-01 solo y `diagnostico.py`. El tipo
  del error y la demora apuntan a la cuota o la lentitud de la API de
  Google, después de muchas consultas seguidas en el día.
- `errores.py` mostró solo el tipo del error, `GoogleAPIError`, porque
  no era un incumplimiento de contrato. Es lo que pide la lección.

**Decisiones.**

- Los contratos son los de este proyecto. Fragmento revisa
  `page_content` y `metadata`, Mensaje revisa el `content` del modelo y
  Salida revisa `respuesta` y `citas`. Salida ignora los campos de más,
  porque `servicio_rag.responder` devuelve también los que usan los
  registros y las pruebas del Gate 2.
- La guardia revisa lo que entrega el modelo antes de que
  `servicio_rag.py` lo use, y lo que la cadena le entrega a la API. Lo
  que trae recuperar en una consulta real no pasa por la guardia,
  porque se llama dentro de `servicio_rag.responder`. Vigilarlo ahí
  obligaría a cambiar el Gate 2, y pasarle los documentos desde afuera
  borraría el tiempo de recuperación del registro.
- `diagnostico.py` usa el índice y el modelo reales, porque la cadena
  de este proyecto no tiene un modelo simulado. Consume un embedding y
  una generación.
- `docs/diagnosticos.md` registra el fallo del Bloque 36, la pregunta
  vacía que llegó a Gemini, que es el fallo de integración que se
  diagnosticó en este proyecto.

## 3. Las pruebas parciales de cada componente

**Corridas.**

- Las pruebas parciales dieron 45 passed con `test_config.py`, con la
  clave y sin el `.env`, apartado fuera del proyecto.
- Los seis defectos de `docs/pruebas_parciales.md` quedaron
  DETECTADO. Recuperar con 1 prueba, filtrar con 1, construir_prompt
  con 5, generar con 3, empaquetar con 2 y configuración con 3.
- `git status` quedó igual después de los seis defectos, porque
  `verificar_defectos.py` los pone en una copia.
- `verificar_parciales.py` dio 5 de 5, con 6 componentes y 32 pruebas.
- `verificar_entrega.py` siguió en 7 de 7, con los 29 archivos que
  cita el README.
- `verificar_stack.py` dio 7 de 7 con la imagen reconstruida, y los 11
  casos pasaron dentro de los contenedores. `buscar_secretos.py` dio 5
  de 5 con esa imagen.

**Decisiones.**

- `test_config.py` prueba `entorno()` y `modelo_configurado()`, porque
  el proyecto no tiene `clave_modelo()`.
- `verificar_defectos.py` deja el `.env` fuera de la copia, para que la
  clave no llegue a la carpeta temporal.
- Los textos de los defectos no llevan comillas dobles, porque Windows
  PowerShell puede quitarlas al pasarlas a Python.
- El plan queda en `docs/pruebas_parciales.md`, y el README lo enlaza
  en vez de repetir la tabla, para que no haya dos copias.

## 4. Sin resolver

- Lo que trae recuperar en una consulta real no pasa por la guardia de
  contrato. Lo cubren `test_recuperar.py`, con un índice falso, y los
  casos de la tabla, con el índice real.
- La suite completa hace varias consultas a Gemini seguidas, y V-01
  falló dos veces por la API. Falta volver a correrla después de una
  pausa larga, para ver si pasa entera.
- No se hizo la práctica de la segunda lección de romper la
  composición a propósito, porque esa lección no tiene entrega.
- `test_filtrar.py`, `test_cadena.py` y `test_contratos.py` escriben
  en `logs/rag_legal.log`, porque el filtro y `servicio_rag.responder`
  registran cada paso. No usan red ni clave, pero dejan líneas de
  prueba en ese archivo.

## 5. Actualización del 7 de diciembre

Lo que se midió o cambió después de escribir este informe. El texto de
arriba queda como se escribió, salvo una frase de la sección 2 que se
reescribió sin cambiar lo que dice.

- **Las pruebas 3 y 4 de la actividad.** Se hicieron al cerrar el
  bloque y no quedaron anotadas. En la 3, un defecto distinto del plan,
  `texto_normalizado = texto.lower()` cambiado por
  `texto_normalizado = texto` en `src/logging_rag.py`, quedó DETECTADO
  por `test_una_inyeccion_se_descarta`. En la 4, sin red, las pruebas
  parciales dieron 45 passed.
- **V-01 pasó.** Al cerrar el Bloque 40, la suite completa dio 114
  passed, con V-01 incluida. Resuelve el segundo punto de Sin resolver.
- **El modelo simulado.** Desde el Bloque 40, `servicio/cadena.py` tiene
  una búsqueda y un modelo simulados, que `servicio/logica.py` usa solo
  con `DATOS_SIMULADOS` encendida, y `diagnostico.py` acepta
  `--simulado`. `ejecutar()` sigue sin modelo por omisión. Corrige lo
  que dicen las decisiones de las secciones 1 y 2 sobre el modelo
  simulado.
- **La guardia con datos simulados.** En ese modo, los documentos de la
  búsqueda simulada llegan a `ejecutar()` como parámetro, y sí pasan por
  la guardia de contrato. Con la búsqueda real sigue valiendo el primer
  punto de Sin resolver.
- **La práctica de la segunda lección.** Sigue sin hacerse. Desde el
  Bloque 40 se puede hacer sin consumir API, con el modo simulado.
- **El conteo de PAR-4.** Desde el Bloque 40, `verificar_parciales.py`
  cuenta 45 pruebas, porque ese bloque sumó pruebas a los archivos del
  plan.
