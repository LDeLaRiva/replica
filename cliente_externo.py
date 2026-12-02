"""El cliente que corre la tabla de casos desde fuera (Bloque 36).

Es el script de la lección 5, sin cambios en el código. Primero
comprueba /salud, y después envía cada caso de casos.py al servicio en
marcha por la red, con httpx2, como lo haría cualquiera que use la
API.

Se corre desde la raíz del proyecto, con el servicio arrancado en otra
terminal, con `python cliente_externo.py`. Si el servicio usa otro
puerto, la dirección va como argumento, por ejemplo
`python cliente_externo.py http://127.0.0.1:8001`. Termina con 0 si se
cumplen todos los casos y con 1 si alguno falla o si no se pudo
conectar.

Consume API solo en V-01 y V-02, una generación y un embedding cada
una. Necesitan GEMINI_API_KEY y AI_MODEL en el .env del servicio.

Por qué conviene una consulta antes de correrlo?

Cada petición espera hasta 10 segundos. Si vectorstore/ está vacía, la
primera consulta construye el índice con veintidós embeddings y puede
pasarse de ese tiempo. Con el índice ya construido, una consulta tarda
unos pocos segundos.
"""

import sys

import httpx2

from casos import CASOS, ejecutar_caso


def main(base_url):
    # Health Check previo antes de ejecutar todos los casos
    with httpx2.Client(base_url=base_url, timeout=5) as chk:
        res = chk.get("/salud")
        if res.status_code != 200:
            print(f"El servicio respondió con estado {res.status_code} en /salud.")
            return False
    cumplidos = 0
    with httpx2.Client(base_url=base_url, timeout=10) as cliente:
        for caso in CASOS:
            ok, estado, _ = ejecutar_caso(cliente, caso)
            veredicto = "PASA " if ok else "FALLA"
            print(
                f"{veredicto} {caso['id']} {caso['metodo']} "
                f"{caso['ruta']} -> esperado {caso['estado']}, "
                f"obtenido {estado}"
            )
            cumplidos += 1 if ok else 0
    print(f"\n{cumplidos} de {len(CASOS)} casos cumplidos")
    return cumplidos == len(CASOS)


if __name__ == "__main__":
    base = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"
    try:
        resultado = main(base)
    except httpx2.ConnectError:
        sys.exit(f"No se pudo conectar a {base}. Arranca el servicio.")
    sys.exit(0 if resultado else 1)
