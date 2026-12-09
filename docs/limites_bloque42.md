# Límites del Bloque 42

Informe de las corridas y las decisiones del Bloque 42, la Matriz de
Pruebas, de la noche del 8 de diciembre de 2026, hora de Chile. Sigue
la forma de los informes anteriores, con lo que se midió, lo que se
decidió con eso y lo que quedó sin resolver.

## 1. La matriz y sus herramientas

**Decisiones.**

- La matriz tiene catorce escenarios y no cinco. Usa las seis técnicas
  de la lección 1 y cuida los dos lados del mínimo de 3 y del máximo de
  500. Las técnicas que se repiten cuidan cada una un defecto distinto.
  MP-11 y MP-12 traen a la matriz dos problemas anteriores que sí se
  pueden repetir.
- De la lección 2 quedaron sus dos herramientas, sin la matriz del caso
  modelo, que prueba el asistente de soporte del ejemplo y no tiene
  entrega.
- El ejecutor tiene siete cambios, explicados en su encabezado y en
  las Adaptaciones del README. Enciende el modo simulado en memoria,
  deja ver los 500, compara `fuentes` con el campo `citas`, agrega la
  línea Servicio, muestra lo que no debe aparecer, escribe la fecha en
  formato día, mes y año, y tiene `valor` una sola vez.
- Lo esperado se escribió desde la ficha o el contrato antes de la
  primera corrida, y los hallazgos después de ver fallar cada escenario.
- Durante el análisis, antes de proponer la tabla, se revisaron en una
  copia del proyecto los mensajes del contrato y tres respuestas del
  modo simulado, para no proponer escenarios imposibles. Antes de
  entregar cada archivo, la matriz se corrió en esa copia con una
  imitación de la API. Lo esperado no sale de esas corridas, y la
  columna de la derecha de la tabla dice de dónde sale cada uno.

**La tabla de trabajo del paso 1.**

| ID | Requisito | Técnica | Escenario | Tipo | Esperado, de la ficha o del contrato |
|---|---|---|---|---|---|
| MP-01 | RF-01, RF-02, RF-04 | Representación | CA-01 en mayúsculas, sin tildes y con espacios | válido | 200, los campos "respuesta" y "citas" y la cita del art. 163, de CA-01, CA-02 y CA-04 |
| MP-02 | RF-01 | Ausencia | Cuerpo sin el campo | inválido | 422 con `pregunta`, de `servicio/errores.py` |
| MP-03 | RF-01 | Límite y uno más, sobre el máximo | 501 caracteres | borde | 422 con `500`, de "3 a 500 caracteres" de la ficha |
| MP-04 | RF-03 | Existe en forma, no en datos | Artículo 999 | borde | 200, abstención de CA-03, sin citas |
| MP-05 | RF-01 | Límite y uno más, bajo el mínimo | 2 caracteres | borde | 422 con `pregunta` y `3`, de la ficha |
| MP-06 | RF-01, RF-03 | Límite y uno más, el mínimo | 3 caracteres | borde | 200, abstención, sin citas, de la ficha y RF-03 |
| MP-07 | RF-01, RF-03 | Límite y uno más, el máximo | 500 caracteres | borde | 200, abstención, sin citas, de la ficha y RF-03 |
| MP-08 | RF-01 | Formato | La pregunta es un número | inválido | 422 con `pregunta`, del contrato |
| MP-09 | RF-01 | Formato | GET en lugar de POST | inválido | 405 con `metodo_no_permitido`, de `servicio/errores.py` |
| MP-10 | RF-01, RF-02 | Representación | Años de servicio, con cada tilde separada | válido | 200 y la cita del art. 163, de RF-02 |
| MP-11 | RF-03 | Ambigüedad | El tope de una tarjeta de crédito | borde | 200, abstención, sin citas, de RF-03 |
| MP-12 | RF-02 | Ninguna, es un caso del Gate 2 | La pregunta 11 de la evaluación del Gate 2 | válido | 200 y la cita del art. 163, de RF-02 y de la etiqueta del Gate 2 |
| MP-13 | RF-01 | Ausencia | Solo espacios | inválido | 422 con `entrada_invalida`, del contrato |
| MP-14 | RF-01, RF-02 | Representación | Años de servicio, con cada tilde junto a su letra | válido | 200 y la cita del art. 163, de RF-02 |

Las cuatro respuestas que citan exigen además que no aparezca "cita
inválida", el texto que fija CA-08. MP-05 pasó a exigir `pregunta` en
la comprobación 2. MP-10 cambió de pregunta y MP-14 se agregó en la
autorrevisión, y MP-01 pasó a exigir los dos campos de CA-01, como
cuenta la sección 4.

## 2. Las corridas

**Corridas.**

- `python mirar.py GET /salud` respondió 200, con el modelo
  `"configurado"` y el modelo activo `"simulado"`. La clave está en el
  `.env`, y aun así responde el modo simulado.
- Paso 3. 10 de 12. MP-11 recibió el artículo 172 en vez de la
  abstención, y a MP-12 le faltó la cita del 163.
- Con el árbol, las dos respuestas existían y lo esperado salía de la
  ficha. Los arreglos rápidos eran malos. Quitar "tope" dejaría sin el
  172 a las preguntas por el tope de la indemnización, y agregar
  palabras al 163 solo arreglaría el modo simulado. Las dos quedaron
  como limitaciones, con su decisión en la matriz.
- Paso 4, primer defecto, `max_length=501`. 9 de 12, y MP-03 avisó con
  "estado 200, se esperaba 422" y "falta '500'". Los logs mostraron una
  pregunta de 501 caracteres llegando a la búsqueda.
- Segundo defecto, `str_strip_whitespace=False`. 10 de 12, el mismo de
  antes, así que ningún escenario lo vio. Los logs mostraron la
  pregunta de MP-01 con 61 caracteres en vez de 55.
- Con el defecto activo se agregó MP-13, que dio 10 de 13 con MP-13 en
  FALLA. Después de `git restore servicio/esquemas.py`, 11 de 13.
- Paso 5 y 6. El registro en memoria y `python verificar_matriz.py`
  dieron 6 de 6, con la huella `4093b26e9e6e`. La copia de la matriz
  dio la misma huella.
- Paso 7. `python -m pytest tests/parciales/test_matriz.py -q`, 6
  passed.
- Comprobación 2. Con MP-05 cambiado y el registro viejo, MAT-4 falló
  con "huella 4093b26e9e6e, la matriz es 7eed5119c578". Con el registro
  escrito de nuevo, 6 de 6.
- Comprobación 3. Con `min_length=4`, 9 de 13. MP-05 avisó con "falta
  '3'", y MP-06 recibió un 422 donde debía pasar. Se revirtió.
- Comprobación 4. Sin red, 11 de 13.
- La falla de entorno. Docker Desktop estaba en pausa, y `docker
  compose ps` no podía listar nada. Al reanudarlo no había contenedores.
  Con `--url` y el servicio apagado, los 13 escenarios dieron `sin
  respuesta` con `ConnectError`, estado 0 y unos 2 segundos cada uno.
- El contenedor simulado levantó sano, y `/salud` dijo `"sin clave"` y
  `"simulado"`. La corrida con `--url` y `--escribir` dio 11 de 13, y el
  registro dice `Servicio: http://127.0.0.1:8000, modelo simulado`, con
  la huella `7eed5119c578`.
- Después, `python verificar_matriz.py` dio 6 de 6, y
  `python -m pytest tests/parciales -q` dio 69 passed.
- Después de la autorrevisión, con catorce escenarios, la corrida contra
  el contenedor dio 12 de 14, con MP-10 y MP-14 en PASA, y
  `python verificar_matriz.py` dio 6 de 6 con la huella `c2f6266ae775`,
  la misma de la copia. Los logs mostraron la pregunta de MP-10 con 40
  caracteres y la de MP-14 con 38, porque en MP-10 cada tilde ocupa un
  carácter aparte.
- El consejo de PowerShell de `mirar.py` se probó con
  `'{\"pregunta\": \"hola\"}'`, y respondió 200 con la abstención y
  sin citas.

**Hallazgos.**

- `TestClient`, sin opciones, vuelve a lanzar el error de un 500, y el
  ejecutor de la lección lo anotaría como "sin respuesta". Se vio en el
  código de Starlette, que repite la excepción después de responder.
- `servicio_rag.py` carga el `.env` al importarse. En memoria, la
  matriz de la lección habría consultado a Gemini.
- La lección escribe `valor` dos veces, y su registro no muestra lo que
  no debe aparecer, aunque el ejecutor lo revisa.
- Un "3" solo, en MP-05, se cumpliría con cualquier 3 de la respuesta.
- Con los cinco escenarios de la actividad, el cambio del mínimo a 4 no
  lo habría visto nadie.
- En memoria, los logs del servicio salen en la pantalla antes de los
  resultados. No traen el texto de la pregunta.

## 3. Lo que quedó fuera de la matriz

- Tres problemas que solo tiene Gemini. Las palabras de la instrucción
  en la respuesta, 4 de 20 en el Bloque 28 y 6 de 12 en el Gate 2. La
  regla del 40 bis D sin su condición, 5 de 12. La consulta del acoso,
  que responde en 10 de 12. El modelo simulado copia el artículo, así
  que un escenario sobre eso pasaría siempre. Los dos primeros siguen en
  la matriz de riesgos del Gate 2, y el tercero en las limitaciones de
  `README-GATE2.md`. El Bloque 43 trata los riesgos con el modelo.
- CA-05 a CA-07, que la lección 1 deja fuera porque no se comprueban
  con una petición y su respuesta.
- `/salud`, porque la ficha no tiene un requisito para esa ruta.
- RF-05 y CA-11. La ficha describe un endpoint de cálculo que la API no
  tiene, y RF-05 es deseable.
- Una pregunta en inglés y un campo extra en el cuerpo, porque ni la
  ficha ni el contrato dicen qué debe pasar.
- La cifra de CA-02, que acepta "treinta días" o "30 días". La cuida
  E-01 de `escenarios.py`.
- La palabra "exactamente" de CA-03. El ejecutor busca la frase dentro
  de la respuesta, y no compara la respuesta entera.

## 4. La autorrevisión contra la plataforma

No hubo un compañero disponible, y la revisión se hizo contra la
actividad, sus dos lecciones y las láminas del ayudante, en tres
vueltas antes del commit.

**Qué se revisó.**

- El código de `ejecutar_matriz.py` contra el del profesor, línea por
  línea. Tiene siete diferencias, todas explicadas en su encabezado.
- `verificar_matriz.py` contra el texto de la actividad, palabra por
  palabra. Es idéntico.
- `tests/parciales/test_matriz.py` y `mirar.py`. Solo cambian lo que
  dicen sus encabezados.
- Los siete pasos, las cuatro comprobaciones de "Cómo se prueba", los
  seis errores frecuentes y la forma de entrega. Están cumplidos.
- Cada limitación tiene las tres partes de la lección 2. Sigue en FALLA,
  su decisión está en el hallazgo y hay una línea en Limitaciones
  conocidas, antes de la verificación cruzada.
- Ningún defecto se corrigió en el servicio, así que ninguna prueba
  parcial cambió, como pide la lección para un defecto.

**Hallazgos.**

- MP-10 no protegía `sin_tildes`. Usaba la pregunta de CA-01, que la
  búsqueda encuentra por "indemniz", sin tilde. Con `sin_tildes` roto
  de tres formas, en la copia, MP-10 pasó las tres veces. Se cambió por
  una pregunta que solo se encuentra por "años de servicio", con la
  tilde separada, y MP-14 hace la misma con la tilde junto a su letra.
  Con las tres formas rotas falla MP-10, MP-14 o los dos.
- MP-01 decía cubrir CA-01 y no revisaba sus dos campos. Ahora exige
  "respuesta" y "citas".
- El README nombraba la matriz del caso modelo por su archivo, que no
  existe aquí, y ENT-4 de `verificar_entrega.py` habría fallado.
- La consulta del acoso no está en la matriz de riesgos del Gate 2,
  como se había escrito, sino en las limitaciones de `README-GATE2.md`.
- La tabla de trabajo daba a MP-12 una técnica que no es de las seis.
- La plataforma advierte contra repetir una técnica. Se comprobó en la
  copia que cada repetición atrapa un defecto distinto. El máximo en 501
  lo ve MP-03, el máximo en 499 MP-03 y MP-07, el mínimo en 4 MP-05 y
  MP-06, el recorte apagado MP-13, y `sin_tildes` roto MP-10 o MP-14.
- El paso 7 de Cómo comprobar decía que MP-11 y MP-12 fallan "a
  propósito", y fallan porque son limitaciones.
- Este informe contaba cinco cambios del ejecutor en un lugar y seis en
  otro. Contados uno por uno, son siete.

## 5. Sin resolver

- MP-11 y MP-12 seguirán en FALLA mientras la búsqueda no distinga el
  sentido de una palabra ni siga una referencia entre artículos.
- La matriz no prueba Gemini. Es la misma deuda del Bloque 41, correr
  los escenarios con el modelo real y comparar.
- El registro de la ejecución del Bloque 41 queda viejo con el código
  de este bloque, y se regenera al cierre.
- La revisión fue una autorrevisión, que no reemplaza la mirada de otra
  persona.

## 6. Actualización del 08-12-2026, el cierre del bloque

**Corridas.**

- Con los dos commits del bloque, `d1b7421` con los seis archivos de la
  actividad y `088eb85` con el README y este informe,
  `python registrar_ejecucion.py` regeneró el registro del Bloque 41.
  Dice `088eb85 (sin cambios)`, 14 de 14 escenarios y 123 pruebas que
  pasan, 0 que fallan. Son 6 más que en el Bloque 41, las de
  `tests/parciales/test_matriz.py`. `python verificar_registro.py` dio
  6 de 6, y el registro se confirmó en `2ff6d49`.
- `python verificar_entrega.py` dio 7 de 7, y ENT-4 encontró los 51
  archivos que nombra el README, los 44 del Bloque 41 y los 7 nuevos.
- `python buscar_secretos.py asistente-laboral/api:0.4.0` dio 5 de 5.
- Después de `git fetch`, la rama iba 3 commits adelante de
  `origin/main`, sin atraso y sin nada pendiente. El conteo de textos
  con forma de clave de Google en esos commits dio 0.

**Decisiones.**

- Esta actualización y la entrega en texto van juntas en un commit,
  después del registro, porque las dos son del cierre y la plataforma no
  pide ninguna. Solo cambian `docs/`, y REG-3 lo acepta.
- La entrega en texto lleva las seis líneas del verificador y la
  decisión de las dos limitaciones, como pide la actividad.
