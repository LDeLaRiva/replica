"""Ejecuta una Matriz de Pruebas y deja el resultado en un registro
(Bloque 42).

Es el ejecutor de la lección 2, ya con el main completo del Paso 7. Se
corre desde la raíz del repositorio.

    python ejecutar_matriz.py
    python ejecutar_matriz.py --escribir
    python ejecutar_matriz.py --url http://127.0.0.1:8000 --escribir

Sin --url usa la aplicación en memoria, sin servicio ni red. Con --url
le habla al servicio levantado en esa dirección.

Qué cambia respecto del ejecutor de la lección?

En memoria enciende DATOS_SIMULADOS. servicio_rag.py carga el .env al
importarse, así que sin este cambio la matriz consultaría a Gemini con
la clave. Gastaría cuota, sus respuestas cambiarían entre corridas y
fallaría sin red. La lección dice que la actividad no necesita clave.
Es el modo simulado del Bloque 40.

El cliente en memoria se abre con raise_server_exceptions=False. Sin
esa opción TestClient vuelve a lanzar el error de un 500, y ejecutar lo
anota como "sin respuesta" con estado 0, igual que si el servicio
estuviera apagado. Con ella un 500 llega como 500 y MAT-6 lo ve.

Lo esperado se sigue llamando "fuentes", como en la plataforma, y se
compara con el campo "citas" de la respuesta, que es como esta API las
entrega desde el Bloque 35. ejecutar_escenarios.py hace lo mismo desde
el Bloque 40.

El registro agrega una línea Servicio, con el lugar de la corrida y el
modelo que informa /salud. RF-04 pide el contenedor, y el registro que
se entrega sale de una corrida contra el contenedor simulado. La
columna Esperado muestra también lo que no debe aparecer, que la
lección deja fuera de la fila aunque el ejecutor sí lo comprueba.

La fecha va en formato día, mes y año, como en el registro del Bloque
41. El verificador lee solo la huella.

La lección escribe valor dos veces, la del main mínimo del Paso 2 y la
del main completo del Paso 7. Aquí está una sola vez.
"""

import hashlib
import importlib
import json
import os
import sys
import time
from datetime import date
from pathlib import Path

CLASIFICACIONES = ("defecto", "expectativa", "limitacion", "entorno")


def cargar(nombre="matriz_pruebas"):
    """Importa el modulo que define MATRIZ."""
    return importlib.import_module(nombre).MATRIZ


def registro_de(nombre):
    return Path("docs") / f"{nombre}.md"


def abrir_cliente(url=None):
    """Devuelve un cliente con .request(), en memoria o por red."""
    if url:
        import httpx2

        return httpx2.Client(base_url=url, timeout=10)
    os.environ["DATOS_SIMULADOS"] = "1"
    from fastapi.testclient import TestClient

    from servicio.main import app

    return TestClient(app, raise_server_exceptions=False)


def motivos_de_falla(esperado, respuesta):
    """Devuelve por que no se cumple lo esperado (vacia: cumple)."""
    motivos = []
    if respuesta.status_code != esperado["estado"]:
        motivos.append(
            f"estado {respuesta.status_code}, "
            f"se esperaba {esperado['estado']}"
        )
    for texto in esperado.get("contiene", []):
        if texto not in respuesta.text:
            motivos.append(f"falta {texto!r}")
    for texto in esperado.get("no_contiene", []):
        if texto in respuesta.text:
            motivos.append(f"no debia aparecer {texto!r}")
    if "fuentes" in esperado:
        try:
            fuentes = respuesta.json().get("citas")
        except ValueError:
            fuentes = None
        if fuentes != esperado["fuentes"]:
            motivos.append(
                f"fuentes {fuentes}, "
                f"se esperaba {esperado['fuentes']}"
            )
    return motivos


def ejecutar(cliente, matriz):
    """Ejecuta cada escenario y devuelve su resultado."""
    resultados = []
    for e in matriz:
        p = e["peticion"]
        inicio = time.perf_counter()
        try:
            r = cliente.request(
                p["metodo"], p["ruta"], json=p.get("json")
            )
            motivos = motivos_de_falla(e["esperado"], r)
            estado = r.status_code
        except Exception as error:  # fallo el entorno, no el servicio
            motivos = [f"sin respuesta: {type(error).__name__}"]
            estado = 0
        ms = round((time.perf_counter() - inicio) * 1000)
        resultados.append(
            {
                "id": e["id"],
                "tipo": e["tipo"],
                "estado": estado,
                "ms": ms,
                "resultado": "PASA" if not motivos else "FALLA",
                "motivos": motivos,
                "hallazgo": e.get("hallazgo"),
            }
        )
    return resultados


def huella(matriz):
    """Identifica la matriz: cambia si cambia cualquier escenario."""
    texto = json.dumps(matriz, sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(texto.encode()).hexdigest()[:12]


def resumen(resultados):
    pasan = sum(1 for r in resultados if r["resultado"] == "PASA")
    return pasan, len(resultados)


def imprimir(resultados):
    for r in resultados:
        print(
            f"{r['resultado']:5} {r['id']} {r['tipo']:8} "
            f"{r['estado']:3} {r['ms']:4} ms"
        )
        for motivo in r["motivos"]:
            print(f"      -> {motivo}")
    pasan, total = resumen(resultados)
    print(f"\nEscenarios: {pasan} de {total} cumplidos")


def describir_peticion(p):
    cuerpo = ""
    if "json" in p:
        cuerpo = " " + json.dumps(p["json"], ensure_ascii=False)
    texto = f"{p['metodo']} {p['ruta']}{cuerpo}"
    return texto if len(texto) <= 60 else texto[:57] + "..."


def describir_esperado(e):
    partes = [str(e["estado"])]
    for texto in e.get("contiene", []):
        partes.append(f"contiene {texto!r}")
    for texto in e.get("no_contiene", []):
        partes.append(f"no contiene {texto!r}")
    if "fuentes" in e:
        partes.append(f"fuentes {e['fuentes']}")
    return "; ".join(partes)


def describir_servicio(cliente, url=None):
    """Dice donde corrio la matriz y que modelo informa /salud."""
    try:
        datos = cliente.request("GET", "/salud").json()
        modelo = datos.get("modelo_activo") or "desconocido"
    except Exception:  # el registro se escribe igual
        modelo = "desconocido"
    return f"{url or 'en memoria'}, modelo {modelo}"


def escribir_registro(resultados, matriz, ruta, servicio="en memoria"):
    pasan, total = resumen(resultados)
    por_id = {e["id"]: e for e in matriz}
    lineas = [
        "# Matriz de Pruebas",
        "",
        f"Fecha: {date.today():%d-%m-%Y}",
        f"Servicio: {servicio}",
        f"Huella de la matriz: {huella(matriz)}",
        f"Escenarios: {pasan} de {total} cumplidos",
        "",
        "| ID | Tipo | Escenario | Peticion | Esperado | Cubre "
        "| Resultado | Hallazgo |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in resultados:
        e = por_id[r["id"]]
        h = r["hallazgo"]
        hallazgo = ""
        if h:
            hallazgo = f"{h['clasificacion']}: {h['decision']}"
        lineas.append(
            f"| {r['id']} | {r['tipo']} | {e['escenario']} "
            f"| `{describir_peticion(e['peticion'])}` "
            f"| {describir_esperado(e['esperado'])} "
            f"| {', '.join(e['cubre'])} "
            f"| {r['resultado']} | {hallazgo} |"
        )
    ruta.parent.mkdir(exist_ok=True)
    ruta.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def valor(argumentos, opcion, por_omision=None):
    if opcion in argumentos:
        return argumentos[argumentos.index(opcion) + 1]
    return por_omision


def main(argumentos):
    nombre = valor(argumentos, "--matriz", "matriz_pruebas")
    url = valor(argumentos, "--url")
    matriz = cargar(nombre)
    cliente = abrir_cliente(url)
    resultados = ejecutar(cliente, matriz)
    imprimir(resultados)
    if "--escribir" in argumentos:
        ruta = registro_de(nombre)
        servicio = describir_servicio(cliente, url)
        escribir_registro(resultados, matriz, ruta, servicio)
        print(f"Registro escrito en {ruta}")
    pasan, total = resumen(resultados)
    return 0 if pasan == total else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
