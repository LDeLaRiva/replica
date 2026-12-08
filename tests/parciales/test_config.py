"""Pruebas parciales de la configuración (Bloques 39, 40 y 41).

La actividad prueba clave_modelo() y ConfiguracionIncompleta, que este
proyecto no tiene, porque la clave la entrega crear_modelo del Gate 2.
Aquí se prueban las funciones de servicio/config.py, entorno() y
modelo_configurado(), desde el Bloque 40 datos_simulados(), y desde el
Bloque 41 modelo_activo(), en sus tres valores. Cada prueba fija sus
variables con monkeypatch, así que da lo mismo si el equipo tiene la
clave o no.

La lección 2 del Bloque 41 pide test_respaldo.py, con pruebas del
respaldo y de su activación. Aquí no hay respaldo, así que esas pruebas
no tienen qué probar. El contrato de ModeloSimulado ya se prueba en
test_modelo.py desde el Bloque 40.
"""

from servicio import config


def sin(monkeypatch, *nombres):
    for nombre in nombres:
        monkeypatch.delenv(nombre, raising=False)


def test_entorno_por_omision_es_desarrollo(monkeypatch):
    sin(monkeypatch, "ENTORNO")
    assert config.entorno() == "desarrollo"


def test_entorno_toma_el_valor_de_la_variable(monkeypatch):
    monkeypatch.setenv("ENTORNO", "produccion")
    assert config.entorno() == "produccion"


def test_con_clave_y_modelo_esta_configurado(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "clave-falsa")
    monkeypatch.setenv("AI_MODEL", "modelo-de-prueba")
    assert config.modelo_configurado() is True


def test_sin_clave_no_esta_configurado(monkeypatch):
    sin(monkeypatch, "GEMINI_API_KEY")
    monkeypatch.setenv("AI_MODEL", "modelo-de-prueba")
    assert config.modelo_configurado() is False


def test_sin_modelo_no_esta_configurado(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "clave-falsa")
    sin(monkeypatch, "AI_MODEL")
    assert config.modelo_configurado() is False


def test_clave_vacia_cuenta_como_ausente(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "")
    monkeypatch.setenv("AI_MODEL", "modelo-de-prueba")
    assert config.modelo_configurado() is False


def test_contrato_devuelve_un_booleano_y_nunca_la_clave(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "clave-falsa-123")
    monkeypatch.setenv("AI_MODEL", "modelo-de-prueba")
    resultado = config.modelo_configurado()
    assert isinstance(resultado, bool)
    assert "clave-falsa-123" not in repr(resultado)
    assert isinstance(config.entorno(), str)


def test_datos_simulados_con_la_variable_en_1(monkeypatch):
    monkeypatch.setenv("DATOS_SIMULADOS", "1")
    assert config.datos_simulados() is True


def test_sin_la_variable_en_1_no_hay_datos_simulados(monkeypatch):
    sin(monkeypatch, "DATOS_SIMULADOS")
    assert config.datos_simulados() is False
    monkeypatch.setenv("DATOS_SIMULADOS", "0")
    assert config.datos_simulados() is False


def test_modelo_activo_simulado_aunque_haya_clave(monkeypatch):
    monkeypatch.setenv("DATOS_SIMULADOS", "1")
    monkeypatch.setenv("GEMINI_API_KEY", "clave-falsa")
    monkeypatch.setenv("AI_MODEL", "modelo-de-prueba")
    assert config.modelo_activo() == "simulado"


def test_modelo_activo_real_con_clave_y_modelo(monkeypatch):
    sin(monkeypatch, "DATOS_SIMULADOS")
    monkeypatch.setenv("GEMINI_API_KEY", "clave-falsa")
    monkeypatch.setenv("AI_MODEL", "modelo-de-prueba")
    assert config.modelo_activo() == "real"


def test_modelo_activo_ninguno_sin_clave(monkeypatch):
    sin(monkeypatch, "DATOS_SIMULADOS", "GEMINI_API_KEY")
    monkeypatch.setenv("AI_MODEL", "modelo-de-prueba")
    assert config.modelo_activo() == "ninguno"
