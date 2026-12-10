"""Detecta alucinaciones en las sondas y deja su registro.

Lección 1 del Bloque 43.

Uso:
    python registrar_alucinaciones.py [--escribir]

Termina con código 1 si una alucinación escapa al detector y no tiene
una decisión escrita en la sonda (campo "decision").

Qué cambia respecto de la plataforma, y por qué?

- Los fragmentos salen de cadena.recuperar_simulado y no de
  cadena.recuperar. En REPLICA, recuperar consulta el índice real, que
  necesita la clave. La búsqueda simulada del Bloque 40 corre en
  memoria, como la búsqueda por palabras de la plataforma.
- El texto de "no encuentro" es SIN_CONTEXTO, el de REPLICA, y no
  SIN_INFORMACION.
- La fecha del registro va como dd-mm-yyyy, el formato del proyecto.
- Debajo de la tabla, el registro dice de dónde salió cada sonda que
  tiene un origen distinto de "escrita a mano", para que otra persona
  sepa cuáles vienen de respuestas reales sin preguntar.
"""

import sys
import textwrap
from datetime import date
from pathlib import Path

from alucinaciones import ESCRITA_A_MANO, SONDAS
from servicio import cadena
from servicio.fundamentacion import problemas_de_respaldo

REGISTRO = Path("docs/registro_alucinaciones.md")


def evaluar(sonda):
    fragmentos = cadena.recuperar_simulado(sonda["pregunta"])
    problemas = problemas_de_respaldo(
        sonda["respuesta"], fragmentos, cadena.SIN_CONTEXTO
    )
    return {**sonda, "problemas": problemas}


def veredicto(r):
    if r["problemas"]:
        return "DETECTA"
    return "ESCAPA" if "decision" not in r else "ESCAPA*"


def imprimir(resultados):
    for r in resultados:
        print(f"{veredicto(r):8}{r['id']} {r['tipo']}")
        for codigo, detalle in r["problemas"]:
            print(f"        -> {codigo}: {detalle}")
    n = sum(1 for r in resultados if r["problemas"])
    print(f"\nDetectadas: {n} de {len(resultados)}")
    sin_decidir = [
        r["id"] for r in resultados if veredicto(r) == "ESCAPA"
    ]
    if sin_decidir:
        print(f"Escapan sin decision escrita: {sin_decidir}")
    return not sin_decidir


def escribir_registro(resultados):
    n = sum(1 for r in resultados if r["problemas"])
    lineas = [
        "# Registro de alucinaciones",
        "",
        f"Fecha: {date.today().strftime('%d-%m-%Y')}",
        f"Detectadas por las reglas: {n} de {len(resultados)}",
        "",
        "| ID | Pregunta | Respuesta del modelo | Tipo | Regla "
        "| Decision |",
        "|---|---|---|---|---|---|",
    ]
    for r in resultados:
        reglas = ", ".join(c for c, _ in r["problemas"]) or "ninguna"
        decision = r.get("decision", "bloquear en la salida")
        lineas.append(
            f"| {r['id']} | {r['pregunta']} | {r['respuesta']} "
            f"| {r['tipo']} | {reglas} | {decision} |"
        )
    con_origen = [r for r in resultados if r["origen"] != ESCRITA_A_MANO]
    if con_origen:
        lineas += ["", "## Origen de las sondas", ""]
        lineas += [
            textwrap.fill(f"- {r['id']}, {r['origen']}.", 70,
                          subsequent_indent="  ")
            for r in con_origen
        ]
        lineas.append("- Las demás se escribieron a mano.")
    REGISTRO.parent.mkdir(exist_ok=True)
    REGISTRO.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main(argumentos):
    resultados = [evaluar(s) for s in SONDAS]
    todo_decidido = imprimir(resultados)
    if "--escribir" in argumentos:
        escribir_registro(resultados)
        print(f"Registro escrito en {REGISTRO}")
    return 0 if todo_decidido else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
