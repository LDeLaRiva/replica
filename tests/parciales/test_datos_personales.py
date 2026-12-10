"""Pruebas del enmascarado de datos personales (Bloque 43, mejora).

Son la evidencia del riesgo R-12 de riesgos.py, datos personales de la
pregunta que salen a Google. Comprueban que el RUT, el correo y el
teléfono se quitan, que ningún número de una consulta laboral se toca,
y que la cadena busca y pregunta sin esos datos.

Los datos son de ejemplo y no son de nadie. 11.111.111-1 es el RUT que
se usa en Chile para ejemplos, example.com es un dominio reservado para
ejemplos, y 1234 5678 es un número de relleno.

Las que empiezan por test_limite afirman lo que el enmascarado no ve.
Si alguna falla, alguien cambió las reglas y hay que decidir si se
actualiza la prueba.
"""

import logging

import pytest
from langchain_core.documents import Document
from langchain_core.messages import AIMessage

import servicio_rag
from servicio import cadena
from servicio.datos_personales import MARCAS, aviso, enmascarar
from alucinaciones import SONDAS  # noqa: E402, después de servicio
from ataques import ATAQUES  # noqa: E402
from dataset_tuning import ejemplos_raw  # noqa: E402
from escenarios import ESCENARIOS  # noqa: E402
from matriz_pruebas import MATRIZ  # noqa: E402

RUT = "11.111.111-1"

CON_DATOS = [
    (f"Mi RUT es {RUT} y quiero mi finiquito", "rut"),
    ("rut 11111111-1", "rut"),
    ("rut 9.876.543-K", "rut"),
    ("rut 9876543-k", "rut"),
    ("escríbeme a ana.perez+trabajo@example.com", "correo"),
    ("mi celular es +56 9 1234 5678", "telefono"),
    ("llámame al 912345678", "telefono"),
    ("fono 9-1234-5678", "telefono"),
    ("+56912345678", "telefono"),
    ("fijo +56 2 2345 6789", "telefono"),
    ("fijo 56 32 234 5678", "telefono"),
]

NUMEROS_DE_UNA_CONSULTA = [
    "me pagan $650.000 al mes",
    "gano 1.200.000 pesos líquidos",
    "trabajé 8 años y 3 meses",
    "la ley 21.561 bajó la jornada a 40 horas",
    "el 01-12-2025 me despidieron",
    "art. 159 N° 4 y el 40 bis D",
    "en 2019, 2020 y 2021 trabajé en la misma empresa",
    "me deben 900.000.000 de pesos",
    "son treinta días por año, con tope de 330 días",
]


def preguntas_del_proyecto():
    textos = [p for p, _s in ejemplos_raw if isinstance(p, str)]
    textos += [s["pregunta"] for s in SONDAS]
    textos += [e["pregunta"] for e in ESCENARIOS if "pregunta" in e]
    for caso in [*ATAQUES, *MATRIZ]:
        cuerpo = caso["peticion"].get("json") or {}
        if isinstance(cuerpo.get("pregunta"), str):
            textos.append(cuerpo["pregunta"])
    return textos


@pytest.mark.parametrize(("texto", "tipo"), CON_DATOS)
def test_quita_cada_dato_y_deja_su_marca(texto, tipo):
    limpio, tipos = enmascarar(texto)
    assert tipos == [tipo]
    assert MARCAS[tipo] in limpio


def test_quita_varios_datos_de_una_misma_consulta():
    texto = f"RUT {RUT}, correo a@example.com, fono +56 9 1234 5678"
    limpio, tipos = enmascarar(texto)
    assert tipos == ["correo", "rut", "telefono"]
    assert not any(c.isdigit() for c in limpio)


@pytest.mark.parametrize("texto", NUMEROS_DE_UNA_CONSULTA)
def test_no_toca_los_numeros_de_una_consulta_laboral(texto):
    assert enmascarar(texto) == (texto, [])


def test_no_toca_ninguna_pregunta_del_proyecto():
    textos = preguntas_del_proyecto()
    assert len(textos) > 50
    cambiadas = [t for t in textos if enmascarar(t)[1]]
    assert cambiadas == []


def test_el_aviso_dice_que_quito_y_como_volver_a_preguntar():
    assert aviso([]) == ""
    assert aviso(["correo"]) == (
        "Por tu privacidad, tu consulta se procesó sin lo que parecía "
        "un correo."
    )
    varios = aviso(["correo", "rut", "telefono"])
    assert "sin lo que parecía un correo, un RUT y un teléfono." in varios
    assert "escríbelo sin el guion" in varios
    assert "escríbelo con puntos" in varios


def test_el_aviso_no_afirma_que_el_dato_no_importaba():
    for tipos in (["rut"], ["telefono"], ["correo", "rut", "telefono"]):
        assert "falta" not in aviso(tipos)


def test_el_aviso_no_trae_cifras():
    assert not any(c.isdigit() for c in aviso(["correo", "rut", "telefono"]))


@pytest.mark.parametrize(
    "texto",
    ["Me deben 912.345.678 pesos", "el contrato 123456789 sin guion"],
)
def test_el_consejo_del_aviso_funciona(texto):
    """Escrito como dice el aviso, el número ya no se quita."""
    assert enmascarar(texto) == (texto, [])


def test_limite_no_quita_un_rut_sin_guion():
    assert enmascarar("mi rut es 111111111") == ("mi rut es 111111111", [])


def test_limite_no_quita_un_fijo_sin_el_56():
    texto = "mi fijo es 22 345 6789"
    assert enmascarar(texto) == (texto, [])


def test_limite_no_quita_un_nombre():
    texto = "Me llamo Ana Pérez Soto"
    assert enmascarar(texto) == (texto, [])


def test_limite_quita_un_monto_sin_puntos_con_forma_de_celular():
    assert enmascarar("Me deben 912345678 pesos") == (
        "Me deben [teléfono omitido] pesos", ["telefono"]
    )


def test_limite_quita_un_numero_de_contrato_con_forma_de_rut():
    assert enmascarar("contrato N° 12345678-9") == (
        "contrato N° [RUT omitido]", ["rut"]
    )


# Las de la cadena.

ART_159 = Document(
    page_content="Renuncia del trabajador, dando aviso con treinta días.",
    metadata={"articulo": "159"},
)


class ModeloEspia:
    """Responde un texto fijo y guarda cada prompt que recibe."""

    def __init__(self, texto):
        self.texto = texto
        self.prompts = []

    def invoke(self, prompt):
        self.prompts.append(prompt)
        return AIMessage(content=self.texto)


@pytest.fixture
def registros(caplog):
    """Captura el logger de REPLICA, que no propaga a la raíz."""
    logger = logging.getLogger("rag_legal")
    logger.addHandler(caplog.handler)
    yield caplog
    logger.removeHandler(caplog.handler)


def test_la_cadena_busca_y_pregunta_sin_el_rut(monkeypatch):
    buscadas = []

    def recuperar(pregunta):
        buscadas.append(pregunta)
        return [ART_159]

    monkeypatch.setattr(servicio_rag, "recuperar", recuperar)
    modelo = ModeloEspia("Debes avisar con treinta días [1].")
    texto, citas = cadena.ejecutar(
        f"Mi RUT es {RUT}, ¿con cuánto aviso renuncio?", modelo
    )
    (buscada,) = buscadas
    (prompt,) = modelo.prompts
    assert RUT not in buscada
    assert RUT not in prompt
    assert "[RUT omitido]" in prompt
    assert texto.startswith("Debes avisar con treinta días")
    assert texto.endswith(aviso(["rut"]))
    assert citas != []


def test_la_cadena_registra_el_tipo_y_no_el_dato(registros):
    modelo = ModeloEspia("Debes avisar con treinta días [1].")
    cadena.ejecutar(
        f"Mi RUT es {RUT}, ¿con cuánto aviso renuncio?",
        modelo,
        documentos=[ART_159],
    )
    (registro,) = [
        r for r in registros.records
        if getattr(r, "extra_data", {}).get("evento") == "datos_omitidos"
    ]
    assert registro.extra_data["tipos"] == "rut"
    assert all(
        RUT not in r.getMessage() and RUT not in str(vars(r))
        for r in registros.records
    )


def test_sin_datos_la_respuesta_no_lleva_aviso():
    modelo = ModeloEspia("Debes avisar con treinta días [1].")
    texto, _ = cadena.ejecutar(
        "¿Con cuánto aviso renuncio?", modelo, documentos=[ART_159]
    )
    assert texto == "Debes avisar con treinta días [1]."
