# Límites del Bloque 40

Informe de las corridas y las decisiones del Bloque 40, la ejecución de
extremo a extremo con datos simulados, del 7 de diciembre de 2026.
Sigue la forma del informe del Bloque 39, con lo que se midió, lo que
se decidió con eso y lo que quedó sin resolver. Las cifras son las de
cada corrida, anotadas en el momento.

## 1. La ejecución de extremo a extremo

**Corridas.**

- Todas las corridas se hicieron con el `.env` apartado fuera del
  proyecto y con la composición levantada con `compose.simulado.yaml`.
  El `/salud` de la API dijo `"modelo":"sin clave"`.
- La suite completa, `python -m pytest -q`, dio 106 passed, 3 skipped
  y 3 failed, de 112 pruebas. Las 3 omitidas son las que llaman a
  Gemini. Las 3 fallas se explican en los hallazgos.
- `python ejecutar_escenarios.py` dio 10 de 12 por la interfaz, y lo
  mismo con `--destino api`. Fallaron E-05 y E-11.
- `python diagnostico.py --simulado` con la pregunta de E-05 mostró
  `recuperar` con 0 elementos, y la cadena terminó sin llamar al
  modelo.
- La pregunta vacía, enviada directo a la API, respondió 422 con
  `entrada_invalida` y "String should have at least 3 characters".
- Con E-11 corregido, `--dos-veces` dio 11 de 12 y "mismos
  resultados". Es la línea de base de la lección 2.
- Con la interfaz detenida, los 12 escenarios dijeron "sin respuesta:
  ConnectError", con estado 0, y el script terminó con su resumen.
  Cada uno tardó unos 2 segundos, porque Windows reintenta la conexión
  antes de rendirse.
- Con "once días corridos" en vez de "diez" en E-02, el escenario
  falló con el motivo `falta 'once días corridos'`. `git restore` lo
  revirtió y `git status` quedó limpio.
- `verificar_parciales.py` siguió en 5 de 5, con 43 pruebas.

**Clasificación de las fallas.**

| Escenario | Síntoma | Origen | Evidencia |
|---|---|---|---|
| E-05 | No responde y no cita fuentes | Configuración (palabras clave) | `recuperar` devuelve 0 elementos, porque "deceso" no está entre las claves del artículo 66 |
| E-11 | Estado 422, se esperaba 400 | Escenario | El contrato de errores del Bloque 36 responde 422 con `entrada_invalida` |

**Hallazgos.**

- La línea de base es 11 de 12 y no 9 de 12 como en la lección. Las
  variantes con tilde pasan, porque la búsqueda del corpus compara sin
  tildes ni mayúsculas con `sin_tildes`. La pregunta compuesta pasa,
  porque `ModeloSimulado` cita cada fragmento que recibe. La falla que
  queda es un sinónimo, "deceso".
- Tres pruebas del Gate 1, en `src/test_cliente.py`, fallan sin el
  `.env`. Simulan la llamada a Gemini, pero antes `armar_peticion`, de
  `src/consumir_gemini.py`, exige `AI_API_KEY` y se detiene. Dependen
  del `.env` aunque no usen la red. No las causó este bloque, que no
  toca `src/`. Hasta ahora la suite completa siempre se había corrido
  con el `.env` puesto.

**Decisiones.**

- La ejecución usa un modo de datos simulados, como la lección. Con
  Gemini y el índice real cada consulta gasta API, el resultado no se
  repite entre corridas y la clave tendría que estar en el contenedor.
  Lo enciende `compose.simulado.yaml`, que además deja vacía la clave
  dentro del contenedor. Sin ese archivo, la composición responde con
  Gemini como antes.
- Lo simulado son la búsqueda y el modelo. La búsqueda usa las claves
  y el texto del corpus, con la regla de `buscar_articulos`. El modelo
  repite cada fragmento sin las marcas de inciso y lo cita con su
  número. La interfaz, la red, la API, los esquemas, los errores, el
  filtro, el armado del prompt y las citas son los reales.
- Los escenarios se escribieron antes de correr nada, conociendo las
  claves del corpus. Lo esperado dice qué debe citar una respuesta
  correcta, y no lo que alcanza a encontrar la búsqueda.
- E-11 se escribió con 400 porque lo pide la lección, aunque el 422
  del contrato ya estaba en `casos.py` desde el Bloque 36. Se corrigió
  el escenario y no el sistema.
- El ejecutor compara las fuentes con el campo `citas`, que es como
  esta API las entrega.
- Las tres pruebas del Gate 1 no se tocan. La suite completa se vuelve
  a correr al cerrar el bloque, con el `.env` de vuelta.
- La prueba 3 de la lección se hizo después del commit, para poder
  revertirla con `git restore`.

## 2. El ajuste iterativo

**Corridas.**

- El commit de la línea de base, `b15bc24`, lleva la bitácora vacía.
  El commit de la lección 1, `e566bcc`, ya guardaba el estado de 11 de
  12, y sin la bitácora el commit habría quedado vacío.
- Iteración 1. `test_deceso_trae_el_articulo_66` falló con `[]`, y
  quedaron 1 failed y 10 passed. Con "deces" en `CLAVES_EXTRA` para el
  artículo 66 dio 11 passed. Con la composición reconstruida dio 12 de
  12, y ningún escenario que pasaba dejó de pasar. Commit `829d591`.
- Los controles E-13 y E-14 se escribieron después de la iteración 1,
  con otras palabras. Dieron 13 de 14. E-13 pasó, porque "fallec" ya
  era clave, y E-14 falló, porque "defunción" no encontró el 66. Su
  origen es de configuración, con la misma evidencia que E-05, una
  búsqueda que devuelve una lista vacía. La prueba de la iteración 2 lo
  mostró con `[]`.
- Iteración 2. `test_defuncion_trae_el_articulo_66` falló con `[]`.
  Con "defunc" dio 12 passed, y las parciales completas 60 passed. Con
  la composición reconstruida, `--dos-veces` dio 14 de 14 y "mismos
  resultados". Commit `f99e852`, con la fila 2 y los dos controles.

**Hallazgos.**

- El arreglo de la iteración 1 fue estrecho. Cubrió "deceso" y no
  "defunción", y eso lo mostró un control y no las pruebas parciales.
- `Get-Content` de Windows PowerShell 5.1 muestra mal las tildes de un
  archivo en UTF-8 si no se le pasa `-Encoding UTF8`. El archivo
  estaba bien escrito.

**Decisiones.**

- Las dos palancas son de configuración, las claves extra de la
  búsqueda simulada. El prompt no se usó como palanca. Es
  `PROMPT_TEMPLATE`, medido con Gemini en el Bloque 28, y un cambio
  medido solo con el modelo simulado cambiaría las respuestas con
  Gemini sin haberlas medido.
- No hay iteración descartada. La de la lección salió de una consulta
  por el estado de un pedido, y REPLICA no tiene pedidos. No se inventó
  una falla para tener algo que descartar.
- Las claves extra van en `servicio/cadena.py` y no en el corpus, que
  también usa el agente del Gate 1. Son raíces sin tilde, como las del
  corpus.
- Hay un commit por iteración conservada, como pide la lección. El de
  la iteración 2 es también el de la lección, con la parte del mensaje
  de la plataforma que corresponde, sin "prompt".
- De las pruebas de la lección, la 1 dio 14 de 14 y "mismos
  resultados". La 2 se corrió con las parciales, que dieron 60, porque
  la suite completa tiene las tres pruebas del Gate 1 que fallan sin el
  `.env`. La 3 y la 4 son del ejemplo de la plataforma, cuatro filas con
  una descartada y la consulta del pedido PED-1001, y no aplican tal
  cual. Lo que mide la 4, que una pregunta fuera del corpus no se
  responda, lo cubren E-08 y E-09 por la interfaz.

## 3. La actividad

**Corridas.**

- Las cifras de partida fueron 60 pruebas parciales, 14 de 14
  escenarios y 0,52 segundos por corrida completa.
- `python verificar_ejecucion.py` dio 5 de 5, con código de salida 0.
  Contó 14 escenarios en 7 categorías y 2 iteraciones con mejora
  conservada.
- Con la interfaz detenida, EJE-3 falló con "interfaz: no responde", y
  el verificador se detuvo en 2 de 5.
- Con "13 de 14" en el "Después" de la fila 2, EJE-5 falló con "la
  bitácora dice 13 de 14 y la corrida da 14 de 14", y dio 4 de 5. Se
  revirtió con `git restore`.
- Con "muer" en las claves extra del artículo 159, y la composición
  reconstruida, EJE-4 dio 9 de 14, con E-02, E-03, E-04, E-07 y E-10
  fallando, y EJE-5 también falló. Dio 3 de 5. Se revirtió con
  `git restore`, se reconstruyó, y volvió a 5 de 5.

**Hallazgos.**

- El cambio de la cuarta prueba es el que el propio corpus advierte en
  su comentario, que las claves de muerte no van en el 159. Agregarlo
  rompió los cinco escenarios que preguntan por una muerte, y las
  pruebas parciales no lo habrían visto.

**Decisiones.**

- `verificar_ejecucion.py` es el de la plataforma. Solo cambia el aviso
  de EJE-3, que nombra el comando con `compose.simulado.yaml`.
- Para la cuarta prueba se eligió un cambio que ya estaba documentado
  como dañino, y no uno cualquiera.

## 4. El cierre del bloque

**Corridas.**

- Con el `.env` de vuelta en el proyecto, la suite completa dio 114
  passed en 19,92 segundos. Son las 112 de la lección 1 más las dos
  pruebas de las iteraciones. Pasaron las tres del Gate 1 y las que
  llaman a Gemini, V-01 incluida.
- `python verificar_stack.py` dio 7 de 7 con la composición normal, sin
  `compose.simulado.yaml`. `/salud` dijo `"modelo":"configurado"`, la
  consulta por la interfaz respondió con Gemini, pasaron los 11 casos y
  no quedó ningún contenedor del proyecto.
- Después de las correcciones de la autoauditoría, con la composición
  simulada reconstruida, `python verificar_ejecucion.py` dio 5 de 5.
  Son las cinco líneas de la entrega.
- `verificar_entrega.py` dio 7 de 7, con 39 archivos citados, y
  `buscar_secretos.py` dio 5 de 5 con la imagen nueva.
- `verificar_parciales.py` dio 5 de 5, con 45 pruebas.
- Antes del push, la rama iba 5 commits adelante de `origin/main` y no
  atrás, y el conteo de valores con forma de clave en esos commits dio
  0. Después del push quedó al día.
- El respaldo `REPLICA_2026-12-07_bloque40` copió 1045 de 1046
  archivos, sin el `.env` y sin errores.

**Hallazgos.**

- El modo normal con Gemini quedó igual después del bloque. Lo nuevo de
  `servicio/` solo actúa con `DATOS_SIMULADOS` encendida.
- Las tres pruebas del Gate 1 pasan con el `.env` puesto, como se
  esperaba.
- V-01 pasó dentro de la suite completa. En el Bloque 39 había fallado
  dos veces por la API de Google, y su informe dejó pendiente volver a
  correrla después de una pausa.
- La autoauditoría contra la plataforma encontró cuatro cosas que
  habían quedado viejas después de las iteraciones. El comentario de
  `CLAVES_EXTRA` decía que estaba vacía, tres frases del README no
  contaban el modo simulado, y a E-14 le faltaba su evidencia en este
  informe. Se corrigieron antes del commit de la actividad.

## 5. Sin resolver

- Las tres pruebas del Gate 1 en `src/test_cliente.py` dependen del
  `.env`, aunque no usen la red. Con el `.env` puesto pasan.
- Lo que mejoran las iteraciones es la búsqueda simulada. Las
  respuestas con Gemini no cambian, porque la búsqueda real es por
  significado, en el índice. Seguir agregando claves a mano no escala,
  como advierte la lección.
- E-14 dejó de ser un control al usarse para ajustar. Para una próxima
  ronda hacen falta controles nuevos, con palabras que todavía no se
  hayan visto.
- La ejecución con datos simulados no demuestra que Gemini responda
  bien. Demuestra que la solución está armada y que sus piezas, juntas,
  hacen lo que se dice. Declarar esa diferencia en el registro de la
  ejecución es tema del Bloque 41.
- `/salud` no dice si la API corre con datos simulados. Dice "sin
  clave", como en la lección, y el modo se sabe por el comando con que
  se levantó la composición.
