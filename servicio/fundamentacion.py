"""Comprueba que una respuesta se apoya en los fragmentos recuperados.

Lección 1 del Bloque 43. Son reglas mecánicas, como las de la
plataforma. Ven cifras, artículos citados y respuestas sin ningún
fragmento. No ven una afirmación agregada sin cifras, ni una regla que
llega sin su condición.

No importa nada de la cadena, para que se pueda probar sola. Recibe
los fragmentos como los entrega REPLICA, documentos de LangChain con
el texto en page_content y el número del artículo en
metadata["articulo"], y solo lee esos dos atributos.

Qué cambia respecto de la plataforma, y por qué?

- La fuente es un artículo y no un archivo. La plataforma busca
  nombres como politica_envios_2024.pdf. Aquí una fuente inventada es
  un artículo que la respuesta cita y que no se recuperó ni aparece
  nombrado en el texto de los fragmentos. Un artículo que el fragmento
  nombra, como el 161 dentro del 163, no es inventado, porque el
  modelo lo leyó.
- Las cifras también se leen en letras. El Código del Trabajo escribe
  con letras 33 de las 34 cantidades del corpus que van antes de una
  unidad. Sin esto, una respuesta correcta que dice "30 días" contra un
  artículo que dice "treinta días" saldría como inventada. En los
  fragmentos se leen todas las cifras en letras. En la respuesta solo
  las que van antes de una unidad, como días o meses, para no leer
  "los dos casos" como una cifra.
- "Un", "una" y "uno" solos no cuentan como cifra, porque casi siempre
  son artículos gramaticales, como en "un mes". Cuentan dentro de otra
  cifra, como en "treinta y un días".
- "Por ciento" es una unidad y no el número cien.
- Antes de comparar se quitan los corchetes con números, que en los
  fragmentos son marcas de inciso y en la respuesta son citas. Sin
  esto, la cita [2] se leería como una cifra.
- En la respuesta no se revisan como cifras las referencias a la
  estructura de la ley, como "artículo 163", "inciso 2" o "Ley N°
  19.728". Es lo mismo que hace la plataforma con los nombres de
  documento, para no contar dos veces un mismo problema. Tampoco la
  numeración de una lista, como "1." al comienzo de una línea, que el
  modelo usa para ordenar la respuesta.

La conversión de letras a números es una función propia. Cubre las
cantidades del corpus, que van de dos a trescientos treinta, y lee
hasta cientos de miles. src/comparar_librerias.py la compara con
librerías que hacen lo mismo, con los mismos casos, para decidir con
datos si conviene adoptar alguna. Lo que se probó y lo que se decidió
queda en el informe del Bloque 43.

Lo que el detector no ve queda escrito como prueba, en las pruebas que
empiezan por test_limite de tests/parciales/test_fundamentacion.py.
"""

import re
import unicodedata

CIFRAS = re.compile(r"\d+")

# Los corchetes con números. Es el mismo patrón que CITA en
# src/recuperacion.py, y una prueba vigila que no se separen.
CORCHETES = re.compile(r"\[([\d\s,.;]+)\]")

# Un artículo citado, con su número y, si lo tiene, bis, ter o quater y
# una letra, como en "40 bis D". Se aplica al texto en minúsculas y sin
# tildes. La letra no puede ser y, e ni o, que unen una lista.
_REF = r"\d+(?:\s+(?:bis|ter|quater)(?:\s+(?![yeo]\b)[a-z]\b)?)?"
ARTICULOS = re.compile(
    rf"\bart(?:iculos?|s?\.)\s*"
    rf"({_REF}(?:\s*(?:,|\by\b|\be\b|\bo\b)\s*{_REF})*)"
)
REFERENCIA = re.compile(_REF)

# Las demás referencias a la estructura de la ley. Sus números no son
# cantidades, y en la respuesta no se revisan como cifras.
ESTRUCTURA = re.compile(
    r"\b(?:incisos?|numeros?|numerales?)\s+\d+"
    r"(?:\s*(?:,|\by\b|\be\b|\bo\b|\ba\b)\s*\d+)*"
    r"|\bn\s*[°º]\s*\d+(?:\.\d+)*"
    r"|\bley(?:es)?\s+\d+(?:\.\d+)*"
)

# El número que abre cada punto de una lista, como "1." o "2)".
LISTA = re.compile(r"(?m)^\s*\d+\s*[.)]-?\s+")

# Las cifras en letras. "Un", "una" y "uno" solo entran después de "y" o
# de una centena, para no leer el artículo gramatical como un número.
_UNO = r"(?:uno|una|un)"
_UNIDAD = r"(?:dos|tres|cuatro|cinco|seis|siete|ocho|nueve)"
_DIEZ = (
    r"(?:diez|once|doce|trece|catorce|quince|dieciseis|diecisiete"
    r"|dieciocho|diecinueve|veinte|veintiuno|veintiuna|veintiun"
    r"|veintidos|veintitres|veinticuatro|veinticinco|veintiseis"
    r"|veintisiete|veintiocho|veintinueve)"
)
_DECENA = (
    r"(?:treinta|cuarenta|cincuenta|sesenta|setenta|ochenta|noventa)"
)
_CENTENA = (
    r"(?:ciento|cien|doscient[oa]s|trescient[oa]s|cuatrocient[oa]s"
    r"|quinient[oa]s|seiscient[oa]s|setecient[oa]s|ochocient[oa]s"
    r"|novecient[oa]s)"
)
_DECENA_Y = rf"{_DECENA}\b(?:\s+y\s+(?:{_UNO}|{_UNIDAD})\b)?"
_HASTA_MIL = (
    rf"(?:{_CENTENA}\b(?:\s+(?:{_DECENA_Y}|{_DIEZ}\b|{_UNO}\b"
    rf"|{_UNIDAD}\b))?|{_DECENA_Y}|{_DIEZ}\b|{_UNIDAD}\b)"
)
_NUMERO = rf"\b(?:(?:{_HASTA_MIL}\s+)?mil\b(?:\s+{_HASTA_MIL})?|{_HASTA_MIL})"

# Las unidades que hacen de una palabra una cantidad en la respuesta.
_MEDIDA = (
    r"(?:dias?|mes(?:es)?|anos?|horas?|semanas?|minutos?|porciento"
    r"|unidades|remuneraciones|sueldos)"
)
EN_LETRAS = re.compile(_NUMERO)
EN_LETRAS_CON_UNIDAD = re.compile(rf"{_NUMERO}(?=\s+{_MEDIDA}\b)")

_VALORES = {
    "un": 1, "uno": 1, "una": 1, "dos": 2, "tres": 3, "cuatro": 4,
    "cinco": 5, "seis": 6, "siete": 7, "ocho": 8, "nueve": 9,
    "diez": 10, "once": 11, "doce": 12, "trece": 13, "catorce": 14,
    "quince": 15, "dieciseis": 16, "diecisiete": 17, "dieciocho": 18,
    "diecinueve": 19, "veinte": 20, "veintiuno": 21, "veintiuna": 21,
    "veintiun": 21, "veintidos": 22, "veintitres": 23,
    "veinticuatro": 24, "veinticinco": 25, "veintiseis": 26,
    "veintisiete": 27, "veintiocho": 28, "veintinueve": 29,
    "treinta": 30, "cuarenta": 40, "cincuenta": 50, "sesenta": 60,
    "setenta": 70, "ochenta": 80, "noventa": 90, "cien": 100,
    "ciento": 100,
}
for _nombre, _valor in (
    ("doscient", 200), ("trescient", 300), ("cuatrocient", 400),
    ("quinient", 500), ("seiscient", 600), ("setecient", 700),
    ("ochocient", 800), ("novecient", 900),
):
    _VALORES[_nombre + "os"] = _VALORES[_nombre + "as"] = _valor


def plano(texto):
    """Minúsculas, sin tildes, y "por ciento" como una sola palabra."""
    base = unicodedata.normalize("NFD", texto)
    sin_tildes = "".join(
        c for c in base if unicodedata.category(c) != "Mn"
    ).lower()
    return re.sub(r"\bpor\s+ciento\b", "porciento", sin_tildes)


def valor(frase):
    """El número que escribe una frase en letras ya normalizada."""
    total, parcial = 0, 0
    for palabra in frase.split():
        if palabra == "y":
            continue
        if palabra == "mil":
            total += (parcial or 1) * 1000
            parcial = 0
        else:
            parcial += _VALORES[palabra]
    return total + parcial


def cifras_en_letras(texto, solo_con_unidad=False):
    """Pares (frase, número) de cada cifra en letras, en orden.

    El texto entra ya normalizado con plano(). Con solo_con_unidad,
    cuenta solo las que van antes de una unidad, como días o meses.
    """
    regla = EN_LETRAS_CON_UNIDAD if solo_con_unidad else EN_LETRAS
    return [(m.group(0), valor(m.group(0))) for m in regla.finditer(texto)]


def articulos_citados(texto):
    """Los artículos que nombra un texto normalizado, sin repetir."""
    citados = []
    for grupo in ARTICULOS.finditer(texto):
        for ref in REFERENCIA.findall(grupo.group(1)):
            citados.append(" ".join(ref.split()))
    return list(dict.fromkeys(citados))


def _cifras_de_la_respuesta(texto):
    """Pares (detalle, cifra) en el orden en que aparecen."""
    halladas = [(m.start(), m.group(0), m.group(0))
                for m in CIFRAS.finditer(texto)]
    for m in EN_LETRAS_CON_UNIDAD.finditer(texto):
        numero = str(valor(m.group(0)))
        halladas.append((m.start(), f"{m.group(0)} ({numero})", numero))
    vistas, salida = set(), []
    for _, detalle, cifra in sorted(halladas):
        if cifra not in vistas:
            vistas.add(cifra)
            salida.append((detalle, cifra))
    return salida


def problemas_de_respaldo(respuesta, fragmentos, sin_informacion):
    """Devuelve (codigo, detalle) por problema; vacía si cuadra.

    Compara sin los espacios del borde, porque el modelo a veces
    termina con un salto de línea, la misma razón de cadena.ejecutar.
    """
    problemas = []
    if not fragmentos and respuesta.strip() != sin_informacion.strip():
        problemas.append(("sin_respaldo", "responde sin ningun fragmento"))

    apoyo = CORCHETES.sub(
        " ", plano(" ".join(f.page_content for f in fragmentos))
    )
    texto = CORCHETES.sub(" ", plano(respuesta))

    cifras_apoyo = set(CIFRAS.findall(apoyo))
    cifras_apoyo |= {str(n) for _, n in cifras_en_letras(apoyo)}
    sin_referencias = LISTA.sub(" ", texto)
    sin_referencias = ARTICULOS.sub(" ", sin_referencias)
    sin_referencias = ESTRUCTURA.sub(" ", sin_referencias)
    for detalle, cifra in _cifras_de_la_respuesta(sin_referencias):
        if cifra not in cifras_apoyo:
            problemas.append(
                ("cifra_inventada", f"{detalle} no esta en el apoyo")
            )

    recuperados = {
        " ".join(plano(f.metadata.get("articulo", "")).split())
        for f in fragmentos
    }
    recuperados |= set(articulos_citados(apoyo))
    for articulo in articulos_citados(texto):
        if articulo not in recuperados:
            problemas.append(
                ("fuente_inventada", f"articulo {articulo} no se recupero")
            )

    return problemas
