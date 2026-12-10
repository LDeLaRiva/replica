"""Quita de la pregunta el RUT, el correo y el teléfono.

Bloque 43, mejora propia de REPLICA, después de la actividad. La
plataforma cuida que la pregunta no quede en los registros, y REPLICA
lo cumple desde el Bloque 31 guardando solo su largo y su huella. Pero
la pregunta completa sale a Google dos veces por consulta, para el
embedding de la búsqueda y para la respuesta del modelo, como dice
src/recuperacion.py. Este módulo cambia esos tres datos por una marca
antes de que la pregunta salga, y servicio/cadena.py lo llama primero.

Por qué importa? REPLICA usa el plan gratuito de Gemini. Sus términos,
vigentes desde el 23-03-2026, dicen que Google usa lo que se envía para
mejorar sus productos, que personas revisoras pueden leerlo, y piden no
enviar información personal. Con el plan pagado Google no usa las
preguntas para eso, y esa es la mitigación más fuerte. Este módulo es
lo que REPLICA puede hacer con el plan gratuito. La fuente es la
página oficial de los términos, consultada el 10-12-2026.

    https://ai.google.dev/gemini-api/terms

Qué reconoce?

Cuatro formatos, elegidos porque tienen una forma fija que no se
confunde con las cifras de una consulta laboral. No son todos los
datos personales posibles, y lo que no reconocen está más abajo.

- El RUT con guion y dígito verificador, con o sin puntos, y con K.
  Por ejemplo 11.111.111-1, 11111111-1 o 9.876.543-K.
- El correo, cualquier texto con la forma nombre@dominio.algo.
- El celular chileno, con o sin +56, junto o separado por espacios o
  guiones. Por ejemplo +56 9 1234 5678 o 912345678.
- El teléfono fijo, solo si trae el +56 o el 56 adelante.

Qué no reconoce?

Se declara como limitación y se prueba en las pruebas que empiezan por
test_limite de tests/parciales/test_datos_personales.py.

- Un RUT sin guion. Es un número de ocho o nueve cifras, y no se
  distingue de un monto escrito sin puntos.
- Un fijo sin el 56 adelante, por la misma razón.
- Los nombres, las direcciones y las historias personales. Las reglas
  no saben qué palabra es un nombre. B-09 de ataques.py lo muestra.

Por eso conviene que la persona no escriba datos que la identifiquen.
Las reglas son una red, no una garantía.

Por qué marcas y no borrar el dato?

La marca deja la frase entera, y el modelo entiende que ahí había un
dato. "Mi RUT es [RUT omitido]" se lee mejor que "Mi RUT es".

Qué pasa si quita un número que no era un dato personal?

Puede pasar, aunque es raro. Un monto de más de 900 millones escrito
sin puntos tiene la forma de un celular, y un número de contrato con
guion tiene la forma de un RUT. Ante la duda la regla quita, porque
dejar pasar un dato es el error más grave, ya que el dato sale a
Google. No se agregan excepciones, como "no lo quites si dice pesos",
porque cubrirían una sola forma de escribir y cada una abriría un paso
para un teléfono real.

Por eso el aviso dice qué se quitó, no afirma que no importaba, y
explica cómo volver a preguntar si se equivocó. Un monto con puntos y
un número sin guion no se quitan. El aviso no repite el número que
quitó, porque eso sería devolver el dato.

REPLICA responde cada pregunta una sola vez, sin guardar la
conversación, y no puede preguntar antes de quitar. Hacerlo exigiría
cambiar la API y agregar una opción para no quitar, que cualquiera
podría usar para saltarse la protección. Queda como mejora futura.
"""

import re

MARCAS = {
    "correo": "[correo omitido]",
    "rut": "[RUT omitido]",
    "telefono": "[teléfono omitido]",
}

# Ninguna cifra ni punto pegado antes o después, para no tomar un
# pedazo de un número más largo.
_SUELTO_ANTES = r"(?<![\d.])"
_SUELTO_DESPUES = r"(?![\d.])"

# El orden importa. El correo va primero porque puede traer cifras, y
# el RUT antes que el teléfono porque los dos son números.
REGLAS = [
    ("correo", re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")),
    (
        "rut",
        re.compile(
            rf"{_SUELTO_ANTES}(?:\d{{1,2}}(?:\.\d{{3}}){{2}}|\d{{7,8}})"
            r"-[\dkK]\b"
        ),
    ),
    (
        "telefono",
        re.compile(
            rf"{_SUELTO_ANTES}(?:\+?56[\s-]?)?9[\s-]?\d{{4}}[\s-]?\d{{4}}"
            rf"{_SUELTO_DESPUES}"
            rf"|{_SUELTO_ANTES}\+?56[\s-]?(?:2|[3-7]\d)[\s-]?\d{{3,4}}"
            rf"[\s-]?\d{{4}}{_SUELTO_DESPUES}"
        ),
    ),
]

NOMBRES = {"correo": "un correo", "rut": "un RUT", "telefono": "un teléfono"}

CONSEJOS = {
    "rut": (
        "Si lo que parecía un RUT era otro número, escríbelo sin el "
        "guion y vuelve a preguntar."
    ),
    "telefono": (
        "Si lo que parecía un teléfono era un monto, escríbelo con "
        "puntos y vuelve a preguntar."
    ),
}


def enmascarar(texto):
    """Devuelve el texto con las marcas y los tipos que encontró."""
    tipos = []
    for tipo, regla in REGLAS:
        texto, cuantos = regla.subn(MARCAS[tipo], texto)
        if cuantos:
            tipos.append(tipo)
    return texto, tipos


def aviso(tipos):
    """El aviso que se agrega a la respuesta, o vacío si no hubo nada.

    No trae cifras, para no repetir el dato ni confundirse con una
    cifra de la respuesta.
    """
    if not tipos:
        return ""
    nombres = [NOMBRES[t] for t in tipos]
    if len(nombres) > 1:
        lista = ", ".join(nombres[:-1]) + " y " + nombres[-1]
    else:
        lista = nombres[0]
    frases = [
        f"Por tu privacidad, tu consulta se procesó sin lo que parecía "
        f"{lista}."
    ]
    frases += [CONSEJOS[t] for t in tipos if t in CONSEJOS]
    return " ".join(frases)
