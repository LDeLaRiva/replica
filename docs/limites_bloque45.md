# Límites del Bloque 45

Informe de las corridas y las decisiones del Bloque 45, el registro de
las decisiones de arquitectura y de las limitaciones, del 12-12-2026,
hora de Chile. Sigue la forma de los informes anteriores, con lo que se
midió, lo que se decidió con eso y lo que quedó sin resolver.

La plataforma recibe solo el enlace del repositorio. Las salidas de los
tres comandos que pide la entrega están en la sección 3.

## 1. Lo que se hizo y lo que no

- **La actividad se hizo completa.** Quedaron `docs/decisiones.md`,
  `docs/limitaciones.md`, `verificar_decisiones.py` con sus pruebas, el
  README con los identificadores y R-09 al día.
- **Las dos lecciones no se hicieron.** El profesor dijo en clase que
  son contenido de clase sin entrega. La prueba de transferencia
  necesita una persona que no conozca el proyecto, y no hubo una
  disponible, como en el Bloque 38. La referencia generada de la API se
  dejó fuera para dar tiempo al video.
- **Por eso el verificador tiene seis reglas.** Falta la que revisa lo
  hallado en la prueba de transferencia, que sin la prueba pasaría sin
  revisar nada. Lo explica la cabecera del script.

## 2. Las decisiones y las limitaciones

**Lo que se registró.**

- Nueve decisiones, de D-01 a D-09. Ocho son las de la tabla del README
  del Bloque 44, y la novena son los dos contenedores, que el README
  mostraba en su diagrama y no en esa tabla.
- Nueve limitaciones, de LIM-01 a LIM-09, que reúnen los diez hallazgos
  que el código declara en `ataques.py`, `alucinaciones.py` y
  `matriz_pruebas.py`. H-04 y H-07 comparten una fila, porque tienen la
  misma causa y el mismo riesgo. MP-11 y MP-12 quedan separadas, porque
  la primera es solo del modo simulado y la segunda de los dos modos.

**Hallazgos.**

- Las limitaciones y la matriz de riesgos ya coincidían. Cada hallazgo
  estaba en la lista de su riesgo, y DEC-4 y DEC-5 pasaron sin cambiar
  ningún valor. En el ejemplo de la plataforma, DEC-5 encuentra una
  contradicción, porque la limitación nueva sale de la prueba de
  transferencia.
- MP-11 y MP-12 no tenían una prueba de pytest que las fijara. Ahora
  las fijan las dos últimas pruebas de `tests/parciales/test_recuperar.py`.
- La sección de limitaciones del README del Bloque 44 mezclaba lo que
  el código declara con límites del alcance y del proceso, como el modo
  simulado o la autorrevisión. Quedó en dos tablas, y solo la primera
  lleva identificadores.
- R-09 cambió solo su mitigación, que ahora nombra
  `docs/limitaciones.md`. El registro de la matriz se regeneró, con la
  huella f015505b201d.
- `verificar_riesgos.py` imprime las líneas de registro del servicio
  antes de su resultado, porque corre la cadena en memoria. No cambian
  el resultado.
- La corrida separada de `test_decisiones.py` y `test_recuperar.py` no
  quedó registrada. Sus nueve pruebas corrieron dentro de la suite
  completa de README-8, y el registro de la ejecución cuenta 296
  pruebas, 287 del Bloque 44 más esas nueve.

## 3. La actividad

**Los commits.**

| Commit | Qué guarda |
|---|---|
| `305322c` | Las decisiones, las limitaciones, el verificador, sus pruebas, R-09, la matriz de riesgos regenerada y el README, con el mensaje de la actividad |
| `e54cb0d` | El registro de la ejecución regenerado, por REG-3 |

**Las tres salidas de la entrega.** Corrieron sobre los archivos que
guarda `305322c`, justo antes del commit, con el `.env` apartado.

```
> python verificar_decisiones.py
PASA  DEC-1 decisiones -> 9 decisiones con sus cinco campos
PASA  DEC-2 costos reales -> cada decision dice que descarto y que
      cuesta
PASA  DEC-3 README cita -> el README cita 9 decisiones y enlaza los
      dos documentos
PASA  DEC-4 limitaciones -> 10 origenes declarados, todos en 9
      limitaciones
PASA  DEC-5 limitaciones utiles -> cada limitacion dice efecto,
      decision y riesgo
PASA  DEC-6 README las lista -> el README menciona las 9 limitaciones

6 de 6 comprobaciones cumplidas
```

```
> python verificar_riesgos.py
PASA  RIE-1 estructura -> 13 riesgos completos
PASA  RIE-2 residual coherente -> ninguna mitigacion sube ni deja
       igual el riesgo
PASA  RIE-3 evidencia -> 31 evidencias, todas como se declaro
PASA  RIE-4 limitaciones -> 10 limitaciones, cada una cubierta
PASA  RIE-5 supervision -> los riesgos altos que quedan tienen
       supervision
PASA  RIE-6 registro vigente -> registro de la matriz f015505b201d

6 de 6 comprobaciones cumplidas
```

```
> python verificar_readme.py
PASA  README-1 secciones -> 10 secciones presentes
PASA  README-2 variables -> 5 variables, todas documentadas
PASA  README-3 comandos -> 18 comandos apuntan a archivos que existen
PASA  README-4 rutas -> 33 rutas citadas, todas existen
PASA  README-5 puertos -> puertos del README: 8000, 8080
PASA  README-6 secretos -> ninguna clave ni valor de secreto
PASA  README-7 version de Python -> el README y la imagen coinciden:
      Python 3.13
PASA  README-8 pruebas -> el comando de pruebas del README termina
      bien

8 de 8 comprobaciones cumplidas
```

**Las demás comprobaciones.**

- `python verificar_entrega.py` dio 7 de 7, con 55 archivos citados.
- `python verificar_registro.py` dio 6 de 6, con `305322c` como el
  código vigente, 14 de 14 escenarios y 296 pruebas.

Las adaptaciones respecto de la plataforma están en `README-MODULO3.md`
y en la cabecera de cada script.

## 4. Los fallos provocados

Se provocaron sobre una copia desechable del proyecto, en Linux y fuera
del equipo de trabajo, con las funciones de `verificar_decisiones.py`.
Esa copia no tiene LangChain, así que los hallazgos de `ataques.py` y
de `alucinaciones.py` se leyeron de sus archivos sin importarlos. Cada
cambio se deshizo antes del siguiente, y cada fallo nombró su causa.

| Cambio en la copia | Lo que respondió el verificador |
|---|---|
| D-03 sin su campo Costo | `D-03: faltan ['Costo']` en DEC-1 y `D-03: Costo demasiado corto` en DEC-2 |
| El README deja de citar D-04 | `el README no cita D-04` |
| Se borra la fila de LIM-03 | `ataques:A-07 se declara y no esta registrada` |
| LIM-03 apunta a R-99 | `LIM-03: el riesgo R-99 no existe` |
| El README deja de listar LIM-05 | `el README no menciona LIM-05` |

## 5. Sin resolver

- **La prueba de transferencia.** Sigue pendiente. Si una persona que
  no conoce el proyecto lo pone en marcha, lo que sea del producto se
  registra en `docs/limitaciones.md` con su riesgo, y la regla 7 vuelve
  al verificador.
- **El paso 5 de "Cómo se prueba".** Pide que otra persona lea
  `docs/limitaciones.md` y cuente una limitación con sus palabras. No se
  hizo, por la misma razón.
- **La referencia generada de la API.** El README muestra las
  operaciones, lo que recibe cada una y qué responde en cada caso, y
  `/docs` trae el contrato completo. Ninguno de los dos ejecuta ejemplos
  para comprobar que las respuestas mostradas siguen siendo las que da
  el servicio.
