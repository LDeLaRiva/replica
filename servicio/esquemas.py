"""Los modelos de lo que entra y lo que sale del servicio (Bloques 35 y 36).

Es la primera de las tres capas del servicio, el contrato. Define la
forma de la consulta, de la respuesta y de los errores, y FastAPI la
usa para validar lo que llega y para armar la documentación de /docs.

No se corre solo. Lo importa servicio/main.py.

No consume API.

Qué agregó el Bloque 36?

La consulta ahora tiene límites, y hay dos modelos nuevos,
CampoInvalido y ErrorRespuesta, que describen la forma de los errores
de servicio/errores.py para que /docs la muestre.

Por qué la pregunta va entre 3 y 500 caracteres?

La lección 4 pide sacar los límites de la ficha, si un requerimiento
no funcional habla de costo o de tamaño de la entrada. La ficha no
tiene uno de tamaño, así que se usan los de la lección. Las 16
preguntas de evaluación miden entre 30 y 99 caracteres, de modo que
500 deja cinco veces de margen. Los espacios del comienzo y del final
se recortan antes de medir, así que una pregunta de solo espacios
queda vacía y se rechaza.

Por qué la respuesta trae "citas" y no "fuentes"?

La lección llama "fuentes" a la lista y pide adaptarla a la ficha de
cada proyecto. La ficha del Bloque 34 la llama "citas" en CA-01,
CA-02, CA-03 y CA-08, y el nombre sale de ahí.

servicio_rag.py arma además una lista llamada fuentes, con los
corchetes que usó la respuesta. Esa lista no viaja en el JSON, porque
la usan las pruebas del Gate 2 y CA-01 pide solo "respuesta" y
"citas".

Por qué cada cita es un texto con su corchete?

Cada entrada junta el corchete y el artículo, como en
"[1] Código del Trabajo de Chile, art. 163 (soporte_corpus_legal.py)".
Así quien lee sabe qué parte de la respuesta respalda cada artículo, y
CA-02 y CA-08 se comprueban buscando un texto dentro de una entrada.
Es la misma forma de la lección, una lista de textos que va vacía
cuando no hay citas.
"""

from pydantic import BaseModel, ConfigDict, Field


class Consulta(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    pregunta: str = Field(
        min_length=3,
        max_length=500,
        description=(
            "Pregunta sobre el Código del Trabajo de Chile, en lenguaje "
            "natural, entre 3 y 500 caracteres."
        ),
        examples=[
            "¿cómo se calcula la indemnización por años de servicio?"
        ],
    )


class Respuesta(BaseModel):
    respuesta: str = Field(
        description=(
            "Texto de la respuesta, con el número entre corchetes del "
            "fragmento del que sale cada afirmación. Si el corpus no "
            "alcanza, es la frase de abstención del proyecto."
        )
    )
    citas: list[str] = Field(
        description=(
            "Artículos que respaldan la respuesta, cada uno con el "
            "corchete con que la respuesta lo cita. Va vacía si la "
            "respuesta no cita ninguno."
        )
    )


class CampoInvalido(BaseModel):
    campo: str = Field(description="Campo que no cumple la regla.")
    problema: str = Field(description="Qué regla incumple.")


class ErrorRespuesta(BaseModel):
    codigo: str = Field(description="Código estable del error.")
    mensaje: str = Field(description="Explicación legible del error.")
    campos: list[CampoInvalido] | None = Field(
        default=None, description="Detalle por campo, si aplica."
    )
