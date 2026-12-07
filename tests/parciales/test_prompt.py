"""Pruebas parciales de construir el prompt (Bloque 39).

En este proyecto son formatear_contexto, que numera los fragmentos y
arma el mapa de citas, y PROMPT_TEMPLATE. Reciben fragmentos escritos
a mano.
"""

from langchain_core.documents import Document

from servicio.cadena import (
    PROMPT_TEMPLATE,
    SIN_CONTEXTO,
    formatear_contexto,
)

ART_163 = Document(page_content="Treinta días por año de servicio.",
                   metadata={"articulo": "163"})
ART_172 = Document(page_content="La última remuneración mensual.",
                   metadata={"articulo": "172"})
CORPUS = "(soporte_corpus_legal.py)"


def test_numera_los_fragmentos_desde_uno():
    contexto, _ = formatear_contexto([ART_163, ART_172])
    assert contexto == (
        "[1] Treinta días por año de servicio.\n\n"
        "[2] La última remuneración mensual."
    )


def test_cada_numero_apunta_a_su_articulo():
    _, citas = formatear_contexto([ART_163, ART_172])
    assert citas == {
        1: f"Código del Trabajo de Chile, art. 163 {CORPUS}",
        2: f"Código del Trabajo de Chile, art. 172 {CORPUS}",
    }


def test_sin_articulo_la_fuente_es_desconocida():
    _, citas = formatear_contexto([Document(page_content="Una nota.")])
    assert citas == {1: "desconocida"}


def test_el_prompt_lleva_contexto_pregunta_y_abstencion():
    contexto, _ = formatear_contexto([ART_163])
    prompt = PROMPT_TEMPLATE.format(contexto=contexto,
                                    pregunta="¿cómo se calcula?")
    assert "[1] Treinta días por año de servicio." in prompt
    assert "Pregunta: ¿cómo se calcula?" in prompt
    assert SIN_CONTEXTO in prompt


def test_contrato_devuelve_texto_y_mapa_de_numeros():
    contexto, citas = formatear_contexto([ART_163, ART_172])
    assert isinstance(contexto, str)
    assert list(citas) == [1, 2]
    assert all(isinstance(fuente, str) for fuente in citas.values())
