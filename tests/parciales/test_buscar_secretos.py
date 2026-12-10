"""Pruebas de la excepción de SEC-1 para la etiqueta de la plataforma.

Bloque 43, actividad. buscar_secretos.py deja pasar el texto exacto
[secreto omitido], que es el valor de la constante SECRETO de
servicio/seguridad.py. Estas pruebas comprueban que la excepción es así
de estrecha, punto por punto, como lo explica el encabezado de
buscar_secretos.py.

Cada línea se arma por partes y en un archivo temporal, para que este
mismo archivo no tenga una asignación con forma de secreto y SEC-1 no
lo cuente.
"""

import pytest

import buscar_secretos

ETIQUETA = "[secreto omitido]"
NOMBRE = "SECRE" + "TO"
CLAVE_FALSA = "AQ." + "x" * 45


def linea(nombre, valor, resto=""):
    return f'{nombre} = "{valor}"{resto}'


@pytest.fixture
def revisar(tmp_path, monkeypatch):
    """Corre la búsqueda de SEC-1 sobre un solo archivo temporal."""

    def revisar(texto, archivo="modulo.py"):
        ruta = tmp_path / archivo
        ruta.write_text(texto + "\n", encoding="utf-8")
        monkeypatch.setattr(buscar_secretos, "archivos", lambda: [ruta])
        return buscar_secretos.buscar_en_archivos()

    return revisar


def test_la_linea_de_la_plataforma_no_se_cuenta(revisar):
    assert revisar(linea(NOMBRE, ETIQUETA)) == []


@pytest.mark.parametrize(
    "valor",
    [
        "secreto",
        "mi secreto omitido",
        "[Secreto omitido]",
        "[secreto omitido] ",
        "[secreto omitido]x",
    ],
)
def test_otro_valor_con_el_mismo_nombre_se_cuenta(revisar, valor):
    assert len(revisar(linea(NOMBRE, valor))) == 1


def test_una_clave_en_la_misma_linea_se_cuenta(revisar):
    (hallazgo,) = revisar(linea(NOMBRE, ETIQUETA, f"  # {CLAVE_FALSA}"))
    assert hallazgo.endswith("AQ.***")


def test_una_clave_como_valor_se_cuenta_dos_veces(revisar):
    assert len(revisar(linea(NOMBRE, CLAVE_FALSA))) == 2


def test_otra_asignacion_en_la_misma_linea_se_cuenta(revisar):
    otra = linea("TO" + "KEN", "abc")
    assert len(revisar(linea(NOMBRE, ETIQUETA, f"; {otra}"))) == 1


def test_la_excepcion_mira_el_valor_y_no_el_nombre(revisar):
    """Otro nombre con la etiqueta exacta pasa, y no es una clave."""
    assert revisar(linea("API" + "_KEY", ETIQUETA)) == []


def test_fuera_de_python_la_misma_linea_se_cuenta(revisar):
    """En un .md el valor se corta en el espacio y la excepción no sirve."""
    assert len(revisar(linea(NOMBRE, ETIQUETA), archivo="notas.md")) == 1


def test_el_env_example_no_acepta_la_etiqueta(tmp_path, monkeypatch):
    """SEC-4 no usa la lista, y un valor en el .env.example falla igual."""
    monkeypatch.chdir(tmp_path)
    nombre = "AI_API" + "_KEY"
    ruta = tmp_path / ".env.example"
    ruta.write_text(f"{nombre}={ETIQUETA}\n", encoding="utf-8")
    cumple, _ = buscar_secretos.ejemplo_sin_valores()
    assert not cumple
