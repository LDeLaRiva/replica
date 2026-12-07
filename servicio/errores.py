"""El formato común de los errores del servicio (Bloques 36 y 39).

Es el archivo de la lección 4, sin cambios en el código. Hace que los
errores 404, 405, 422 y 500 respondan con la misma forma, un "codigo"
estable que un programa puede comparar, un "mensaje" que una persona
puede leer y, en el 422, la lista de "campos" con su problema.

No se corre solo. servicio/main.py lo activa con registrar(app).

No consume API.

Por qué el 422 no repite lo que llegó?

FastAPI copia en su error el valor recibido, en el campo input.
entrada_invalida se queda solo con el nombre del campo y la regla que
incumple. Así una pregunta con datos personales no vuelve en la
respuesta ni termina copiada en un registro, que es lo que cuida
RNF-02 de la ficha para los logs.

Por qué el 500 no muestra el detalle?

error_interno responde un mensaje genérico y deja en la terminal del
servidor una línea con el método, la ruta y el tipo de error, sin su
mensaje. En este servicio el 500 aparece, por ejemplo, cuando falta
GEMINI_API_KEY o cuando el modelo no responde. La línea queda en la
terminal, como en la lección, y no en logs/, para no mezclarla con los
logs de las consultas.

Qué cambió en el Bloque 39?

Cuando el error es un ContratoIncumplido, la línea del servidor trae su
mensaje completo, con el componente y los campos. Es seguro, porque
exigir() nunca pone el valor recibido en el mensaje. Los demás errores
siguen mostrando solo su tipo.
"""

import logging

from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from servicio.contratos import ContratoIncumplido

logger = logging.getLogger("servicio")
CODIGOS = {404: "no_encontrado", 405: "metodo_no_permitido"}


def error(estado, codigo, mensaje, **extra):
    contenido = {"codigo": codigo, "mensaje": mensaje, **extra}
    return JSONResponse(status_code=estado, content=contenido)


async def entrada_invalida(request, exc):
    campos = []
    for e in exc.errors():
        partes = [p for p in e["loc"][1:] if isinstance(p, str)]
        campos.append(
            {
                "campo": ".".join(partes) or "cuerpo",
                "problema": e["msg"],
            }
        )
    return error(
        422,
        "entrada_invalida",
        "La peticion no cumple el formato esperado.",
        campos=campos,
    )


async def error_http(request, exc):
    codigo = CODIGOS.get(exc.status_code, f"http_{exc.status_code}")
    return error(exc.status_code, codigo, str(exc.detail))


async def error_interno(request, exc):
    if isinstance(exc, ContratoIncumplido):
        detalle = str(exc)
    else:
        detalle = type(exc).__name__
    logger.error(
        "error interno en %s %s: %s",
        request.method,
        request.url.path,
        detalle,
    )
    return error(500, "error_interno", "Ocurrio un error inesperado.")


def registrar(app):
    app.add_exception_handler(RequestValidationError, entrada_invalida)
    app.add_exception_handler(StarletteHTTPException, error_http)
    app.add_exception_handler(Exception, error_interno)
