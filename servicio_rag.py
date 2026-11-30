"""Servicio RAG legal completo, de punta a punta (Gate 2).

Qué hace? Une en un solo flujo las piezas que este proyecto fue
construyendo bloque por bloque. Indexa si hace falta, recupera, filtra
el contexto recuperado antes de armar el prompt, llama al modelo,
registra el consumo y devuelve la respuesta con sus fuentes y su
auditoría, todo bajo un mismo `trace_id`.

Cómo se corre? desde la raíz del proyecto.

    python servicio_rag.py                 una consulta de ejemplo
    python servicio_rag.py "mi pregunta"   la que tú quieras
    python servicio_rag.py --supervision   el punto de supervision

Por qué este archivo vive en la raíz y no en `src/`? Los otros
archivos de este módulo viven en `src/`, que es donde vive el código
de este repositorio, y así quedó declarado en cada uno. Este es la
excepción, porque la actividad del Gate 2 lo corre desde la raíz y
con ese nombre.

    Antes de ejecutar "python3 servicio_rag.py" (o "python
    servicio_rag.py" en Windows)

Puesto en `src/`, ese comando falla con un error de archivo no
encontrado, y el primer criterio no compensable es justamente que el
pipeline corra. El comando manda sobre la convención.

Qué NO reconstruye? Nada. Importa de los módulos del proyecto el
índice, la plantilla del prompt, el formateador del contexto, el
lector de citas, el logging con `trace_id`, el filtro de inyección y
el grafo de supervisión. Un servicio que rearmara cualquiera de esas
piezas dejaría dos versiones que se pueden desincronizar, que es el
criterio de este proyecto desde el Bloque 28.

Las desviaciones del ejemplo de referencia, y por qué cada una.

Primera. El filtro corre **entre** la recuperación y el armado del
prompt, y no dentro de `construir_prompt`. Esa función de
`recuperacion.py` recupera y arma el prompt en un solo paso, así que
llamarla dejaría el filtro después del prompt. Es el error que la
lección del ensayo nombra entre los frecuentes, "el filtro de
inyección corre después de armar el prompt, no antes [...] igual va a
pasar la inyección del contenido sospechoso al prompt".

Segunda. Hay un camino para cuando el filtro descarta todo. Si
después de filtrar no queda ningún documento limpio, el servicio no
llama al modelo, devuelve la frase de abstención del proyecto y deja
un evento `sin_contexto_confiable` en el log. La lección lo nombra,
"el pipeline [...] seguiría adelante con limpios vacío, armaría un
contexto vacío y le pediría al modelo que respondiera igual".

Tercera. El modelo entra por parámetro. Es la convención de este
repositorio desde `recuperacion.py`, y es lo que permite que
`test_gate2.py` pruebe este mismo código con un modelo falso, sin
clave y sin cuota.

Cuarta. Las rutas del índice se resuelven contra la ubicación de este
archivo y no contra el directorio actual. `CARPETA_INDICE` vale
`"vectorstore/"`, que es relativo, y correr el servicio desde otra
carpeta crearía un índice nuevo y vacío sin lanzar ningún error. Es
el fallo más silencioso de esta etapa y está advertido en la cabecera
de `recuperacion.py`.

Quinta. El servicio indexa solo si no hay nada en disco. Quien clone
este repositorio no recibe el índice, porque `vectorstore/` está en
el `.gitignore`, así que la primera corrida lo construye. Cuesta
veintidós llamadas de embedding y el servicio lo avisa antes de
gastarlas.

Sexta. `fuentes` devuelve los marcadores que el modelo escribió, del
tipo `[1]`, y no el nombre de la fuente. El modelo cita por número y
este programa traduce ese número a su artículo, que es la decisión
del Bloque 26. La tabla de errores de la lección pide exactamente
este ajuste, "haz que la lista fuentes use los mismos identificadores
que la respuesta cita". La traducción completa va en `citas`.

Séptima. El servicio comprueba que ningún número citado sea inválido.
No lo pide la actividad. En una respuesta legal, un `[9]` cuando se
pasaron tres bloques es una fuente inventada, y `fuentes_citadas` ya
lo detecta.

Octava. El servicio comprueba la clave antes de tocar el índice y, si
falta, nombra las cuatro cosas que sí se pueden verificar sin ella. El
chequeo de `src/indexar_corpus.py` vive dentro de su
`if __name__ == "__main__"`, así que al importar `construir` no corre,
y una clave ausente daba un error de validación desde dentro de la
librería. Es el caso de quien clona el repositorio y todavía no puso
su `.env`.

Novena. `fuentes` y `citas` usan el corchete tal como el modelo lo
escribió, y no el número reconstruido. El modelo a veces subnumera,
`[3.1]` en vez de `[3]`, y la comprobación del criterio 2 busca en la
respuesta las cadenas de `fuentes`. Con el número reconstruido, una
respuesta que cita `[3.1]` quedaría informada como una respuesta que
no cita su fuente. `citas` muestra todos los corchetes de cada
bloque, porque es lo que el lector busca, y `fuentes` lleva uno por
bloque, que es lo que la comprobación necesita.

"""

import io
import logging
import os
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "src"))

from dotenv import load_dotenv
from langchain_core.documents import Document

from indexar_corpus import (
    CARPETA_INDICE,
    COLECCION,
    cargar_vectorstore,
    hay_algo_en_disco,
    indexar_corpus,
    preparar_documentos,
)
from logging_rag import (
    JsonFormatter,
    filtrar_documentos_sospechosos,
    huella,
    logger,
    registrar_consumo,
    texto_de,
    trace_id_var,
)
from recuperacion import (
    CITA,
    MARCADOR,
    PROMPT_TEMPLATE,
    RECUPERADOS,
    SIN_CONTEXTO,
    formatear_contexto,
    fuentes_citadas,
)

load_dotenv()


# La carpeta del indice, resuelta contra este archivo. Asi el
# servicio apunta siempre al mismo indice sin importar desde donde
# se ejecute.
CARPETA = str(RAIZ / CARPETA_INDICE)

PREGUNTA_DE_EJEMPLO = (
    "¿cómo se calcula la indemnización por años de servicio?"
)

ANCHO = 68

AYUDA_SIN_CLAVE = """
  Sin la clave, estas cuatro cosas si se pueden verificar.

    python verificar_entorno.py           que falta y donde
    python -m pytest test_gate2.py -v     8 pruebas, 1 se omite
    python rubrica_gate2.py               la rubrica y el puntaje
    python servicio_rag.py --supervision  el punto de supervision

  Las ocho pruebas cubren los cuatro criterios no compensables del
  Gate. Reciben sus documentos y su modelo ya armados, asi que no
  llaman a la API.
"""


def marcadores_escritos(respuesta: str) -> dict[int, list[str]]:
    """Empareja cada bloque citado con los corchetes que lo citaron.

    La etiqueta de un bloque es el corchete entero donde apareció, de
    modo que siempre es una subcadena literal de la respuesta.

    El modelo cita casi siempre `[3]`, y a veces subnumera, `[3.1]`,
    y a veces junta varios bloques en un corchete, `[1, 4]`.
    `fuentes_citadas` resuelve las dos formas al mismo bloque, el 3,
    pero el lector de la respuesta ve el corchete que el modelo
    escribió. Si `fuentes` devolviera `[3]` cuando el texto dice
    `[3.1]`, la comprobación del criterio 2 buscaría en la respuesta
    una cadena que no está, y el servicio informaría que la respuesta
    no cita su fuente cuando sí la cita.

    Devuelve los corchetes en el orden en que aparecieron, sin
    repetir.
    """
    vistos: dict[int, list[str]] = {}
    for grupo in CITA.findall(respuesta):
        # El corchete entero, tal como esta en el texto. Asi cada
        # etiqueta es una subcadena literal de la respuesta, tambien
        # cuando el modelo cita varios bloques juntos, [1, 4].
        etiqueta = f"[{grupo}]"
        for marcador in MARCADOR.findall(grupo):
            numero = int(marcador.split(".")[0])
            if etiqueta not in vistos.setdefault(numero, []):
                vistos[numero].append(etiqueta)
    return vistos


def con_espia_de_logs(funcion):
    """Corre la función y devuelve su resultado y los logs que emitió.

    Agrega un manejador de memoria al lado de los que ya hay, en vez
    de reemplazarlos, para que los logs sigan saliendo por pantalla y
    al archivo mientras se capturan. Lo quita en un `finally`.

    Sirve para comprobar el criterio 3 sobre la corrida misma y no
    sobre una corrida anterior.
    """
    memoria = io.StringIO()
    espia = logging.StreamHandler(memoria)
    espia.setFormatter(JsonFormatter())
    logger.addHandler(espia)
    try:
        return funcion(), memoria.getvalue()
    finally:
        logger.removeHandler(espia)


def exigir_clave() -> None:
    """Corta con un mensaje util si falta la clave o el modelo.

    Va antes de `asegurar_indice` porque el chequeo equivalente de
    `indexar_corpus.py` vive en su `if __name__ == "__main__"` y al
    importar `construir` no corre. Sin esto, una clave ausente da un
    error de validacion desde dentro de la libreria.
    """
    faltan = [n for n in ("GEMINI_API_KEY", "AI_MODEL")
              if not os.environ.get(n)]
    if not faltan:
        return
    raise SystemExit(
        f'\n  Falta {" y ".join(faltan)} en tu archivo ".env".\n'
        + AYUDA_SIN_CLAVE
    )


def coleccion_con_contenido(carpeta: str, coleccion: str) -> bool:
    """Dice si esa colección tiene fragmentos, no solo la carpeta.

    La tabla de errores de la actividad pide comprobar el contenido
    y no el disco, "comprueba antes si el índice ya tiene contenido
    (vectorstore.get()["ids"])". Una carpeta con archivos de otra
    colección pasaría la comprobación del disco y dejaría al
    servicio consultando una colección vacía.

    Si la comprobación misma falla, por ejemplo porque falta la
    credencial que el cliente de embeddings necesita para
    construirse, informa que no hay contenido. Vale más indexar de
    más que consultar un índice vacío.
    """
    try:
        return bool(cargar_vectorstore(carpeta, coleccion).get()["ids"])
    except Exception as error:
        print(f"  No pude leer la coleccion {coleccion}, {error}")
        return False


def asegurar_indice(carpeta: str = CARPETA,
                    coleccion: str = COLECCION) -> bool:
    """Construye el índice si no existe. Devuelve si lo construyó.

    El índice no viaja en el repositorio, así que la primera corrida
    después de clonar lo arma. Cuesta una llamada de embedding por
    fragmento y el servicio lo avisa antes de gastarlas.

    Mira el disco y además el contenido de la colección, porque una
    carpeta con archivos de otra colección no es un índice para esta
    consulta.
    """
    if hay_algo_en_disco(carpeta):
        if coleccion_con_contenido(carpeta, coleccion):
            return False
        print("  La carpeta del indice existe pero la coleccion")
        print(f"  {coleccion} no tiene fragmentos.")
        print()

    print("  No hay indice en disco. Construyendolo, esto gasta una")
    print("  llamada de embedding por fragmento y se hace una sola")
    print("  vez.")
    print()
    textos, metadatos = preparar_documentos()
    indexar_corpus(textos, metadatos, carpeta, coleccion)
    print()
    return True


def recuperar(pregunta: str, k: int = RECUPERADOS,
              carpeta: str = CARPETA,
              coleccion: str = COLECCION) -> list[Document]:
    """Trae los k fragmentos más cercanos. No indexa nada."""
    vectorstore = cargar_vectorstore(carpeta, coleccion)
    return vectorstore.as_retriever(
        search_kwargs={"k": k}).invoke(pregunta)


def responder(pregunta: str, modelo: object,
              k: int = RECUPERADOS,
              documentos: list[Document] | None = None,
              ) -> dict[str, object]:
    """Procesa una consulta completa y devuelve todo lo que produjo.

    El orden importa y es el que pide la lección del ensayo.
    Recuperar, filtrar, armar el contexto, armar el prompt, llamar al
    modelo. El filtro va antes del prompt para que un documento
    sospechoso no llegue a él.

    Args:
        modelo: el modelo de lenguaje ya creado. Entra por parámetro
            para que se pueda correr con uno falso.
        documentos: si se pasan, se usan tal cual y no se toca el
            índice. Es como la actividad del Bloque 31 pide probar
            el filtro, con documentos armados a mano.
    """
    token = trace_id_var.set("trace-" + os.urandom(4).hex())
    tiempos: dict[str, float] = {}

    try:
        logger.info("consulta recibida", extra={"extra_data": {
            "evento": "consulta_recibida",
            "pregunta_len": len(pregunta),
            "pregunta_huella": huella(pregunta),
        }})

        resultado: dict[str, object] = {
            "trace_id": trace_id_var.get(),
            "respuesta": "",
            "fuentes": (),
            "citas": (),
            "auditoria": {
                "pregunta_len": len(pregunta),
                "pregunta_huella": huella(pregunta),
                "k": k,
                "sin_contexto_confiable": False,
                "citas_invalidas": (),
                "consumo": None,
                "tiempos_ms": tiempos,
            },
        }
        auditoria = resultado["auditoria"]

        inicio = time.perf_counter()
        if documentos is None:
            documentos = recuperar(pregunta, k)
        tiempos["recuperacion"] = round(
            (time.perf_counter() - inicio) * 1000, 2)

        limpios, descartados = filtrar_documentos_sospechosos(
            documentos)
        logger.info("contexto filtrado", extra={"extra_data": {
            "evento": "contexto_filtrado",
            "n_recuperados": len(documentos),
            "n_limpios": len(limpios),
            "n_descartados": len(descartados),
        }})
        auditoria["n_recuperados"] = len(documentos)
        auditoria["n_limpios"] = len(limpios)
        auditoria["n_descartados"] = len(descartados)

        # El camino que la leccion del ensayo nombra. Sin documentos
        # limpios no se llama al modelo, porque un contexto vacio
        # produce una respuesta sin ningun respaldo.
        if not limpios:
            logger.warning(
                "sin contexto confiable", extra={"extra_data": {
                    "evento": "sin_contexto_confiable",
                    "n_recuperados": len(documentos),
                    "n_descartados": len(descartados),
                }})
            auditoria["sin_contexto_confiable"] = True
            resultado["respuesta"] = SIN_CONTEXTO
            return resultado

        contexto, citas = formatear_contexto(limpios)
        prompt = PROMPT_TEMPLATE.format(contexto=contexto,
                                        pregunta=pregunta)

        inicio = time.perf_counter()
        respuesta_cruda = modelo.invoke(prompt)
        tiempos["generacion"] = round(
            (time.perf_counter() - inicio) * 1000, 2)

        texto = texto_de(respuesta_cruda)
        resultado["respuesta"] = texto
        auditoria["consumo"] = registrar_consumo(respuesta_cruda)

        citadas = fuentes_citadas(texto, citas)
        escritos = marcadores_escritos(texto)

        def etiquetas(numero: int) -> list[str]:
            return escritos.get(numero) or [f"[{numero}]"]

        # `citas` muestra todos los corchetes de ese bloque, que es lo
        # que el lector busca. `fuentes` lleva uno por bloque, que es
        # lo que la comprobacion del criterio 2 busca en el texto.
        resultado["citas"] = tuple(
            (", ".join(etiquetas(numero)), fuente)
            for numero, fuente in citadas)
        resultado["fuentes"] = tuple(
            etiquetas(numero)[0] for numero, _fuente in citadas)
        auditoria["citas_invalidas"] = tuple(
            etiquetas(numero)[0] for numero, fuente in citadas
            if "nv" in fuente and "lida" in fuente
        )

        tiempos["total"] = round(sum(
            v for clave, v in tiempos.items() if clave != "total"), 2)

        logger.info("respuesta entregada", extra={"extra_data": {
            "evento": "respuesta_entregada",
            "respuesta_len": len(texto),
            "n_fuentes": len(resultado["fuentes"]),
            "n_citas_invalidas": len(auditoria["citas_invalidas"]),
            "tiempos_ms": tiempos,
        }})
        return resultado

    finally:
        trace_id_var.reset(token)


def crear_modelo() -> object:
    """Crea el modelo real del proyecto, con el nombre del entorno."""
    from langchain_google_genai import ChatGoogleGenerativeAI

    if not os.environ.get("GEMINI_API_KEY"):
        raise SystemExit(
            'Falta GEMINI_API_KEY. Definela en tu archivo ".env".'
        )
    if not os.getenv("AI_MODEL"):
        raise SystemExit(
            'Falta AI_MODEL. Es el nombre del modelo de chat y va en '
            'el mismo archivo ".env".'
        )
    return ChatGoogleGenerativeAI(model=os.getenv("AI_MODEL"))


def ejecutar_servicio(pregunta: str, modelo: object | None = None,
                      documentos: list[Document] | None = None,
                      ) -> tuple[str, tuple[str, ...]]:
    """La respuesta y sus fuentes, que es lo que prueba el Gate.

    Es la firma que espera `test_gate2.py`, con dos parámetros más
    que tienen un valor por defecto, de modo que llamarla con solo
    la pregunta sigue funcionando igual.

    Con los dos en None hace la consulta real, indexa si hace falta
    y crea el modelo del proyecto.

    Pasándole un modelo falso y unos documentos, corre este mismo
    código **sin clave y sin gastar cuota**. Eso hace falta porque
    recuperar cuesta el embedding de la pregunta aunque el modelo
    sea falso, y una prueba automática que dependa de la cuota no
    da el mismo resultado todas las veces.
    """
    if modelo is None:
        asegurar_indice()
        modelo = crear_modelo()
    salida = responder(pregunta, modelo, documentos=documentos)
    return salida["respuesta"], salida["fuentes"]


def crear_supervision() -> tuple[object, dict[str, object]]:
    """El grafo de supervisión y el estado con que se invoca.

    Es la firma que espera `test_gate2.py`. El grafo vive en
    `src/grafo_supervision.py` y aquí solo se expone, para que el
    servicio tenga una sola puerta.
    """
    from grafo_supervision import HUELLA_ACTUAL, app_despliegue

    return app_despliegue, {"huella_nueva": HUELLA_ACTUAL,
                            "aprobado": False}


def envolver(texto: str, ancho: int = ANCHO) -> list[str]:
    """Parte el texto en líneas cortas para leerlo en pantalla."""
    lineas: list[str] = []
    actual = ""
    for palabra in texto.split():
        if actual and len(actual) + 1 + len(palabra) > ancho:
            lineas.append(actual)
            actual = palabra
        else:
            actual = f"{actual} {palabra}".strip()
    if actual:
        lineas.append(actual)
    return lineas


def mostrar_supervision() -> None:
    """Corre el punto de supervisión humana y muestra las dos fases."""
    from langgraph.types import Command

    from grafo_supervision import nueva_config

    app, entrada = crear_supervision()
    config = nueva_config("servicio")

    print("=" * 70)
    print("  EL PUNTO DE SUPERVISION HUMANA")
    print("=" * 70)
    print()

    pausado = app.invoke(entrada, config=config)
    if "__interrupt__" not in pausado:
        raise SystemExit(
            "El grafo no se detuvo. Revisa el checkpointer y el "
            "thread_id de src/grafo_supervision.py"
        )
    pendiente = app.get_state(config).interrupts[0].value
    print("  PAUSADO, esperando una decision humana")
    print(f"    motivo   {pendiente['motivo']}")
    print(f"    version  {pendiente['huella_propuesta']}")
    print()

    final = app.invoke(Command(resume=True), config=config)
    print("  REANUDADO con la aprobacion")
    print(f"    aprobado {final['aprobado']}")
    print(f"    quedan interrupciones pendientes "
          f"{'__interrupt__' in final}")
    print()


def main() -> None:
    if "--supervision" in sys.argv:
        mostrar_supervision()
        return

    exigir_clave()

    sueltos = [a for a in sys.argv[1:] if not a.startswith("--")]
    pregunta = sueltos[0] if sueltos else PREGUNTA_DE_EJEMPLO

    print()
    print("=" * 70)
    print("  SERVICIO RAG LEGAL")
    print("=" * 70)
    print(f"\n  indice      {CARPETA}")
    print(f"  coleccion   {COLECCION}")
    print(f"  k           {RECUPERADOS}")
    print(f"  modelo      {os.getenv('AI_MODEL', 'sin AI_MODEL')}")
    print()

    construido = asegurar_indice()
    if not construido:
        print("  El indice ya estaba en disco, no se gasto ninguna")
        print("  llamada de embedding por indexar.")
        print()

    modelo = crear_modelo()

    print("  LA CONSULTA")
    for linea in envolver(pregunta):
        print(f"    {linea}")
    print()
    print("  LOS LOGS DE ESTA CONSULTA")

    salida, logs_de_la_corrida = con_espia_de_logs(
        lambda: responder(pregunta, modelo))

    auditoria = salida["auditoria"]
    print()
    print("  LA RESPUESTA")
    for linea in envolver(salida["respuesta"]):
        print(f"    {linea}")

    print()
    print("  LAS FUENTES")
    if not salida["citas"]:
        print("    ninguna, la respuesta no trae numeros entre "
              "corchetes")
    for marcador, fuente in salida["citas"]:
        print(f"    {marcador}  {fuente}")

    print()
    print("  LA AUDITORIA")
    print(f"    trace_id            {salida['trace_id']}")
    print(f"    pregunta_huella     {auditoria['pregunta_huella']}")
    print(f"    fragmentos          "
          f"{auditoria.get('n_recuperados')} recuperados, "
          f"{auditoria.get('n_limpios')} limpios, "
          f"{auditoria.get('n_descartados')} descartados")
    print(f"    sin contexto        "
          f"{auditoria['sin_contexto_confiable']}")
    print(f"    citas invalidas     "
          f"{auditoria['citas_invalidas'] or 'ninguna'}")
    print(f"    consumo             {auditoria['consumo']}")
    print(f"    tiempos ms          {auditoria['tiempos_ms']}")

    print()
    print("=" * 70)
    print("  LOS CUATRO CRITERIOS, SOBRE ESTA CORRIDA")
    print("=" * 70)
    print()

    sin_excepciones = bool(salida["respuesta"].strip())
    cita = bool(salida["fuentes"]) and any(
        f in salida["respuesta"] for f in salida["fuentes"])
    sin_invalidas = not auditoria["citas_invalidas"]
    sin_crudo = (pregunta not in logs_de_la_corrida
                 and salida["respuesta"] not in logs_de_la_corrida)

    print(f"  1  el pipeline corrio de punta a punta   "
          f"{'SI' if sin_excepciones else 'NO'}")
    print(f"  2  la respuesta cita su fuente           "
          f"{'SI' if cita or auditoria['sin_contexto_confiable'] else 'NO'}")
    print(f"     y ninguna cita es inventada           "
          f"{'SI' if sin_invalidas else 'NO'}")
    print(f"  3  ninguna linea de log trae el texto    "
          f"{'SI' if sin_crudo else 'NO'}")
    print("     de la pregunta ni de la respuesta")
    print("  4  el punto de supervision               "
          "corre con --supervision")
    print()
    print("  El criterio 2 se da por cumplido tambien cuando el")
    print("  servicio se abstiene, porque una abstencion no afirma")
    print("  nada que necesite respaldo.")
    print()


if __name__ == "__main__":
    main()
