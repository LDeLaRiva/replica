"""Muestra la respuesta del servicio a una petición, sin red
(Bloque 42).

Es el mirar.py de la lección 2. Sirve para reproducir un escenario que
falló y ver la respuesta completa, después de haber escrito lo
esperado.

    python mirar.py GET /salud
    python mirar.py POST /consultas '{"pregunta": "Hola?"}'

El cuerpo es JSON y admite escapes como \\u0301.

Qué cambia respecto de la lección?

Enciende DATOS_SIMULADOS y abre el cliente con
raise_server_exceptions=False, por las mismas razones que explica
ejecutar_matriz.py. Los ejemplos usan las rutas de este proyecto.

Cómo se escribe el JSON en PowerShell?

PowerShell 5.1 quita las comillas dobles de un argumento escrito entre
comillas simples, y el JSON llega roto. Se arregla escribiendo cada
comilla doble con una barra invertida delante.

    python mirar.py POST /consultas '{\\"pregunta\\": \\"Hola?\\"}'
"""

import json
import os
import sys

from fastapi.testclient import TestClient

from servicio.main import app


def main(argumentos):
    if len(argumentos) < 2:
        print(__doc__)
        return 2
    os.environ["DATOS_SIMULADOS"] = "1"
    metodo, ruta = argumentos[0].upper(), argumentos[1]
    cuerpo = None
    if len(argumentos) > 2:
        cuerpo = json.loads(argumentos[2])
    cliente = TestClient(app, raise_server_exceptions=False)
    r = cliente.request(metodo, ruta, json=cuerpo)
    print(f"estado {r.status_code}")
    print(json.dumps(r.json(), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
