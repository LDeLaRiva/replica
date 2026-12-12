"""El cálculo de la indemnización por años de servicio (Gate 3).

Es el RF-05 de la ficha de diseño, con su criterio CA-11. Recibe la
antigüedad y la última remuneración mensual de un contrato simulado y
devuelve el monto, cómo se llegó a él, los incisos de la ley que lo
respaldan y los avisos de lo que el cálculo no cubre.

No se corre solo. Lo importa servicio/logica.py.

No consume API ni llama al modelo. Funciona igual sin clave y en el
modo simulado.

De dónde salen las reglas?

Son las de calcular_indemnizacion_anos_servicio, la herramienta del
agente del Módulo 2 en src/agente_con_herramientas.py. Exige un año de
antigüedad, suma la fracción superior a seis meses y aplica el tope de
once años, que son trescientos treinta días. Las dos versiones dan el
mismo monto con los mismos datos. Este archivo no importa el agente,
porque el agente necesita librerías que la imagen de la API no trae y
devuelve un texto, y la API necesita el número por separado. El agente
queda como se entregó en el Módulo 2.

Por qué la cuenta la hace Python y no el modelo?

Es una regla del proyecto desde el Módulo 1. Un número que produce el
modelo no se puede contrastar con nada, y en una consulta laboral el
monto es la cifra que la persona se lleva. Además la revisión de
respaldo de la cadena bloquearía una respuesta con el monto, porque
esa cifra no está en ningún artículo. Por eso el cálculo tiene su
propio endpoint y no pasa por servicio/cadena.py.

De dónde sale el respaldo?

Del mismo corpus que usa el asistente, src/soporte_corpus_legal.py.
Qué incisos respaldan el cálculo es fijo, porque la regla programada
siempre sale de los mismos. El texto de cada inciso se toma del
corpus, sin las notas entre [nota: ...], que son agregados del
proyecto y no texto legal.

Qué no cubre?

- La jornada parcial. Con treinta horas semanales o menos, el artículo
  40 bis D calcula sobre el promedio de las remuneraciones de todo el
  contrato, reajustadas por el IPC. Ese historial no viene en los
  datos, así que el cálculo lo avisa, y el monto del artículo 163 queda
  como piso, porque el mismo 40 bis D dice que se aplica si es mayor.
- El tope de 90 UF del artículo 172, si no se indica el valor de la UF.
  El valor cambia cada día, y el cálculo no lo busca. Con el valor, el
  detalle dice cuánto es el tope en pesos, y el tope se aplica si la
  remuneración lo supera. Sin él, el cálculo lo avisa.
- La remuneración variable. El artículo 172 pide el promedio de los
  últimos tres meses calendario. El cálculo no lo saca, recibe ese
  promedio como remuneración y lo avisa.
- Los contratos por obra o faena y los trabajadores de casa particular,
  que tienen sus propias reglas en los incisos 3 y 5 del artículo 163.
- La indemnización sustitutiva del aviso previo, que el inciso 4 del
  mismo artículo declara compatible con esta. Es otro monto, y el
  cálculo lo avisa.
"""

import re
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

# El corpus vive en src/. servicio_rag.py pone esa carpeta en la ruta
# al importarse, pero este archivo no lo importa, para no cargar el
# .env ni LangChain en un cálculo que no los usa.
_SRC = str(Path(__file__).resolve().parent.parent / "src")
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)

from soporte_corpus_legal import ARTICULOS  # noqa: E402

MESES_POR_ANO = 12
FRACCION_QUE_SUMA = 6
TOPE_ANOS = 11
TOPE_UF = 90

_NOTA = re.compile(r"\s*\[nota: [^\]]*\]")
_INCISO = re.compile(r"^\[(\d+)\] (.*)$")


def pesos(monto):
    """Escribe un monto en pesos chilenos, como $5.100.000."""
    return "$" + f"{monto:,}".replace(",", ".")


def valor_en_uf(valor_uf):
    """Escribe el valor de la UF con dos decimales, como $41.525,97."""
    valor = Decimal(str(valor_uf)).quantize(Decimal("0.01"), ROUND_HALF_UP)
    return "$" + f"{valor:,}".translate(str.maketrans(",.", ".,"))


def incisos(articulo):
    """Devuelve los incisos del artículo, numerados desde 1.

    Busca en el corpus la entrada que empieza con "[1] Art. 163.", la
    separa por sus marcas [1], [2] y quita las notas del proyecto.
    """
    inicio = f"[1] Art. {articulo}. "
    for _, texto in ARTICULOS:
        if texto.startswith(inicio):
            break
    else:
        raise LookupError(f"el corpus no tiene el artículo {articulo}")
    resultado = {}
    for linea in texto.split("\n"):
        marca = _INCISO.match(linea.strip())
        if marca:
            numero = int(marca.group(1))
            cuerpo = _NOTA.sub("", marca.group(2)).strip()
            if numero == 1:
                cuerpo = cuerpo.removeprefix(f"Art. {articulo}. ")
            resultado[numero] = cuerpo
    return resultado


def respaldo_de(articulo, numero):
    """Un inciso como entrada del respaldo, con su texto del corpus."""
    return {
        "cita": f"Código del Trabajo de Chile, art. {articulo}, "
                f"inciso {numero}",
        "texto": incisos(articulo)[numero],
    }


def tope_en_pesos(valor_uf):
    """90 UF en pesos, redondeado al peso más cercano."""
    tope = Decimal(str(valor_uf)) * TOPE_UF
    return int(tope.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def calcular_indemnizacion(anios, meses, remuneracion_mensual,
                           valor_uf=None):
    """Calcula la indemnización legal por años de servicio.

    anios y meses son la antigüedad, con meses de 0 a 11. La
    remuneración va en pesos. valor_uf es opcional, y si llega se
    aplica el tope de 90 UF a la remuneración.
    """
    total = anios * MESES_POR_ANO + meses
    if total < MESES_POR_ANO:
        return {
            "monto": 0,
            "anios_computados": 0,
            "detalle": (
                "No corresponde indemnización por años de servicio. El "
                "artículo 163 la reconoce solo si el contrato estuvo "
                f"vigente un año o más, y este alcanzó {total} meses."
            ),
            "respaldo": [respaldo_de("163", 1)],
            "avisos": [],
        }

    computables = anios + (1 if meses > FRACCION_QUE_SUMA else 0)
    anios_computados = min(computables, TOPE_ANOS)

    base = remuneracion_mensual
    con_tope_uf = False
    if valor_uf is not None:
        tope = tope_en_pesos(valor_uf)
        if remuneracion_mensual > tope:
            base = tope
            con_tope_uf = True

    monto = anios_computados * base

    detalle = [
        f"{anios_computados} años de servicio, a razón de treinta días "
        f"de {pesos(base)} por año."
    ]
    if meses > FRACCION_QUE_SUMA:
        detalle.append(
            f"Los {meses} meses adicionales cuentan como un año, porque "
            "superan los seis."
        )
    elif meses > 0:
        detalle.append(
            f"Los {meses} meses adicionales no suman, porque el artículo "
            "163 cuenta solo la fracción superior a seis meses."
        )
    if computables > TOPE_ANOS:
        detalle.append(
            f"Se computaron {computables} años, pero se aplicó el tope de "
            "once años, que equivale a trescientos treinta días."
        )
    if con_tope_uf:
        detalle.append(
            f"Con la UF de {valor_en_uf(valor_uf)}, el tope de 90 UF es "
            f"{pesos(tope)}. La remuneración de "
            f"{pesos(remuneracion_mensual)} lo supera, así que se usó el "
            "tope."
        )
    elif valor_uf is not None:
        detalle.append(
            f"Con la UF de {valor_en_uf(valor_uf)}, el tope de 90 UF es "
            f"{pesos(tope)}, y la remuneración no lo supera."
        )

    respaldo = [
        respaldo_de("163", 1),
        respaldo_de("163", 2),
        respaldo_de("172", 1),
    ]
    if con_tope_uf:
        respaldo.append(respaldo_de("172", 3))

    avisos = [
        "El monto supone que el contrato terminó por el artículo 161, "
        "por necesidades de la empresa o por desahucio, y que no se "
        "pactó una indemnización mayor. No se aplica a los contratos por "
        "obra o faena ni a los trabajadores de casa particular, que "
        "tienen sus propias reglas en el artículo 163.",
        "No incluye la indemnización sustitutiva del aviso previo, que "
        "corresponde cuando el despido no se avisó con treinta días de "
        "anticipación. El artículo 163 la declara compatible con esta.",
    ]
    if valor_uf is None:
        avisos.append(
            "No se aplicó el tope de 90 UF del artículo 172, porque no se "
            "indicó el valor de la UF. Si la remuneración supera 90 UF "
            "del último día del mes anterior al pago, el monto es menor."
        )
    avisos.append(
        "Si la remuneración es variable, se debe usar el promedio de los "
        "últimos tres meses calendario, como dice el artículo 172."
    )
    avisos.append(
        "Si la jornada es parcial, de treinta horas semanales o menos, el "
        "artículo 40 bis D calcula sobre el promedio de las "
        "remuneraciones de todo el contrato, reajustadas por el IPC, y "
        "este monto pasa a ser un piso."
    )

    return {
        "monto": monto,
        "anios_computados": anios_computados,
        "detalle": " ".join(detalle),
        "respaldo": respaldo,
        "avisos": avisos,
    }
