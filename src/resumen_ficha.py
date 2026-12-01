"""Resumen de los hechos de la ficha de diseño funcional (Bloque 34).

Muestra en siete líneas lo que una revisión necesita tener a mano.
Cuántos RF y RNF hay, cómo quedó repartido el alcance, cuántos
criterios hay y qué imprescindibles o RNF quedaron sin criterio,
cuántas horas suman los hitos contra el tope, y qué criterios o hitos
quedaron sueltos.

Se corre desde la raíz del proyecto con
`python src/resumen_ficha.py`.

No consume API. Solo lee un archivo de texto.

Para qué sirve antes de la revisión?

La lección lo pide antes de revisar la ficha, para que lo que se puede
contar lo cuente un script y la lectura se dedique a lo que solo una
persona puede juzgar. Si el resumen muestra un problema, se arregla
antes de la revisión.

Informa y no decide. Termina sin error aunque encuentre problemas, y
lo que impide dar la ficha por verificada lo dice
verificar_ficha_completa.py.

Por qué vive en src/ y no en la raíz?

Igual que verificar_ficha.py, explicada en su cabecera.

"""

import os
import sys

from ficha_datos import RUTA, cargar


def lista(elementos):
    """Une los elementos con comas, o dice ninguno si no hay."""
    return ", ".join(elementos) if elementos else "ninguno"


def resumen(ficha):
    """Imprime los hechos de la ficha, uno por línea.

    El tope de horas se informa solo si la sección 5 trae las dos
    líneas, la de las horas disponibles y la del margen. Sin una de
    ellas no hay tope contra el cual comparar, y se muestra solo la
    suma de los hitos.
    """
    rf, rnf, cajones = ficha["rf"], ficha["rnf"], ficha["cajones"]
    con_criterio = {r for c in ficha["criterios"] for r in c["cubre"]}
    probados = {c for h in ficha["hitos"] for c in h["criterios"]}
    ids_criterios = {c["id"] for c in ficha["criterios"]}
    exigidos = cajones["Imprescindible"] + list(rnf)

    print(f"RF: {len(rf)} | RNF: {len(rnf)}")
    print(
        f"Alcance: imprescindibles {len(cajones['Imprescindible'])}, "
        f"deseables {len(cajones['Deseable'])}, "
        f"fuera de alcance {len(cajones['Fuera de alcance'])}"
    )
    print(f"Criterios de aceptacion: {len(ficha['criterios'])}")
    print(
        "Imprescindibles y RNF sin criterio:",
        lista([r for r in exigidos if r not in con_criterio]),
    )
    total = sum(h["horas"] for h in ficha["hitos"])
    disponibles, margen = ficha["disponibles"], ficha["margen"]
    linea = f"Hitos: {len(ficha['hitos'])}"
    linea += f" | Horas planificadas: {total:.1f} h"
    if disponibles is not None and margen is not None:
        tope = disponibles - margen
        linea += f" de {tope:.1f} h posibles"
        linea += f" ({disponibles:.1f} h menos {margen:.1f} h de margen)"
    print(linea)
    print(
        "Criterios que ningun hito comprueba:",
        lista(sorted(ids_criterios - probados)),
    )
    print(
        "Hitos sin criterio:",
        lista([h["id"] for h in ficha["hitos"] if not h["criterios"]]),
    )


if __name__ == "__main__":
    if not os.path.exists(RUTA):
        sys.exit(f"No existe {RUTA}. Ejecuta el script desde la raiz.")
    resumen(cargar())
