"""Comprueba que las comprobaciones del Gate 2 pueden fallar (Bloque S1).

Qué hace? Rompe a propósito cada uno de los cuatro criterios no
compensables y comprueba que la verificación correspondiente lo
detecta. Una comprobación que no puede fallar no comprueba nada, y
este archivo es la evidencia de que las del proyecto sí pueden.

Por qué existe? Durante el ensayo del Gate 2 se encontró que el
resumen de `servicio_rag.py` afirmaba el criterio 3 con un texto
escrito a mano en vez de medirlo. Estaba en el hallazgo 3 de
`docs/ensayo_funcional_gate2.md`. Después de eso, afirmar que las
otras comprobaciones sí miden algo pide una demostración y no una
explicación.

Es la técnica que la lección de la rúbrica describe sobre su propia
prueba, "en la prueba se provocó cambiando pregunta_len por
pregunta". Aquí se provoca cada falla y se mira si la comprobación
la ve.

Cómo se corre? desde la raíz del proyecto.

    python src/probar_las_pruebas.py

Qué cuesta? Nada. Las cinco mutaciones usan documentos armados a mano
y modelos falsos, así que no hay una sola llamada a la API.

Qué NO hace? No modifica ningún archivo del proyecto. Las mutaciones
son en memoria, sobre el módulo ya importado, y la de la huella se
restituye en un `finally`.

Las cinco mutaciones, y qué criterio ataca cada una.

    1  el modelo lanza una excepcion          criterio 1
    2  la respuesta no cita nada              criterio 2
    3  la respuesta cita un bloque inexistente  criterio 2
    4  el log guarda la pregunta en texto     criterio 3
    5  el grafo contesta sin pausar           criterio 4

Qué significa el resultado? Cada línea tiene que decir DETECTADA. Una
que diga NO DETECTADA es una comprobación que no sirve, y hay que
arreglarla antes de entregar.
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "src"))

from langchain_core.documents import Document
from langchain_core.messages import AIMessage

import servicio_rag
from servicio_rag import responder

DOCUMENTOS = [
    Document(
        page_content=(
            "Art. 163. Si el contrato hubiere estado vigente un año o "
            "mas, el empleador debera pagar una indemnizacion "
            "equivalente a treinta dias de la ultima remuneracion."
        ),
        metadata={"articulo": "163"},
    ),
    Document(
        page_content=(
            "Art. 172. Para los efectos de las indemnizaciones, no se "
            "considerara una remuneracion mensual superior a 90 "
            "unidades de fomento."
        ),
        metadata={"articulo": "172"},
    ),
]

PREGUNTA = "¿cómo se calcula la indemnización por años de servicio?"


class ModeloQueResponde:
    """Devuelve el texto que se le pase, con su consumo."""

    def __init__(self, texto: str) -> None:
        self.texto = texto

    def invoke(self, prompt: str) -> AIMessage:
        return AIMessage(
            content=self.texto,
            usage_metadata={"input_tokens": 180, "output_tokens": 22,
                            "total_tokens": 202},
        )


class ModeloQueRevienta:
    """Lanza una excepción al ser invocado."""

    def invoke(self, prompt: str) -> AIMessage:
        raise RuntimeError("falla provocada a proposito")


def titulo(numero: int, texto: str) -> None:
    print()
    print(f"  MUTACION {numero}, {texto}")


def veredicto(detectada: bool, detalle: str) -> bool:
    estado = "DETECTADA" if detectada else "NO DETECTADA"
    print(f"     {estado:14} {detalle}")
    return detectada


def mutacion_1() -> bool:
    """El modelo revienta. El criterio 1 pide que no se trague eso."""
    titulo(1, "el modelo lanza una excepcion")
    print("     el criterio 1 pide que el pipeline corra de punta a")
    print("     punta, asi que una falla real tiene que propagarse y")
    print("     no quedar escondida en una respuesta vacia")
    try:
        responder(PREGUNTA, ModeloQueRevienta(), documentos=DOCUMENTOS)
    except RuntimeError as error:
        return veredicto(True, f"la excepcion se propago, {error}")
    return veredicto(False, "el servicio se trago la excepcion")


def mutacion_2() -> bool:
    """La respuesta no cita nada. El criterio 2 tiene que verlo."""
    titulo(2, "la respuesta no cita ninguna fuente")
    salida = responder(
        PREGUNTA,
        ModeloQueResponde("Son treinta dias por cada año de servicio."),
        documentos=DOCUMENTOS,
    )
    cita = bool(salida["fuentes"]) and any(
        f in salida["respuesta"] for f in salida["fuentes"])
    return veredicto(
        not cita,
        f"fuentes quedo en {salida['fuentes'] or 'vacio'}, "
        f"criterio 2 {'SI' if cita else 'NO'}",
    )


def mutacion_3() -> bool:
    """La respuesta cita un bloque que no existe en el contexto."""
    titulo(3, "la respuesta cita un bloque inexistente")
    salida = responder(
        PREGUNTA,
        ModeloQueResponde("Dice esto [1] y tambien esto [9]."),
        documentos=DOCUMENTOS,
    )
    invalidas = salida["auditoria"]["citas_invalidas"]
    return veredicto(
        bool(invalidas),
        f"citas invalidas {invalidas or 'ninguna'}",
    )


def mutacion_4() -> bool:
    """El log guarda la pregunta en texto, que es la falla que la
    lección de la rúbrica dice haber provocado en su propia prueba."""
    titulo(4, "el log guarda la pregunta en texto")
    print("     se cambia la huella por la pregunta misma, que es")
    print("     equivalente a lo que la leccion describe, cambiar")
    print("     pregunta_len por pregunta")
    original = servicio_rag.huella
    servicio_rag.huella = lambda texto: texto
    try:
        salida, logs = servicio_rag.con_espia_de_logs(
            lambda: responder(
                PREGUNTA,
                ModeloQueResponde("Son treinta dias [1]."),
                documentos=DOCUMENTOS,
            )
        )
    finally:
        servicio_rag.huella = original

    sin_crudo = (PREGUNTA not in logs
                 and salida["respuesta"] not in logs)
    return veredicto(
        not sin_crudo,
        f"criterio 3 {'SI' if sin_crudo else 'NO'}, "
        f"la pregunta aparece en los logs "
        f"{PREGUNTA in logs}",
    )


class GrafoQueNoSeDetiene:
    """Un grafo que responde sin detenerse en la supervisión.

    Devuelve un estado aprobado y sin la clave `__interrupt__`, que
    es lo que pasaría si el `interrupt()` del Bloque 32 se quitara
    del nodo o si el checkpointer no guardara el estado.
    """

    def invoke(self, entrada, config=None):
        return {"huella_nueva": "faa337bde6a2", "aprobado": True}


def mutacion_5() -> bool:
    """El grafo no se detiene, y `mostrar_supervision` lo detecta.

    Se reemplaza `crear_supervision` en el módulo ya importado, de
    modo que la comprobación que corre es la del proyecto y no una
    copia escrita aquí.
    """
    titulo(5, "el grafo de supervision no se detiene")
    print("     se reemplaza el grafo por uno que contesta sin")
    print("     pausar, y se llama a mostrar_supervision tal como")
    print("     la corre python servicio_rag.py --supervision")
    original = servicio_rag.crear_supervision
    servicio_rag.crear_supervision = lambda: (
        GrafoQueNoSeDetiene(), {"aprobado": False})
    try:
        servicio_rag.mostrar_supervision()
    except SystemExit as error:
        return veredicto(True, f"corto con, {str(error)[:44]}")
    finally:
        servicio_rag.crear_supervision = original
    return veredicto(
        False, "mostrar_supervision siguio sin que el grafo pausara")


def main() -> None:
    print()
    print("=" * 70)
    print("  LAS COMPROBACIONES DEL GATE 2 PUEDEN FALLAR")
    print("=" * 70)
    print()
    print("  Cinco fallas provocadas a proposito. Cada una tiene que")
    print("  terminar en DETECTADA. No hay ninguna llamada a la API.")

    resultados = [mutacion_1(), mutacion_2(), mutacion_3(),
                  mutacion_4(), mutacion_5()]

    print()
    print("=" * 70)
    detectadas = sum(resultados)
    print(f"  {detectadas} de {len(resultados)} fallas detectadas")
    print("=" * 70)
    print()
    if detectadas != len(resultados):
        raise SystemExit(
            "Hay una comprobacion que no detecta su propia falla. "
            "Eso es una comprobacion que no sirve."
        )
    print("  Las cinco comprobaciones ven su falla cuando la hay, de")
    print("  modo que un SI en el resumen de servicio_rag.py es un")
    print("  SI medido y no un texto escrito a mano.")
    print()


if __name__ == "__main__":
    main()
