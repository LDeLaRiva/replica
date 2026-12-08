# Límites del Bloque 41

Informe de las corridas y las decisiones del Bloque 41, el registro de
la evidencia de ejecución, de la noche del 7 al 8 de diciembre de 2026,
hora de Chile. Sigue la forma del informe del Bloque 40, con lo que se
midió, lo que se decidió con eso y lo que quedó sin resolver. Las horas
del registro están en UTC, tres horas adelante de Chile en diciembre.

## 1. El registro de la ejecución

**Corridas.**

- Todas las corridas de esta parte se hicieron con la composición en
  modo simulado y con el `.env` en su lugar, porque la suite completa
  incluye tres pruebas del Gate 1 que lo necesitan.
- `python verificar_ejecucion.py` dio 5 de 5 antes de registrar.
- La primera corrida de `registrar_ejecucion.py` se hizo antes de
  confirmarlo. El registro dijo `6d4cedf (con cambios sin confirmar)`,
  con Python 3.13.16, las imágenes `asistente-laboral/api:0.3.0` y
  `asistente-laboral/interfaz:0.1.0`, 14 de 14 escenarios, 114 pruebas
  que pasan, 0 que fallan y 2 iteraciones con 2 conservadas.
- Con el generador confirmado en `266dbcb`, la corrida siguiente dijo
  `266dbcb (sin cambios)`.
- Prueba 1. Al regenerar, la fecha pasó a 08-12-2026 01:54:11 UTC, y
  las tres secciones manuales quedaron intactas, sin ningún
  `[COMPLETAR]`.
- Prueba 2. Con un comentario sin guardar en `servicio/logica.py`, el
  registro dijo `266dbcb (con cambios sin confirmar)`. Se revirtió con
  `git restore`.
- Prueba 3. Con la interfaz detenida, el generador se negó con "La
  solución no responde" y el comando para levantarla.
- Prueba 4. `Select-String` no encontró la palabra KEY en el registro.
- La última corrida volvió a `266dbcb (sin cambios)`, y el registro se
  confirmó en `2e712dc`.

**Hallazgos.**

- La lección muestra "sin cambios" con el generador todavía sin
  confirmar, pero su propio código no lo permite. La primera corrida lo
  confirmó, con "con cambios sin confirmar".
- El modelo simulado devuelve el artículo completo, con las anotaciones
  del proyecto entre corchetes, aunque la pregunta necesite una sola
  frase. Quedó escrito en "Qué se observó".

**Decisiones.**

- El generador se probó antes del commit, y la corrida que vale se hizo
  después.
- La tabla de componentes describe las piezas de REPLICA, sin pedidos y
  con el corpus legal.
- La fecha del registro va en formato día, mes y año, y sigue en UTC.

## 2. El modelo activo

**Corridas.**

- `python -m pytest tests/parciales -q` dio 63 passed, las 60 de antes
  más las tres de `modelo_activo`. `python verificar_parciales.py` dio
  5 de 5, con 48 pruebas en PAR-4.
- `git --no-pager grep -n "0\.3\.0"` dejó solo cinco líneas que cuentan
  bloques anteriores, en dos informes, en el registro de la lección 1 y
  en la sección del Bloque 38 de `servicio/main.py`.
- Ensayo sin clave, con el `.env` apartado y la composición normal.
  `/salud` dijo `"modelo":"sin clave"` y `"modelo_activo":"ninguno"`.
  `ejecutar_escenarios.py` dio 2 de 14, con E-11 y E-12 en 422 y los
  otros doce en 500, entre 9 y 103 milisegundos. La salida de la
  composición no quedó anotada, pero los escenarios pasaron por la
  interfaz, que solo arranca con la API sana. El `.env` volvió a su
  lugar enseguida.
- Ensayo en modo simulado, sin `--build`, como el plan B del README. Los
  dos contenedores quedaron sanos en 7,2 segundos, `/salud` dijo
  `"modelo_activo":"simulado"`, y `--dos-veces` dio 14 de 14, con los
  mismos resultados en las dos corridas. Se corrió dos veces.
- Un registro de prueba mostró las filas de búsqueda y modelo en
  `simulado`, leídas de `/salud`, y la imagen `api:0.4.0`. Se revirtió
  con `git restore`.
- Ensayo en modo normal, con el `.env` puesto. `/salud` dijo
  `"modelo":"configurado"` y `"modelo_activo":"real"`, sin llamar a
  Gemini.
- `python verificar_imagen.py` dio 6 de 6 con la imagen 0.4.0 y sin
  clave. IMG-5 pasó 9 de 9 casos, con 2 omitidos porque llaman al
  modelo.
- La suite completa dio 117 passed en 12,17 segundos, las 114 de antes
  más las tres nuevas.
- El commit `54c07a3` lleva el mensaje acordado y un cuerpo que dice que
  no agrega el componente de respaldo del mensaje de la lección.

**Hallazgos.**

- En el registro de prueba, la interfaz apareció con la huella
  `sha256:524870d8...` y no con su nombre. Es la misma huella que mostró
  la construcción de la lección 1. El `--build` del ensayo sin clave
  volvió a construir la interfaz con otra huella y le pasó el nombre a
  la imagen nueva, y el contenedor no se recreó, porque su
  configuración no cambió. `docker compose ps` lo confirmó, con el
  contenedor creado dos horas antes. `--force-recreate` lo resolvió.
- `verificar_entrega.py` revisa, en ENT-4, que exista cada archivo que
  nombra el README. Por eso el README describe lo que no se hizo de la
  lección sin escribir nombres de archivos que no existen.
- El primer `git grep` se cortó, porque git esperaba una tecla para
  mostrar el resto. Con `--no-pager` sale completo.

**Decisiones.**

- No hay componente de respaldo. La actividad lo pide solo si el modelo
  real no está completo, y sin clave falla también la búsqueda real, así
  que un respaldo solo del modelo no serviría. El día en que Gemini
  falle lo cubre el modo simulado, que el README explica en "Si Gemini
  falla durante una demostración".
- `/salud` sigue en 200 sin modelo. El 503 de la lección dejaría la API
  como no sana cada vez que falte la clave, porque aquí el modelo real
  es el modo normal, y `verificar_imagen.py` lo confirma al correr la
  imagen sin clave.
- `modelo_activo` no lleva un campo de motivo, porque `"modelo"` ya dice
  "sin clave".
- La imagen de la API pasó a 0.4.0. En el `Dockerfile` y en
  `buscar_secretos.py`, los comandos de ejemplo se cambiaron a mano, para
  no reemplazar archivos de los que no había una copia actual.
- Los pasos 5 y 6 de Cómo comprobar del README no usan `--build`, por el
  hallazgo de la huella.

## 3. La actividad

**Corridas.**

- `python verificar_registro.py`, sobre el registro de la lección 1,
  dio 5 de 6. REG-3 falló con "el código cambió después de 266dbcb", y
  nombró `Dockerfile`, `README.md` y `buscar_secretos.py`.
- El verificador y el README se confirmaron en `e872783`, antes de
  registrar.
- La composición se levantó en modo simulado con `--force-recreate`, y
  `verificar_ejecucion.py` dio 5 de 5.
- El primer registro definitivo dijo 08-12-2026 03:26:49 UTC,
  `e872783 (sin cambios)`, las imágenes `api:0.4.0` e `interfaz:0.1.0`
  por su nombre, la búsqueda y el modelo en `simulado`, 14 de 14
  escenarios, 117 pruebas que pasan, 0 que fallan y 2 iteraciones con 2
  conservadas.
- Prueba 1. `verificar_registro.py` dio 6 de 6, con código de salida 0.
  Siguió en 6 de 6 después de confirmar el registro en `a56b5fe`.
- Prueba 2. Con `[COMPLETAR]` al final del registro, REG-2 falló con
  "'Siguiente paso' sigue sin completar". Se corrigió con `git restore`.
- Prueba 3. En un clon desechable, con un comentario confirmado en
  `servicio/logica.py`, REG-3 falló con "el código cambió después de
  e872783" y nombró ese archivo. El clon se borró, y `Test-Path` lo
  confirmó.
- Prueba 4. Con E-03 cambiado a "falla" a mano, REG-4 falló con "la
  tabla suma 13 de 14, la cifra dice 14 de 14". Se revirtió con
  `git restore`.
- Al final, `git status` quedó limpio y el verificador volvió a 6 de 6.
- Después de la autorrevisión de la sección 4, el README sumó tres
  explicaciones. `verificar_ejecucion.py` dio 5 de 5, y el primer
  intento de regenerar el registro se hizo con el README preparado y
  todavía sin confirmar. El registro dijo
  `ae2ead1 (con cambios sin confirmar)`, y REG-3 falló con "se ejecutó
  con cambios sin confirmar", con código de salida 1. Es el cuarto caso
  del Paso 6 de la actividad.
- Con el README confirmado en `fdff8c0`, el registro definitivo dice
  `fdff8c0 (sin cambios)`, con las mismas cifras.
  `verificar_registro.py` dio 6 de 6, con código de salida 0, antes y
  después de confirmar el registro en `e6bf6fe`.

**Hallazgos.**

- Las secciones manuales vienen de la lección 1, y se revisaron contra
  la corrida final, porque la actividad advierte que el texto viejo
  puede afirmar algo que ya no es cierto. Las tres siguen siendo
  ciertas.
- El verificador comprueba coherencia y forma, no verdad. La lectura de
  otra persona que pide la prueba 5 no se pudo hacer.
- REG-3 rechazó la corrida con el README sin confirmar, aunque el código
  del servicio no había cambiado. El generador cuenta cualquier archivo
  sin confirmar salvo el registro, y el README también es parte de lo
  que se entrega.

**Decisiones.**

- La corrida registrada es la del modo simulado, declarada en la tabla
  de componentes y en "Qué no se probó".
- La prueba 3 se hizo en un clon, para no dejar commits de prueba en el
  historial.
- La prueba 5 fue una autorrevisión.
- La aclaración pendiente del informe del Bloque 38, sobre
  `README-GATE1.md` y `README-GATE2.md`, quedó en la fila de entregas
  anteriores del README. Esos archivos siguen sin modificar.

## 4. La autorrevisión contra la plataforma

Se revisaron los entregables, las pruebas y los errores frecuentes de
la actividad, y las pruebas de las dos lecciones.

- **Los entregables.** Están el registro, la bitácora y los escenarios
  sin cambios, el generador y los dos verificadores. El documento de
  respaldos no corresponde, porque la actividad lo pide solo si se usó
  un respaldo.
- **Los errores frecuentes.** El registro se hizo sobre código
  confirmado, la zona automática no se editó a mano, el modo está
  declarado, y el registro no tiene nombres ni valores de claves.
- **La frase final de la actividad.** Dice que al cerrar la unidad hay
  "un componente de respaldo declarado". Supone el camino del ejemplo.
  Aquí el equivalente es el plan B escrito en el README y visible en
  `/salud`, como explican las adaptaciones.
- **La prueba 1 de la lección 2.** Espera tres pruebas omitidas, las
  del contrato del modelo real. Aquí no se escriben, porque llamarían a
  Gemini en cada corrida de la suite. El contrato de `ModeloSimulado`
  se prueba desde el Bloque 40.
- **Tres explicaciones que faltaban en el README.** Las consultas sin
  modelo siguen en 500, sin el 503 que agrega la lección 2. El generador
  nombra el comando con `compose.simulado.yaml`. No hay pruebas del
  contrato del modelo real. Estaban en las cabeceras o en este informe,
  pero no en las adaptaciones del README. Se agregaron en `fdff8c0`, y
  como el README está fuera de `docs/`, el registro se regeneró.
- **Los casos que solo se mostraron.** El Paso 6 de la actividad muestra
  cinco casos y no los pide como prueba. Tres coinciden con las pruebas
  2, 3 y 4. El cuarto ocurrió sin querer, como cuenta la sección 3. El
  quinto, un texto con forma de clave, se probó en una copia de prueba
  del proyecto, y REG-6 lo rechazó. Lo mismo pasó con el tercer caso
  incómodo de la lección 1, en el que el generador se negó a escribir.
- **Un hallazgo de la propia revisión.** El primer análisis del bloque
  no mencionó la frase de la lección 2 que dice que, con el modelo
  terminado, el respaldo sirve para el día en que la clave falle. Se
  revisó antes de decidir, y ese día lo cubre el modo simulado.

## 5. El cierre del bloque

**Corridas.**

- Antes de la autorrevisión, con el borrador de este informe en su
  lugar, `python verificar_entrega.py` dio 7 de 7,
  `python buscar_secretos.py asistente-laboral/api:0.4.0` dio 5 de 5,
  `python verificar_registro.py` dio 6 de 6, y la rama iba 5 commits
  adelante de `origin/main`, sin atraso.
- Después de la autorrevisión, con el README corregido y el registro
  regenerado, se repitieron. `verificar_entrega.py` dio 7 de 7, y ENT-4
  encontró los 44 archivos que nombra el README. `buscar_secretos.py`
  dio 5 de 5, y SEC-5 no encontró valores de secretos en la imagen
  0.4.0. Después de `git fetch`, la rama iba 8 commits adelante, sin
  atraso y sin nada pendiente.

**Decisiones.**

- El informe va en un commit aparte, después del registro. Solo cambia
  `docs/`, y REG-3 lo acepta.
- El push va después de contar, en los commits nuevos, los textos con
  forma de clave de Google. El conteo tiene que dar 0.

## 6. Sin resolver

- El registro no prueba el modelo real. El siguiente paso es correr los
  14 escenarios con Gemini y comparar sus respuestas con las de esta
  corrida.
- Nadie más leyó el registro. Si alguien lo lee, el resultado se agrega
  en una actualización con fecha.
- Sin clave, las consultas responden 500 con el mensaje genérico.
  `/salud` explica por qué, y las adaptaciones del README dicen por qué
  no hay un 503 en las consultas.
- La búsqueda simulada depende de palabras exactas. Para preguntas que
  nadie anticipó, como las del Gate 3, sirve Gemini.
- Las tres pruebas del Gate 1 en `src/test_cliente.py` siguen
  dependiendo del `.env`.
