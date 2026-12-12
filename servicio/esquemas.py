"""Los modelos de lo que entra y sale del servicio (Bloques 35 y 36, y Gate 3).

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

Qué agregó el Gate 3?

Los modelos del cálculo de la indemnización, Calculo, Inciso y
ResultadoCalculo, para el endpoint del RF-05 de la ficha. Los años van
de 0 a 100 y los meses de 0 a 11, porque doce meses ya son un año. La
remuneración va en pesos y tiene que ser mayor que cero. El valor de la
UF es opcional, y si llega tiene que ser mayor que cero.

Por qué el campo se llama anios y no años?

Los nombres de los campos van sin tildes ni eñes, como pregunta y
citas, para que se escriban igual en cualquier teclado y en cualquier
terminal.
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


class Calculo(BaseModel):
    anios: int = Field(
        ge=0,
        le=100,
        description="Años completos de servicio.",
        examples=[5],
    )
    meses: int = Field(
        ge=0,
        le=11,
        description="Meses adicionales a los años completos, de 0 a 11.",
        examples=[8],
    )
    remuneracion_mensual: int = Field(
        gt=0,
        description=(
            "Última remuneración mensual, en pesos. Si es variable, el "
            "promedio de los últimos tres meses calendario."
        ),
        examples=[850000],
    )
    valor_uf: float | None = Field(
        default=None,
        gt=0,
        description=(
            "Opcional. Valor en pesos de la UF del último día del mes "
            "anterior al pago. Si se indica, se aplica el tope de 90 UF "
            "a la remuneración."
        ),
        examples=[None],
    )


class Inciso(BaseModel):
    cita: str = Field(description="Artículo e inciso del que sale la regla.")
    texto: str = Field(description="Texto del inciso, tomado del corpus.")


class ResultadoCalculo(BaseModel):
    monto: int = Field(description="Indemnización en pesos.")
    anios_computados: int = Field(
        description="Años que cuentan para el cálculo, con el tope de once."
    )
    detalle: str = Field(description="Cómo se llegó al monto.")
    respaldo: list[Inciso] = Field(
        description="Los incisos de la ley que respaldan el cálculo."
    )
    avisos: list[str] = Field(
        description="Lo que el cálculo supone o no cubre."
    )
