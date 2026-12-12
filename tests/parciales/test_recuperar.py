"""Pruebas parciales de recuperar (Bloques 39 y 40).

El índice real calcula el embedding de la pregunta con la API. Aquí lo
reemplaza un índice falso que anota lo que recibe. Desde el Bloque 40
se prueba también la búsqueda simulada, que no usa índice ni red.

Desde el Bloque 45, las dos últimas pruebas fijan lo que la búsqueda
simulada no hace, LIM-01 y LIM-02 de docs/limitaciones.md. Si un cambio
en la búsqueda las arregla o las empeora, estas pruebas avisan que hay
que actualizar ese documento, la Matriz de Pruebas y R-09.
"""

from langchain_core.documents import Document

import servicio_rag
from servicio import cadena
from servicio.cadena import recuperar
from servicio.contratos import Fragmento, exigir
from soporte_corpus_legal import ARTICULOS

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


def articulos(documentos):
    return [d.metadata["articulo"] for d in documentos]


def test_la_busqueda_simulada_trae_el_articulo_de_la_clave():
    documentos = cadena.recuperar_simulado(
        "¿Cuántos días de permiso me dan por la muerte de un hijo?")
    assert articulos(documentos) == ["66"]


def test_la_busqueda_simulada_no_distingue_tildes_ni_mayusculas():
    for pregunta in ("¿QUÉ PASA CON EL FINIQUITO?",
                     "que pasa con el finiquito"):
        assert articulos(cadena.recuperar_simulado(pregunta)) == ["177"]


def test_la_busqueda_simulada_sin_claves_no_trae_nada():
    pregunta = "¿Cuál es la receta del pastel de choclo?"
    assert cadena.recuperar_simulado(pregunta) == []


def test_las_claves_extra_se_suman_a_las_del_corpus(monkeypatch):
    monkeypatch.setitem(cadena.CLAVES_EXTRA, "177", ("clave-de-prueba",))
    documentos = cadena.recuperar_simulado("una clave-de-prueba")
    assert articulos(documentos) == ["177"]


def test_contrato_la_busqueda_simulada_entrega_el_texto_del_corpus():
    documentos = cadena.recuperar_simulado("finiquito y muerte de un hijo")
    exigir(list[Fragmento], documentos, "recuperar")
    textos = {texto for _, texto in ARTICULOS}
    assert articulos(documentos) == ["66", "177"]
    assert all(d.page_content in textos for d in documentos)


def test_deceso_trae_el_articulo_66():
    pregunta = "¿Qué permiso me dan por el deceso de mi hijo?"
    assert articulos(cadena.recuperar_simulado(pregunta)) == ["66"]


def test_defuncion_trae_el_articulo_66():
    pregunta = "¿Qué permiso me dan por la defunción de mi madre?"
    assert articulos(cadena.recuperar_simulado(pregunta)) == ["66"]


def test_limitacion_lim_01_no_distingue_el_sentido():
    """Fija lo que no hace: ver LIM-01 en docs/limitaciones.md."""
    pregunta = "¿Cuál es el tope de mi tarjeta de crédito?"
    assert articulos(cadena.recuperar_simulado(pregunta)) == ["172"]


def test_limitacion_lim_02_no_sigue_la_referencia_al_163():
    """Fija lo que no hace: ver LIM-02 en docs/limitaciones.md."""
    pregunta = ("me despidieron por necesidades de la empresa, "
                "¿a qué tengo derecho?")
    assert articulos(cadena.recuperar_simulado(pregunta)) == ["161"]
