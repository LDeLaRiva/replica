"""La cadena del asistente, por componentes (Bloque 39).

Reúne con sus nombres las piezas de la cadena del Módulo 2, para
probarlas por separado en tests/parciales/. No copia ninguna, porque
viven en servicio_rag.py y en src/, donde las usan los programas y las
pruebas de los Gates 1 y 2. ejecutar() corre la cadena completa.

Los componentes de la lección y lo que es cada uno aquí, en orden.
- recuperar, servicio_rag.recuperar, que trae los fragmentos.
- filtrar, filtrar_documentos_sospechosos, el filtro del Gate 2.
- construir_prompt, formatear_contexto y PROMPT_TEMPLATE.
- generar, el modelo, y texto_de, que saca el texto de su respuesta.
- empaquetar, fuentes_citadas, que da las fuentes sin repetir.

Por qué ejecutar() no trae un modelo simulado?

El servicio responde con Gemini, y el modelo lo crea logica.py en la
primera consulta. Los modelos falsos van solo en las pruebas.

Dónde están las guardias de la segunda lección?

ejecutar() revisa con exigir() lo que entrega el modelo, antes de que
servicio_rag.py lo use, y lo que servicio_rag.responder le entrega a
la API. Revisa también los documentos que recibe como parámetro. Los
que trae recuperar en una consulta real no pasan por la guardia,
porque recuperar se llama dentro de servicio_rag.responder, y
vigilarlo ahí obligaría a cambiar el Gate 2. Los cubren
test_recuperar.py y la tabla de casos.
"""

# servicio_rag va primero, porque agrega src/ a la ruta de Python.
import servicio_rag
from logging_rag import filtrar_documentos_sospechosos, texto_de
from recuperacion import (
    PROMPT_TEMPLATE,
    SIN_CONTEXTO,
    formatear_contexto,
    fuentes_citadas,
)

from servicio.contratos import Fragmento, Mensaje, Salida, exigir

recuperar = servicio_rag.recuperar

__all__ = [
    "PROMPT_TEMPLATE",
    "SIN_CONTEXTO",
    "ejecutar",
    "filtrar_documentos_sospechosos",
    "formatear_contexto",
    "fuentes_citadas",
    "recuperar",
    "texto_de",
]


class _ModeloVigilado:
    """Le pasa cada prompt al modelo y revisa lo que devuelve."""

    def __init__(self, modelo):
        self._modelo = modelo

    def invoke(self, prompt):
        respuesta = self._modelo.invoke(prompt)
        exigir(Mensaje, respuesta, "generar")
        return respuesta


def ejecutar(pregunta, modelo, documentos=None):
    """Corre la cadena completa y devuelve el texto y sus citas.

    Los documentos se pasan solo en las pruebas, para no tocar el
    índice. Cada cita queda como el corchete y su artículo. Al texto se
    le quitan los espacios del final, porque el modelo a veces termina
    con un salto de línea y CA-03 compara la frase exacta.
    """
    if documentos is not None:
        exigir(list[Fragmento], documentos, "recuperar")
    salida = servicio_rag.responder(
        pregunta, _ModeloVigilado(modelo), documentos=documentos
    )
    exigir(Salida, salida, "servicio_rag.responder")
    citas = [
        f"{marcador} {articulo}"
        for marcador, articulo in salida["citas"]
    ]
    return salida["respuesta"].strip(), citas
