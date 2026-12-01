"""Verificación de la ficha de diseño funcional completa (Bloque 34).

Reúne las comprobaciones de las cinco secciones y la del registro de
la revisión. Reutiliza verificar_ficha.py para las secciones 1 a 3 y
agrega las de la sección 4, la sección 5 y docs/revision_alcance.md.
Separa errores y avisos, igual que verificar_ficha.py, y termina con
código de salida 1 si hay algún error.

Se corre desde la raíz del proyecto con
`python src/verificar_ficha_completa.py`.

No consume API. Solo lee archivos de texto.

Qué comprueba, en este orden?

  las secciones 1 a 3, con verificar_ficha.py
  las secciones 4 y 5 no conservan marcas [PENDIENTE] ni [COMPLETAR]
  cada criterio sigue el formato y cubre un RF o un RNF que existe
  cada imprescindible y cada RNF tiene al menos un criterio
  hay entre 3 y 6 hitos y sus horas no pasan del tope
  cada hito cubre algo y se comprueba con criterios que existen
  cada imprescindible tiene un hito y cada criterio un hito que lo usa
  el registro tiene al menos dos hallazgos, cada uno con su decisión

Se detiene en la primera capa que tiene errores, así que los
problemas aparecen por tandas y no todos de golpe.

Qué no comprueba?

Revisa la forma y la coherencia, no el contenido. Un criterio sin
ningún número ni comilla en su primera línea queda como aviso y no
como error. Que un criterio sea decidible, que las horas sean
creíbles y que el registro venga de una revisión real lo juzga quien
lee la ficha, no este script.

Por qué dos expresiones no son las de la lección?

La lección imprime las dos expresiones que leen el registro con
caracteres de menos, igual que las de ficha_datos.py.

En la de los hallazgos faltan los mismos caracteres que en la de los
criterios. Así impresa no cuenta un hallazgo escrito como el del
ejemplo de la lección, "- Hallazgo 1 (criterio 4): ...", porque no
reconoce el paréntesis con el criterio.

En la de las decisiones quedó un solo espacio antes de "Decisión:",
y la lección exige exactamente dos y muestra que solo la sangría de
dos espacios pasa. Con un espacio pasaría la sangría equivocada y
fallaría la correcta.

Las dos se reconstruyeron para que el script dé los resultados que la
lección muestra, con el registro de ejemplo y con las seis sangrías
de su tabla. El comentario junto a cada una muestra cómo aparece
impresa y cómo quedó. El resto del código es el de la lección.

Por qué vive en src/ y no en la raíz?

Igual que verificar_ficha.py, explicada en su cabecera.
"""

import os
import re
import sys

from ficha_datos import RUTA, cargar
from verificar_ficha import verificar

# El registro de la revisión cruzada, y el rango de hitos que pide la
# actividad, entre tres y seis.
REVISION = "docs/revision_alcance.md"
MIN_HITOS, MAX_HITOS = 3, 6


def verificar_pendientes(ficha):
    """Comprueba que las secciones 4 y 5 ya no tengan marcas."""
    errores = []
    for numero in (4, 5):
        texto = ficha[f"texto{numero}"]
        if "[PENDIENTE" in texto or "[COMPLETAR" in texto:
            errores.append(f"la seccion {numero} todavia tiene marcas")
    return errores


def verificar_criterios(ficha):
    """Comprueba la sección 4 y devuelve errores y avisos.

    Cuenta las líneas que empiezan con "- CA" y las compara con los
    criterios que ficha_datos.py pudo leer. Si no coinciden, hay un
    criterio mal escrito que de otro modo pasaría sin que nadie lo
    viera.
    """
    errores, avisos = [], []
    existentes = set(ficha["rf"]) | set(ficha["rnf"])
    if not ficha["criterios"]:
        errores.append("la seccion 4 no tiene criterios (formato CA-NN)")
    escritos = len(re.findall(r"(?m)^- CA", ficha["texto4"]))
    if escritos != len(ficha["criterios"]):
        errores.append(
            f"{escritos - len(ficha['criterios'])} criterio(s) "
            "no siguen el formato '- CA-NN (RF-NN): texto'"
        )
    cubiertos = set()
    for c in ficha["criterios"]:
        if not c["cubre"]:
            errores.append(f"{c['id']} no indica que RF o RNF cubre")
        for rid in c["cubre"]:
            if rid not in existentes:
                errores.append(f"{c['id']} cubre {rid}, que no existe")
        cubiertos.update(c["cubre"])
        if not re.search(r'\d|"', c["texto"]):
            avisos.append(f"{c['id']} no tiene ningun dato concreto")
    exigidos = ficha["cajones"]["Imprescindible"] + list(ficha["rnf"])
    for rid in exigidos:
        if rid not in cubiertos:
            errores.append(f"{rid} no tiene criterio de aceptacion")
    return errores, avisos


def verificar_plan(ficha):
    """Comprueba la sección 5 contra el alcance y los criterios.

    El tope es las horas disponibles menos el margen, las dos líneas
    que abren la sección. Si falta una, no hay tope y eso es un error.
    """
    errores = []
    hitos = ficha["hitos"]
    ids_ca = {c["id"] for c in ficha["criterios"]}
    existentes = set(ficha["rf"]) | set(ficha["rnf"])
    escritos = len(re.findall(r"(?m)^- H\d", ficha["texto5"]))
    if escritos != len(hitos):
        errores.append(
            f"{escritos - len(hitos)} hito(s) no siguen el formato "
            "'- H1 (3 h): descripcion. Cubre: ... Se comprueba con: ...'"
        )
    if not MIN_HITOS <= len(hitos) <= MAX_HITOS:
        errores.append(
            f"hay {len(hitos)} hitos y se piden entre "
            f"{MIN_HITOS} y {MAX_HITOS}"
        )
    if ficha["disponibles"] is None or ficha["margen"] is None:
        errores.append(
            "faltan las lineas 'Horas disponibles:' y "
            "'Margen de imprevistos:'"
        )
    else:
        tope = ficha["disponibles"] - ficha["margen"]
        total = sum(h["horas"] for h in hitos)
        if total > tope:
            errores.append(
                f"los hitos suman {total:.1f} h y el tope es {tope:.1f} h"
            )
    cubiertos, probados = set(), set()
    for h in hitos:
        if not h["cubre"]:
            errores.append(f"{h['id']} no indica que cubre")
        if not h["criterios"]:
            errores.append(f"{h['id']} no tiene criterio de aceptacion")
        for rid in h["cubre"]:
            if rid not in existentes:
                errores.append(f"{h['id']} cubre {rid}, que no existe")
        for cid in h["criterios"]:
            if cid not in ids_ca:
                errores.append(f"{h['id']} usa {cid}, que no existe")
        cubiertos.update(h["cubre"])
        probados.update(h["criterios"])
    for rid in ficha["cajones"]["Imprescindible"]:
        if rid not in cubiertos:
            errores.append(f"{rid} imprescindible sin hito que lo cubra")
    for cid in sorted(ids_ca - probados):
        errores.append(f"{cid} no lo comprueba ningun hito")
    return errores


def verificar_revision(ruta=REVISION):
    """Comprueba que el registro exista y que cada hallazgo se decida.

    Cuenta los hallazgos y las líneas "Decisión:" con su sangría de
    dos espacios. Lee la forma del registro, no si la revisión ocurrió
    ni si la fecha deja el día de espera de una autorrevisión.
    """
    if not os.path.exists(ruta):
        return [f"falta {ruta}: registra la revision cruzada"]
    with open(ruta, encoding="utf-8") as archivo:
        texto = archivo.read()
    # Reconstruida. La lección imprime (?: [)]*)? en lugar de
    # (?: \([^)]*\))?, y así no acepta "- Hallazgo 1 (criterio 4): ...".
    patron = r"(?m)^- Hallazgo \d+(?: \([^)]*\))?: .+$"
    hallazgos = re.findall(patron, texto)
    # Reconstruida. La lección imprime un espacio y exige dos.
    decisiones = re.findall(
        r"(?m)^  Decisión: (?:aceptado|rechazado|aplazado)\b", texto
    )
    errores = []
    if len(hallazgos) < 2:
        errores.append(f"hay {len(hallazgos)} hallazgos y se piden 2")
    if len(decisiones) != len(hallazgos):
        errores.append("cada hallazgo necesita su linea 'Decisión:'")
    return errores


if __name__ == "__main__":
    if not os.path.exists(RUTA):
        sys.exit(f"No existe {RUTA}. Ejecuta el script desde la raiz.")
    with open(RUTA, encoding="utf-8") as archivo:
        errores, avisos = verificar(archivo.read())
    if not errores:
        ficha = cargar()
        errores = verificar_pendientes(ficha)
        if not errores:
            errores, avisos_ca = verificar_criterios(ficha)
            errores += verificar_plan(ficha)
            avisos += avisos_ca
        if not errores:
            errores = verificar_revision()
    for aviso in avisos:
        print("AVISO:", aviso)
    for error in errores:
        print("ERROR:", error)
    if errores:
        print(f"\n{len(errores)} problema(s) por resolver")
        sys.exit(1)
    print("Ficha verificada: las cinco secciones son coherentes")
