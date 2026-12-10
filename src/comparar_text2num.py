"""Compara la lectura de cifras en letras con la librería text2num.

Bloque 43, lección 1. Es un experimento y no forma parte del servicio.
servicio/fundamentacion.py lee las cifras en letras con una función
propia. La librería text2num cubre más formas, como miles, millones o
decimales, y este script pasa los mismos textos por las dos para
decidir con datos si conviene adoptarla.

Se corre desde la raíz del repositorio.

    python src/comparar_text2num.py

Si la librería no está instalada, muestra solo la función propia. No
lee el .env ni usa la red.

Qué compara?

Cada caso trae un texto y los números que dice, escritos a mano. Los
primeros son las cantidades del corpus que van antes de una unidad, y
el script confirma que cada una aparece en el corpus. Los demás son
formas que el corpus no tiene y que pueden aparecer en una respuesta o
en una pregunta. Para cada método se muestra qué números lee y si
coinciden con los esperados.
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


def lectura_propia(texto):
    normal = plano(texto)
    numeros = {int(c) for c in CIFRAS.findall(normal)}
    return numeros | {n for _, n in cifras_en_letras(normal)}


def cargar_text2num():
    try:
        from text_to_num import alpha2digit
    except ImportError:
        return None, None
    return alpha2digit, metadata.version("text2num")


def lectura_text2num(alpha2digit, texto):
    convertido = alpha2digit(texto, "es")
    return {int(c) for c in re.findall(r"\d+", convertido)}, convertido


def en_el_corpus(texto):
    buscado = plano(texto)
    return any(buscado in plano(t) for _claves, t in ARTICULOS)


def mostrar(numeros):
    return "{" + ", ".join(str(n) for n in sorted(numeros)) + "}"


def main():
    alpha2digit, version = cargar_text2num()
    print(f"Python {platform.python_version()} en {platform.system()}")
    if alpha2digit is None:
        print("text2num no esta instalada, se muestra solo la propia")
    else:
        print(f"text2num {version}")
    print()
    aciertos = {"propia": 0, "text2num": 0}
    faltan_del_corpus = []
    casos = [("corpus", *c) for c in DEL_CORPUS]
    casos += [("otra", *c) for c in OTRAS_FORMAS]
    for origen, texto, esperado in casos:
        if origen == "corpus" and not en_el_corpus(texto):
            faltan_del_corpus.append(texto)
        propia = lectura_propia(texto)
        aciertos["propia"] += propia == esperado
        linea = (
            f"{texto:26} esperado {mostrar(esperado):10} "
            f"propia {mostrar(propia):12} "
            f"{'OK' if propia == esperado else 'DIFIERE'}"
        )
        if alpha2digit is not None:
            leidos, convertido = lectura_text2num(alpha2digit, texto)
            aciertos["text2num"] += leidos == esperado
            linea += (
                f"  text2num {mostrar(leidos):12} "
                f"{'OK' if leidos == esperado else 'DIFIERE'}"
                f"  ({convertido})"
            )
        print(linea)
    total = len(casos)
    print(f"\npropia: {aciertos['propia']} de {total}")
    if alpha2digit is not None:
        print(f"text2num: {aciertos['text2num']} de {total}")
    if faltan_del_corpus:
        print(f"No estan en el corpus: {faltan_del_corpus}")
    else:
        print(f"Las {len(DEL_CORPUS)} formas del corpus estan en el corpus")
    return 0


if __name__ == "__main__":
    sys.exit(main())
