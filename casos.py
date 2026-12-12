"""La tabla de casos válidos e inválidos de la API (Bloque 36).

Cada caso es una petición con lo que se espera de ella, un estado HTTP
y un fragmento que tiene que aparecer en la respuesta. La misma tabla
la corren tests/test_api.py desde dentro, y cliente_externo.py y
registrar_pruebas.py desde fuera, contra el servicio en marcha.

No se corre sola. ejecutar_caso es la de la lección 5, sin cambios.

Consume API solo en V-01 y V-02, una generación y un embedding cada
una. Los casos inválidos se rechazan en la validación antes de llegar
al modelo, y /salud no lo usa.

Por qué la tabla tiene estos casos?

Los tres válidos cubren los dos endpoints y el resultado vacío, que la
actividad pide. V-01 es la consulta de CA-02 y V-02 la de CA-03, que
el corpus no cubre. Los ocho inválidos cubren siete tipos de fallo,
falta el campo, valor corto, valor largo, tipo equivocado, cuerpo que
no es JSON, método no permitido y ruta inexistente. I-02 e I-03
parecen iguales, pero I-03 comprueba además que los espacios se
recortan antes de medir, y la lección los trae separados.

Qué agregó el Gate 3?

Tres casos del endpoint de cálculo. V-04 es CA-11, con 5 años, 8 meses
y $850.000, que dan $5.100.000. No lleva usa_modelo, porque el cálculo
no llama a Gemini, así que corre también sin clave, como pide CA-11.
I-09 es el cálculo sin la remuneración, e I-10 pide 12 meses, uno sobre
el máximo, porque doce meses ya son un año.

Por qué no hay casos con identificador?

El servicio no tiene recursos con identificador, como los pedidos del
ejemplo. Por eso no hay caso de identificador mal formado ni de
recurso inexistente, y el 404 de la tabla es una ruta que no existe,
que la lección también incluye.

Por qué V-01 y V-02 llevan usa_modelo?

Son los únicos que llegan a Gemini. tests/test_api.py los omite cuando
falta la clave, igual que test_5 del Gate 2, para que python -m pytest
sin clave no los informe como fallas del servicio. ejecutar_caso no
mira esa clave, así que cliente_externo.py y registrar_pruebas.py los
corren igual. La clave nunca va en esta tabla, va solo en el .env.

Por qué el fragmento de V-02 es "citas":[] y no la frase de
abstención?

La lección pide un fragmento estable y no una frase entera. La frase
exacta la comprueba CA-03 en verificar_servicio.py.
"""

LARGA = "a" * 600

CASOS = [
    {"id": "V-01", "descripcion": "CA-02, la indemnización cita el art. 163",
     "metodo": "POST", "ruta": "/consultas",
     "json": {"pregunta": "¿cómo se calcula la indemnización por años "
                          "de servicio?"},
     "estado": 200, "contiene": "Código del Trabajo de Chile, art. 163",
     "usa_modelo": True},
    {"id": "V-02", "descripcion": "CA-03, vacaciones fuera del corpus",
     "metodo": "POST", "ruta": "/consultas",
     "json": {"pregunta": "¿cuántos días de vacaciones me corresponden "
                          "al año?"},
     "estado": 200, "contiene": '"citas":[]',
     "usa_modelo": True},
    {"id": "V-03", "descripcion": "comprobación de salud",
     "metodo": "GET", "ruta": "/salud",
     "estado": 200, "contiene": "ok"},
    {"id": "V-04", "descripcion": "CA-11, el cálculo de 5 años y 8 meses",
     "metodo": "POST", "ruta": "/calculos/indemnizacion",
     "json": {"anios": 5, "meses": 8, "remuneracion_mensual": 850000},
     "estado": 200, "contiene": '"monto":5100000'},
    {"id": "I-01", "descripcion": "falta el campo pregunta",
     "metodo": "POST", "ruta": "/consultas", "json": {},
     "estado": 422, "contiene": "entrada_invalida"},
    {"id": "I-02", "descripcion": "pregunta vacía",
     "metodo": "POST", "ruta": "/consultas", "json": {"pregunta": ""},
     "estado": 422, "contiene": "at least 3 characters"},
    {"id": "I-03", "descripcion": "pregunta solo con espacios",
     "metodo": "POST", "ruta": "/consultas", "json": {"pregunta": "   "},
     "estado": 422, "contiene": "at least 3 characters"},
    {"id": "I-04", "descripcion": "pregunta de 600 caracteres",
     "metodo": "POST", "ruta": "/consultas", "json": {"pregunta": LARGA},
     "estado": 422, "contiene": "at most 500 characters"},
    {"id": "I-05", "descripcion": "pregunta con tipo incorrecto",
     "metodo": "POST", "ruta": "/consultas", "json": {"pregunta": 123},
     "estado": 422, "contiene": "valid string"},
    {"id": "I-06", "descripcion": "cuerpo que no es JSON válido",
     "metodo": "POST", "ruta": "/consultas", "contenido": '{"pregunta": ',
     "estado": 422, "contiene": "JSON decode error"},
    {"id": "I-07", "descripcion": "método no permitido en /consultas",
     "metodo": "GET", "ruta": "/consultas",
     "estado": 405, "contiene": "metodo_no_permitido"},
    {"id": "I-08", "descripcion": "ruta que no existe",
     "metodo": "GET", "ruta": "/ruta-inexistente",
     "estado": 404, "contiene": "no_encontrado"},
    {"id": "I-09", "descripcion": "cálculo sin la remuneración",
     "metodo": "POST", "ruta": "/calculos/indemnizacion",
     "json": {"anios": 5, "meses": 8},
     "estado": 422, "contiene": "remuneracion_mensual"},
    {"id": "I-10", "descripcion": "cálculo con 12 meses, uno de más",
     "metodo": "POST", "ruta": "/calculos/indemnizacion",
     "json": {"anios": 5, "meses": 12, "remuneracion_mensual": 850000},
     "estado": 422, "contiene": "less than or equal to 11"},
]


def ejecutar_caso(cliente, caso):
    """Envia el caso con cualquier cliente que tenga .request()."""
    if "contenido" in caso:
        r = cliente.request(
            caso["metodo"],
            caso["ruta"],
            content=caso["contenido"],
            headers={"Content-Type": "application/json"},
        )
    else:
        r = cliente.request(
            caso["metodo"], caso["ruta"], json=caso.get("json")
        )
    ok = r.status_code == caso["estado"] and caso["contiene"] in r.text
    return ok, r.status_code, r.text
