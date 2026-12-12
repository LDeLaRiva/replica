# Verificadores del proyecto

Cada verificador revisa una parte de la entrega que las pruebas de
pytest no cubren. Todos se corren desde la raíz del proyecto, con el
entorno de desarrollo activo, y terminan con código 0 solo si se cumplen
todas sus comprobaciones. El entorno se instala como dice
[el README](../README.md#instalación-para-desarrollo-opcional).

Lo que cada uno comprueba en detalle está en la cabecera de su archivo.
Lo que dieron en cada corrida está en los informes de cada bloque, que
lista [docs/README.md](README.md).

## Qué necesita cada uno

| Comando | Bloque | Qué revisa | Necesita |
|---|---|---|---|
| `python -m pytest -q` | Todos | Las pruebas de `src/`, `test_gate2.py` y `tests/` | Nada. Con la clave en el `.env`, las que llaman a Gemini gastan cuota |
| `python verificar_fastapi.py` | 35 | Las versiones instaladas de las librerías del servicio | Nada |
| `python verificar_servicio.py` | 35 | El servicio contra los criterios de la ficha | La clave y el modelo en el `.env`. Hace tres consultas a Gemini |
| `python cliente_externo.py` | 36 | La tabla de casos de `casos.py`, desde fuera | La API arrancada en otra terminal |
| `python registrar_pruebas.py` | 36 | Lo mismo, y escribe `docs/registro_pruebas.md` | La API arrancada en otra terminal |
| `python verificar_dockerfile.py` | 37 | Las reglas de un Dockerfile, sin construirlo. Con `interfaz/Dockerfile` como argumento revisa el de la interfaz | Nada |
| `python verificar_imagen.py` | 37, 38 y 41 | Un contenedor de la imagen de la API, que arranca y elimina al terminar | Docker Desktop abierto y el puerto 8099 libre |
| `python buscar_secretos.py` | 38 | Que no haya claves en el repositorio. Con el nombre de la imagen como argumento, revisa también la imagen | Nada, o Docker para la imagen |
| `python verificar_stack.py` | 38 | Levanta la solución, corre la tabla de casos contra la API y la apaga | Docker, los puertos 8000 y 8080 libres y la clave |
| `python verificar_entrega.py` | 38 | La composición, el README, las variables, los puertos, la verificación cruzada y los secretos | Docker Desktop abierto |
| `python verificar_parciales.py` | 39 | El plan de `docs/pruebas_parciales.md` y sus archivos | Nada |
| `python verificar_defectos.py` | 39 | Que una prueba parcial vea un defecto puesto a propósito en una copia. Recibe el archivo, el texto actual, el texto nuevo y la prueba | Nada. La copia deja fuera el `.env` |
| `python ejecutar_escenarios.py --dos-veces` | 40 | Los escenarios de `escenarios.py`, dos veces seguidas | La solución en modo simulado |
| `python verificar_ejecucion.py` | 40 | Los escenarios, la bitácora y la ejecución | La solución en modo simulado |
| `python registrar_ejecucion.py` | 41 | Escribe la parte automática de `docs/registro_ejecucion.md` | La solución en modo simulado |
| `python verificar_registro.py` | 41 | El registro de la ejecución | Nada |
| `python ejecutar_matriz.py` | 42 | Los escenarios de `matriz_pruebas.py`, en memoria | Nada. Enciende el modo simulado |
| `python verificar_matriz.py` | 42 | La matriz y su registro | Nada |
| `python registrar_alucinaciones.py` | 43 | Las sondas de `alucinaciones.py` contra la revisión de respaldo | Nada |
| `python verificar_mitigaciones.py` | 43 | Los ataques, las sondas y las fugas, con el servicio completo en memoria | Nada. Enciende el modo simulado |
| `python verificar_riesgos.py` | 43 | La evidencia de cada riesgo de `riesgos.py` y su registro | Nada. Enciende el modo simulado |
| `python verificar_readme.py` | 44 | Que el README no mienta, en ocho reglas que lo cruzan con el resto del proyecto | Nada. Su última regla corre pytest, así que conviene el `.env` apartado |
| `python contar_friccion.py --readme README.md` | 44 | Que el README tenga cada sección que pide el diario de fricción | Nada |
| `python probar_en_frio.py` | 44 | Sigue el README en un clon limpio, con su instalación, sus pruebas, su arranque y una consulta | Todo guardado en git y el puerto 8000 libre. Tarda varios minutos |
| `python verificar_decisiones.py` | 45 | Las decisiones y las limitaciones, cruzadas con el código, con `riesgos.py` y con el README | Nada |

Los verificadores del Módulo 2, `verificar_entorno.py`, `test_gate2.py`,
`ensayo_gate2.py` y `rubrica_gate2.py`, se explican en
[README-GATE2.md](../README-GATE2.md).

## La revisión completa de la entrega

Con Docker Desktop abierto, la clave en el `.env` y la solución
levantada con Gemini, como en
[Cómo arrancar](../README.md#cómo-arrancar).

```bash
python verificar_dockerfile.py
python verificar_dockerfile.py interfaz/Dockerfile
python buscar_secretos.py asistente-laboral/api:0.4.0
python verificar_stack.py
python verificar_entrega.py
python -m pytest tests/parciales -q
python verificar_parciales.py
```

El nombre de la imagen está en `compose.yaml`. Si cambia su versión, hay
que cambiarlo también en el tercer comando.

## El README técnico

Se corren con el `.env` apartado, después de guardar en git el README y
los scripts, porque la prueba en frío clona lo que está en un commit.
Antes se baja la solución con `docker compose down`, para dejar libre
el puerto 8000. La prueba en frío arranca la API del clon en modo
simulado, porque el clon no trae la clave.

```bash
python verificar_readme.py
python contar_friccion.py --readme README.md
python probar_en_frio.py
```

## Las decisiones y las limitaciones

Se corren con el `.env` apartado, porque `verificar_readme.py` corre
todas las pruebas. Si cambió `riesgos.py`, antes se regenera su registro
con `python riesgos.py --escribir`, porque RIE-6 compara la huella del
registro con la matriz.

```bash
python verificar_decisiones.py
python verificar_riesgos.py
python verificar_readme.py
```

## La ejecución de extremo a extremo

Se levanta la solución en modo simulado, se corren los escenarios y su
verificador, y al final se vuelve al modo con Gemini. No hace falta
`--build` si las imágenes ya están construidas.

```bash
docker compose -f compose.yaml -f compose.simulado.yaml up -d --wait
python ejecutar_escenarios.py --dos-veces
python verificar_ejecucion.py
docker compose up -d
```

## El registro de la ejecución

`registrar_ejecucion.py` reescribe la parte automática del registro, con
la fecha en UTC, el commit, las imágenes, el modo de cada pieza y los
resultados. Se niega a escribir si la solución no responde o si algo
tiene forma de clave. Deja el registro modificado en git, y
`verificar_registro.py` no acepta código nuevo después de la corrida.

```bash
docker compose -f compose.yaml -f compose.simulado.yaml up -d --wait
python registrar_ejecucion.py
python verificar_registro.py
docker compose up -d
```

## La matriz de pruebas

Corre en memoria y en modo simulado, sin Docker, sin red y sin clave.

```bash
python ejecutar_matriz.py
python verificar_matriz.py
python -m pytest tests/parciales/test_matriz.py -q
```

El registro entregado se escribió contra el contenedor en modo simulado,
porque un escenario cubre el requerimiento del contenedor.

```bash
docker compose -f compose.yaml -f compose.simulado.yaml up -d --wait
python ejecutar_matriz.py --url http://127.0.0.1:8000 --escribir
docker compose up -d
```

## Alucinaciones, ataques y riesgos

Corren en memoria y en modo simulado, sin Docker, sin red y sin clave.
En el Bloque 43 se corrieron con el `.env` apartado, por precaución.
Ninguno de los tres cambia los registros. Se reescriben con
`python registrar_alucinaciones.py --escribir` y
`python riesgos.py --escribir`.

```bash
python registrar_alucinaciones.py
python verificar_mitigaciones.py
python verificar_riesgos.py
```

`verificar_mitigaciones.py` acepta `--sin-defensas`, que muestra el
estado de partida de la lección 2 del Bloque 43, y `--sin-fundamentacion`,
que muestra el del paso 1 de su actividad.

## La corrida con Gemini

Sus resultados están en `docs/corrida_gemini_b43.json`, y la revisión a
mano de cada respuesta en `docs/revision_corrida_gemini.md`.
`python corrida_gemini.py --simulado` ensaya la corrida sin clave ni
cuota, y `python evaluar_corrida.py --resumen` cuenta las marcas de la
revisión. La corrida real necesita la clave, llama muchas veces a Gemini
y no reemplaza la guardada sin `--sobrescribir`.
