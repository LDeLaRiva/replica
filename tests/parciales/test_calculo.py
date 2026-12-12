"""Las pruebas del cálculo de la indemnización (Gate 3).

Prueban servicio/calculo.py solo, sin la API y sin el modelo. Cubren
el caso de CA-11, los dos lados de cada regla del artículo 163, el tope
de 90 UF del artículo 172 y el respaldo tomado del corpus.

Se corren con `python -m pytest -q`, junto con las demás. Son la fila
del cálculo en docs/pruebas_parciales.md.

No consumen API.

Por qué la comparación con el agente lee su archivo y no lo importa?

El agente del Módulo 2 importa LangChain y prepara el modelo al
cargarse. La prueba toma del archivo solo la función de cálculo, sin
su decorador, y la ejecuta con los mismos datos que este cálculo. Así
compara las dos reglas sin clave y sin librerías extra, y avisa si
alguna de las dos cambia.
"""

import ast
import re
from pathlib import Path

import pytest

from servicio.calculo import calcular_indemnizacion, incisos, tope_en_pesos
from soporte_corpus_legal import ARTICULOS

AGENTE = Path(__file__).resolve().parents[2] / "src" / (
    "agente_con_herramientas.py"
)


def monto(anios, meses, remuneracion, uf=None):
    return calcular_indemnizacion(anios, meses, remuneracion, uf)["monto"]


def test_contrato_devuelve_los_cinco_campos_con_su_tipo():
    resultado = calcular_indemnizacion(5, 8, 850000)
    assert set(resultado) == {
        "monto", "anios_computados", "detalle", "respaldo", "avisos"
    }
    assert isinstance(resultado["monto"], int)
    assert isinstance(resultado["anios_computados"], int)
    assert isinstance(resultado["detalle"], str)
    assert all(
        set(r) == {"cita", "texto"} for r in resultado["respaldo"]
    )
    assert all(isinstance(a, str) for a in resultado["avisos"])


def test_ca_11_cinco_anios_y_ocho_meses():
    resultado = calcular_indemnizacion(5, 8, 850000)
    assert resultado["monto"] == 5100000
    assert resultado["anios_computados"] == 6


def test_once_meses_no_dan_indemnizacion():
    resultado = calcular_indemnizacion(0, 11, 850000)
    assert resultado["monto"] == 0
    assert "un año o más" in resultado["detalle"]
    assert [r["cita"] for r in resultado["respaldo"]] == [
        "Código del Trabajo de Chile, art. 163, inciso 1"
    ]


def test_doce_meses_dan_un_anio():
    assert monto(1, 0, 850000) == 850000


def test_seis_meses_exactos_no_suman():
    assert monto(5, 6, 850000) == 5 * 850000


def test_siete_meses_suman_un_anio():
    assert monto(5, 7, 850000) == 6 * 850000


def test_tope_de_once_anios():
    resultado = calcular_indemnizacion(15, 0, 1000000)
    assert resultado["anios_computados"] == 11
    assert resultado["monto"] == 11 * 1000000
    assert "tope de once años" in resultado["detalle"]


def test_tope_de_90_uf_redondeado_al_peso():
    assert tope_en_pesos(41525.97) == 3737337


def test_aplica_el_tope_de_90_uf_si_la_remuneracion_lo_supera():
    resultado = calcular_indemnizacion(5, 8, 5000000, 41525.97)
    assert resultado["monto"] == 6 * 3737337
    citas = [r["cita"] for r in resultado["respaldo"]]
    assert "Código del Trabajo de Chile, art. 172, inciso 3" in citas
    assert not any("90 UF del artículo 172" in a for a in resultado["avisos"])
    assert "el tope de 90 UF es $3.737.337" in resultado["detalle"]
    assert "$5.000.000 lo supera" in resultado["detalle"]


def test_no_aplica_el_tope_si_la_remuneracion_es_menor():
    resultado = calcular_indemnizacion(5, 8, 850000, 41525.97)
    assert resultado["monto"] == 5100000
    citas = [r["cita"] for r in resultado["respaldo"]]
    assert "Código del Trabajo de Chile, art. 172, inciso 3" not in citas
    assert "Con la UF de $41.525,97" in resultado["detalle"]
    assert "no lo supera" in resultado["detalle"]


def test_sin_valor_de_uf_el_detalle_no_habla_del_tope():
    assert "tope de 90 UF" not in calcular_indemnizacion(5, 8, 850000)[
        "detalle"
    ]


def test_sin_valor_de_uf_avisa_que_no_aplico_el_tope():
    avisos = calcular_indemnizacion(5, 8, 850000)["avisos"]
    assert any("90 UF del artículo 172" in a for a in avisos)


def test_avisa_la_jornada_parcial_y_la_remuneracion_variable():
    avisos = " ".join(calcular_indemnizacion(5, 8, 850000)["avisos"])
    assert "40 bis D" in avisos
    assert "últimos tres meses" in avisos


def test_el_respaldo_sale_del_corpus_sin_las_notas():
    resultado = calcular_indemnizacion(5, 8, 5000000, 41525.97)
    corpus = " ".join(texto for _, texto in ARTICULOS)
    corpus = re.sub(r"\s*\[nota: [^\]]*\]", "", corpus)
    for entrada in resultado["respaldo"]:
        assert "[nota:" not in entrada["texto"]
        assert entrada["texto"] in corpus


@pytest.mark.parametrize("articulo,cuantos", [("163", 5), ("172", 3)])
def test_encuentra_los_incisos_del_articulo(articulo, cuantos):
    assert sorted(incisos(articulo)) == list(range(1, cuantos + 1))


def test_un_articulo_que_no_esta_en_el_corpus():
    with pytest.raises(LookupError):
        incisos("999")


def _calculo_del_agente():
    arbol = ast.parse(AGENTE.read_text(encoding="utf-8"))
    funcion = next(
        n for n in arbol.body
        if isinstance(n, ast.FunctionDef)
        and n.name == "calcular_indemnizacion_anos_servicio"
    )
    funcion.decorator_list = []
    espacio = {}
    modulo = ast.Module(body=[funcion], type_ignores=[])
    exec(compile(modulo, str(AGENTE), "exec"), espacio)
    return espacio["calcular_indemnizacion_anos_servicio"]


def test_da_el_mismo_monto_que_el_agente_del_modulo_2():
    agente = _calculo_del_agente()
    for anios in range(0, 16):
        for meses in range(0, 12):
            for remuneracion in (320000, 850000, 1234567):
                texto = agente(anios, meses, remuneracion, 0)
                cifra = re.search(r"es de \$([\d,]+)", texto)
                esperado = (
                    int(cifra.group(1).replace(",", "")) if cifra else 0
                )
                assert monto(anios, meses, remuneracion) == esperado
