"""Los contratos entre componentes, escritos como código (Bloque 39).

exigir() comprueba un valor contra su contrato. Si no cumple, lanza
ContratoIncumplido con el componente y los campos, nunca con el valor
recibido, que podría ser un dato de quien consulta o un secreto.

Los contratos son los de este proyecto y no los del ejemplo.
- Fragmento, lo que entrega recuperar, un documento con page_content
  y metadata.
- Mensaje, lo que entrega el modelo, con su content como texto o como
  lista de bloques.
- Salida, lo que servicio_rag.responder le entrega a la API.

Por qué Salida ignora los campos de más?

servicio_rag.responder devuelve además trace_id, fuentes y auditoria,
que usan los registros y las pruebas del Gate 2. La API solo necesita
respuesta y citas, así que el contrato revisa esas dos.
"""

from pydantic import BaseModel, ConfigDict, TypeAdapter, ValidationError


class ContratoIncumplido(Exception):
    """Un componente entregó algo distinto de lo que prometió."""


class Fragmento(BaseModel):
    model_config = ConfigDict(extra="forbid", from_attributes=True)

    page_content: str
    metadata: dict


class Mensaje(BaseModel):
    model_config = ConfigDict(extra="forbid", from_attributes=True)

    content: str | list[str | dict]


class Salida(BaseModel):
    model_config = ConfigDict(extra="ignore")

    respuesta: str
    citas: list[tuple[str, str]]


def exigir(tipo, valor, componente):
    """Comprueba que valor cumple el tipo o falla nombrando al culpable."""
    try:
        TypeAdapter(tipo).validate_python(valor)
    except ValidationError as error:
        problemas = "; ".join(
            f"{'.'.join(str(p) for p in e['loc']) or 'valor'}: {e['msg']}"
            for e in error.errors()
        )
        mensaje = f"{componente} no cumple su contrato: {problemas}"
        raise ContratoIncumplido(mensaje) from None
