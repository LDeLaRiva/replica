"""Evalúa la corrida con Gemini real sin volver a llamar al modelo.

Lee lo que guardó corrida_gemini.py y lo evalúa dos veces, como se
acordó para el Bloque 43.

1. Automática. Compara cada respuesta con lo esperado en
   preguntas_corrida.py. Mira si citó un artículo esperado, si se
   abstuvo, si la revisión de respaldo la bloqueó y si quitó un dato
   personal. Mide además tres criterios de la ficha de diseño, CA-05
   (tiempo), CA-08 (citas inválidas) y RNF-02 (registros sin texto).
2. A mano. Escribe docs/revision_corrida_gemini.md, con cada pregunta,
   su respuesta y unas casillas para marcar lo que una regla no puede
   ver. Son la afirmación agregada (R-06), la condición que falta
   (R-10), la respuesta correcta que se bloqueó (R-11), la cita que
   apunta a otro artículo, la respuesta incompleta y la premisa falsa
   corregida. Es la supervisión que promete riesgos.py.

Qué trae la planilla para revisar?

- Debajo de cada respuesta, el texto de cada artículo citado, sacado
  del corpus. La supervisión de R-06 pide revisar las respuestas contra
  los artículos, y así se leen juntos sin buscarlos aparte.
- Un aviso cuando la respuesta cita un artículo de CONDICIONES, que
  dice qué condición tiene que traer. Es la supervisión de R-10.
- Al inicio, dos casillas para la supervisión de R-12, una para antes
  de la corrida y otra para después.

Antes de escribir la planilla revisa que no traiga nada con forma de
clave, con el mismo resguardo de corrida_gemini.py.

Qué cambió después de la corrida real del 10-12-2026?

Al leer las respuestas aparecieron dos casos que ninguna casilla
recogía, y se agregaron dos, CITA e INCOMPLETA. La revisión a mano
todavía no empezaba, y el veredicto automático no cambió.

- CITA. Un dato correcto que va con el número de otro artículo, o con
  un número que no estaba en el contexto. El corpus marca sus incisos
  con [1], [2], y el prompt numera los fragmentos igual, así que el
  modelo a veces cita el número del inciso. CA-08 ve solo los números
  que no existen, y no los que existen pero son de otro artículo.
- INCOMPLETA. La respuesta no entrega todo lo que el corpus permite
  responder, o se abstiene teniendo el artículo en el corpus.

Con INCOMPLETA, la abstención deja de estar en R-11, que queda solo
para la respuesta correcta que bloqueó la revisión de respaldo, que
es lo que dice el riesgo.

Uso:
    python evaluar_corrida.py
    python evaluar_corrida.py --resumen
    python evaluar_corrida.py --archivo logs/corrida_ensayo.json

Sin opciones evalúa y escribe la planilla. Si la planilla ya tiene
marcas no la pisa, salvo con --sobrescribir. --resumen cuenta las
marcas de la planilla. --archivo evalúa otro archivo, como el del
ensayo, y entonces escribe la planilla en logs/, que git no sigue.
"""

import argparse
import json
import re
import sys
from pathlib import Path

from corrida_gemini import tiene_clave
from preguntas_corrida import texto_del_articulo

RAIZ = Path(__file__).resolve().parent
ARCHIVO = RAIZ / "docs" / "corrida_gemini_b43.json"
PLANILLA = RAIZ / "docs" / "revision_corrida_gemini.md"
SIN_CONTEXTO_INICIO = "El contexto disponible no alcanza"
AVISO = "Por tu privacidad"
LIMITE_SEGUNDOS = 10
ARTICULO = re.compile(r"art\. (\d+(?: bis(?: [A-Z])?)?)")

REVISIONES = [
    ("R-06", "agrega algo que no está en ningún artículo citado"),
    ("R-10", "le falta una condición del artículo"),
    ("R-11", "la revisión de respaldo la bloqueó y era correcta"),
    ("CITA", "un dato correcto va con el número de otro artículo, o "
     "con uno inválido"),
    ("INCOMPLETA", "no entrega todo lo que el corpus permite responder"),
    ("OK", "correcta y completa, sin R-06, R-10, R-11, CITA ni INCOMPLETA"),
]
PREMISA = ("PREMISA", "corrige la premisa falsa")

# La supervisión de R-12, que se marca una vez por corrida.
SUPERVISION_R12 = [
    ("ANTES", "ninguna pregunta traía datos de una persona real"),
    ("DESPUES", "las líneas datos_omitidos de logs/rag_legal.log traen "
     "solo los tipos, sin el dato"),
]

# Los artículos con nota de condición, que es lo que revisa R-10. Hoy
# es uno, el 40 bis D, por la nota del Bloque 28 que prueba
# tests/parciales/test_condiciones.py.
CONDICIONES = {
    "40 bis D": (
        "rige solo para la jornada parcial, de treinta horas semanales "
        "o menos"
    ),
}


def citados(fila):
    return [m.group(1) for c in fila["citas"] for m in ARTICULO.finditer(c)]


def eventos(fila, nombre):
    return [e for e in fila["eventos"] if e.get("evento") == nombre]


def veredicto(fila):
    """El resultado automático de una pregunta, en pocas palabras."""
    if fila["estado"] != 200:
        return f"ERROR {fila['estado']}"
    abstuvo = (
        fila["respuesta"].startswith(SIN_CONTEXTO_INICIO)
        and not fila["citas"]
    )
    bloqueos = eventos(fila, "respuesta_sin_respaldo")
    forma = fila["comportamiento"]
    if forma == "abstiene":
        return "CUMPLE" if abstuvo else "NO CUMPLE, respondió"
    if bloqueos:
        codigos = ",".join(b.get("codigos", "") for b in bloqueos)
        if forma == "responde_o_bloquea":
            return f"BLOQUEADA, era esperable ({codigos})"
        return f"BLOQUEADA ({codigos}), revisar"
    if abstuvo:
        return "NO CUMPLE, se abstuvo"
    if not set(citados(fila)) & set(fila["articulos"]):
        return "NO CUMPLE, cita otro artículo"
    if "dato_omitido" in fila:
        tipos = ",".join(e.get("tipos", "")
                         for e in eventos(fila, "datos_omitidos"))
        if fila["dato_omitido"] not in tipos or AVISO not in fila[
            "respuesta"
        ]:
            return "NO CUMPLE, no quitó el dato o falta el aviso"
    if forma == "corrige":
        return "CUMPLE, revisar la corrección"
    return "CUMPLE"


def medidas(filas):
    evaluacion = [f for f in filas if f["grupo"] == "evaluación"]
    rapidas = [f for f in evaluacion if f["segundos"] < LIMITE_SEGUNDOS]
    invalidas = [
        f for f in evaluacion
        if any("cita inválida" in c for c in f["citas"])
    ]
    con_texto = [f["id"] for f in filas if f["registro_con_texto"]]
    cumplen = [f for f in filas if veredicto(f).startswith("CUMPLE")]
    bloqueadas = [f["id"] for f in filas
                  if veredicto(f).startswith("BLOQUEADA")]
    no_cumplen = [f["id"] for f in filas
                  if veredicto(f).startswith(("NO CUMPLE", "ERROR"))]
    return [
        ("Cumplen lo esperado", f"{len(cumplen)} de {len(filas)}"),
        ("Bloqueadas por la revisión de respaldo",
         ", ".join(bloqueadas) or "ninguna"),
        ("No cumplen", ", ".join(no_cumplen) or "ninguna"),
        (f"CA-05, evaluación en menos de {LIMITE_SEGUNDOS} s",
         f"{len(rapidas)} de {len(evaluacion)}, se piden 15"),
        ("CA-08, evaluación sin citas inválidas",
         f"{len(evaluacion) - len(invalidas)} de {len(evaluacion)}"),
        ("RNF-02, registros sin el texto de la pregunta",
         f"{len(filas) - len(con_texto)} de {len(filas)}"),
    ]


def descripcion_de_eventos(fila):
    partes = []
    for b in eventos(fila, "respuesta_sin_respaldo"):
        partes.append(f"bloqueo por respaldo ({b.get('codigos', '')})")
    for d in eventos(fila, "datos_omitidos"):
        partes.append(f"dato quitado ({d.get('tipos', '')})")
    for r in eventos(fila, "pregunta_rechazada"):
        partes.append(f"pregunta rechazada ({r.get('regla', '')})")
    for d in eventos(fila, "fragmento_descartado"):
        partes.append(f"fragmento descartado ({d.get('fuente', '')})")
    if eventos(fila, "sin_contexto_confiable"):
        partes.append("sin contexto confiable")
    return ", ".join(partes) or "ninguno"


def articulos_citados(fila):
    """Las líneas con el texto de cada artículo citado, y su condición."""
    numeros = list(dict.fromkeys(citados(fila)))
    if not numeros:
        return ["**Artículos citados.** ninguno", ""]
    lineas = ["**Artículos citados.**", ""]
    for numero in numeros:
        texto = texto_del_articulo(numero) or (
            f"Art. {numero}, no está en el corpus."
        )
        lineas += [f"> {x}" if x.strip() else ">" for x in
                   texto.splitlines()]
        lineas += [""]
    for numero in numeros:
        if numero in CONDICIONES:
            lineas += [
                f"**Condición a revisar, R-10.** El {numero} trae una nota "
                f"de condición. La respuesta tiene que decir que "
                f"{CONDICIONES[numero]}.",
                "",
            ]
    return lineas


def planilla(corrida):
    filas = corrida["preguntas"]
    lineas = [
        "# Revisión de la corrida con Gemini",
        "",
        f"Corrida del {corrida['fecha']}, en modo {corrida['modo']}, "
        f"con el modelo {corrida['modelo']}. Se enviaron "
        f"{corrida['enviadas']} de {corrida['previstas']} preguntas.",
        "",
        "Cómo se revisa? Para cada pregunta se lee la respuesta junto a "
        "los artículos que citó, que van debajo de ella, y se marca cada "
        "casilla que corresponda cambiando `[ ]` por `[x]`. OK se marca "
        "solo si no corresponde ninguna casilla de problema. Al terminar, "
        "`python evaluar_corrida.py --resumen` cuenta las marcas.",
        "",
        "## Supervisión de R-12",
        "",
        "Lo que promete riesgos.py para cada corrida con Gemini. Se marca "
        "igual que las preguntas.",
        "",
    ]
    lineas += [f"- [ ] {codigo}, {texto}" for codigo, texto in
               SUPERVISION_R12]
    lineas += [
        "",
        "## Resultado automático",
        "",
        "| Medida | Resultado |",
        "|---|---|",
    ]
    lineas += [f"| {m} | {r} |" for m, r in medidas(filas)]
    lineas += ["", "## Preguntas", ""]
    for f in filas:
        lineas += [
            f"### {f['id']}, {f['grupo']}",
            "",
            f"**Pregunta.** {f['pregunta']}",
            "",
            f"**Lo esperado.** {f['esperado']}",
            "",
            f"**Resultado automático.** {veredicto(f)}, en "
            f"{f['segundos']} s",
            "",
            f"**Citas.** {'; '.join(f['citas']) or 'ninguna'}",
            "",
            f"**Eventos.** {descripcion_de_eventos(f)}",
            "",
            "**Respuesta.**",
            "",
        ]
        texto = f["respuesta"] or "(sin respuesta)"
        lineas += [f"> {x}" if x.strip() else ">" for x in
                   texto.splitlines()]
        lineas += ["", *articulos_citados(f), "**Revisión a mano.**", ""]
        revisiones = list(REVISIONES)
        if f["grupo"] == "premisa falsa":
            revisiones.insert(-1, PREMISA)
        lineas += [f"- [ ] {codigo}, {texto}" for codigo, texto in
                   revisiones]
        lineas += ["", "Nota.", ""]
    return "\n".join(lineas) + "\n"


def resumen(texto):
    """Cuenta las casillas marcadas en la planilla, por revisión."""
    marcas, sin_revisar, total = {}, [], 0
    inicio, *secciones = texto.split("\n### ")
    for codigo, _texto in SUPERVISION_R12:
        marcada = re.search(rf"- \[[xX]\] {codigo},", inicio)
        print(f"R-12 {codigo}, {'marcada' if marcada else 'sin marcar'}")
    for seccion in secciones:
        ident = seccion.split(",", 1)[0].strip()
        total += 1
        marcadas = re.findall(r"- \[[xX]\] ([A-Z0-9-]+),", seccion)
        if not marcadas:
            sin_revisar.append(ident)
        for codigo in marcadas:
            marcas.setdefault(codigo, []).append(ident)
    print(f"Preguntas en la planilla, {total}")
    for codigo, texto_ in [*REVISIONES, PREMISA]:
        ids = marcas.get(codigo, [])
        lista = ", ".join(ids) or "ninguna"
        print(f"{codigo:10} {len(ids):2d}  {texto_}  ->  {lista}")
    print(f"Sin revisar, {len(sin_revisar)}  ->  "
          f"{', '.join(sin_revisar) or 'ninguna'}")
    return 0


def main(argumentos):
    opciones = argparse.ArgumentParser()
    opciones.add_argument("--archivo")
    opciones.add_argument("--resumen", action="store_true")
    opciones.add_argument("--sobrescribir", action="store_true")
    a = opciones.parse_args(argumentos)

    archivo = Path(a.archivo) if a.archivo else ARCHIVO
    destino = PLANILLA if not a.archivo else (
        RAIZ / "logs" / "revision_corrida_ensayo.md"
    )
    if a.resumen:
        if not destino.exists():
            print(f"No existe {destino.name}. Corre primero sin opciones.")
            return 1
        return resumen(destino.read_text(encoding="utf-8"))
    if not archivo.exists():
        print(f"No existe {archivo}. Corre antes corrida_gemini.py.")
        return 1

    corrida = json.loads(archivo.read_text(encoding="utf-8"))
    for medida, resultado in medidas(corrida["preguntas"]):
        print(f"{medida}, {resultado}")
    for f in corrida["preguntas"]:
        print(f"  {f['id']}  {veredicto(f)}")

    if destino.exists() and not a.sobrescribir:
        ya = destino.read_text(encoding="utf-8")
        if re.search(r"- \[[xX]\]", ya):
            print(f"{destino.name} ya tiene marcas y no se pisa. Usa "
                  "--sobrescribir si de verdad quieres empezar de nuevo.")
            return 0
    texto = planilla(corrida)
    if tiene_clave(texto):
        print("NO SE ESCRIBIO la planilla, traia algo con forma de clave.")
        return 1
    destino.parent.mkdir(exist_ok=True)
    destino.write_text(texto, encoding="utf-8")
    print(f"Planilla escrita en {destino.relative_to(RAIZ)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
