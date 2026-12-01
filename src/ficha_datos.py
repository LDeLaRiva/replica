"""Lectura de la ficha de diseño funcional como datos (Bloque 34).

Convierte docs/ficha_diseno_funcional.md en un diccionario con los RF,
los RNF, los tres cajones del alcance, los criterios de la sección 4 y
los hitos de la sección 5. Lo usan resumen_ficha.py y
verificar_ficha_completa.py, que así leen la ficha de una sola forma y
no pueden llegar a conclusiones distintas sobre el mismo archivo.

No se corre solo. Lo importan los otros dos scripts, que se corren
desde la raíz del proyecto.

No consume API. Solo lee un archivo de texto.

Qué lee de cada criterio y de cada hito?

Cada criterio y cada hito se lee hasta el final de su primera línea.
Por eso cada hito va en una sola línea, con su "Cubre:" y su "Se
comprueba con:", y por eso el dato concreto de un criterio tiene que
quedar en su primera línea, que es la que verificar_ficha_completa.py
revisa.

Por qué dos expresiones no son las de la lección?

La lección imprime la expresión de los criterios y la de los hitos con
caracteres de menos. El formato que la lección exige lleva paréntesis,
"- CA-01 (RF-01): texto" y "- H1 (3 h): texto", y para que una
expresión reconozca un paréntesis escrito en el texto hay que
anteponerle una barra. Sin la barra, el paréntesis solo agrupa y no
busca nada. Al imprimirse se perdieron esas barras y el signo que en
la de los criterios dice cualquier carácter menos el cierre de
paréntesis. En la de los hitos se perdieron también los paréntesis y
las llaves que insertan el número de horas.

Así impresas, ninguna de las dos reconoce el paréntesis del formato.
La de los criterios aceptaría una línea como "- CA-01 : texto", que
ningún criterio usa, y la de los hitos busca la palabra NUMEROh
escrita tal cual. Copiadas como aparecen, no encuentran ningún
criterio ni ningún hito, y el resumen de cualquier ficha da cero en
los dos.

Las dos se reconstruyeron con el formato que la misma lección exige,
"- CA-01 (RF-01): texto" y "- H1 (3 h): texto". Con ellas los tres
scripts dan los resultados que la lección muestra, sobre su ficha de
ejemplo y sobre la ficha con defectos de la práctica de revisión. El
comentario junto a cada una muestra cómo aparece impresa y cómo quedó.
El resto del código es el de la lección.

Por qué vive en src/ y no en la raíz?

Igual que verificar_ficha.py, explicada en su cabecera.
Los tres scripts del Bloque 34 viven en src/ junto a él, y al correr
python src/resumen_ficha.py Python busca los módulos en src/, así que
el import de verificar_ficha funciona sin cambiarlo.
"""

import re

from verificar_ficha import RUTA, leer_secciones

# Un número de horas, entero o con decimales, con punto o con coma.
# La ficha escribe 4,5 h y el script lo lee como 4.5.
NUMERO = r"(\d+(?:[.,]\d+)?)"


def a_numero(texto):
    """Convierte un número escrito con coma o con punto en float."""
    return float(texto.replace(",", "."))


def cargar(ruta=RUTA):
    """Devuelve la ficha como diccionario.

    Las secciones 2, 4 y 5 se leen con leer_secciones de
    verificar_ficha.py, el mismo lector que usa la verificación de las
    secciones 1 a 3. Si la sección 4 o la 5 no existen, quedan vacías
    en vez de reventar, y es la verificación la que informa que faltan.

    Las horas disponibles y el margen quedan en None si su línea no
    está, para que la verificación pueda distinguir una línea ausente
    de un cero.
    """
    with open(ruta, encoding="utf-8") as archivo:
        secciones = leer_secciones(archivo.read())
    req = secciones[2][1]
    cuerpo4 = secciones.get(4, ("", ""))[1]
    cuerpo5 = secciones.get(5, ("", ""))[1]
    ficha = {
        "rf": dict(re.findall(r"(?m)^- (RF-\d{2}): (.+)$", req)),
        "rnf": dict(re.findall(r"(?m)^- (RNF-\d{2}): (.+)$", req)),
        "cajones": {},
        "criterios": [],
        "hitos": [],
        "texto4": cuerpo4,
        "texto5": cuerpo5,
    }
    for nombre in ("Imprescindible", "Deseable", "Fuera de alcance"):
        m = re.search(rf"(?m)^{nombre}:\s*(.*)$", req)
        ficha["cajones"][nombre] = (
            re.findall(r"RF-\d{2}", m.group(1)) if m else []
        )
    # Reconstruida. La lección imprime ([)]*) en lugar de \(([^)]*)\).
    patron_ca = r"(?m)^- (CA-\d{2}) \(([^)]*)\): (.+)$"
    for id_, cubre, texto in re.findall(patron_ca, cuerpo4):
        ficha["criterios"].append(
            {
                "id": id_,
                "cubre": re.findall(r"RNF?-\d{2}|RF-\d{2}", cubre),
                "texto": texto,
            }
        )
    for clave, etiqueta in (
        ("disponibles", "Horas disponibles"),
        ("margen", "Margen de imprevistos"),
    ):
        m = re.search(rf"(?m)^{etiqueta}:\s*{NUMERO} h", cuerpo5)
        ficha[clave] = a_numero(m.group(1)) if m else None
    # Reconstruida. La lección imprime NUMEROh en lugar de \({NUMERO} h\).
    patron_h = rf"(?m)^- (H\d+) \({NUMERO} h\): (.+)$"
    for id_, horas, resto in re.findall(patron_h, cuerpo5):
        m = re.search(r"Cubre:(.*?)Se comprueba con:(.*)$", resto)
        ficha["hitos"].append(
            {
                "id": id_,
                "horas": a_numero(horas),
                "cubre": re.findall(r"RNF?-\d{2}|RF-\d{2}", m.group(1))
                if m
                else [],
                "criterios": re.findall(r"CA-\d{2}", m.group(2))
                if m
                else [],
            }
        )
    return ficha
