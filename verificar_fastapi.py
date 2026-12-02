"""Comprobación de las librerías del servicio FastAPI (Bloque 35).

Es el script de la primera lección del Bloque 35, sin cambios en el
código. Confirma que las cuatro librerías del servicio están
instaladas en el entorno activo y que FastAPI y Pydantic se pueden
importar.

Se corre desde la raíz del proyecto con
`python verificar_fastapi.py`.

No consume API. Solo lee las versiones instaladas.

Por qué el resultado no es el de la lección?

La lección fija fastapi 0.143.0, uvicorn 0.46.0, pydantic 2.13.3 y
httpx2 2.13.0, y pide que las versiones instaladas coincidan con las
de requirements.txt. fastapi coincide con la lección. Las otras tres
ya estaban fijadas en requirements.txt en versiones más nuevas, porque
otras librerías del proyecto dependen de ellas, y se mantienen. En
este proyecto el resultado esperado es este.

    fastapi 0.143.0
    uvicorn 0.54.0
    pydantic 2.14.3
    httpx2 2.16.0
    Importaciones correctas

Por qué está en la raíz?

La lección 3 lo corre con python verificar_fastapi.py desde la raíz,
y un comando que se escribe con el nombre del archivo se corre desde
donde el archivo está. Es el mismo criterio de verificar_entorno.py.
"""

from importlib.metadata import PackageNotFoundError, version

for paquete in ("fastapi", "uvicorn", "pydantic", "httpx2"):
    try:
        print(paquete, version(paquete))
    except PackageNotFoundError:
        raise SystemExit(
            f"Falta {paquete}. Ejecuta: pip install -r requirements.txt"
        )

from fastapi import FastAPI
from pydantic import BaseModel

print("Importaciones correctas")
