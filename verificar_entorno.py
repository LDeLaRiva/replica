"""Verificación del entorno antes de la corrida final (Gate 2).

Qué hace. Comprueba de una vez que estén el Python, las librerías,
las variables de entorno y el índice persistido que este servicio
necesita. Muestra la versión de cada paquete y si cada variable está
definida, **nunca su valor**, y termina con código de salida 1 si
falta algo.

Cómo se corre, desde la raíz del proyecto.

    python verificar_entorno.py

Es el script de la actividad del Gate 2, con los ajustes que la
propia actividad autoriza, "ajusta la lista de paquetes y la carpeta
del índice si tu proyecto usa otros nombres".

Los ajustes a este proyecto, y por qué cada uno.

Primero. La carpeta del índice es `vectorstore`, que es la que usa
`src/indexar_corpus.py`, y no `indice_gate2` del ejemplo.

Segundo. La lista de paquetes suma `langchain-google-genai`. La
actividad la nombra sin fijar el nombre del paquete, "y la librería
de Gemini que usa tu servicio si llama al modelo real", y en este
proyecto esa librería es esa.

Tercero. La lista de variables suma `AI_MODEL`. Este proyecto nunca
escribe el nombre del modelo en el código, lo lee del entorno, y
todos sus scripts se detienen si falta. Sin esa variable el servicio
no corre, así que pertenece a esta comprobación.

Cuarto, y es el que importa. **Este archivo no importa nada del
proyecto**, solo la biblioteca estándar y `dotenv` dentro de un
`try`. Su trabajo es decir qué falta, y un archivo que importara
`indexar_corpus` reventaría con `ModuleNotFoundError` antes de poder
informar que falta `langchain-chroma`. Por eso la carpeta del índice
va escrita aquí en vez de importada, que es la única duplicación de
todo el repositorio y tiene esa razón.

Quinto. La ruta del índice se resuelve contra la ubicación de este
archivo y no contra el directorio actual, para que corriéndolo desde
otra carpeta no informe que el índice falta cuando sí está.

Sexto. La lista de paquetes suma `pytest`, que no es una dependencia
del servicio. Es la dependencia del procedimiento de verificación que
la actividad indica, "puedes comprobarlas con un solo comando usando
el archivo test_gate2.py", y la lección de la rúbrica da la prueba
automática de cada criterio en la forma
`python -m pytest test_gate2.py -k test_2`. Sin `pytest` instalado,
los cuatro criterios no compensables no se pueden comprobar, de modo
que pertenece a esta lista aunque el servicio corra sin él.
"""

import os
import sys
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

PAQUETES = [
    "langchain-core",
    "langchain-chroma",
    "langgraph",
    "python-dotenv",
    "langchain-google-genai",
    "pytest",
]

VARIABLES = ["GEMINI_API_KEY", "AI_MODEL"]

# La carpeta del vector store persistido. Va escrita y no importada,
# por la razón cuarta de la cabecera.
INDICE_DIR = Path(__file__).resolve().parent / "vectorstore"

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass


problemas: list[str] = []

print("Python:", sys.version.split()[0])
if sys.version_info < (3, 10):
    problemas.append("usar Python 3.10 o superior")

for paquete in PAQUETES:
    try:
        print(f"{paquete}: {version(paquete)}")
    except PackageNotFoundError:
        print(f"{paquete}: NO instalado")
        problemas.append(f"instalar {paquete}")

for nombre in VARIABLES:
    estado = "definida" if os.getenv(nombre) else "FALTA"
    print(f"{nombre}: {estado}")
    if estado == "FALTA":
        problemas.append(f"definir {nombre} en el archivo .env")

if INDICE_DIR.is_dir() and any(INDICE_DIR.iterdir()):
    print(f"indice en {INDICE_DIR.name}/: ok")
else:
    print(f"indice en {INDICE_DIR.name}/: NO existe o esta vacio")
    problemas.append(
        "indexar el corpus con python src/indexar_corpus.py"
    )

print()
if problemas:
    print("Pendiente: " + "; ".join(problemas))
    sys.exit(1)

print("Entorno listo para la corrida final")
