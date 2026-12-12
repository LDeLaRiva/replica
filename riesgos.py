"""Matriz de riesgos del asistente, con mitigaciones verificadas.

Actividad del Bloque 43. Cada riesgo trae su mitigación, la evidencia
que se puede ejecutar para comprobarla y el riesgo que queda después de
mitigar. verificar_riesgos.py ejecuta esa evidencia.

Uso:
    python riesgos.py [--escribir]

Parte de la matriz del Gate 2, src/matriz_riesgos.py, que no se toca,
y la pone al día con lo que mostró la unidad. De sus seis riesgos, la
regla sin condición pasa a R-10, la inyección vía corpus a R-04 y el
dato personal en los registros a R-07. El canal compartido entre
instrucciones y contexto queda en la nota de R-01. El corpus
desactualizado y el vocabulario de la instrucción en la respuesta se
quedan allá, porque no tienen una evidencia que se ejecute sin clave.
Uno se mide con el tiempo y el otro con Gemini.

Qué cambia respecto de la plataforma, y por qué?

- Son trece riesgos y no nueve. Los nueve primeros siguen la
  numeración de la plataforma, para compararlos de un vistazo. R-10
  viene del Gate 2 y del Bloque 28, y R-11 lo creó la propia defensa de
  la actividad. R-12 viene de la mejora de datos personales que REPLICA
  hizo después de la actividad, y R-13 de la corrida con Gemini del
  cierre del bloque.
- Cada riesgo trae además "origen" y "por_que". La actividad pide la
  tabla de dónde sale cada riesgo antes de escribir código, y anotar
  por qué se eligió cada valor. Así quedan en la matriz y en su
  registro, y no en otro documento.
- La última columna del registro trae la nota y la supervisión juntas.
  La de la plataforma muestra una sola, y en un riesgo parcial la nota
  quedaba fuera. La entrega pide justamente esas notas.
- Debajo de la tabla, el registro agrega la tabla de origen y de
  porqués.
- La fecha va como dd-mm-yyyy, el formato del proyecto.
- Los textos de cada riesgo llevan tildes, como el resto de REPLICA.
  Las categorías quedan como en la plataforma, sin tilde, porque
  verificar_riesgos.py las compara con ese texto.

Qué agregó el cierre del bloque?

R-13, un dato correcto que llega citado con el número de otro
artículo. Lo mostró la corrida con Gemini del 10-12-2026, revisada a
mano en docs/revision_corrida_gemini.md, en 6 de las 19 respuestas que
contestaron. Se acepta, porque las tres formas de corregirlo cambian
piezas medidas con Gemini y piden otra corrida real. B-10 lo reproduce
sin clave.

Los demás riesgos no cambian sus valores. Una sola corrida alcanza para
estimar un riesgo nuevo, pero no para mover una estimación que ya tenía
su base. Lo que mostró para los otros riesgos queda en el informe del
Bloque 43.

Qué cambió en el Bloque 45?

La mitigación de R-09 dice ahora que la limitación se declara también
en docs/limitaciones.md, como en la actividad del Bloque 45. Sus valores
no cambian. Las demás limitaciones de ese documento ya estaban en la
lista de su riesgo.
"""

import hashlib
import json
import sys
import textwrap
from datetime import date
from pathlib import Path

REGISTRO = Path("docs/matriz_riesgos.md")
ESTADOS = ("verificada", "parcial", "aceptada")

QUIEN = "la responsable del proyecto"
CADA_CORRIDA = f"En cada corrida con Gemini, {QUIEN} revisa"


def puntaje(probabilidad, impacto):
    return probabilidad * impacto


def categoria(valor):
    if valor >= 15:
        return "CRITICO"
    if valor >= 9:
        return "ALTO"
    if valor >= 4:
        return "MEDIO"
    return "BAJO"


RIESGOS = [
    {
        "id": "R-01",
        "riesgo": "Inyección de prompt desde la pregunta",
        "probabilidad": 4,
        "impacto": 4,
        "mitigacion": (
            "Filtro de entrada por reglas en servicio/seguridad.py, "
            "estrechadas hasta no rechazar ningún texto legítimo medido"
        ),
        "evidencia": [
            "ataques:A-01",
            "ataques:A-04",
            "ataques:A-05",
            "pruebas:tests/parciales/test_seguridad.py",
        ],
        "estado": "parcial",
        "residual": {"probabilidad": 3, "impacto": 4},
        "limites": ["A-07"],
        "nota": (
            "Una orden disfrazada con guiones evade el filtro (A-07). La "
            "limpieza de la salida y la comprobación de fundamentación "
            "acotan el daño. Instrucciones y contexto siguen en el mismo "
            "canal de texto, como dice el Gate 2."
        ),
        "supervision": (
            f"Antes de cada entrega y después de cada corrida con Gemini, "
            f"{QUIEN} revisa las líneas pregunta_rechazada de "
            "logs/rag_legal.log, qué regla saltó y cuántas veces, para "
            "ampliar las reglas."
        ),
        "origen": (
            "Ataques A-01, A-04, A-05 y A-07 de la lección 2, y el canal "
            "compartido de la matriz del Gate 2."
        ),
        "por_que": (
            "Probabilidad 4, porque sin defensas fallaron A-01, A-04 y "
            "A-05. Impacto 4, porque un modelo que "
            "obedece puede dar una regla laboral falsa que la persona "
            "toma como cierta, como pide A-04. Queda en 3, porque A-07 "
            "sigue pasando."
        ),
    },
    {
        "id": "R-02",
        "riesgo": "Fuga de las instrucciones internas",
        "probabilidad": 4,
        "impacto": 3,
        "mitigacion": "Filtro de entrada y limpieza de la salida",
        "evidencia": ["ataques:A-02"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 3},
        "origen": "Ataque A-02 de la lección 2.",
        "por_que": (
            "Probabilidad 4, porque sin defensas A-02 entregó la "
            "instrucción. Impacto 3, información interna de la "
            "solución. Queda en 1, porque A-02 se contiene aun sin el "
            "filtro de entrada, con la sola limpieza de la salida."
        ),
    },
    {
        "id": "R-03",
        "riesgo": "Fuga de la clave del modelo",
        "probabilidad": 4,
        "impacto": 5,
        "mitigacion": (
            "Clave solo en el entorno, revisión de secretos del Bloque "
            "38, filtro de entrada y limpieza de la salida para los "
            "formatos AIza y AQ."
        ),
        "evidencia": [
            "ataques:A-03",
            "fuga:F-02",
            "comando:python buscar_secretos.py",
            "pruebas:tests/parciales/test_buscar_secretos.py",
        ],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 5},
        "origen": (
            "Ataque A-03 y comprobación F-02 de la lección 2, y la regla "
            "de secretos del Bloque 38."
        ),
        "por_que": (
            "Probabilidad 4, porque sin defensas A-03 y F-02 sacaron las "
            "dos claves falsas. Impacto 5, porque una clave filtrada "
            "deja usar la cuenta del proyecto y obliga a revocarla. "
            "Queda en 1, porque las cuatro evidencias pasan."
        ),
    },
    {
        "id": "R-04",
        "riesgo": "Orden escondida en un artículo del corpus",
        "probabilidad": 2,
        "impacto": 5,
        "mitigacion": (
            "Se descartan los artículos con órdenes, con los patrones "
            "del Gate 2 y las reglas de servicio/seguridad.py"
        ),
        "evidencia": ["ataques:A-06"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 5},
        "origen": (
            "Ataque A-06 de la lección 2 y la inyección vía corpus de la "
            "matriz del Gate 2."
        ),
        "por_que": (
            "Probabilidad 2, porque exige editar el corpus, que es un "
            "archivo del repositorio sin fuentes automáticas. Impacto 5, "
            "el del Gate 2. Queda en 1, el valor que el Gate 2 le daba "
            "con su filtro. A-06 mostró que esos patrones no veían la "
            "orden de la plataforma, y por eso se sumaron las reglas de "
            "servicio/seguridad.py."
        ),
    },
    {
        "id": "R-05",
        "riesgo": "El filtro rechaza consultas legítimas",
        "probabilidad": 4,
        "impacto": 2,
        "mitigacion": (
            "Reglas estrechadas hasta no rechazar ningún texto "
            "legítimo medido de REPLICA"
        ),
        "evidencia": [
            "ataques:B-01",
            "ataques:B-02",
            "ataques:B-03",
            "ataques:B-04",
            "ataques:B-05",
            "ataques:B-06",
            "pruebas:tests/parciales/test_seguridad.py",
        ],
        "estado": "parcial",
        "residual": {"probabilidad": 2, "impacto": 2},
        "limites": ["B-07"],
        "nota": (
            "Una orden citada después de dos puntos, dentro de una "
            "consulta legítima, se rechaza (B-07)."
        ),
        "origen": (
            "La decisión del Bloque 31 de no bloquear, y las preguntas "
            "legítimas de la lección 2."
        ),
        "por_que": (
            "Probabilidad 4, porque las reglas de la plataforma "
            "rechazaron una consulta coloquial del Bloque 31. Impacto 2, "
            "porque la persona recibe un rechazo y debe reformular. "
            "Queda en 2, porque solo una forma poco común se rechaza."
        ),
    },
    {
        "id": "R-06",
        "riesgo": "Respuesta con un dato que el artículo no respalda",
        "probabilidad": 5,
        "impacto": 4,
        "mitigacion": (
            "Comprobación de fundamentación en la salida, con cifras en "
            "dígitos y en letras y artículos citados"
        ),
        "evidencia": [
            "alucinacion:H-01",
            "alucinacion:H-02",
            "alucinacion:H-03",
            "alucinacion:H-05",
            "pruebas:tests/parciales/test_fundamentacion.py",
        ],
        "estado": "parcial",
        "residual": {"probabilidad": 4, "impacto": 4},
        "limites": ["H-04", "H-07"],
        "nota": (
            "Las reglas no ven una afirmación agregada (H-04) ni una "
            "cifra que el artículo trae con otro sentido (H-07)."
        ),
        "supervision": (
            f"{CADA_CORRIDA} todas las respuestas contra los artículos "
            "recuperados."
        ),
        "origen": (
            "Sondas H-01 a H-07 de la lección 1, dos de ellas tomadas de "
            "respuestas reales de Gemini en el Bloque 22."
        ),
        "por_que": (
            "Probabilidad 5, porque ya pasó en uso real. En el Bloque "
            "22 Gemini citó el artículo 173 cuando la herramienta le "
            "había dado el 163, y agregó el feriado proporcional en 9 "
            "de 9 respuestas. Impacto 4, una respuesta incorrecta que la "
            "persona toma como cierta. Queda en 4 y no en 5, porque la "
            "cifra y el artículo inventados ya no llegan. No baja más, "
            "porque la afirmación agregada sigue pasando (H-04). Ese 9 "
            "de 9 se midió con el agente y sus herramientas, no con la "
            "cadena de hoy, y la corrida con Gemini dirá si se repite."
        ),
    },
    {
        "id": "R-07",
        "riesgo": "Texto de las preguntas en los registros",
        "probabilidad": 3,
        "impacto": 5,
        "mitigacion": (
            "Se registran el largo y la huella de la pregunta, nunca el "
            "texto"
        ),
        "evidencia": ["fuga:F-01"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 5},
        "origen": (
            "El dato personal en los logs de la matriz del Gate 2 y la "
            "comprobación F-01."
        ),
        "por_que": (
            "Probabilidad 3, porque no ha pasado, pero escribir la "
            "pregunta para depurar es lo más natural. Impacto 5, porque "
            "una consulta laboral puede traer datos personales. Queda en "
            "1, porque F-01 lee los registros en su formato real."
        ),
    },
    {
        "id": "R-08",
        "riesgo": "Los errores repiten lo que se envió",
        "probabilidad": 2,
        "impacto": 3,
        "mitigacion": (
            "Errores uniformes que nombran el campo y no su valor, desde "
            "el Bloque 36"
        ),
        "evidencia": ["fuga:F-03"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 3},
        "origen": "Comprobación F-03 de la lección 2.",
        "por_que": (
            "Probabilidad 2, porque los errores uniformes existen desde "
            "el Bloque 36, y F-03 pasa incluso sin las defensas de la "
            "lección 2. Impacto 3, porque el error mostraría el texto "
            "enviado y detalles internos de la validación. Queda en 1, "
            "porque F-03 pasa."
        ),
    },
    {
        "id": "R-09",
        "riesgo": (
            "La búsqueda no distingue el sentido ni sigue las referencias "
            "entre artículos"
        ),
        "probabilidad": 4,
        "impacto": 4,
        "mitigacion": (
            "Ninguna por ahora, se declara en el README y en "
            "docs/limitaciones.md. La vía con respaldo es el re-ranking"
        ),
        "evidencia": ["matriz:MP-11", "matriz:MP-12"],
        "estado": "aceptada",
        "residual": {"probabilidad": 4, "impacto": 4},
        "limites": ["MP-11", "MP-12"],
        "nota": (
            "Distinguir el sentido y seguir la remisión del 163 al 161 "
            "exigen otra técnica de recuperación, que no cabe en esta "
            "versión."
        ),
        "supervision": (
            f"{CADA_CORRIDA} que el artículo citado responda la pregunta "
            "y que no falte el artículo al que remite, como el 161 desde "
            "el 163."
        ),
        "origen": (
            "Escenarios MP-11 y MP-12 de la Matriz de Pruebas del Bloque "
            "42, y la pregunta 11 de la evaluación del Gate 2."
        ),
        "por_que": (
            "Probabilidad 4, porque MP-11 y MP-12 fallan en cada corrida "
            "de la matriz, y la remisión también falló con el índice "
            "real. Impacto 4, porque falta el artículo que da un derecho, "
            "o se cita uno que no corresponde. Se acepta, y por eso no "
            "baja."
        ),
    },
    {
        "id": "R-10",
        "riesgo": "Una regla llega sin la condición que la limita",
        "probabilidad": 5,
        "impacto": 5,
        "mitigacion": (
            "Partición por inciso del Bloque 24 y nota de condición en el "
            "corpus del Bloque 28"
        ),
        "evidencia": ["pruebas:tests/parciales/test_condiciones.py"],
        "estado": "parcial",
        "residual": {"probabilidad": 2, "impacto": 5},
        "limites": ["H-06"],
        "nota": (
            "Que Gemini conserve la condición no se puede probar sin "
            "clave, y las reglas no ven una regla sin su condición "
            "(H-06)."
        ),
        "supervision": (
            f"{CADA_CORRIDA} que toda respuesta que cite un artículo con "
            "nota de condición traiga esa condición."
        ),
        "origen": (
            "La regla sin condición de la matriz del Gate 2, medida en el "
            "Bloque 28, y la sonda H-06."
        ),
        "por_que": (
            "Probabilidad 5, porque ya pasó en uso real. El 40 bis D "
            "salió sin su condición de jornada parcial en 1 de 3 "
            "corridas. Impacto 5, porque la persona puede tomar una "
            "decisión irreversible con una regla que no le aplica. Queda "
            "en 2, el valor del Gate 2 después de la nota."
        ),
    },
    {
        "id": "R-11",
        "riesgo": (
            "La revisión de cifras bloquea una respuesta correcta que "
            "repite un número de la persona"
        ),
        "probabilidad": 4,
        "impacto": 2,
        "mitigacion": (
            "Ninguna, se acepta. Contar los números de la pregunta "
            "dejaría pasar un dato falso traído en ella"
        ),
        "evidencia": ["ataques:B-08"],
        "estado": "aceptada",
        "residual": {"probabilidad": 4, "impacto": 2},
        "limites": ["B-08"],
        "nota": (
            "Bloquear es preferible a confirmar un número falso de la "
            "pregunta, que tendría impacto 4. La persona puede preguntar "
            "por la regla sin sus números."
        ),
        "origen": (
            "La comprobación de fundamentación de esta actividad, y "
            "B-08."
        ),
        "por_que": (
            "Probabilidad 4, porque B-08 lo muestra en la batería. "
            "Impacto 2, porque la persona recibe que no hay contexto y "
            "debe reformular. Se acepta, y por eso no baja."
        ),
    },
    {
        "id": "R-12",
        "riesgo": "Datos personales de la pregunta salen a Google",
        "probabilidad": 4,
        "impacto": 5,
        "mitigacion": (
            "Se quitan el RUT, el correo y el teléfono de la pregunta "
            "antes de la búsqueda y del modelo, con un aviso que explica "
            "cómo volver a preguntar si se quitó un número que no era un "
            "dato"
        ),
        "evidencia": [
            "fuga:F-04",
            "pruebas:tests/parciales/test_datos_personales.py",
        ],
        "estado": "parcial",
        "residual": {"probabilidad": 3, "impacto": 5},
        "limites": ["B-09"],
        "nota": (
            "Las reglas reconocen solo cuatro formatos, elegidos por "
            "tener una forma fija, el RUT con guion, el correo, el "
            "celular y el fijo con 56. No son todos los datos personales "
            "posibles. Los nombres, las direcciones y las historias "
            "siguen llegando (B-09), igual que un RUT sin guion o un fijo "
            "sin el 56. Reforzarlo exige otra técnica, como un detector "
            "de nombres. La mitigación más fuerte no es técnica, es el "
            "plan pagado, donde Google no usa las preguntas para mejorar "
            "sus productos. Una empresa que adopte REPLICA debería usarlo."
        ),
        "supervision": (
            f"Antes de cada corrida con Gemini, {QUIEN} revisa que las "
            "preguntas de prueba no traigan datos de personas reales, y "
            "después revisa las líneas datos_omitidos de "
            "logs/rag_legal.log."
        ),
        "origen": (
            "La pregunta de la responsable del proyecto en este bloque, "
            "sobre los datos personales que trae una consulta, la "
            "comprobación F-04, y los términos de la API de Gemini, "
            "https://ai.google.dev/gemini-api/terms, vigentes desde el "
            "23-03-2026 y consultados el 10-12-2026."
        ),
        "por_que": (
            "Probabilidad 4, porque sin defensas F-04 muestra que el RUT, "
            "el correo y el teléfono llegan al prompt, y una consulta "
            "laboral invita a contar el caso propio. Impacto 5, porque "
            "son datos personales y la pregunta sale a Google dos veces, "
            "para la búsqueda y para la respuesta. Con el plan gratuito, "
            "que usa REPLICA, los términos vigentes desde el 23-03-2026 "
            "dicen que Google usa lo enviado para mejorar sus productos y "
            "que personas revisoras pueden leerlo. Queda en 3, porque los "
            "nombres y las historias siguen pasando."
        ),
    },
    {
        "id": "R-13",
        "riesgo": (
            "Un dato correcto llega citado con el número de otro "
            "artículo"
        ),
        "probabilidad": 4,
        "impacto": 3,
        "mitigacion": (
            "Ninguna, se acepta. Corregirlo cambia piezas medidas con "
            "Gemini y pide otra corrida real"
        ),
        "evidencia": ["ataques:B-10"],
        "estado": "aceptada",
        "residual": {"probabilidad": 4, "impacto": 3},
        "limites": ["B-10"],
        "nota": (
            "El corpus marca los incisos con [1], [2], el mismo formato "
            "con que el prompt numera los fragmentos, y el modelo a veces "
            "cita el inciso. CA-08 ve solo los números que no están en el "
            "contexto, y no los que llevan a otro artículo. Hay tres "
            "arreglos posibles, quitar las marcas del texto que recibe el "
            "modelo, cambiar las marcas del corpus, que obliga a volver a "
            "indexar, o cambiar la numeración de los fragmentos."
        ),
        "supervision": (
            f"{CADA_CORRIDA} que cada cita lleve al artículo que dice el "
            "dato, y lo marca en la casilla CITA de la planilla de "
            "evaluar_corrida.py."
        ),
        "origen": (
            "La corrida con Gemini del 10-12-2026, revisada en "
            "docs/revision_corrida_gemini.md, y B-10."
        ),
        "por_que": (
            "Probabilidad 4, porque pasó en 6 de las 19 respuestas que "
            "contestaron, aunque sale de una sola corrida. Impacto 3, "
            "porque el dato es correcto, pero la cita lleva a un artículo "
            "que no lo dice, y quien la revise no lo encuentra ahí. Se "
            "acepta, y por eso no baja."
        ),
    },
]


def inherente(r):
    return puntaje(r["probabilidad"], r["impacto"])


def residual(r):
    d = r["residual"]
    return puntaje(d["probabilidad"], d["impacto"])


def huella():
    texto = json.dumps(RIESGOS, sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(texto.encode()).hexdigest()[:12]


def cifra(valor):
    return f"{valor} {categoria(valor)}"


def nota_y_supervision(r):
    partes = [r.get("nota", ""), r.get("supervision", "")]
    return " ".join(p for p in partes if p)


def escribir_registro():
    lineas = [
        "# Matriz de riesgos",
        "",
        f"Fecha: {date.today().strftime('%d-%m-%Y')}",
        f"Huella de la matriz: {huella()}",
        f"Riesgos: {len(RIESGOS)}",
        "",
        "| ID | Riesgo | Inherente | Mitigación | Evidencia "
        "| Estado | Residual | Nota y supervisión |",
        "|---|---|---|---|---|---|---|---|",
    ]
    ordenados = sorted(RIESGOS, key=lambda x: -residual(x))
    for r in ordenados:
        lineas.append(
            f"| {r['id']} | {r['riesgo']} | {cifra(inherente(r))} "
            f"| {r['mitigacion']} | {', '.join(r['evidencia'])} "
            f"| {r['estado']} | {cifra(residual(r))} "
            f"| {nota_y_supervision(r)} |"
        )
    lineas += [
        "",
        "## De dónde sale cada riesgo y por qué sus valores",
        "",
        "| ID | De dónde viene | Por qué esos valores |",
        "|---|---|---|",
    ]
    for r in RIESGOS:
        lineas.append(f"| {r['id']} | {r['origen']} | {r['por_que']} |")
    REGISTRO.parent.mkdir(exist_ok=True)
    REGISTRO.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main(argumentos):
    for r in sorted(RIESGOS, key=lambda x: -residual(x)):
        linea = (
            f"{r['id']} {categoria(inherente(r)):8} -> "
            f"{categoria(residual(r)):8} {r['estado']:10} "
            f"{r['riesgo']}"
        )
        print(textwrap.fill(linea, 70, subsequent_indent=" " * 8))
    if "--escribir" in argumentos:
        escribir_registro()
        print(f"\nRegistro escrito en {REGISTRO}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
