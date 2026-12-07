"""Pruebas parciales de empaquetar (Bloque 39).

En este proyecto es fuentes_citadas, que traduce cada número citado a
su artículo y no repite fuentes. Recibe textos escritos a mano.
"""

from servicio.cadena import fuentes_citadas

CITAS = {1: "art. 163", 2: "art. 172"}


def test_una_cita_se_traduce_a_su_articulo():
    assert fuentes_citadas("Son treinta días [1].", CITAS) == (
        (1, "art. 163"),
    )


def test_no_repite_fuentes():
    texto = "Son treinta días [1]. Con tope de once años [1]."
    assert fuentes_citadas(texto, CITAS) == ((1, "art. 163"),)


def test_lee_varias_en_un_corchete_y_las_subnumeradas():
    assert fuentes_citadas("Ver [2, 1] y [1.1].", CITAS) == (
        (2, "art. 172"),
        (1, "art. 163"),
    )


def test_un_numero_que_no_existe_es_cita_invalida():
    ((numero, fuente),) = fuentes_citadas("Según [7].", CITAS)
    assert numero == 7
    assert "cita inválida" in fuente


def test_sin_corchetes_no_hay_fuentes():
    assert fuentes_citadas("No cita nada.", CITAS) == ()


def test_contrato_devuelve_pares_de_numero_y_texto():
    for numero, fuente in fuentes_citadas("[1] y [2]", CITAS):
        assert isinstance(numero, int)
        assert isinstance(fuente, str)
