"""Pruebas de la nota de condición del corpus (Bloque 43, actividad).

Son la evidencia del riesgo R-10 de riesgos.py, una regla que llega sin
la condición que la limita. La mitigación viene del Bloque 28, una nota
en el corpus que dice cuándo se aplica el artículo 40 bis D. Estas
pruebas comprueban que la nota existe y que llega entera a una
respuesta fiel. Que Gemini la conserve no se puede probar sin clave, y
por eso el riesgo queda parcial, con la sonda H-06 como límite.
"""

import servicio_rag  # noqa: F401, agrega src/ a la ruta de Python
from indexar_corpus import ETIQUETA
from langchain_core.documents import Document
from logging_rag import texto_de
from recuperacion import PROMPT_TEMPLATE, formatear_contexto
from soporte_corpus_legal import ARTICULOS

from servicio.cadena import ModeloSimulado

CONDICION = "jornada no superior a treinta horas semanales"
FUERA = "Fuera de la jornada parcial no se aplica"


def articulo_40_bis_d():
    for _claves, texto in ARTICULOS:
        if ETIQUETA.match(texto).group(1).strip() == "40 bis D":
            return texto
    raise KeyError("40 bis D")


def test_el_40_bis_d_trae_la_nota_de_su_condicion():
    texto = articulo_40_bis_d()
    assert "[nota:" in texto
    assert CONDICION in texto
    assert FUERA in texto


def test_la_respuesta_fiel_al_40_bis_d_conserva_la_condicion():
    fragmento = Document(
        page_content=articulo_40_bis_d(),
        metadata={"articulo": "40 bis D"},
    )
    contexto, _ = formatear_contexto([fragmento])
    prompt = PROMPT_TEMPLATE.format(contexto=contexto, pregunta="x")
    respuesta = texto_de(ModeloSimulado().invoke(prompt))
    assert CONDICION in respuesta
    assert FUERA in respuesta
