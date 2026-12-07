"""Pruebas de los contratos entre componentes (Bloque 39).

Comprueban que exigir() nombra al componente y a los campos sin copiar
el valor, y que la cadena rechaza documentos con otra forma y un modelo
que devuelve un objeto en lugar de un mensaje.
"""

import pytest
from langchain_core.documents import Document
from langchain_core.messages import AIMessage

import servicio_rag
from servicio import cadena
from servicio.contratos import (
    ContratoIncumplido,
    Fragmento,
    Mensaje,
    Salida,
    exigir,
)

ART_163 = Document(page_content="Treinta días por año de servicio.",
                   metadata={"articulo": "163"})
PREGUNTA = "¿cómo se calcula la indemnización por años de servicio?"


class ModeloFijo:
    """Devuelve siempre la misma respuesta, sea cual sea el prompt."""

    def __init__(self, respuesta):
        self.respuesta = respuesta

    def invoke(self, prompt):
        return self.respuesta


def test_un_documento_correcto_cumple_el_contrato():
    exigir(list[Fragmento], [ART_163], "recuperar")


def test_un_campo_con_otro_nombre_nombra_al_componente():
    documentos = [{"contenido": "Hola.", "metadata": {}}]
    with pytest.raises(ContratoIncumplido) as error:
        exigir(list[Fragmento], documentos, "recuperar")
    mensaje = str(error.value)
    assert mensaje.startswith("recuperar no cumple su contrato")
    assert "0.page_content: Field required" in mensaje
    assert "0.contenido: Extra inputs are not permitted" in mensaje


def test_el_mensaje_no_incluye_el_contenido_recibido():
    documentos = [{"contenido": "SECRETO", "metadata": {}}]
    with pytest.raises(ContratoIncumplido) as error:
        exigir(list[Fragmento], documentos, "recuperar")
    assert "SECRETO" not in str(error.value)


def test_la_cadena_rechaza_documentos_con_otro_contrato():
    with pytest.raises(ContratoIncumplido) as error:
        cadena.ejecutar(PREGUNTA, ModeloFijo(AIMessage(content="Ver [1].")),
                        documentos=[{"contenido": "x"}])
    assert str(error.value).startswith("recuperar")


def test_la_cadena_rechaza_un_modelo_que_devuelve_un_objeto():
    modelo = ModeloFijo({"respuesta": "Son treinta días."})
    with pytest.raises(ContratoIncumplido) as error:
        cadena.ejecutar(PREGUNTA, modelo, documentos=[ART_163])
    assert str(error.value).startswith("generar")


def test_contrato_un_mensaje_del_modelo_cumple_el_contrato():
    exigir(Mensaje, AIMessage(content="Son treinta días [1]."), "generar")
    exigir(Mensaje, AIMessage(content=[{"type": "text", "text": "x"}]),
           "generar")


def test_contrato_lo_que_entrega_responder_cumple_el_contrato():
    salida = servicio_rag.responder(
        PREGUNTA, ModeloFijo(AIMessage(content="Son treinta días [1].")),
        documentos=[ART_163],
    )
    exigir(Salida, salida, "servicio_rag.responder")
