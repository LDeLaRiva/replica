"""La configuración que el servicio lee del entorno (Bloque 38).

Reúne lo que /salud informa de la configuración, el entorno en que
corre el servicio y si el modelo tiene lo que necesita para responder.
Nada se lee al importar el archivo. Cada función lee el entorno recién
cuando alguien la llama, así el servicio arranca y muestra /docs y
/salud aunque falte la clave.

No se corre solo. Lo importa servicio/main.py.

No consume API.

Qué cambia respecto del config.py de la lección?

Son dos cosas.

modelo_configurado revisa GEMINI_API_KEY y también AI_MODEL, porque el
servicio necesita las dos para responder. Con la clave y sin el nombre
del modelo, la primera consulta falla igual, y /salud diría
"configurado" sin que fuera cierto. Si falta cualquiera de las dos,
/salud dice "sin clave".

No están clave_modelo ni ConfiguracionIncompleta, la excepción que esa
función lanza. En la lección, clave_modelo entrega la clave cuando la
cadena la necesita por primera vez. En este proyecto eso ya lo hace
crear_modelo, en servicio_rag.py, que revisa las dos variables y crea
el modelo recién en la primera consulta. Una segunda función para lo
mismo quedaría sin nadie que la llame, y conectarla obligaría a cambiar
servicio_rag.py, que es código del Gate 2.

Por qué ENTORNO tiene valor por omisión y la clave no?

ENTORNO es configuración. Dice si el servicio corre en desarrollo o en
producción, y conocer ese dato no le da poder a nadie, así que puede
tener un valor por omisión y documentarse abiertamente. La clave es un
secreto, y para un secreto no existe un valor razonable por omisión.
Si falta, la primera consulta responde 500 con el mensaje genérico.
"""

import os


def entorno():
    """Devuelve el entorno, que no es secreto y vale desarrollo si falta."""
    return os.environ.get("ENTORNO", "desarrollo")


def modelo_configurado():
    """Dice si están la clave y el modelo, sin devolver ninguno de los dos."""
    return all(os.environ.get(n) for n in ("GEMINI_API_KEY", "AI_MODEL"))
