"""Pruebas parciales de recuperar (Bloque 39).

El índice real calcula el embedding de la pregunta con la API. Aquí lo
reemplaza un índice falso que anota lo que recibe.
"""

from langchain_core.documents import Document

import servicio_rag
from servicio.cadena import recuperar

DOCUMENTOS = [
    Document(page_content=f"Texto del artículo {n}.",
             metadata={"articulo": n})
    for n in ("163", "172", "40 bis D", "161")
]


class IndiceFalso:
    """Hace de Chroma y anota el índice, la k y la pregunta."""

    def __init__(self, documentos):
        self.documentos = documentos
        self.carpeta = self.coleccion = self.k = self.pregunta = None

    def as_retriever(self, search_kwargs):
        self.k = search_kwargs["k"]
        return self

    def invoke(self, pregunta):
        self.pregunta = pregunta
        return self.documentos[: self.k]


def usar_indice(monkeypatch, documentos):
    indice = IndiceFalso(documentos)

    def cargar(carpeta, coleccion):
        indice.carpeta, indice.coleccion = carpeta, coleccion
        return indice

    monkeypatch.setattr(servicio_rag, "cargar_vectorstore", cargar)
    return indice


def test_pide_tres_fragmentos_por_omision(monkeypatch):
    indice = usar_indice(monkeypatch, DOCUMENTOS)
    assert len(recuperar("¿cuántos días de vacaciones?")) == 3
    assert indice.k == 3


def test_respeta_otra_cantidad(monkeypatch):
    indice = usar_indice(monkeypatch, DOCUMENTOS)
    assert len(recuperar("¿qué es el finiquito?", k=2)) == 2
    assert indice.k == 2


def test_entrega_la_pregunta_tal_cual(monkeypatch):
    indice = usar_indice(monkeypatch, DOCUMENTOS)
    recuperar("¿cómo se calcula la indemnización?")
    assert indice.pregunta == "¿cómo se calcula la indemnización?"


def test_indice_vacio_devuelve_lista_vacia(monkeypatch):
    usar_indice(monkeypatch, [])
    assert recuperar("¿qué es el finiquito?") == []


def test_contrato_usa_el_indice_del_proyecto_y_devuelve_documentos(
    monkeypatch,
):
    indice = usar_indice(monkeypatch, DOCUMENTOS)
    resultado = recuperar("¿qué es el finiquito?")
    assert indice.carpeta == servicio_rag.CARPETA
    assert indice.coleccion == servicio_rag.COLECCION
    assert isinstance(resultado, list)
    for documento in resultado:
        assert isinstance(documento.page_content, str)
        assert "articulo" in documento.metadata
