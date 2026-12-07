"""Pruebas parciales de lo que sale del modelo (Bloque 39).

El modelo real es Gemini y necesita la clave. Lo que se prueba aquí es
texto_de, que saca el texto de su respuesta, con respuestas escritas a
mano.
"""

from langchain_core.messages import AIMessage

from servicio.cadena import texto_de


def test_un_texto_simple_queda_igual():
    respuesta = AIMessage(content="Son treinta días [1].")
    assert texto_de(respuesta) == "Son treinta días [1]."


def test_de_los_bloques_se_toman_solo_los_de_texto():
    respuesta = AIMessage(content=[
        {"type": "text", "text": "Son treinta "},
        {"type": "thinking", "thinking": "nota interna"},
        {"type": "text", "text": "días [1]."},
    ])
    assert texto_de(respuesta) == "Son treinta días [1]."


def test_una_respuesta_vacia_da_texto_vacio():
    assert texto_de(AIMessage(content="")) == ""


def test_contrato_siempre_devuelve_un_texto():
    for contenido in ("hola", [], ["hola"],
                      [{"type": "text", "text": "hola"}]):
        assert isinstance(texto_de(AIMessage(content=contenido)), str)
