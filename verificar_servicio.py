"""Verificación del servicio contra los criterios de la ficha (Bloque 35).

Es el verificador de la lección 3, con los criterios de la ficha del
Bloque 34 en lugar de los del ejemplo. Llama a la aplicación con el
cliente de pruebas de FastAPI, sin levantar un servidor, y corre una
comprobación por función. Las dos primeras revisan la documentación y
las otras tres son CA-01, CA-02 y CA-03.

Se corre desde la raíz del proyecto con
`python verificar_servicio.py`. Termina con 0 si se cumplen todas y
con 1 si alguna falla.

Consume API. Son tres consultas, cada una con una generación y un
embedding, y necesitan GEMINI_API_KEY y AI_MODEL en el .env. Sin
ellas, DOC-1 y DOC-2 pasan, y CA-01 a CA-03 fallan con el aviso de la
variable que falta como evidencia. Es como la lección trata una
comprobación que lanza un error.

Por qué estos tres criterios y no los once?

CA-01 a CA-03 son los del H1 y el H2, que este bloque construye. Los
otros ocho dependen de hitos que todavía no existen.

    CA-04, CA-07                 H3, el contenedor
    CA-10                        H4, la aprobación en la terminal
    CA-11                        H5, el endpoint de cálculo
    CA-05, CA-06, CA-08, CA-09   H6, las pruebas de las 16 preguntas

Por qué cada criterio hace su propia consulta?

Es como lo hace la lección. CA-02 usa la misma pregunta de CA-01, pero
cada llamada es una respuesta nueva del modelo, así que cada criterio
juzga la suya.

Por qué los textos de los criterios van escritos aquí?

La frase de abstención existe también en src/recuperacion.py, y no se
importa de ahí a propósito. CA-03 exige esa frase exacta, así que si
alguien la cambiara en el código, este verificador tiene que fallar y
no adaptarse al cambio. Lo mismo vale para los textos de CA-02.

Por qué la salida trae líneas de log?

El servicio escribe en la pantalla las líneas de log de cada consulta,
con su trace_id. Aparecen entre las líneas de PASA y FALLA, y el
resumen de comprobaciones cumplidas sale igual al final.
"""

from fastapi.testclient import TestClient

from servicio.main import app

cliente = TestClient(app)

# Los textos de los criterios, copiados de la sección 4 de la ficha.
PREGUNTA = "¿cómo se calcula la indemnización por años de servicio?"
PREGUNTA_SIN_CORPUS = "¿cuántos días de vacaciones me corresponden al año?"
ARTICULO_163 = "Código del Trabajo de Chile, art. 163"
PLAZOS = ("treinta días", "30 días")
ABSTENCION = "El contexto disponible no alcanza para responder esta consulta."


def esquema():
    return cliente.get("/openapi.json").json()


def docs_navegables():
    r = cliente.get("/docs")
    if r.status_code != 200:
        return False, f"/docs responde {r.status_code}"
    return True, f"rutas documentadas: {sorted(esquema()['paths'])}"


def campos_documentados():
    esquemas = esquema()["components"]["schemas"]
    sin = [
        f"{nombre}.{campo}"
        for nombre in ("Consulta", "Respuesta")
        for campo, datos in esquemas[nombre]["properties"].items()
        if "description" not in datos
    ]
    if sin:
        return False, f"sin descripcion: {sin}"
    return True, "todos los campos tienen descripcion"


def ca_01():
    r = cliente.post("/consultas", json={"pregunta": PREGUNTA})
    ok = r.status_code == 200 and set(r.json()) == {
        "respuesta",
        "citas",
    }
    return ok, f"estado {r.status_code}, campos {sorted(r.json())}"


def ca_02():
    r = cliente.post("/consultas", json={"pregunta": PREGUNTA})
    datos = r.json()
    cita_163 = any(ARTICULO_163 in cita for cita in datos["citas"])
    plazo = any(texto in datos["respuesta"] for texto in PLAZOS)
    return (
        cita_163 and plazo,
        f"art. 163 en citas: {cita_163}, treinta o 30 dias: {plazo}",
    )


def ca_03():
    r = cliente.post(
        "/consultas", json={"pregunta": PREGUNTA_SIN_CORPUS}
    )
    datos = r.json()
    ok = datos["respuesta"] == ABSTENCION and datos["citas"] == []
    return (
        ok,
        f"citas: {datos['citas']}, respuesta: {datos['respuesta'][:70]!r}",
    )


COMPROBACIONES = [
    ("DOC-1", "documentacion en /docs", docs_navegables),
    ("DOC-2", "campos documentados", campos_documentados),
    ("CA-01", "respuesta con respuesta y citas", ca_01),
    ("CA-02", "cita el art. 163 y dice treinta dias", ca_02),
    ("CA-03", "sin corpus, se abstiene y no cita", ca_03),
]


def ejecutar(comprobaciones):
    cumplidas = 0
    for id_, descripcion, prueba in comprobaciones:
        try:
            ok, evidencia = prueba()
        except Exception as error:
            ok = False
            evidencia = f"error: {type(error).__name__}({error})"
        estado = "PASA " if ok else "FALLA"
        print(f"{estado} {id_} {descripcion} -> {evidencia}")
        cumplidas += 1 if ok else 0
    print(
        f"\n{cumplidas} de {len(comprobaciones)} comprobaciones cumplidas"
    )
    return cumplidas == len(comprobaciones)


if __name__ == "__main__":
    raise SystemExit(0 if ejecutar(COMPROBACIONES) else 1)
