"""Compara la lectura de cifras en letras con librerías que hacen lo mismo.

Bloque 43, lección 1. Es un experimento y no forma parte del servicio.
servicio/fundamentacion.py lee las cifras en letras con una función
propia. Este script pasa los mismos textos por esa función y por cada
librería instalada, para decidir con datos si conviene adoptar alguna.

Se corre desde la raíz del repositorio.

    python src/comparar_librerias.py

Las librerías que no estén instaladas se saltan, y el script lo dice.
No lee el .env ni usa la red.

Qué compara?

Cada caso trae un texto y los números que dice, escritos a mano. Los
primeros son las cantidades del corpus que van antes de una unidad, y
el script confirma que cada una aparece en el corpus. Los demás son
formas que el corpus no tiene y que pueden aparecer en una respuesta o
en una pregunta. Para cada método se muestra qué números lee y si
coinciden con los esperados.

Por qué cambió de nombre?

Se llamaba comparar_text2num.py y comparaba solo esa librería. Leyó 24
de 31 casos contra 30 de 31 de la función propia, en Windows y en
Linux con Python 3.13 y 3.14. Que una librería no sirva no prueba que
ninguna sirva, así que el script ahora compara también number-parser,
la siguiente candidata.
"""

import platform
import re
import sys
from importlib import metadata
from pathlib import Path

# La raíz del repositorio, para importar servicio/ al correr desde src.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from soporte_corpus_legal import ARTICULOS  # noqa: E402

from servicio.fundamentacion import (  # noqa: E402
    CIFRAS,
    cifras_en_letras,
    plano,
)

DEL_CORPUS = [
    ("once años", {11}),
    ("dos años", {2}),
    ("diez días", {10}),
    ("siete días", {7}),
    ("cuatro días", {4}),
    ("treinta días", {30}),
    ("dos días", {2}),
    ("tres días", {3}),
    ("seis días", {6}),
    ("trescientos treinta días", {330}),
    ("quince días", {15}),
    ("sesenta días", {60}),
    ("noventa días", {90}),
    ("treinta horas", {30}),
    ("doce meses", {12}),
    ("quince meses", {15}),
    ("seis meses", {6}),
    ("tres meses", {3}),
    ("un treinta por ciento", {30}),
    ("un cincuenta por ciento", {50}),
    ("un ochenta por ciento", {80}),
    ("un cien por ciento", {100}),
]

OTRAS_FORMAS = [
    ("un mes", set()),
    ("el primer año", set()),
    ("treinta y un días", {31}),
    ("veintitrés días", {23}),
    ("ciento veinte días", {120}),
    ("cuarenta y cinco días", {45}),
    ("veinte horas a la semana", {20}),
    ("dos mil quinientos pesos", {2500}),
    ("700 mil pesos", {700000}),
]


def _con_text2num():
    from text_to_num import alpha2digit
    return lambda texto: alpha2digit(texto, "es")


def _con_number_parser():
    from number_parser import parse
    return lambda texto: parse(texto, language="es")


# Nombre con que se muestra, nombre del paquete en pip y cómo se carga.
LIBRERIAS = [
    ("text2num", "text2num", _con_text2num),
    ("number-parser", "number-parser", _con_number_parser),
]


def lectura_propia(texto):
    normal = plano(texto)
    numeros = {int(c) for c in CIFRAS.findall(normal)}
    return numeros | {n for _, n in cifras_en_letras(normal)}


def cargar_librerias():
    """Las librerías instaladas, como (nombre, versión, convertir)."""
    cargadas = []
    for nombre, paquete, cargar in LIBRERIAS:
        try:
            convertir = cargar()
        except ImportError:
            print(f"{nombre} no esta instalada, se salta")
            continue
        try:
            version = metadata.version(paquete)
        except metadata.PackageNotFoundError:
            version = "sin version registrada"
        cargadas.append((nombre, version, convertir))
    return cargadas


def leidos(convertir, texto):
    convertido = convertir(texto)
    return {int(c) for c in re.findall(r"\d+", convertido)}, convertido


def en_el_corpus(texto):
    buscado = plano(texto)
    return any(buscado in plano(t) for _claves, t in ARTICULOS)


def mostrar(numeros):
    return "{" + ", ".join(str(n) for n in sorted(numeros)) + "}"


def marca(numeros, esperado):
    return "OK" if numeros == esperado else "DIFIERE"


def main():
    print(f"Python {platform.python_version()} en {platform.system()}")
    librerias = cargar_librerias()
    for nombre, version, _ in librerias:
        print(f"{nombre} {version}")
    print()
    aciertos = {"propia": 0}
    aciertos.update({nombre: 0 for nombre, _, _ in librerias})
    faltan_del_corpus = []
    casos = [("corpus", *c) for c in DEL_CORPUS]
    casos += [("otra", *c) for c in OTRAS_FORMAS]
    for origen, texto, esperado in casos:
        if origen == "corpus" and not en_el_corpus(texto):
            faltan_del_corpus.append(texto)
        propia = lectura_propia(texto)
        aciertos["propia"] += propia == esperado
        print(
            f"{texto:26} esperado {mostrar(esperado):10} "
            f"propia {mostrar(propia):12} {marca(propia, esperado)}"
        )
        for nombre, _, convertir in librerias:
            numeros, convertido = leidos(convertir, texto)
            aciertos[nombre] += numeros == esperado
            print(
                f"{'':26} {nombre:13} {mostrar(numeros):19} "
                f"{marca(numeros, esperado):7} ({convertido})"
            )
    total = len(casos)
    print()
    for nombre, n in aciertos.items():
        print(f"{nombre}: {n} de {total}")
    if faltan_del_corpus:
        print(f"No estan en el corpus: {faltan_del_corpus}")
    else:
        print(f"Las {len(DEL_CORPUS)} formas del corpus estan en el corpus")
    return 0


if __name__ == "__main__":
    sys.exit(main())
