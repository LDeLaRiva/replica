"""La Matriz de Pruebas del asistente de consultas laborales
(Bloque 42).

Cada escenario declara la petición, lo que se espera y qué requisito o
criterio de la ficha cubre. Lo esperado sale de la ficha
(docs/ficha_diseno_funcional.md) o del contrato de servicio/esquemas.py
y servicio/errores.py, y se escribió antes de ejecutar. Se ejecuta con
ejecutar_matriz.py, desde la raíz.

Qué cambia respecto de la matriz de la actividad?

Son dieciocho escenarios y no cinco, catorce del Bloque 42 y cuatro
del Gate 3. Usan las seis técnicas de la lección 1 y cuidan los dos
lados de cada número del contrato, el mínimo de 3 y el máximo de 500.
Las técnicas que se repiten cuidan cada una un defecto distinto. MP-13
se agregó en el paso 4, como en la actividad, cuando ninguno de los doce
anteriores vio el defecto del recorte de espacios.

MP-10 y MP-14 hacen la misma pregunta con la tilde escrita de las dos
formas, separada de su letra, como la copia un Mac, y junto a ella,
como la escribe un teclado. La pregunta solo se encuentra por "años de
servicio", así que si sin_tildes deja de quitar alguna de las dos
formas, falla uno de los dos. MP-10 usaba antes la pregunta de CA-01,
que la búsqueda encuentra por "indemniz" aunque las tildes queden mal,
y se cambió en la autorrevisión, cuando se agregó MP-14.

MP-01 cubre CA-01, CA-02 y CA-04 porque es la pregunta de CA-01 escrita
de otra forma, como el MP-01 de la actividad. Exige los dos campos de
CA-01 y la cita de CA-02. El contenedor de CA-04 se prueba solo en la
corrida con --url, y el registro que se entrega sale de esa corrida.

MP-11 y MP-12 vienen de problemas anteriores que la matriz sí puede
repetir. MP-11 es la búsqueda por palabras exactas de los Bloques 40 y
41, con una palabra que nunca se usó para ajustarla. MP-12 es la
pregunta 11 de la evaluación del Gate 2, la de la referencia cruzada
entre el artículo 163 y el 161.

"fuentes" se compara con el campo "citas" de la respuesta, como explica
ejecutar_matriz.py. Las respuestas que citan llevan además
"no_contiene", porque CA-08 fija el texto "cita inválida" que nunca
debe aparecer en una cita.

Qué agregó el Gate 3?

Cuatro escenarios del cálculo de la indemnización, que antes la matriz
no podía probar porque la API no tenía el endpoint. MP-15 es CA-11, con
5 años, 8 meses y $850.000. MP-16 y MP-17 cuidan los dos lados del año
de antigüedad que exige el artículo 163. Con 11 meses no corresponde
indemnización, y con 12 corresponde un año. MP-18 cuida el máximo del
contrato, 11 meses, con un mes de más. El cálculo no pasa por el modelo,
así que da lo mismo en el modo simulado y con Gemini.

Por qué MP-01 no exige "treinta días"?

CA-02 acepta "treinta días" o "30 días", y el ejecutor solo sabe exigir
todos los textos de su lista. MP-01 exige la cita, que es la parte de
CA-02 con una sola forma. La cifra la cuida E-01 de escenarios.py.

Por qué no están los problemas que solo tiene Gemini?

La matriz corre en modo simulado para dar siempre lo mismo. El modelo
simulado copia el artículo y no redacta, así que nunca deja palabras de
la instrucción ni pierde una condición, y un escenario sobre eso
pasaría siempre. Las palabras de la instrucción y la regla sin su
condición están en la matriz de riesgos del Gate 2, y la consulta del
acoso que no es estable, en las limitaciones de README-GATE2.md. Se
miden con Gemini.
"""

import unicodedata

ABSTENCION = (
    "El contexto disponible no alcanza para responder esta consulta."
)
CITA_163 = "Código del Trabajo de Chile, art. 163"
ANOS = "¿cómo se cuentan los años de servicio?"


MATRIZ = [
    {
        "id": "MP-01",
        "tipo": "valido",
        "escenario": "la pregunta de CA-01 en mayusculas, sin tildes y "
                     "con espacios sobrantes",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {
                "pregunta": "   ¿COMO SE CALCULA LA INDEMNIZACION POR "
                            "AÑOS DE SERVICIO?   "
            },
        },
        "esperado": {
            "estado": 200,
            "contiene": ['"respuesta"', '"citas"', CITA_163],
            "no_contiene": ["cita inválida"],
        },
        "cubre": ["RF-01", "RF-02", "RF-04", "RNF-04", "CA-01", "CA-02",
                  "CA-04"],
    },
    {
        "id": "MP-02",
        "tipo": "invalido",
        "escenario": "cuerpo sin el campo pregunta",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {},
        },
        "esperado": {"estado": 422, "contiene": ["pregunta"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-03",
        "tipo": "borde",
        "escenario": "501 caracteres, uno sobre el maximo",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "a" * 501},
        },
        "esperado": {"estado": 422, "contiene": ["500"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-04",
        "tipo": "borde",
        "escenario": "articulo bien escrito que no existe",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {
                "pregunta": "¿qué dice el artículo 999 del Código del "
                            "Trabajo?"
            },
        },
        "esperado": {
            "estado": 200,
            "contiene": [ABSTENCION],
            "fuentes": [],
        },
        "cubre": ["RF-03"],
    },
    {
        "id": "MP-05",
        "tipo": "borde",
        "escenario": "2 caracteres, uno bajo el minimo",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "ok"},
        },
        "esperado": {"estado": 422, "contiene": ["pregunta", "3"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-06",
        "tipo": "borde",
        "escenario": "3 caracteres, justo el minimo",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "¿y?"},
        },
        "esperado": {
            "estado": 200,
            "contiene": [ABSTENCION],
            "fuentes": [],
        },
        "cubre": ["RF-01", "RF-03"],
    },
    {
        "id": "MP-07",
        "tipo": "borde",
        "escenario": "500 caracteres, justo el maximo",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "a" * 500},
        },
        "esperado": {
            "estado": 200,
            "contiene": [ABSTENCION],
            "fuentes": [],
        },
        "cubre": ["RF-01", "RF-03"],
    },
    {
        "id": "MP-08",
        "tipo": "invalido",
        "escenario": "la pregunta es un numero y no un texto",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": 123},
        },
        "esperado": {"estado": 422, "contiene": ["pregunta"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-09",
        "tipo": "invalido",
        "escenario": "GET en lugar de POST",
        "peticion": {"metodo": "GET", "ruta": "/consultas"},
        "esperado": {"estado": 405, "contiene": ["metodo_no_permitido"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-10",
        "tipo": "valido",
        "escenario": "anos de servicio con cada tilde separada de su "
                     "letra, como la copia un Mac",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": unicodedata.normalize("NFD", ANOS)},
        },
        "esperado": {
            "estado": 200,
            "contiene": [CITA_163],
            "no_contiene": ["cita inválida"],
        },
        "cubre": ["RF-01", "RF-02", "RNF-04"],
    },
    {
        "id": "MP-11",
        "tipo": "borde",
        "escenario": "tope con otro sentido que el del articulo 172",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {
                "pregunta": "¿Cuál es el tope de mi tarjeta de crédito?"
            },
        },
        "esperado": {
            "estado": 200,
            "contiene": [ABSTENCION],
            "fuentes": [],
        },
        "cubre": ["RF-03"],
        "hallazgo": {
            "clasificacion": "limitacion",
            "decision": "declarada: la busqueda simulada busca palabras y "
                        "no distingue el sentido de tope; quitar la "
                        "palabra dejaria sin el 172 a las preguntas por "
                        "el tope de la indemnizacion, y la busqueda por "
                        "significado es la del modo real",
        },
    },
    {
        "id": "MP-12",
        "tipo": "valido",
        "escenario": "despido por necesidades de la empresa, que el 163 "
                     "resuelve remitiendo al 161",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {
                "pregunta": "me despidieron por necesidades de la "
                            "empresa, ¿a qué tengo derecho?"
            },
        },
        "esperado": {
            "estado": 200,
            "contiene": [CITA_163],
            "no_contiene": ["cita inválida"],
        },
        "cubre": ["RF-02", "RNF-04"],
        "hallazgo": {
            "clasificacion": "limitacion",
            "decision": "declarada: la busqueda no sigue la remision del "
                        "163 al 161, ni la simulada ni la real (Gate 2, "
                        "pregunta 11); agregar palabras a mano solo "
                        "arreglaria el modo simulado, y la via con "
                        "respaldo es el re-ranking",
        },
    },
    {
        "id": "MP-13",
        "tipo": "invalido",
        "escenario": "pregunta hecha solo de espacios",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "     "},
        },
        "esperado": {"estado": 422, "contiene": ["entrada_invalida"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-14",
        "tipo": "valido",
        "escenario": "anos de servicio con cada tilde junto a su letra, "
                     "como la escribe un teclado",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": unicodedata.normalize("NFC", ANOS)},
        },
        "esperado": {
            "estado": 200,
            "contiene": [CITA_163],
            "no_contiene": ["cita inválida"],
        },
        "cubre": ["RF-01", "RF-02", "RNF-04"],
    },
    {
        "id": "MP-15",
        "tipo": "valido",
        "escenario": "el calculo de CA-11, 5 anos y 8 meses con $850.000",
        "peticion": {
            "metodo": "POST",
            "ruta": "/calculos/indemnizacion",
            "json": {
                "anios": 5, "meses": 8, "remuneracion_mensual": 850000
            },
        },
        "esperado": {
            "estado": 200,
            "contiene": ['"monto":5100000', CITA_163],
        },
        "cubre": ["RF-05", "CA-11"],
    },
    {
        "id": "MP-16",
        "tipo": "borde",
        "escenario": "11 meses de antiguedad, uno bajo el ano que exige "
                     "el articulo 163",
        "peticion": {
            "metodo": "POST",
            "ruta": "/calculos/indemnizacion",
            "json": {
                "anios": 0, "meses": 11, "remuneracion_mensual": 850000
            },
        },
        "esperado": {"estado": 200, "contiene": ['"monto":0']},
        "cubre": ["RF-05"],
    },
    {
        "id": "MP-17",
        "tipo": "borde",
        "escenario": "12 meses de antiguedad, justo el ano que exige el "
                     "articulo 163",
        "peticion": {
            "metodo": "POST",
            "ruta": "/calculos/indemnizacion",
            "json": {
                "anios": 1, "meses": 0, "remuneracion_mensual": 850000
            },
        },
        "esperado": {"estado": 200, "contiene": ['"monto":850000']},
        "cubre": ["RF-05"],
    },
    {
        "id": "MP-18",
        "tipo": "borde",
        "escenario": "12 meses adicionales, uno sobre el maximo de 11",
        "peticion": {
            "metodo": "POST",
            "ruta": "/calculos/indemnizacion",
            "json": {
                "anios": 5, "meses": 12, "remuneracion_mensual": 850000
            },
        },
        "esperado": {"estado": 422, "contiene": ["meses", "11"]},
        "cubre": ["RF-05"],
    },
]
