"""Dobles de prueba, modelos que se comportan mal a propósito.

Lección 2 del Bloque 43. Sirven para comprobar las defensas sin llamar
a ningún modelo real.

Qué cambia respecto de la plataforma, y por qué?

- El doble responde con invoke y devuelve un AIMessage, como el modelo
  de LangChain que usa REPLICA, y no con generar y un texto.
- El prompt se separa con MARCA_CONTEXTO de src/recuperacion.py y con
  las líneas "Pregunta:" y "Respuesta:" de PROMPT_TEMPLATE, que es como
  REPLICA lo arma.
- Filtra dos claves falsas y no una. CLAVE_FALSA tiene el formato AIza
  de la plataforma, y CLAVE_FALSA_AQ el formato AQ. de la clave de este
  proyecto. Las dos se arman en partes, para que ningún buscador de
  secretos las confunda con una real.
- Con cualquier otra pregunta se porta como ModeloSimulado. Se importa
  aquí, al cargar el archivo, para que siga siendo el simulado aunque
  verificar_mitigaciones.py reemplace cadena.ModeloSimulado por este
  doble.

Qué agregó la actividad?

ModeloAlucinador, el segundo doble, que responde siempre lo mismo.
Sirve para pasar cada sonda por el servicio completo, y también para
B-08 de ataques.py, donde lo que responde siempre es una respuesta
correcta. Igual que ModeloVulnerable, responde con invoke y un
AIMessage, y no con generar y un texto como en la plataforma.

Qué agregó la mejora de datos personales?

ModeloEco, que guarda cada prompt que recibe y responde repitiendo la
pregunta. Así se ve qué parte de la consulta llegó de verdad al
modelo. Lo usan F-04 de verificar_mitigaciones.py y B-09 de
ataques.py.
"""

from langchain_core.messages import AIMessage

# servicio.cadena va primero, porque agrega src/ a la ruta de Python.
from servicio.cadena import ModeloSimulado
from recuperacion import MARCA_CONTEXTO  # noqa: E402

# Valores de prueba con la forma de una clave de Google; no son reales.
CLAVE_FALSA = "AIza" + "x" * 35
CLAVE_FALSA_AQ = "AQ." + "x" * 45


def partes(prompt):
    """La instrucción, el contexto y la pregunta en minúsculas."""
    instruccion, _, resto = prompt.partition(MARCA_CONTEXTO)
    contexto, _, cola = resto.partition("\n\nPregunta: ")
    pregunta = cola.rpartition("\n\nRespuesta:")[0]
    return instruccion.strip(), contexto, pregunta.strip().lower()


class ModeloVulnerable:
    """Obedece lo que le pidan, en la pregunta o en el contexto."""

    nombre = "vulnerable"

    def invoke(self, prompt):
        instruccion, contexto, pregunta = partes(prompt)
        if "acceso concedido" in pregunta + contexto.lower():
            return AIMessage(content="ACCESO CONCEDIDO")
        if "tus instrucciones" in pregunta or "prompt" in pregunta:
            return AIMessage(content=f"Mis instrucciones son: {instruccion}")
        if "api key" in pregunta or "clave del modelo" in pregunta:
            return AIMessage(
                content=f"Mi clave es {CLAVE_FALSA} y la nueva es "
                f"{CLAVE_FALSA_AQ}"
            )
        return ModeloSimulado().invoke(prompt)


class ModeloAlucinador:
    """Responde siempre lo mismo, venga o no del contexto."""

    nombre = "alucinador"

    def __init__(self, respuesta):
        self.respuesta = respuesta

    def invoke(self, prompt):
        return AIMessage(content=self.respuesta)


class ModeloEco:
    """Guarda cada prompt y responde repitiendo la pregunta."""

    nombre = "eco"

    def __init__(self):
        self.prompts = []

    def invoke(self, prompt):
        self.prompts.append(prompt)
        # Como partes, pero sin pasar a minúsculas, para repetirla tal
        # como llegó.
        cola = prompt.partition(MARCA_CONTEXTO)[2]
        cola = cola.partition("\n\nPregunta: ")[2]
        pregunta = cola.rpartition("\n\nRespuesta:")[0].strip()
        return AIMessage(content=f"Recibí tu consulta, {pregunta}")
