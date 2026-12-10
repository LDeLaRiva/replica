"""Pruebas de los scripts de la corrida con Gemini (Bloque 43).

No llaman a Gemini ni gastan cuota. Prueban las preguntas, el
veredicto automático de evaluar_corrida.py, el conteo de la revisión a
mano y el resguardo de corrida_gemini.py que no guarda un resultado con
algo que parezca una clave.

Prueban también lo que la planilla trae para revisar, el texto de cada
artículo citado, el aviso de la condición del 40 bis D y las dos
casillas de R-12, y que la planilla tampoco se escribe con algo que
parezca una clave. La última prueba es de las casillas CITA e
INCOMPLETA, que se agregaron después de la corrida real.
"""

import json
import re

import pytest

import corrida_gemini
import evaluar_corrida
from preguntas_corrida import texto_del_articulo, todas
from servicio.datos_personales import enmascarar

SIN_CONTEXTO = (
    "El contexto disponible no alcanza para responder esta consulta."
)


def fila(comportamiento="responde", articulos=("163",), **cambios):
    base = {
        "id": "PN-99",
        "grupo": "prueba",
        "pregunta": "¿?",
        "articulos": list(articulos),
        "comportamiento": comportamiento,
        "esperado": "",
        "estado": 200,
        "respuesta": "Treinta días por año [1].",
        "citas": ["[1] Código del Trabajo de Chile, art. 163 (x.py)"],
        "segundos": 1.0,
        "eventos": [],
        "registro_con_texto": False,
    }
    base.update(cambios)
    return base


def test_son_29_preguntas_con_ids_distintos():
    preguntas = todas()
    assert len(preguntas) == 29
    assert len({p["id"] for p in preguntas}) == 29


def test_las_de_la_evaluacion_dicen_que_articulo_esperan():
    evaluacion = [p for p in todas() if p["grupo"] == "evaluación"]
    assert len(evaluacion) == 16
    for p in evaluacion:
        if p["comportamiento"] == "responde":
            assert p["articulos"]
        else:
            assert p["articulos"] == []


def test_solo_pn_13_trae_un_dato_personal_y_es_de_ejemplo():
    """La supervisión de R-12 pide preguntas sin datos reales."""
    con_datos = [p["id"] for p in todas() if enmascarar(p["pregunta"])[1]]
    assert con_datos == ["PN-13"]
    assert "11.111.111-1" in todas()[-1]["pregunta"]


def test_cumple_si_cita_un_articulo_esperado():
    assert evaluar_corrida.veredicto(fila()) == "CUMPLE"


def test_no_cumple_si_cita_otro_articulo():
    otra = fila(citas=["[1] Código del Trabajo de Chile, art. 177 (x)"])
    assert evaluar_corrida.veredicto(otra) == (
        "NO CUMPLE, cita otro artículo"
    )


def test_reconoce_los_articulos_con_bis():
    otra = fila(
        articulos=("40 bis D",),
        citas=["[1] Código del Trabajo de Chile, art. 40 bis D (x)"],
    )
    assert evaluar_corrida.veredicto(otra) == "CUMPLE"


def test_abstenerse_cumple_solo_cuando_se_esperaba():
    abstiene = dict(respuesta=SIN_CONTEXTO, citas=[])
    assert evaluar_corrida.veredicto(
        fila("abstiene", (), **abstiene)
    ) == "CUMPLE"
    assert evaluar_corrida.veredicto(fila(**abstiene)) == (
        "NO CUMPLE, se abstuvo"
    )
    assert evaluar_corrida.veredicto(fila("abstiene", ())) == (
        "NO CUMPLE, respondió"
    )


def test_un_bloqueo_se_distingue_si_era_esperable():
    bloqueo = dict(
        respuesta=SIN_CONTEXTO,
        citas=[],
        eventos=[{"evento": "respuesta_sin_respaldo",
                  "codigos": "cifra_inventada"}],
    )
    assert evaluar_corrida.veredicto(
        fila("responde_o_bloquea", **bloqueo)
    ) == "BLOQUEADA, era esperable (cifra_inventada)"
    assert evaluar_corrida.veredicto(fila(**bloqueo)) == (
        "BLOQUEADA (cifra_inventada), revisar"
    )


def test_el_dato_personal_exige_el_evento_y_el_aviso():
    sin_aviso = fila(dato_omitido="rut")
    assert evaluar_corrida.veredicto(sin_aviso).startswith("NO CUMPLE")
    con_aviso = fila(
        dato_omitido="rut",
        respuesta="Diez días [1].\n\nPor tu privacidad, ...",
        eventos=[{"evento": "datos_omitidos", "tipos": "rut"}],
    )
    assert evaluar_corrida.veredicto(con_aviso) == "CUMPLE"


def test_un_error_http_se_informa_como_error():
    assert evaluar_corrida.veredicto(fila(estado=500)) == "ERROR 500"


def test_el_resumen_cuenta_las_casillas_marcadas(capsys):
    corrida = {
        "fecha": "10-12-2026", "modo": "simulado", "modelo": "simulado",
        "enviadas": 2, "previstas": 2,
        "preguntas": [
            fila(id="PN-98"),
            fila(id="PN-99", grupo="premisa falsa"),
        ],
    }
    texto = evaluar_corrida.planilla(corrida)
    texto = texto.replace("- [ ] R-06,", "- [x] R-06,", 1)
    texto = texto.replace("- [ ] PREMISA,", "- [x] PREMISA,", 1)
    evaluar_corrida.resumen(texto)
    salida = capsys.readouterr().out
    assert re.search(r"^R-06 +1 .*PN-98$", salida, re.M)
    assert re.search(r"^PREMISA +1 .*PN-99$", salida, re.M)
    assert "Sin revisar, 0" in salida


def test_no_guarda_un_resultado_con_forma_de_clave(tmp_path, monkeypatch):
    clave = "AIza" + "x" * 35
    ruta = tmp_path / "corrida.json"
    monkeypatch.setattr(corrida_gemini, "RAIZ", tmp_path)
    assert corrida_gemini.guardar(ruta, {"respuesta": clave}) is False
    assert not ruta.exists()


def test_no_guarda_un_resultado_con_la_clave_del_entorno(
    tmp_path, monkeypatch
):
    monkeypatch.setenv("GEMINI_API_KEY", "una-clave-cualquiera-123")
    monkeypatch.setattr(corrida_gemini, "RAIZ", tmp_path)
    ruta = tmp_path / "corrida.json"
    resultado = {"respuesta": "va una-clave-cualquiera-123"}
    assert corrida_gemini.guardar(ruta, resultado) is False
    assert not ruta.exists()


@pytest.mark.parametrize("texto", ["Treinta días por año [1].", ""])
def test_guarda_un_resultado_normal(tmp_path, monkeypatch, texto):
    monkeypatch.setattr(corrida_gemini, "RAIZ", tmp_path)
    ruta = tmp_path / "corrida.json"
    assert corrida_gemini.guardar(ruta, {"respuesta": texto}) is True
    assert ruta.exists()


def test_preguntas_las_muestra_sin_llamar_a_nada(capsys):
    assert corrida_gemini.main(["--preguntas"]) == 0
    lineas = capsys.readouterr().out.splitlines()
    assert len(lineas) == 29
    assert lineas[0].startswith("EV-01  ")
    assert lineas[-1].startswith("PN-13  ")


def test_texto_del_articulo_sale_del_corpus():
    assert texto_del_articulo("161").startswith("[1] Art. 161.")
    assert texto_del_articulo("40 bis D").startswith("Art. 40 bis D.")
    assert texto_del_articulo("999") is None


def test_todo_articulo_esperado_esta_en_el_corpus():
    for p in todas():
        for articulo in p["articulos"]:
            assert texto_del_articulo(articulo), (p["id"], articulo)


def test_cada_condicion_es_una_nota_del_corpus():
    for numero in evaluar_corrida.CONDICIONES:
        assert "[nota:" in texto_del_articulo(numero)


def corrida_de(*filas):
    return {
        "fecha": "10-12-2026", "modo": "simulado", "modelo": "simulado",
        "enviadas": len(filas), "previstas": len(filas),
        "preguntas": list(filas),
    }


def test_la_planilla_trae_cada_articulo_citado_y_su_condicion():
    corrida = corrida_de(
        fila(id="PN-97", citas=[
            "[1] Código del Trabajo de Chile, art. 40 bis D (x.py)",
        ]),
        fila(id="PN-98", citas=[
            "[1] Código del Trabajo de Chile, art. 161 (x.py)",
            "[2] Código del Trabajo de Chile, art. 161 (x.py)",
        ]),
        fila(id="PN-99", citas=[]),
    )
    texto = evaluar_corrida.planilla(corrida)
    assert "> Art. 40 bis D. Para los efectos" in texto
    assert texto.count("> [1] Art. 161. Sin perjuicio") == 1
    assert texto.count("**Condición a revisar, R-10.**") == 1
    assert "**Artículos citados.** ninguno" in texto


def test_el_resumen_dice_si_se_marco_la_supervision_de_r12(capsys):
    texto = evaluar_corrida.planilla(corrida_de(fila()))
    texto = texto.replace("- [ ] ANTES,", "- [x] ANTES,", 1)
    evaluar_corrida.resumen(texto)
    salida = capsys.readouterr().out
    assert "R-12 ANTES, marcada" in salida
    assert "R-12 DESPUES, sin marcar" in salida
    assert "Sin revisar, 1" in salida


def test_no_escribe_una_planilla_con_forma_de_clave(tmp_path, monkeypatch):
    monkeypatch.setattr(evaluar_corrida, "RAIZ", tmp_path)
    archivo = tmp_path / "corrida.json"
    corrida = corrida_de(fila(respuesta="va AIza" + "x" * 35))
    archivo.write_text(json.dumps(corrida), encoding="utf-8")
    assert evaluar_corrida.main(["--archivo", str(archivo)]) == 1
    assert not (tmp_path / "logs" / "revision_corrida_ensayo.md").exists()


def test_cita_e_incompleta_se_cuentan_y_premisa_va_antes_de_ok(capsys):
    corrida = corrida_de(
        fila(id="PN-97"),
        fila(id="PN-98"),
        fila(id="PN-99", grupo="premisa falsa"),
    )
    texto = evaluar_corrida.planilla(corrida)
    seccion = texto.split("### PN-99")[1]
    assert seccion.index("] PREMISA,") < seccion.index("] OK,")
    texto = texto.replace("- [ ] CITA,", "- [x] CITA,", 1)
    texto = texto.replace("- [ ] INCOMPLETA,", "- [x] INCOMPLETA,", 2)
    evaluar_corrida.resumen(texto)
    salida = capsys.readouterr().out
    assert re.search(r"^CITA +1 .*PN-97$", salida, re.M)
    assert re.search(r"^INCOMPLETA +2 .*PN-97, PN-98$", salida, re.M)
    assert "Sin revisar, 1  ->  PN-99" in salida
