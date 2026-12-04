"""Verificación de la composición completa (Bloque 38).

Hace siete comprobaciones, de STK-1 a STK-7. compose.yaml es válido,
los servicios arrancan y quedan sanos, la API responde, la interfaz
llega a la API por la red interna, la tabla de casos pasa contra la API
publicada y, al terminar, no queda ningún contenedor del proyecto.
Siempre apaga la solución al final, aunque algo falle.

Se corre desde la raíz del proyecto, con Docker Desktop abierto y los
puertos 8000 y 8080 libres, con `python verificar_stack.py`. Necesita
httpx2, que se instala con requirements-dev.txt.

Consume API cuando el .env tiene la clave. STK-5 hace una consulta a
través de la interfaz, y STK-6 corre V-01 y V-02, cada una con una
generación y un embedding. Si el volumen vectorstore está vacío, la
primera consulta suma los embeddings del índice.

Por qué vive en la raíz?

La actividad lo corre por su nombre desde la raíz, y el script importa
casos.py, que está ahí.

Qué cambia respecto del script de la lección?

Son tres cosas. PREGUNTA es la consulta de CA-01 y no la del ejemplo de
soporte. STK-5 busca "citas" en la respuesta, que es el campo de las
fuentes en esta API, y no "fuentes". Y STK-5 y STK-6 esperan hasta 30
segundos, y no 5 y 10, por la misma razón que la interfaz. La primera
consulta construye el índice antes de llamar a Gemini.

Qué pasa sin clave?

La lección de composición deja la clave vacía, porque su servicio de
ejemplo responde sin modelo. Este responde con Gemini, así que sin
clave fallan STK-5 y STK-6. La consulta válida recibe 500, y uvicorn
cierra la conexión después de ese error, así que el caso siguiente falla
con un error de conexión. En la prueba sin clave fue RemoteProtocolError,
porque el servidor se desconectó sin responder. Sin clave, el resultado
esperado es 5 de 7.
Con la clave en el .env, que es como la actividad pide comprobar la
solución, el resultado esperado es 7 de 7.
"""

import json
import subprocess
import sys

import httpx2

from casos import CASOS, ejecutar_caso

API = "http://127.0.0.1:8000"
INTERFAZ = "http://127.0.0.1:8080"
PREGUNTA = "¿cómo se calcula la indemnización por años de servicio?"
ESPERA = 30


def compose(*args):
    r = subprocess.run(
        ["docker", "compose", *args], capture_output=True, text=True
    )
    return r.returncode, (r.stdout + r.stderr).strip()


def ultima_linea(texto):
    lineas = [ln for ln in texto.splitlines() if ln.strip()]
    return lineas[-1][:150] if lineas else "sin mensaje"


def configuracion_valida():
    codigo, texto = compose("config", "--quiet")
    if codigo != 0:
        return False, ultima_linea(texto)
    return True, "compose.yaml es valido"


def arranca():
    codigo, texto = compose(
        "up", "-d", "--build", "--wait", "--wait-timeout", "120"
    )
    if codigo != 0:
        return False, ultima_linea(texto)
    return True, "docker compose up --wait termino sin errores"


def servicios_sanos():
    _, texto = compose("ps", "--format", "json")
    filas = [json.loads(ln) for ln in texto.splitlines() if ln]
    estados = {f["Service"]: f["Health"] or f["State"] for f in filas}
    ok = bool(estados) and set(estados.values()) == {"healthy"}
    return ok, f"servicios: {estados}"


def api_responde():
    r = httpx2.get(API + "/salud", timeout=5)
    return r.status_code == 200, f"GET {API}/salud -> {r.json()}"


def interfaz_llega_a_api():
    r = httpx2.get(
        INTERFAZ + "/preguntar", params={"texto": PREGUNTA}, timeout=ESPERA
    )
    ok = r.status_code == 200 and "citas" in r.json()
    return ok, f"estado {r.status_code}: {r.text[:60]}"


def casos_pasan():
    with httpx2.Client(base_url=API, timeout=ESPERA) as cliente:
        resultados = [ejecutar_caso(cliente, c) for c in CASOS]
    bien = sum(1 for ok, _, _ in resultados if ok)
    return bien == len(CASOS), f"{bien} de {len(CASOS)} casos en la API"


def baja_limpia():
    compose("down")
    _, restantes = compose("ps", "-q")
    return restantes == "", "no queda ningun contenedor del proyecto"


COMPROBACIONES = [
    ("STK-1", "compose.yaml valido", configuracion_valida),
    ("STK-2", "los servicios arrancan", arranca),
    ("STK-3", "todos los servicios sanos", servicios_sanos),
    ("STK-4", "la API responde", api_responde),
    ("STK-5", "la interfaz llega a la API", interfaz_llega_a_api),
    ("STK-6", "la tabla de casos pasa", casos_pasan),
    ("STK-7", "se apaga sin dejar restos", baja_limpia),
]


def ejecutar():
    cumplidas = 0
    try:
        for i, (id_, descripcion, prueba) in enumerate(COMPROBACIONES):
            try:
                ok, evidencia = prueba()
            except Exception as error:
                ok, evidencia = False, f"error: {error!r}"
            estado = "PASA " if ok else "FALLA"
            print(f"{estado} {id_} {descripcion} -> {evidencia}")
            cumplidas += 1 if ok else 0
            if i <= 1 and not ok:
                break
    finally:
        compose("down")
    total = len(COMPROBACIONES)
    print(f"\n{cumplidas} de {total} comprobaciones cumplidas")
    return cumplidas == total


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
