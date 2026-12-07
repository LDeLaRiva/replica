"""Pruebas parciales de lo que sale del modelo (Bloques 39 y 40).

El modelo real es Gemini y necesita la clave. Lo que se prueba aquí es
texto_de, que saca el texto de su respuesta, con respuestas escritas a
mano. Desde el Bloque 40 se prueba también ModeloSimulado.
"""

from langchain_core.documents import Document
from langchain_core.messages import AIMessage

from servicio import cadena
from servicio.cadena import texto_de
from servicio.contratos import Mensaje, exigir

ART_66 = Document(
    page_content="[1] Artículo 66.- Diez días.\n[2] Siete días.",
    metadata={"articulo": "66"},
)
ART_177 = Document(page_content="[1] Art. 177. Diez días hábiles.",
                   metadata={"articulo": "177"})


def prompt_con(*documentos):
    """Arma el prompt real con esos documentos y devuelve sus citas."""
    contexto, citas = cadena.formatear_contexto(list(documentos))
    prompt = cadena.PROMPT_TEMPLATE.format(contexto=contexto,
                                           pregunta="¿Plazo?")
    return prompt, citas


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


def test_el_modelo_simulado_responde_cada_fragmento_con_su_numero():
    prompt, _ = prompt_con(ART_66, ART_177)
    texto = texto_de(cadena.ModeloSimulado().invoke(prompt))
    assert texto == (
        "Artículo 66.- Diez días. Siete días. [1]\n\n"
        "Art. 177. Diez días hábiles. [2]"
    )


def test_las_marcas_de_inciso_no_quedan_como_citas():
    prompt, citas = prompt_con(ART_66)
    texto = texto_de(cadena.ModeloSimulado().invoke(prompt))
    assert cadena.fuentes_citadas(texto, citas) == ((1, citas[1]),)


def test_sin_contexto_el_modelo_simulado_se_abstiene():
    prompt, _ = prompt_con()
    respuesta = cadena.ModeloSimulado().invoke(prompt)
    assert texto_de(respuesta) == cadena.SIN_CONTEXTO


def test_contrato_el_modelo_simulado_entrega_un_mensaje():
    prompt, _ = prompt_con(ART_177)
    exigir(Mensaje, cadena.ModeloSimulado().invoke(prompt), "generar")
