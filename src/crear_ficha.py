"""Esqueleto de la Ficha de Diseño Funcional (Bloque 33).

Crea docs/ficha_diseno_funcional.md con las cinco secciones de la
ficha ya numeradas y con una marca [COMPLETAR] en cada espacio que
hay que escribir. Las secciones 4 y 5 quedan con la marca
[PENDIENTE], porque se completan en el Bloque 34.

Se corre una sola vez, desde la raíz del proyecto, con
`python src/crear_ficha.py`.

No consume API. Solo escribe un archivo de texto.

Por qué vive en src/ y no en la raíz?

La actividad lo guarda en la raíz del repositorio, y la razón que da
es que, corrido desde otra carpeta, la ficha se crearía en un lugar
equivocado. Eso depende de la carpeta desde la que se corre y no de
la carpeta donde está guardado, porque la ruta de la ficha es
relativa a la terminal. Guardado en src/ y corrido desde la raíz
hace lo mismo, que es como se corren los demás scripts de src/.

Por qué se niega a sobrescribir?

Si la ficha ya existe, termina sin tocarla. Corrido por error con la
ficha a medio escribir, borraría el trabajo hecho.
"""

import os

RUTA = "docs/ficha_diseno_funcional.md"

# El texto es el de la actividad, sin cambios. Los títulos de las
# secciones no se renombran, porque verificar_ficha.py los busca por
# su número y su nombre.
ESQUELETO = """# Ficha de Diseño Funcional

## 1. Problema de negocio
[COMPLETAR: quién tiene el problema, qué pasa hoy, cuánto cuesta
(estimación) y qué resultado se espera. Sin nombrar la solución.]

## 2. Requerimientos y alcance (MVP)
### Requerimientos funcionales
- RF-01: [COMPLETAR: algo que el sistema hace y se puede observar]
### Requerimientos no funcionales
- RNF-01: [COMPLETAR: qué tan bien lo hace, con un número]
### Alcance
Imprescindible: [COMPLETAR: ids de los RF que forman el MVP]
Deseable: [COMPLETAR: ids de los RF que solo entran si sobra tiempo]
Fuera de alcance: [COMPLETAR: ids de los RF descartados, con motivo]

## 3. Arquitectura de la solución
[COMPLETAR: referencia al diagrama (por ejemplo,
docs/diagrama_arquitectura.png) y una frase por cada decisión: modelo,
vector store, orquestación, exposición y empaquetado.]

## 4. Criterios de aceptación
[PENDIENTE: se completa en el Bloque 34]

## 5. Plan de construcción por hitos
[PENDIENTE: se completa en el Bloque 34]
"""

if os.path.exists(RUTA):
    raise SystemExit(
        f"{RUTA} ya existe: no se sobrescribe para no perder tu trabajo."
    )
os.makedirs("docs", exist_ok=True)
with open(RUTA, "w", encoding="utf-8") as archivo:
    archivo.write(ESQUELETO)
print("Ficha creada en", RUTA)
