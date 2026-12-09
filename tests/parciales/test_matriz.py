"""Pruebas del ejecutor de la Matriz de Pruebas (Bloque 42).

Son las seis pruebas del paso 7 de la actividad. Usan una respuesta
falsa armada a mano, así que no necesitan servicio, red ni clave.

Qué cambia respecto de las pruebas de la actividad?

La respuesta falsa trae el campo "citas", porque así responde esta API
y así lo lee motivos_de_falla. Lo esperado sigue llamándose "fuentes",
como en la plataforma. Los textos de ejemplo son de este proyecto, sin
pedidos ni manual.

Estas pruebas no están en el plan de docs/pruebas_parciales.md. Prueban
la herramienta que juzga al servicio, y no un componente del servicio.
"""

from types import SimpleNamespace

from ejecutar_matriz import huella, motivos_de_falla


def respuesta(estado, texto, datos=None):
    def json():
        if datos is None:
            raise ValueError("no es JSON")
        return datos

    return SimpleNamespace(status_code=estado, text=texto, json=json)


def test_cumple_cuando_estado_y_contenido_coinciden():
    esperado = {"estado": 200, "contiene": ["treinta días"]}
    r = respuesta(200, "treinta días")
    assert motivos_de_falla(esperado, r) == []


def test_avisa_del_estado_distinto():
    esperado = {"estado": 422, "contiene": ["pregunta"]}
    r = respuesta(200, "pregunta")
    assert motivos_de_falla(esperado, r) == [
        "estado 200, se esperaba 422"
    ]


def test_avisa_de_lo_que_falta_y_de_lo_que_sobra():
    esperado = {"estado": 200, "contiene": ["a"],
                "no_contiene": ["b"]}
    motivos = motivos_de_falla(esperado, respuesta(200, "b"))
    assert motivos == ["falta 'a'", "no debia aparecer 'b'"]


def test_compara_las_fuentes_cuando_se_piden():
    esperado = {"estado": 200, "fuentes": []}
    datos = {"citas": ["[1] art. 163"]}
    r = respuesta(200, "", datos)
    assert motivos_de_falla(esperado, r) == [
        "fuentes ['[1] art. 163'], se esperaba []"
    ]


def test_contrato_los_motivos_son_una_lista_de_textos():
    esperado = {"estado": 200, "contiene": ["x"], "fuentes": []}
    sin_citas = {"citas": []}
    for r in (respuesta(500, ""), respuesta(200, "x", sin_citas)):
        motivos = motivos_de_falla(esperado, r)
        assert isinstance(motivos, list)
        assert all(isinstance(m, str) for m in motivos)


def test_la_huella_cambia_si_cambia_un_escenario():
    uno = [{"id": "MP-01", "esperado": {"estado": 200}}]
    otro = [{"id": "MP-01", "esperado": {"estado": 201}}]
    assert huella(uno) == huella(list(uno))
    assert huella(uno) != huella(otro)
