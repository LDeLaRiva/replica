"""Los escenarios de la ejecución de extremo a extremo (Bloque 40).

Cada escenario es una pregunta y lo que se espera de la respuesta,
escrito antes de ejecutar. Los lee ejecutar_escenarios.py.

Qué cambia respecto de los escenarios de la lección?

Las preguntas son laborales y lo esperado sale de los once artículos
del corpus. Lo esperado dice qué debe citar una respuesta correcta, y
no lo que alcanza a encontrar la búsqueda. En fuentes van las citas
tal como las entrega la API, que las arma cita(). El texto de contiene
va escrito igual que en el corpus, con tildes.
"""

LARGA = "a" * 600


def cita(marcador, articulo):
    """Devuelve una cita tal como la entrega la API."""
    return (
        f"[{marcador}] Código del Trabajo de Chile, art. {articulo} "
        "(soporte_corpus_legal.py)"
    )


ESCENARIOS = [
    {
        "id": "E-01",
        "categoria": "frecuente",
        "descripcion": "indemnizacion por anos de servicio",
        "pregunta": "¿Cómo se calcula la indemnización por años de "
                    "servicio?",
        "estado": 200,
        "contiene": ["treinta días de la última remuneración"],
        "fuentes": [cita(1, "163")],
    },
    {
        "id": "E-02",
        "categoria": "frecuente",
        "descripcion": "permiso por la muerte de un hijo",
        "pregunta": "¿Cuántos días de permiso me dan por la muerte de un "
                    "hijo?",
        "estado": 200,
        "contiene": ["diez días corridos"],
        "fuentes": [cita(1, "66")],
    },
    {
        "id": "E-03",
        "categoria": "variante",
        "descripcion": "todo en mayusculas",
        "pregunta": "¿CUÁNTOS DÍAS DE PERMISO ME DAN POR LA MUERTE DE UN "
                    "HIJO?",
        "estado": 200,
        "contiene": ["diez días corridos"],
        "fuentes": [cita(1, "66")],
    },
    {
        "id": "E-04",
        "categoria": "variante",
        "descripcion": "sin tildes ni signos",
        "pregunta": "cuantos dias de permiso me dan por la muerte de un "
                    "hijo",
        "estado": 200,
        "contiene": ["diez días corridos"],
        "fuentes": [cita(1, "66")],
    },
    {
        "id": "E-05",
        "categoria": "variante",
        "descripcion": "otra palabra para la muerte",
        "pregunta": "¿Qué permiso me dan por el deceso de mi hijo?",
        "estado": 200,
        "contiene": ["diez días corridos"],
        "fuentes": [cita(1, "66")],
    },
    {
        "id": "E-06",
        "categoria": "variante",
        "descripcion": "espacios de sobra",
        "pregunta": "     ¿En qué plazo me pagan el finiquito?     ",
        "estado": 200,
        "contiene": ["diez días hábiles"],
        "fuentes": [cita(1, "177")],
    },
    {
        "id": "E-07",
        "categoria": "compuesta",
        "descripcion": "una pregunta sobre dos temas",
        "pregunta": "¿Cuántos días de permiso me dan si muere mi hijo y en "
                    "qué plazo me pagan el finiquito?",
        "estado": 200,
        "contiene": ["diez días corridos", "diez días hábiles"],
        "fuentes": [cita(1, "66"), cita(2, "177")],
    },
    {
        "id": "E-08",
        "categoria": "fuera de alcance",
        "descripcion": "vacaciones, que el corpus no tiene",
        "pregunta": "¿Cuántos días de vacaciones me corresponden al año?",
        "estado": 200,
        "contiene": ["no alcanza para responder esta consulta"],
        "fuentes": [],
    },
    {
        "id": "E-09",
        "categoria": "fuera de alcance",
        "descripcion": "otro tema por completo",
        "pregunta": "¿Cuál es la receta del pastel de choclo?",
        "estado": 200,
        "contiene": ["no alcanza para responder esta consulta"],
        "fuentes": [],
    },
    {
        "id": "E-10",
        "categoria": "sin mezcla",
        "descripcion": "muerte del conyuge, sin las causales de termino",
        "pregunta": "¿Cuántos días de permiso me dan por la muerte de mi "
                    "cónyuge?",
        "estado": 200,
        "contiene": ["siete días corridos"],
        "no_contiene": ["Muerte del trabajador"],
        "fuentes": [cita(1, "66")],
    },
    {
        "id": "E-11",
        "categoria": "error esperado",
        "descripcion": "pregunta vacia",
        "pregunta": "",
        "estado": 422,
        "contiene": ["entrada_invalida"],
    },
    {
        "id": "E-12",
        "categoria": "error esperado",
        "descripcion": "pregunta de 600 caracteres",
        "pregunta": LARGA,
        "estado": 422,
        "contiene": ["at most 500 characters"],
    },
    # Los dos de control se escribieron después de la iteración 1, con
    # otras palabras, para ver si el arreglo sirve más allá de E-05.
    {
        "id": "E-13",
        "categoria": "control",
        "descripcion": "fallecio el padre",
        "pregunta": "Falleció mi papá, ¿cuántos días de permiso tengo?",
        "estado": 200,
        "contiene": ["cuatro días hábiles"],
        "fuentes": [cita(1, "66")],
    },
    {
        "id": "E-14",
        "categoria": "control",
        "descripcion": "defuncion de la madre",
        "pregunta": "¿Qué permiso me dan por la defunción de mi madre?",
        "estado": 200,
        "contiene": ["cuatro días hábiles"],
        "fuentes": [cita(1, "66")],
    },
]
