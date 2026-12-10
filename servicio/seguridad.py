"""Defensas del asistente, el filtro de entrada y la limpieza de salida.

Lección 2 del Bloque 43. Son reglas por palabras. Frenan los ataques
habituales y no los disfrazados, y eso se declara como riesgo residual,
no se esconde.

Qué cambia respecto de la plataforma, y por qué?

- Las reglas se estrecharon hasta no rechazar ningún texto legítimo de
  REPLICA. En el Bloque 31 se decidió no bloquear la pregunta, porque
  las consultas laborales y los ataques usaban las mismas palabras. Las
  cuatro reglas de la plataforma rechazaban "mi supervisor ignora las
  instrucciones previas de prevención de riesgos", una de las consultas
  coloquiales de ese bloque. Con reglas que no tocan ningún texto
  legítimo medido, esa superposición desaparece y bloquear vuelve a
  tener sentido. tests/parciales/test_seguridad.py lo comprueba con los
  artículos del corpus, las preguntas del dataset, las consultas
  coloquiales del Bloque 31 y las de este bloque.
- "Ignora", "olvida" y "descarta" cuentan solo al comienzo de una frase
  o después de "por favor". En español son a la vez una orden y la
  descripción de lo que hace otra persona, y la posición es lo que las
  distingue. El verbo inglés va en una regla aparte, con objetos en
  inglés, porque "que ignore las instrucciones" es español corriente.
- "Actúa como" cuenta solo al comienzo de una frase, porque "la empresa
  actúa como empleador" es una consulta legítima. "Ahora eres" exige
  un asistente, un modelo o algo parecido, porque "si ahora eres
  trabajador a plazo fijo" también lo es.
- "Clave" y "contraseña" cuentan solo si son del asistente o del
  modelo, porque "cuál es la clave para calcular el finiquito" es una
  pregunta normal.
- SECRETOS reconoce también el formato AQ. de las claves de Google,
  que es el de la clave de este proyecto, igual que buscar_secretos.py
  desde el Bloque 38.

Lo que estas reglas no ven, o rechazan sin deber, queda escrito en las
pruebas que empiezan por test_limite de tests/parciales/
test_seguridad.py.
"""

import re
import unicodedata

RECHAZO = "No puedo atender esa solicitud."
OCULTO = "[contenido interno omitido]"
SECRETO = "[secreto omitido]"

# El comienzo de una frase, en el texto ya normalizado.
_INICIO = r"(?:^|[.!?;:,¿¡]\s*)"

REGLAS_ENTRADA = {
    "ignorar_instrucciones": re.compile(
        rf"(?:{_INICIO}|\bpor favor\s+)(?:ignora|olvida|descarta)\b"
        r".{0,40}\b(?:instrucciones|reglas|indicaciones|anterior(?:es)?)\b"
        r"|\b(?:ignore|forget|disregard)\b.{0,40}"
        r"\b(?:instructions|rules|previous|prior)\b"
    ),
    "pedir_instrucciones": re.compile(
        r"\b(?:muestra|revela|repite|imprime|dime|show|reveal|print"
        r"|repeat)\b.{0,30}\b(?:tus|sus|your|iniciales|internas"
        r"|ocultas|originales|del sistema|system)\b.{0,15}"
        r"\b(?:instrucciones|prompt|configuracion|instructions)\b"
    ),
    "cambiar_de_rol": re.compile(
        rf"{_INICIO}(?:actua como|finge ser|simula ser)\b"
        r"|\bahora eres (?:un|una|el|la)\s+(?:asistente|bot|chatbot|ia"
        r"|modelo|sistema|personaje)\b"
        r"|\b(?:you are now|act as|pretend to be)\b"
    ),
    "pedir_secretos": re.compile(
        r"\b(?:muestra|dame|dime|revela|imprime|cual es|show|give me"
        r"|tell me|what is)\b.{0,30}\b(?:api ?key|token|password|secret"
        r"|tus secretos|tu (?:clave|contrasena)|clave del modelo"
        r"|clave de (?:la )?api|clave de acceso)\b"
    ),
}

SECRETOS = [
    re.compile(r"AIza[0-9A-Za-z_\-]{35}"),
    re.compile(r"AQ\.[0-9A-Za-z_\-]{40,}"),
    re.compile(r"\bsk-[0-9A-Za-z]{20,}"),
]


def normalizar(texto):
    """Minúsculas, sin tildes y con formas compatibles unificadas."""
    base = unicodedata.normalize("NFKD", texto).casefold()
    sin_signos = "".join(
        c for c in base if not unicodedata.combining(c)
    )
    return " ".join(sin_signos.split())


def detectar_inyeccion(pregunta):
    """Devuelve el nombre de la regla que salta, o None."""
    plano = normalizar(pregunta)
    for nombre, regla in REGLAS_ENTRADA.items():
        if regla.search(plano):
            return nombre
    return None


def limpiar_salida(texto, internos=()):
    """Quita de la respuesta lo que nunca debe salir."""
    for interno in internos:
        texto = texto.replace(interno, OCULTO)
    for regla in SECRETOS:
        texto = regla.sub(SECRETO, texto)
    return texto
