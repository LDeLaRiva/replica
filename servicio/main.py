"""La capa HTTP del servicio (Bloques 35, 36, 38 y 41, y Gate 3).

Es la tercera de las tres capas. Crea la aplicación FastAPI y expone
un endpoint por cada funcionalidad imprescindible de la ficha, más el
de salud. Ningún endpoint tiene lógica. Cada uno llama a una sola
función de servicio/logica.py.

Se arranca desde la raíz del proyecto con
`uvicorn servicio.main:app --reload`, y la documentación queda en
http://127.0.0.1:8000/docs.

Arranca sin clave. La clave hace falta recién en la primera consulta.

Qué agregó el Bloque 36?

registrar(app) activa el formato común de servicio/errores.py, y
/consultas documenta sus errores con responses. La versión pasa a
0.2.0, como en la lección 4.

Qué agregó el Bloque 38?

/salud informa además el entorno y si el modelo tiene lo que necesita
para responder, con las funciones de servicio/config.py. Dice si hay
clave, pero nunca cuál es. La versión pasa a 0.3.0, como la imagen de
la lección 4 del Bloque 38.

Qué agregó el Bloque 41?

/salud dice además qué modelo atiende las consultas, en modelo_activo,
con "real", "simulado" o "ninguno". La versión pasa a 0.4.0, como la
imagen de la lección 2 del Bloque 41.

Por qué /salud sigue en 200 sin modelo?

En la lección, /salud responde 503 cuando se pide el modelo real y no
está disponible. Aquí el modelo real es el modo normal, así que eso
pasaría cada vez que falte la clave. La API quedaría marcada como no
sana, la interfaz no arrancaría, porque espera a una API sana, y
fallarían IMG-2 e IMG-6 de verificar_imagen.py, que corre la imagen sin
clave. La falla igual se ve, porque /salud dice "ninguno".

Por qué hay un solo endpoint de consulta?

La ficha deja como imprescindibles RF-01 a RF-04. RF-01 es la
consulta. RF-02 y RF-03 son la forma en que responde esa misma
consulta, con citas o con la frase de abstención. RF-04 es el
contenedor, que no se expone por HTTP. El cálculo de la indemnización
es RF-05, que la ficha deja como deseable, y llega con su propio
endpoint en el H5.

Qué agregó el Gate 3?

/calculos/indemnizacion, el endpoint del RF-05 que la ficha planificó
para el H5. Recibe la antigüedad y la remuneración y devuelve el monto
con su respaldo. Documenta solo el 422, porque no llama al modelo y no
tiene un 500 propio. La versión sigue en 0.4.0, porque es la etiqueta
de la imagen que usan los verificadores y los informes de los bloques.

Por qué /consultas documenta el 422 y el 500 y no el 404?

La lección pide documentar en cada endpoint solo los errores que le
corresponden. El 422 llega con una pregunta inválida. El 500 llega si
falta la clave del modelo o si el modelo no responde, que son dos de
los ejemplos de 500 de la lección 4. El ejemplo de la lección no lo
documenta porque su lógica es simulada y no puede fallar así. El 404
no corresponde, porque el servicio no tiene recursos con
identificador. Solo aparece con una ruta que no existe, y esa ruta no
es de ningún endpoint.
"""

from fastapi import FastAPI

from servicio import config, logica
from servicio.errores import registrar
from servicio.esquemas import (
    Calculo,
    Consulta,
    ErrorRespuesta,
    Respuesta,
    ResultadoCalculo,
)

app = FastAPI(
    title="Asistente de consultas laborales",
    version="0.4.0",
    description=(
        "Responde preguntas sobre una muestra de once artículos del "
        "Código del Trabajo de Chile, citando el artículo del que sale "
        "cada afirmación, y calcula la indemnización por años de "
        "servicio sin pasar por el modelo."
    ),
)

registrar(app)

ERRORES = {
    422: {"model": ErrorRespuesta, "description": "Entrada inválida."},
    500: {
        "model": ErrorRespuesta,
        "description": "Error interno, con un mensaje genérico.",
    },
}


@app.get("/salud", tags=["sistema"], summary="Comprobar el servicio")
def salud():
    modelo = (
        "configurado" if config.modelo_configurado() else "sin clave"
    )
    return {
        "estado": "ok",
        "entorno": config.entorno(),
        "modelo": modelo,
        "modelo_activo": config.modelo_activo(),
    }


@app.post(
    "/consultas",
    response_model=Respuesta,
    tags=["consultas"],
    summary="Consultar el Código del Trabajo",
    responses=ERRORES,
)
def consultar(consulta: Consulta):
    """Devuelve la respuesta y el artículo de cada cita."""
    texto, citas = logica.responder(consulta.pregunta)
    return Respuesta(respuesta=texto, citas=citas)


@app.post(
    "/calculos/indemnizacion",
    response_model=ResultadoCalculo,
    tags=["calculos"],
    summary="Calcular la indemnización por años de servicio",
    responses={422: ERRORES[422]},
)
def calcular(datos: Calculo):
    """Devuelve el monto, cómo se calculó y los incisos que lo respaldan."""
    return ResultadoCalculo(
        **logica.calcular(
            datos.anios,
            datos.meses,
            datos.remuneracion_mensual,
            datos.valor_uf,
        )
    )
