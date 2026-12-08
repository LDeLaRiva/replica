"""Verificación del contenedor en ejecución (Bloques 37, 38 y 41).

Arranca un contenedor de la imagen en el puerto 8099, hace seis
comprobaciones y lo elimina al terminar, también si algo falla. La
imagen existe, el contenedor responde en /salud, el proceso no corre
como administrador, /app no trae .env ni .git, la tabla de casos de
casos.py pasa contra el contenedor, y Docker lo declara sano.

Se corre desde la raíz del proyecto, con Docker Desktop abierto, con
`python verificar_imagen.py asistente-laboral/api:0.4.0`. Sin argumento
usa ese mismo nombre.

No consume API. El contenedor arranca sin la clave de Gemini, así que
ninguna comprobación llega al modelo.

Necesita el puerto 8099 libre y httpx2, que se instala con
requirements-dev.txt.

Las desviaciones del código de la actividad, y por qué cada una.

Primera. El nombre de la imagen por omisión es
asistente-laboral/api:0.4.0 y no asistente-soporte:0.2, que es el del
ejemplo. Es el mismo de compose.yaml, con la versión de
servicio/main.py, y así el script funciona también sin argumento.

Segunda. IMG-5 omite los casos marcados con usa_modelo, que en
casos.py son V-01 y V-02. Esos dos llaman a Gemini y necesitan la
clave, y la actividad del Bloque 37 arranca el contenedor sin ella,
porque cómo entregársela es el tema del Bloque 38. Sin la clave
responden 500, y Uvicorn cierra la conexión después de ese error, de
modo que el caso siguiente fallaría con ReadError, que es el punto 56
de los pendientes. Es el mismo criterio de tests/test_api.py, que los
omite sin clave. La evidencia dice cuántos se omitieron, para que no
pase en silencio. En el Bloque 38 la clave llega con Compose, y los
once corren en STK-6 de verificar_stack.py. Este script sigue revisando
el contenedor sin clave, y eso también es una prueba, la de que el
servicio arranca aunque falte la clave.

Qué cambió en el Bloque 41?

Solo la versión de la imagen, que pasa a 0.4.0. Sin clave, /salud
sigue respondiendo 200, con "modelo_activo": "ninguno", así que IMG-2 e
IMG-6 se cumplen igual. Con el 503 de la lección 2, las dos fallarían.
"""

import subprocess
import sys
import time

import httpx2

from casos import CASOS, ejecutar_caso

IMAGEN = sys.argv[1] if len(sys.argv) > 1 else "asistente-laboral/api:0.4.0"
NOMBRE = "verificacion-imagen"
PUERTO = 8099
BASE = f"http://127.0.0.1:{PUERTO}"


def docker(*args):
    r = subprocess.run(
        ["docker", *args], capture_output=True, text=True
    )
    return r.returncode, (r.stdout + r.stderr).strip()


def arrancar():
    publicar = f"{PUERTO}:8000"
    docker("run", "-d", "--name", NOMBRE, "-p", publicar, IMAGEN)


def esperar(url, segundos=20):
    limite = time.time() + segundos
    while time.time() < limite:
        try:
            if httpx2.get(url, timeout=2).status_code == 200:
                return True
        except httpx2.HTTPError:
            pass
        time.sleep(0.5)
    return False


def existe_imagen():
    codigo, _ = docker("image", "inspect", IMAGEN)
    if codigo != 0:
        return False, f"no existe la imagen {IMAGEN}"
    return True, f"imagen {IMAGEN}"


def responde_salud():
    esperado = esperar(BASE + "/salud")
    return esperado, f"GET /salud en el puerto {PUERTO}"


def usuario_comun():
    _, uid = docker("exec", NOMBRE, "id", "-u")
    return uid != "0", f"uid del proceso: {uid}"


def sin_claves():
    _, listado = docker("exec", NOMBRE, "ls", "-a", "/app")
    archivos = listado.split()
    ok = ".env" not in archivos and ".git" not in archivos
    return ok, f"contenido de /app: {archivos}"


def casos_pasan():
    # Los casos que llaman al modelo quedan fuera, por la segunda
    # desviación de la cabecera.
    casos = [c for c in CASOS if not c.get("usa_modelo")]
    omitidos = len(CASOS) - len(casos)
    with httpx2.Client(base_url=BASE, timeout=10) as cliente:
        resultados = [ejecutar_caso(cliente, c) for c in casos]
    bien = sum(1 for ok, _, _ in resultados if ok)
    evidencia = f"{bien} de {len(casos)} casos"
    if omitidos:
        evidencia += f", {omitidos} omitidos porque llaman al modelo"
    return bien == len(casos), evidencia


def con_salud():
    plantilla = (
        "{{if .State.Health}}{{.State.Health.Status}}"
        "{{else}}sin healthcheck{{end}}"
    )
    for _ in range(20):
        _, estado = docker("inspect", "-f", plantilla, NOMBRE)
        if estado in ("healthy", "sin healthcheck"):
            break
        time.sleep(1)
    return estado == "healthy", f"estado de salud: {estado}"


COMPROBACIONES = [
    ("IMG-1", "la imagen existe", existe_imagen),
    ("IMG-2", "el contenedor responde en /salud", responde_salud),
    ("IMG-3", "no corre como administrador", usuario_comun),
    ("IMG-4", "sin claves ni git dentro", sin_claves),
    ("IMG-5", "la tabla de casos pasa", casos_pasan),
    ("IMG-6", "el contenedor se declara sano", con_salud),
]


def ejecutar():
    cumplidas = 0
    try:
        docker("rm", "-f", NOMBRE)
        for i, (id_, descripcion, prueba) in enumerate(COMPROBACIONES):
            if i == 1:
                arrancar()
            try:
                ok, evidencia = prueba()
            except Exception as error:
                ok, evidencia = False, f"error: {error!r}"
            estado = "PASA " if ok else "FALLA"
            print(f"{estado} {id_} {descripcion} -> {evidencia}")
            cumplidas += 1 if ok else 0
            if i == 0 and not ok:
                break
    finally:
        docker("rm", "-f", NOMBRE)
    total = len(COMPROBACIONES)
    print(f"\n{cumplidas} de {total} comprobaciones cumplidas")
    return cumplidas == total


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
