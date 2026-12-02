"""La funcionalidad del servicio (Bloque 35).

Es la segunda de las tres capas. Recibe una pregunta y devuelve la
respuesta con sus citas, sin nada de HTTP. Para eso llama al flujo del
Módulo 2, que vive en servicio_rag.py, y no lo copia.

No se corre solo. Lo importa servicio/main.py.

Consume API en cada consulta, una generación y un embedding. La
primera consulta construye además el índice si vectorstore/ está
vacía, con veintidós embeddings.

Por qué llama a servicio_rag.py y no copia el flujo?

La lección pide reemplazar el cuerpo de responder por la llamada al
flujo propio. Copiarlo dejaría dos versiones que se pueden
desincronizar sin que nada avise, y test_gate2.py dejaría de probar el
código que corre el servicio.

La llamada funciona cuando el comando se corre desde la raíz, que es
la misma condición de la lección para uvicorn servicio.main:app y para
verificar_servicio.py. El índice y los logs no dependen de eso, porque
servicio_rag.py y logging_rag.py los ubican desde su propio archivo.

Por qué el modelo se crea en la primera consulta?

La lección pide construir la cadena la primera vez que se usa y no al
importar, para que el servicio arranque y muestre /docs sin clave.
Importar servicio_rag.py carga el .env y prepara el archivo de logs,
pero no crea el cliente de Gemini. Lo crea crear_modelo, que aquí se
llama recién en la primera consulta, junto con asegurar_indice. Las
consultas siguientes reutilizan el mismo modelo.

Por qué la falta de clave se convierte en RuntimeError?

crear_modelo termina con SystemExit cuando falta GEMINI_API_KEY o
AI_MODEL. En la terminal es lo correcto, porque ahí servicio_rag.py es
el programa entero. En el servicio el programa es el servidor, y esa
orden de terminar no debería llegar hasta él. Como RuntimeError, solo
falla esa consulta, y verificar_servicio.py la cuenta como FALLA con
el aviso a la vista. Desde el Bloque 36, servicio/errores.py responde
ese caso como un 500 con un mensaje genérico, sin el detalle.

Por qué se quitan los espacios del final?

El texto del modelo llega tal cual, a veces con un salto de línea al
final. CA-03 compara la frase de abstención exacta, y ese salto de
línea la haría fallar sin que la respuesta esté mal.
"""

import servicio_rag

# El modelo se crea en la primera consulta y queda guardado aquí para
# las siguientes. Al importar este archivo vale None.
_modelo = None


def _obtener_modelo():
    """Devuelve el modelo, y la primera vez lo crea y asegura el índice."""
    global _modelo
    if _modelo is None:
        try:
            modelo = servicio_rag.crear_modelo()
        except SystemExit as falta:
            raise RuntimeError(str(falta)) from None
        servicio_rag.asegurar_indice()
        # Se guarda después de asegurar el índice. Si eso falla, la
        # consulta siguiente vuelve a intentar las dos cosas.
        _modelo = modelo
    return _modelo


def responder(pregunta):
    """Devuelve el texto de la respuesta y la lista de sus citas."""
    salida = servicio_rag.responder(pregunta, _obtener_modelo())
    citas = [
        f"{marcador} {articulo}"
        for marcador, articulo in salida["citas"]
    ]
    return salida["respuesta"].strip(), citas
