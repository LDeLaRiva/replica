"""Corre la cadena un paso a la vez y muestra la forma de cada salida.

Es el script de la segunda lección del Bloque 39, adaptado a la cadena
de este proyecto. Usa el índice y el modelo reales, así que necesita la
clave en el .env y consume un embedding y una generación. Se corre
desde la raíz, sin Docker.

Uso:
  python diagnostico.py
  python diagnostico.py "otra pregunta"
"""

import sys

import servicio_rag
from servicio import cadena


def forma(valor):
    """Resume un valor sin mostrarlo entero."""
    if isinstance(valor, (list, tuple)):
        tipos = sorted({type(e).__name__ for e in valor})
        return f"{type(valor).__name__} de {len(valor)} elemento(s) {tipos}"
    if isinstance(valor, dict):
        return f"dict con las claves {sorted(valor)}"
    return f"{type(valor).__name__}: {str(valor)[:45]!r}"


def paso(nombre, funcion, *args):
    """Ejecuta un componente y dice ok con su forma, o FALLA y se detiene."""
    try:
        resultado = funcion(*args)
    except Exception as error:
        print(f"FALLA {nombre} -> {type(error).__name__}: {error}")
        raise SystemExit(1)
    print(f"ok    {nombre} -> {forma(resultado)}")
    return resultado


def main(pregunta):
    modelo = servicio_rag.crear_modelo()
    servicio_rag.asegurar_indice()
    documentos = paso("recuperar", cadena.recuperar, pregunta)
    limpios, _ = paso(
        "filtrar", cadena.filtrar_documentos_sospechosos, documentos
    )
    if not limpios:
        print("fin   sin documentos limpios, la cadena no llama al modelo")
        return
    contexto, citas = paso(
        "construir_prompt", cadena.formatear_contexto, limpios
    )
    prompt = cadena.PROMPT_TEMPLATE.format(contexto=contexto,
                                           pregunta=pregunta)
    respuesta = paso("generar", modelo.invoke, prompt)
    texto = paso("texto del modelo", cadena.texto_de, respuesta)
    paso("empaquetar", cadena.fuentes_citadas, texto, citas)


if __name__ == "__main__":
    main(" ".join(sys.argv[1:]) or servicio_rag.PREGUNTA_DE_EJEMPLO)
