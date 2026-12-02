"""La suite de pytest que corre la tabla de casos desde dentro (Bloque 36).

Es la suite de la actividad, con un solo agregado. Llama a la
aplicación con el cliente de pruebas de FastAPI, sin levantar un
servidor, y convierte cada caso de casos.py en una prueba con su
identificador como nombre.

Se corre desde la raíz del proyecto con `python -m pytest -q`, que
corre también las pruebas de src/ y del Gate 2. Para ver solo un caso,
`python -m pytest -q -k "I-03" --tb=short`.

Consume API solo en V-01 y V-02, cuando hay clave.

Por qué omite V-01 y V-02 sin clave?

Es el agregado respecto de la lección. Son los dos casos que llegan a
Gemini, y sin GEMINI_API_KEY o AI_MODEL el servicio responde 500. La
prueba se omite y pytest la marca como omitida, no como pasada, igual
que test_5 del Gate 2. Así python -m pytest sin clave no informa una
falla del servicio que en realidad es falta de configuración. Con la
clave, corren como las demás.

La clave se lee del .env, que carga servicio_rag.py al importarse
junto con la aplicación.

Por qué raise_server_exceptions=False?

Hace que una excepción interna se convierta en la respuesta 500 que
daría el servicio real, en vez de cortar la prueba. Es como lo pide la
lección.
"""

import os

import pytest
from fastapi.testclient import TestClient

from casos import CASOS, ejecutar_caso
from servicio.main import app

cliente = TestClient(app, raise_server_exceptions=False)
HAY_MODELO = bool(os.environ.get("GEMINI_API_KEY")) and bool(
    os.environ.get("AI_MODEL")
)


@pytest.mark.parametrize("caso", CASOS, ids=[c["id"] for c in CASOS])
def test_caso(caso):
    if caso.get("usa_modelo") and not HAY_MODELO:
        pytest.skip("necesita GEMINI_API_KEY y AI_MODEL en el .env")
    ok, estado, cuerpo = ejecutar_caso(cliente, caso)
    assert ok, (
        f"{caso['id']}: esperado {caso['estado']} con "
        f"{caso['contiene']!r}, obtenido {estado}: {cuerpo[:80]}"
    )
