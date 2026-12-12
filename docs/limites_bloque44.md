# Límites del Bloque 44

Informe de las corridas y las decisiones del Bloque 44, el diario de
fricción y el README técnico completo, del 11-12-2026, hora de Chile.
Sigue la forma de los informes anteriores, con lo que se midió, lo que
se decidió con eso y lo que quedó sin resolver.

La plataforma recibe solo el enlace del repositorio. Las salidas de los
tres comandos que pide la entrega están en la sección 3.

## 1. El diario de fricción

**Corrida.**

- El recorrido se hizo en Windows, con PowerShell, sobre REPLICA-ajena.
  Es un clon local hecho con `git clone --no-hardlinks`, sin `origin`,
  con el README de seis líneas de la lección guardado en el commit
  "README minimo".
- Antes de seguir, una revisión que solo responde True o False dio ocho
  False. No había `.env` en el clon ni en las carpetas de más arriba, ni
  la clave en las variables de Windows.
- La carpeta tenía 57 entradas, 50 archivos y 7 carpetas.
- En un entorno nuevo, `pip install -r requirements.txt` funcionó y
  `python -m pytest -q` respondió `No module named pytest`. Con
  `requirements-dev.txt` dio 280 passed y 3 skipped.
- El puerto 8000 estaba ocupado por los contenedores de REPLICA, que
  seguían arriba, y se liberó con `docker compose down`.
- La API arrancó con uvicorn. `/salud` dijo "sin clave" y "ninguno".
  Una consulta con `question` respondió 422 y nombró el campo correcto,
  y otra con `pregunta` respondió 500 con el mensaje genérico. La causa,
  que faltaba `GEMINI_API_KEY`, solo apareció en la terminal del
  servicio.
- Al terminar, `git -C ..\REPLICA status -sb` dio `## main...origin/main`,
  y el clon se borró.

**Hallazgos.**

- Salieron 13 fricciones en 10 secciones, y no 12. Cómo arrancar,
  Estructura e Instalación tienen dos cada una.
- Dos fricciones no están en la lección. Son los tres README de la raíz
  y los dos archivos de Compose, que nada explicaba.
- El puerto ocupado no hubo que simularlo con `http.server`. Ocurrió de
  verdad.
- El 500 con mensaje genérico es lo que decidió el Bloque 36, para no
  mostrar detalles internos. Sin README, deja a quien recibe el proyecto
  sin saber la causa. El README nuevo lo cubre en Configuración y en
  Problemas frecuentes.

**Decisiones.** Las filas se escribieron como las vería quien recibe el
proyecto, en primera persona, como el ejemplo de la lección. Las filas
12 y 13 salen de dos preguntas hechas sin ejecutar nada, como la
fricción once de la lección. El diario está en
`docs/diario_de_friccion.md`, con sus adaptaciones al final.

## 2. El README técnico

**Lo que se decidió.**

- El README anterior pasó a llamarse `README-MODULO3.md` y quedó como la
  bitácora del Módulo 3. El `README.md` nuevo tiene las diez secciones
  de la actividad y las seis que exige `verificar_entrega.py`,
  ordenadas por las tres preguntas de la lección 1.
- El README no lleva cifras de corridas. Quedan en los informes y los
  registros de `docs/`.
- El detalle va en cinco documentos de apoyo, `docs/README.md`,
  `docs/arquitectura.md`, `docs/estructura.md`,
  `docs/seguridad_y_datos.md` y `docs/verificadores.md`.
- `.env.example` suma `DATOS_SIMULADOS`, que el servicio lee y no
  estaba en la plantilla.
- Los dos diagramas van en Mermaid, y el color sale de cuatro
  recuadros de aviso de GitHub y de los propios diagramas.

**Hallazgos.**

- ENT-4 de `verificar_entrega.py` toma `.py` como un archivo cuando va
  después de un asterisco, como en un nombre con comodín. La fila de
  Estructura que lo usaba se reescribió sin el asterisco.
- README-2 busca la etiqueta "(secreto)" o "(configuración)" en la
  primera línea donde aparece cada variable. Por eso la tabla de
  variables va antes de los pasos que las nombran.
- "Obtener el proyecto" quedó como sección propia, separada de la
  instalación, porque la prueba en frío ejecuta el primer bloque de la
  instalación y no debe clonar otra vez.
- Con `git mv` y un `README.md` nuevo en el mismo commit, git no
  registró un cambio de nombre. Guardó `README.md` modificado y
  `README-MODULO3.md` como archivo nuevo. La historia del README
  anterior sigue bajo `README.md`.
- La huella anunciada para `.env.example` antes del cambio era la del
  archivo con finales de línea CRLF, y el del equipo tenía LF. La que
  salió, C1F94758, es la del mismo contenido en LF, así que el contenido
  no difería.
- El comando de PowerShell de "Cómo comprobar" respondió bien, pero
  mostró la respuesta como una tabla cortada, sin las citas, y con los
  acentos mal. El commit `3cce6d1` agregó `| Format-List`, que muestra
  los dos campos completos, y una fila en Problemas frecuentes. Los
  acentos no se corrigen desde el README. Windows PowerShell 5.1 lee la
  respuesta con otra codificación porque la API no la declara, y
  Microsoft cambió esa codificación por omisión a UTF-8 en PowerShell
  7.4.

## 3. La actividad

**Los commits.**

| Commit | Qué guarda |
|---|---|
| `6513bba` | El diario y `contar_friccion.py`, con el mensaje de la lección 2 |
| `b4905b0` | El README nuevo, `README-MODULO3.md`, los documentos de apoyo y `.env.example` |
| `6b25b21` | `verificar_readme.py`, `probar_en_frio.py` y sus pruebas, con el mensaje de la actividad |
| `f23784c` | El registro de la ejecución regenerado |
| `3cce6d1` | El ejemplo de PowerShell corregido y el aviso de los acentos |
| `f3f0309` | El registro regenerado otra vez, por REG-3 |

**Las tres salidas de la entrega.** El verificador y la prueba en frío
corrieron sobre el commit `3cce6d1`, con el `.env` apartado. El
contador corrió sobre el README de `6b25b21`, y `3cce6d1` no cambió
ningún título.

```
> python verificar_readme.py
PASA  README-1 secciones -> 10 secciones presentes
PASA  README-2 variables -> 5 variables, todas documentadas
PASA  README-3 comandos -> 17 comandos apuntan a archivos que existen
PASA  README-4 rutas -> 33 rutas citadas, todas existen
PASA  README-5 puertos -> puertos del README: 8000, 8080
PASA  README-6 secretos -> ninguna clave ni valor de secreto
PASA  README-7 version de Python -> el README y la imagen coinciden:
      Python 3.13
PASA  README-8 pruebas -> el comando de pruebas del README termina
      bien

8 de 8 comprobaciones cumplidas
```

```
> python contar_friccion.py --readme README.md
Cómo arrancar         2
Estructura            2
Instalación           2
Configuración         1
Cómo comprobar        1
Decisiones            1
Descripción           1
Limitaciones          1
Problemas frecuentes  1
Requisitos            1

13 fricciones en 10 secciones
README.md tiene las 10 secciones del diario
```

```
> python probar_en_frio.py
PASA  FRIO-1 clon limpio -> 188 archivos llegan desde git
PASA  FRIO-2 instalacion -> 2 comandos del README terminaron bien
PASA  FRIO-3 pruebas -> 287 passed, 3 skipped in 1.66s
PASA  FRIO-4 arranque -> /salud responde {'estado': 'ok', 'entorno':
            'desarrollo', 'modelo': 'sin clave', 'modelo_activo':
            'simulado'}
PASA  FRIO-5 consulta -> citas: ['[1] Código del Trabajo de Chile,
            art. 163 (soporte_corpus_legal.py)']

5 de 5 pasos cumplidos
```

**Las demás comprobaciones.**

- `python -m pytest tests/parciales/test_readme.py -q` dio 7 passed.
- `python verificar_entrega.py` dio 7 de 7, con 56 archivos citados.
- `python verificar_registro.py` dio 6 de 6, con `3cce6d1` como el
  código vigente, 14 de 14 escenarios y 287 pruebas.
- Con la solución en modo simulado, `docker compose ps` mostró los dos
  contenedores en healthy, y `/salud` respondió "sin clave" y
  "simulado", como dice "Cómo comprobar".

Las adaptaciones respecto de la plataforma están en `README-MODULO3.md`
y en la cabecera de cada script.

## 4. Los fallos provocados

Se provocaron sobre una copia desechable del proyecto, en Linux y fuera
del equipo de trabajo, con las funciones de `verificar_readme.py`. Cada
uno nombró su causa.

| Cambio en la copia | Lo que respondió el verificador |
|---|---|
| Una variable `REGION` leída en `servicio/config.py` | `REGION se lee en el codigo y no esta en .env.example` |
| `verificar_stack.py` con otro nombre | `no existe verificar_stack.py` |
| Una clave falsa con la forma de las de Google al final del README | `linea 458: clave; linea 458: valor de secreto` |

En la misma copia, sin red, la prueba en frío pasó FRIO-1 y se detuvo
en FRIO-2, porque pip no pudo descargar las librerías. Nombró el
comando que falló y la librería que no encontró.

## 5. Sin resolver

- **Los diagramas y los recuadros de color.** GitHub los dibuja, y se
  revisan en la página del repositorio después del push.
- **El camino con Gemini.** La prueba en frío sigue el arranque sin
  Docker y en modo simulado, porque el clon no trae la clave. El camino
  con Docker y Gemini lo revisa `verificar_stack.py`, que no se corrió
  en este bloque.
- **Si el README se entiende.** El verificador y la prueba en frío no
  lo saben. Hace falta otra persona, y la verificación cruzada del
  Bloque 38 fue una autorrevisión.
- **El diario lo hizo quien conoce el proyecto.** Las fricciones que
  dependen de no conocerlo pueden haber quedado cortas.
- **Los acentos en Windows PowerShell 5.1.** Se resolverían si la API
  declarara su codificación en cada respuesta. Es un cambio en el código
  del servicio, y queda para cuando se vuelva a tocar la API.
