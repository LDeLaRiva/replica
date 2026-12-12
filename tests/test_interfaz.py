"""Las pruebas de la sección de cálculo de la interfaz (Gate 3).

Llaman a la interfaz con el cliente de pruebas de FastAPI, sin
levantar un servidor y sin la API. La llamada a la API se reemplaza por
una falsa que guarda lo que recibió y responde lo que la prueba pide.

Se corren con `python -m pytest -q`, junto con las demás.

No consumen API.

Por qué no prueban la consulta?

La parte de la consulta no cambió en el Gate 3, y la prueban
verificar_stack.py y verificar_imagen.py contra la solución en marcha.
Estas pruebas cuidan solo lo nuevo, la página con la sección de
cálculo, la lectura de los montos escritos a la chilena y la ruta
/calcular que reenvía los datos a la API.
"""

import io
import json
import urllib.error

import pytest
from fastapi.testclient import TestClient

from interfaz import main as interfaz

cliente = TestClient(interfaz.app)


class RespuestaFalsa:
    def __init__(self, cuerpo):
        self.cuerpo = json.dumps(cuerpo).encode()

    def read(self):
        return self.cuerpo

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False


@pytest.fixture
def api_falsa(monkeypatch):
    """Reemplaza la llamada a la API y guarda cada petición."""
    recibidas = []
    respuesta = {"monto": 5100000}

    def urlopen(peticion, timeout):
        recibidas.append(
            {
                "url": peticion.full_url,
                "cuerpo": json.loads(peticion.data),
            }
        )
        return RespuestaFalsa(respuesta)

    monkeypatch.setattr(interfaz.urllib.request, "urlopen", urlopen)
    return recibidas


def test_la_pagina_trae_la_seccion_de_calculo():
    pagina = cliente.get("/").text
    assert "Calcular la indemnización por años de servicio" in pagina
    assert 'id="anios"' in pagina
    assert "¿Cómo se calcula?" in pagina


def test_la_pagina_explica_el_tope_y_acepta_montos_con_puntos():
    pagina = cliente.get("/").text
    assert "90 UF" in pagina
    assert 'id="remuneracion" inputmode="numeric"' in pagina
    assert 'id="uf" inputmode="decimal"' in pagina


@pytest.mark.parametrize(
    "texto, con_decimales, esperado",
    [
        ("850000", False, "850000"),
        ("850.000", False, "850000"),
        ("$ 850.000", False, "850000"),
        ("850,000", False, "850000"),
        ("1.234.567", False, "1234567"),
        ("850000,50", False, "850000,50"),
        ("41.525,97", True, "41525.97"),
        ("$41.525,97", True, "41525.97"),
        ("41525,97", True, "41525.97"),
        ("41525.97", True, "41525.97"),
        ("41.525", True, "41525"),
        ("abc", True, "abc"),
        ("  ", True, ""),
    ],
)
def test_cifra_lee_el_formato_chileno_sin_adivinar(
    texto, con_decimales, esperado
):
    assert interfaz.cifra(texto, con_decimales) == esperado


def test_calcular_envia_los_montos_escritos_a_la_chilena(api_falsa):
    cliente.get(
        "/calcular",
        params={"anios": "5", "meses": "8", "remuneracion": "$850.000",
                "uf": "41.525,97"},
    )
    assert api_falsa[0]["cuerpo"]["remuneracion_mensual"] == 850000
    assert api_falsa[0]["cuerpo"]["valor_uf"] == 41525.97


def test_calcular_reenvia_los_numeros_a_la_api(api_falsa):
    r = cliente.get(
        "/calcular",
        params={"anios": "5", "meses": "8", "remuneracion": "850000"},
    )
    assert r.status_code == 200
    assert r.json() == {"monto": 5100000}
    assert api_falsa[0]["url"].endswith("/calculos/indemnizacion")
    assert api_falsa[0]["cuerpo"] == {
        "anios": 5,
        "meses": 8,
        "remuneracion_mensual": 850000,
    }


def test_calcular_envia_la_uf_solo_si_viene(api_falsa):
    cliente.get(
        "/calcular",
        params={"anios": "5", "meses": "8", "remuneracion": "850000",
                "uf": "41525.97"},
    )
    cliente.get(
        "/calcular",
        params={"anios": "5", "meses": "8", "remuneracion": "850000",
                "uf": ""},
    )
    assert api_falsa[0]["cuerpo"]["valor_uf"] == 41525.97
    assert "valor_uf" not in api_falsa[1]["cuerpo"]


def test_calcular_deja_que_la_api_rechace_lo_que_no_es_numero(api_falsa):
    cliente.get(
        "/calcular", params={"anios": "", "meses": "8",
                             "remuneracion": "850000"},
    )
    assert api_falsa[0]["cuerpo"]["anios"] == ""


def test_calcular_devuelve_el_error_de_la_api(monkeypatch):
    error = {"codigo": "entrada_invalida", "mensaje": "La peticion no "
             "cumple el formato esperado."}

    def urlopen(peticion, timeout):
        raise urllib.error.HTTPError(
            peticion.full_url, 422, "Unprocessable", None,
            io.BytesIO(json.dumps(error).encode()),
        )

    monkeypatch.setattr(interfaz.urllib.request, "urlopen", urlopen)
    r = cliente.get("/calcular", params={"anios": "5", "meses": "12",
                                         "remuneracion": "850000"})
    assert r.status_code == 422
    assert r.json() == error


def test_calcular_sin_api_responde_502(monkeypatch):
    def urlopen(peticion, timeout):
        raise OSError("sin red")

    monkeypatch.setattr(interfaz.urllib.request, "urlopen", urlopen)
    r = cliente.get("/calcular", params={"anios": "5", "meses": "8",
                                         "remuneracion": "850000"})
    assert r.status_code == 502
    assert r.json()["codigo"] == "api_no_disponible"
