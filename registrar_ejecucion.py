"""Genera docs/registro_ejecucion.md con la evidencia de una corrida
(Bloque 41).

Es el generador de la lección 1, con el cambio del Paso 8 de la lección
2. Escribe solo la zona automática, entre
AUTO:INICIO y AUTO:FIN, y conserva lo que haya fuera de ella. Se niega
a escribir si la solución no responde o si el texto tiene forma de
secreto.

Se corre desde la raíz, con la solución levantada en modo simulado.

    python registrar_ejecucion.py

Los escenarios no consumen API, porque van por el modo simulado. Desde
el Bloque 43 las pruebas del Gate 1 no necesitan el .env. Con el .env
en su lugar, la suite corre también las tres pruebas que llaman a
Gemini, y esas sí consumen API.

Qué cambia respecto del generador de la lección?

COMPONENTES describe las piezas de REPLICA, sin los datos de pedidos
del ejemplo. El aviso de main nombra el comando con
compose.simulado.yaml, como verificar_ejecucion.py. Y la fecha va en
formato día, mes y año, el que se usa en Chile, aunque sigue en UTC
como en la lección.

Qué cambió en la lección 2?

El modo ya no se escribe a mano. modelo_activo() se lo pregunta a
/salud, como en el Paso 8. La lección agrega solo la fila del modelo.
Aquí se agregan dos, la búsqueda y el modelo, porque en REPLICA la
búsqueda también cambia con el modo. Con Gemini usa el índice con sus
embeddings, y en modo simulado busca por palabras clave. Los detalles
no tienen "respaldo", porque este proyecto no tiene ese componente.

Por qué se confirma antes de correrlo?

commit_del_codigo cuenta como cambio cualquier archivo sin confirmar,
salvo el propio registro. Si este archivo sigue sin commit, el registro
dice "con cambios sin confirmar". Las salidas de la lección no lo
muestran, pero su mismo código lo haría.
"""

import datetime
import json
import platform
import re
import subprocess
import sys
from pathlib import Path

import httpx2

import ejecutar_escenarios as ee
from buscar_secretos import ASIGNACION, CLAVE_GOOGLE
from escenarios import ESCENARIOS

REGISTRO = Path("docs/registro_ejecucion.md")
BITACORA = Path("docs/bitacora_ajustes.md")
INICIO = "<!-- AUTO:INICIO -->"
FIN = "<!-- AUTO:FIN -->"
LEVANTAR = (
    "docker compose -f compose.yaml -f compose.simulado.yaml up -d"
)

# Lo declaras tú. La búsqueda y el modelo los dice /salud.
COMPONENTES = [
    (
        "Interfaz web",
        "real",
        "contenedor asistente-laboral/interfaz",
    ),
    ("API", "real", "contenedor asistente-laboral/api"),
    (
        "Corpus legal",
        "real",
        "once artículos del Código del Trabajo",
    ),
]

DETALLE_BUSQUEDA = {
    "simulado": "palabras clave (recuperar_simulado en cadena.py)",
    "real": "índice con embeddings de Gemini",
    "ninguno": "sin clave no hay embeddings para buscar",
}

DETALLE_MODELO = {
    "simulado": "ModeloSimulado, sin red ni clave",
    "real": "modelo real de Gemini",
    "ninguno": "ningún modelo disponible",
}

PARTE_MANUAL = """## Qué se observó

[COMPLETAR] Lo que viste al ejecutar y que las cifras no dicen.

## Qué no se probó

[COMPLETAR] Lo que esta ejecución no demuestra, en una o dos frases.

## Siguiente paso

[COMPLETAR] Una sola acción concreta para la próxima iteración.
"""


def comando(*args):
    r = subprocess.run(args, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()


def commit_del_codigo():
    codigo, hash_corto = comando(
        "git", "rev-parse", "--short", "HEAD"
    )
    if codigo != 0:
        return "sin repositorio git"
    _, cambios = comando(
        "git", "status", "--porcelain", "--", ".", f":!{REGISTRO}"
    )
    estado = (
        "con cambios sin confirmar" if cambios else "sin cambios"
    )
    return f"{hash_corto} ({estado})"


def imagenes():
    _, texto = comando(
        "docker", "compose", "ps", "--format", "json"
    )
    filas = [json.loads(ln) for ln in texto.splitlines() if ln]
    return ", ".join(
        f"{f['Image']} ({f['Health'] or f['State']})" for f in filas
    )


def pruebas():
    _, texto = comando(sys.executable, "-m", "pytest", "-q")
    pasan = re.search(r"(\d+) passed", texto)
    fallan = re.search(r"(\d+) failed", texto)
    return (
        int(pasan.group(1)) if pasan else 0,
        int(fallan.group(1)) if fallan else 0,
    )


def modelo_activo():
    """Pregunta a la API qué modelo atiende, en vez de suponerlo."""
    try:
        datos = httpx2.get(
            ee.DESTINOS["api"] + "/salud", timeout=5
        ).json()
    except (httpx2.HTTPError, ValueError):
        return "desconocido"
    return datos.get("modelo_activo", "desconocido")


def iteraciones():
    if not BITACORA.exists():
        return 0, 0
    filas = [
        ln
        for ln in BITACORA.read_text(encoding="utf-8").splitlines()
        if ln.startswith("| ") and ln[2].isdigit()
    ]
    conservadas = sum(1 for ln in filas if "| conservar |" in ln)
    return len(filas), conservadas


def zona_automatica():
    resultados = ee.correr("interfaz")
    cumplidos = sum(1 for r in resultados if not r["motivos"])
    pasan, fallan = pruebas()
    hechas, conservadas = iteraciones()
    ahora = datetime.datetime.now(datetime.timezone.utc)
    lineas = [
        "## Ejecución",
        "",
        "| Campo | Valor |",
        "|---|---|",
        f"| Fecha (UTC) | {ahora:%d-%m-%Y %H:%M:%S} |",
        f"| Commit del código | {commit_del_codigo()} |",
        f"| Python | {platform.python_version()} |",
        f"| Imágenes | {imagenes()} |",
        "",
        "## Componentes",
        "",
        "| Componente | Modo | Detalle |",
        "|---|---|---|",
    ]
    modo = modelo_activo()
    filas = COMPONENTES + [
        (
            "Recuperación",
            modo,
            DETALLE_BUSQUEDA.get(modo, "no se pudo consultar"),
        ),
        (
            "Modelo",
            modo,
            DETALLE_MODELO.get(modo, "no se pudo consultar"),
        ),
    ]
    lineas += [f"| {c} | {m} | {d} |" for c, m, d in filas]
    lineas += [
        "",
        "## Resultados",
        "",
        f"- Escenarios: {cumplidos} de {len(resultados)} cumplidos "
        "(por la interfaz).",
        f"- Pruebas automáticas: {pasan} pasan, {fallan} fallan.",
        f"- Ajustes: {hechas} iteraciones, {conservadas} conservadas "
        "(ver docs/bitacora_ajustes.md).",
        "",
        "| Escenario | Categoría | Resultado |",
        "|---|---|---|",
    ]
    for r in resultados:
        veredicto = (
            "pasa" if not r["motivos"] else "; ".join(r["motivos"])
        )
        lineas.append(
            f"| {r['id']} | {r['categoria']} | {veredicto} |"
        )
    return "\n".join(lineas)


def con_forma_de_secreto(texto):
    return bool(
        CLAVE_GOOGLE.search(texto) or ASIGNACION.search(texto)
    )


def armar(zona, previo):
    if previo and INICIO in previo and FIN in previo:
        antes, _, resto = previo.partition(INICIO)
        _, _, despues = resto.partition(FIN)
        return f"{antes}{INICIO}\n{zona}\n{FIN}{despues}"
    return (
        "# Registro de ejecución\n\n"
        f"{INICIO}\n{zona}\n{FIN}\n\n{PARTE_MANUAL}"
    )


def main():
    try:
        httpx2.get(ee.DESTINOS["interfaz"] + "/salud", timeout=5)
    except httpx2.HTTPError:
        print(f"La solución no responde: ejecuta {LEVANTAR}")
        return 1
    zona = zona_automatica()
    previo = (
        REGISTRO.read_text(encoding="utf-8")
        if REGISTRO.exists()
        else ""
    )
    texto = armar(zona, previo)
    if con_forma_de_secreto(texto):
        print("El registro tiene forma de secreto: no se escribio.")
        return 1
    REGISTRO.write_text(texto, encoding="utf-8")
    print(f"Registro escrito en {REGISTRO}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
