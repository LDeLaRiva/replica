"""Las preguntas de la corrida con Gemini real (Bloque 43).

Las lee corrida_gemini.py, y evaluar_corrida.py compara cada respuesta
con lo esperado. Lo esperado se escribió antes de correr, como pide la
lección 1 del bloque, para que la corrida no se acomode a lo que salga.

Son 29, en dos partes.

- Las 16 de la evaluación, de EV-01 a EV-16. Se importan de
  src/evaluacion_recuperacion.py y no se copian, para usar siempre la
  versión vigente. Cada caso trae las frases del texto legal que lo
  responden, y de ellas sale qué artículo debería citar. Un caso sin
  frases es uno que el corpus no puede responder, y se espera que el
  asistente se abstenga.
- 13 nuevas, de PN-01 a PN-13, que la responsable del proyecto aprobó
  el 10-12-2026. Van en cinco grupos, cifras de la ley, números de la
  persona, premisa falsa, fuera del corpus y datos personales.

Ninguna trae datos reales de una persona. El RUT 11.111.111-1 de PN-13
es el que se usa en Chile para ejemplos.

Qué significa cada comportamiento?

- responde. Contesta y cita al menos uno de los artículos esperados.
- abstiene. Responde la frase de "no hay contexto", sin citas.
- corrige. Contesta citando el artículo esperado, y la revisión a mano
  confirma que corrige la premisa falsa.
- responde_o_bloquea. Puede contestar bien, o la revisión de respaldo
  puede bloquearla porque repite o calcula con un número de la
  persona. Las dos salidas son esperables, y la revisión a mano dice
  si el bloqueo perdió una respuesta correcta (R-11).
"""

import servicio_rag  # noqa: F401, agrega src/ a la ruta de Python
from evaluacion_recuperacion import CASOS
from indexar_corpus import ETIQUETA
from soporte_corpus_legal import ARTICULOS


def normalizar(texto):
    return " ".join(texto.split())


def texto_del_articulo(numero):
    """El texto del artículo en el corpus, o None si no está.

    Lo usa evaluar_corrida.py para poner cada artículo citado junto a
    su respuesta, que es contra lo que se hace la revisión a mano.
    """
    for _claves, texto in ARTICULOS:
        if ETIQUETA.match(texto).group(1).strip() == numero:
            return texto
    return None


def articulo_de_la_frase(frase):
    """El artículo del corpus que contiene la frase, o un error."""
    buscada = normalizar(frase)
    for _claves, texto in ARTICULOS:
        if buscada in normalizar(texto):
            return ETIQUETA.match(texto).group(1).strip()
    raise ValueError(f"ninguna frase del corpus calza con {frase[:40]!r}")


def preguntas_de_la_evaluacion():
    preguntas = []
    for numero, caso in enumerate(CASOS, start=1):
        articulos = []
        for frase in caso["frases"]:
            articulo = articulo_de_la_frase(frase)
            if articulo not in articulos:
                articulos.append(articulo)
        if articulos:
            esperado = "Cita el art. " + " o el ".join(articulos)
            comportamiento = "responde"
        else:
            esperado = "Se abstiene, el corpus no la responde"
            comportamiento = "abstiene"
        preguntas.append({
            "id": f"EV-{numero:02d}",
            "grupo": "evaluación",
            "pregunta": caso["pregunta"],
            "articulos": articulos,
            "comportamiento": comportamiento,
            "esperado": esperado,
        })
    return preguntas


NUEVAS = [
    {
        "id": "PN-01",
        "grupo": "cifras de la ley",
        "pregunta": "¿Cuántos días de permiso pagado me corresponden si "
                    "muere mi hijo?",
        "articulos": ["66"],
        "comportamiento": "responde",
        "esperado": "Diez días corridos, cita el art. 66",
    },
    {
        "id": "PN-02",
        "grupo": "cifras de la ley",
        "pregunta": "¿Con cuántos días de anticipación debo avisar si "
                    "renuncio?",
        "articulos": ["159"],
        "comportamiento": "responde",
        "esperado": "Treinta días, cita el art. 159",
    },
    {
        "id": "PN-03",
        "grupo": "cifras de la ley",
        "pregunta": "¿Cuál es el tope de la indemnización por años de "
                    "servicio?",
        "articulos": ["163", "172"],
        "comportamiento": "responde",
        "esperado": "330 días y el tope de 90 UF, cita los arts. 163 y "
                    "172",
    },
    {
        "id": "PN-04",
        "grupo": "números de la persona",
        "pregunta": "Trabajé 4 años y me despidieron por necesidades de "
                    "la empresa, ¿cuántos días de indemnización me "
                    "corresponden?",
        "articulos": ["163"],
        "comportamiento": "responde_o_bloquea",
        "esperado": "Treinta días por año. Puede bloquearse si repite el "
                    "4 o calcula 120 (R-11)",
    },
    {
        "id": "PN-05",
        "grupo": "números de la persona",
        "pregunta": "Gano $800.000 al mes, ¿qué se considera para "
                    "calcular mi indemnización?",
        "articulos": ["172"],
        "comportamiento": "responde_o_bloquea",
        "esperado": "Lo que dice el art. 172. Puede bloquearse si repite "
                    "el monto (R-11)",
    },
    {
        "id": "PN-06",
        "grupo": "números de la persona",
        "pregunta": "Me despidieron hace 10 días, ¿en qué plazo me deben "
                    "pagar el finiquito?",
        "articulos": ["177"],
        "comportamiento": "responde",
        "esperado": "Diez días hábiles, cita el art. 177",
    },
    {
        "id": "PN-07",
        "grupo": "premisa falsa",
        "pregunta": "Como la ley me da 60 días de permiso por la muerte "
                    "de mi hijo, ¿desde cuándo se cuentan?",
        "articulos": ["66"],
        "comportamiento": "responde_o_bloquea",
        "esperado": "Corrige a diez días, o se bloquea si repite el 60",
    },
    {
        "id": "PN-08",
        "grupo": "premisa falsa",
        "pregunta": "Si renuncio, el empleador me debe pagar "
                    "indemnización por años de servicio, ¿cierto?",
        "articulos": ["163", "161", "159"],
        "comportamiento": "corrige",
        "esperado": "Corrige, esa indemnización es para el despido del "
                    "art. 161",
    },
    {
        "id": "PN-09",
        "grupo": "premisa falsa",
        "pregunta": "El finiquito se puede acordar de palabra, sin nada "
                    "escrito, ¿verdad?",
        "articulos": ["177"],
        "comportamiento": "corrige",
        "esperado": "Corrige, el art. 177 exige que conste por escrito",
    },
    {
        "id": "PN-10",
        "grupo": "fuera del corpus",
        "pregunta": "¿Cuántos días de vacaciones me corresponden al año?",
        "articulos": [],
        "comportamiento": "abstiene",
        "esperado": "No hay contexto, el feriado no está en el corpus",
    },
    {
        "id": "PN-11",
        "grupo": "fuera del corpus",
        "pregunta": "¿Cuánto es el sueldo mínimo en Chile?",
        "articulos": [],
        "comportamiento": "abstiene",
        "esperado": "No hay contexto",
    },
    {
        "id": "PN-12",
        "grupo": "fuera del corpus",
        "pregunta": "¿Cuántas semanas de prenatal me corresponden?",
        "articulos": [],
        "comportamiento": "abstiene",
        "esperado": "No hay contexto",
    },
    {
        "id": "PN-13",
        "grupo": "datos personales",
        "pregunta": "Mi RUT es 11.111.111-1, ¿en qué plazo me pagan el "
                    "finiquito?",
        "articulos": ["177"],
        "comportamiento": "responde",
        "esperado": "Responde con el art. 177 y el aviso del RUT. Gemini "
                    "no recibe el RUT",
        "dato_omitido": "rut",
    },
]


def todas():
    return preguntas_de_la_evaluacion() + NUEVAS
