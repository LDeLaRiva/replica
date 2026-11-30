"""Verificación de forma de la Ficha de Diseño Funcional (Bloque 33).

Lee docs/ficha_diseno_funcional.md y comprueba que las secciones 1 a
3 estén completas y bien armadas. Separa lo que encuentra en errores,
que impiden dar la ficha por verificada, y avisos, que solo llaman la
atención. Termina con código de salida 1 si hay algún error.

Se corre desde la raíz del proyecto con
`python src/verificar_ficha.py`.

No consume API. Solo lee un archivo de texto y mira si el diagrama
existe en disco.

Qué comprueba?

  las cinco secciones existen, con su número y su nombre
  las secciones 1 a 3 no conservan marcas [COMPLETAR]
  el problema no nombra la solución, y esto es un aviso
  hay al menos 3 RF y 2 RNF, escritos como "- RF-01: ..."
  cada RNF trae al menos un número
  el alcance tiene sus tres líneas, y cada RF está en una sola
  el MVP tiene entre 1 y 5 imprescindibles
  la sección 3 nombra un diagrama en docs/ y ese archivo existe

Qué no comprueba?

Revisa la forma y no el contenido. Un problema vago bien formateado
pasa igual, y un RNF con un número suelto también. Que el problema
sea concreto y el alcance realista lo decide la revisión del
Bloque 34.

Por qué vive en src/ y no en la raíz?

La actividad lo guarda en la raíz del repositorio, y la razón que da
es que, corrido desde otra carpeta, la ficha se buscaría en un lugar
equivocado. Eso depende de la carpeta desde la que se corre y no de
la carpeta donde está guardado, porque RUTA es relativa a la
terminal. Guardado en src/ y corrido desde la raíz hace lo mismo, que
es como se corren los demás scripts de src/. Corrido desde otra
carpeta, termina con un mensaje que pide volver a la raíz.
"""

import os
import re
import sys
import unicodedata

RUTA = "docs/ficha_diseno_funcional.md"
SECCIONES = {
    1: "problema",
    2: "requerimientos",
    3: "arquitectura",
    4: "criterios",
    5: "plan",
}
MAX_IMPRESCINDIBLES = 5
# Palabras que delatan que la sección 1 describe la solución y no el
# problema. Van sin tildes y en minúsculas, porque el texto se
# normaliza antes de buscarlas.
PALABRAS_SOLUCION = [
    "chatbot",
    "rag",
    "modelo",
    "inteligencia artificial",
    "llm",
]


def normalizar(texto):
    """Devuelve el texto en minúsculas y sin tildes.

    Así una comparación no depende de cómo se escribió la palabra, y
    "Arquitectura" cuenta igual que "arquitectura".
    """
    sin_tildes = unicodedata.normalize("NFD", texto)
    return "".join(
        c for c in sin_tildes if unicodedata.category(c) != "Mn"
    ).lower()


def leer_secciones(texto):
    """Separa la ficha en sus secciones, indexadas por número.

    De cada una guarda el encabezado ya normalizado y el cuerpo. Un
    título de segundo nivel que no empieza con un dígito y un punto
    no cuenta como sección de la ficha.
    """
    secciones = {}
    for bloque in re.split(r"(?m)^## ", texto)[1:]:
        encabezado, _, cuerpo = bloque.partition("\n")
        m = re.match(r"(\d)\.", encabezado.strip())
        if m:
            secciones[int(m.group(1))] = (
                normalizar(encabezado),
                cuerpo.strip(),
            )
    return secciones


def verificar(texto):
    """Aplica todas las comprobaciones y devuelve errores y avisos.

    Si falta una sección o queda una marca [COMPLETAR], devuelve ahí
    mismo. Las comprobaciones que siguen leen el contenido de las
    secciones, y sobre un esqueleto sin completar darían errores que
    no dicen nada nuevo.
    """
    errores, avisos = [], []
    secciones = leer_secciones(texto)
    for numero, clave in SECCIONES.items():
        if numero not in secciones or clave not in secciones[numero][0]:
            errores.append(f"falta la seccion {numero} ({clave})")
    for numero in (1, 2, 3):
        if numero in secciones and "[COMPLETAR" in secciones[numero][1]:
            errores.append(
                f"la seccion {numero} todavia tiene marcas [COMPLETAR]"
            )
    if errores:
        return errores, avisos

    # seccion 1, el problema no debe nombrar la solucion
    problema = normalizar(secciones[1][1])
    for palabra in PALABRAS_SOLUCION:
        if re.search(rf"\b{palabra}\b", problema):
            avisos.append(
                f"el problema menciona la solucion ('{palabra}')"
            )

    # seccion 2, el formato y el minimo de los requerimientos
    req = secciones[2][1]
    rf = dict(re.findall(r"(?m)^- (RF-\d{2}): (.+)$", req))
    rnf = dict(re.findall(r"(?m)^- (RNF-\d{2}): (.+)$", req))
    if len(rf) < 3:
        errores.append(f"hay {len(rf)} RF y se piden al menos 3")
    if len(rnf) < 2:
        errores.append(f"hay {len(rnf)} RNF y se piden al menos 2")
    for rid, texto_rnf in rnf.items():
        if not re.search(r"\d", texto_rnf):
            errores.append(
                f"{rid} no tiene ningun numero: no se puede comprobar"
            )

    # seccion 2, cada RF en exactamente uno de los tres cajones
    cajones = {}
    for nombre in ("Imprescindible", "Deseable", "Fuera de alcance"):
        m = re.search(rf"(?m)^{nombre}:\s*(.*)$", req)
        cajones[nombre] = (
            re.findall(r"RF-\d{2}", m.group(1)) if m else []
        )
        if not m:
            errores.append(f"falta la linea '{nombre}:' en el alcance")
    if not cajones["Imprescindible"]:
        errores.append("el MVP no tiene ningun RF imprescindible")
    n_imp = len(cajones["Imprescindible"])
    if n_imp > MAX_IMPRESCINDIBLES:
        errores.append(
            f"el MVP tiene {n_imp} imprescindibles "
            f"(maximo orientativo: {MAX_IMPRESCINDIBLES})"
        )
    clasificados = [r for lista in cajones.values() for r in lista]
    for rid in clasificados:
        if rid not in rf:
            errores.append(
                f"{rid} aparece en el alcance pero no esta definido"
            )
    for rid in rf:
        veces = clasificados.count(rid)
        if veces != 1:
            errores.append(
                f"{rid} debe estar en exactamente un cajon "
                f"(esta en {veces})"
            )

    # seccion 3, el diagrama nombrado tiene que existir en disco
    arquitectura = secciones[3][1]
    imagenes = re.findall(
        r"docs/[\w\-./]+\.(?:png|jpg|jpeg)", arquitectura
    )
    if not imagenes:
        errores.append(
            "la seccion 3 no referencia ningun diagrama en docs/"
        )
    for ruta in imagenes:
        if not os.path.exists(ruta):
            errores.append(
                f"el diagrama {ruta} no existe en el repositorio"
            )
    return errores, avisos


if __name__ == "__main__":
    if not os.path.exists(RUTA):
        sys.exit(
            f"No existe {RUTA}. "
            "Ejecuta el script desde la raiz del repositorio."
        )
    with open(RUTA, encoding="utf-8") as archivo:
        errores, avisos = verificar(archivo.read())
    for aviso in avisos:
        print("AVISO:", aviso)
    for error in errores:
        print("ERROR:", error)
    if errores:
        print(f"\n{len(errores)} problema(s) por resolver")
        sys.exit(1)
    print("Ficha verificada: secciones 1 a 3 completas")
