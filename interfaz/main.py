"""La interfaz mínima del asistente laboral (Bloque 38).

Es el segundo servicio de la composición. Muestra una página con un
campo para escribir la pregunta, se la envía a la API por la red interna
de Docker Compose y muestra lo que la API contestó, incluidos sus
errores. La dirección de la API llega en la variable de entorno
API_URL, que compose.yaml fija en http://api:8000.

No se corre sola. La levanta Docker Compose desde la raíz del proyecto,
con `docker compose up -d --build`, y queda en http://127.0.0.1:8080.

No recibe la clave de Gemini ni la necesita. La clave llega solo a la
API, que es la que consulta al modelo.

Por qué hay una interfaz web, si la ficha deja RF-07 fuera de alcance?

RF-07 es una interfaz web con inicio de sesión. Esta página no tiene
inicio de sesión, así que RF-07 sigue fuera de alcance. Es la página de
prueba que la actividad pide como segundo servicio cuando la solución
es solo una API, para comprobar que dos contenedores se comunican.

Qué cambia respecto de la interfaz de la lección?

Son dos cosas. El título y el texto de ayuda hablan de consultas
laborales y no de soporte. Y la interfaz espera a la API hasta 30
segundos, y no 5. La primera consulta construye el índice del corpus
antes de llamar a Gemini, y la ficha acepta hasta 10 segundos por
consulta con el índice ya construido. Con 5 segundos, la interfaz
podría responder 502 aunque todo funcione.
"""

import json
import os
import urllib.error
import urllib.request

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse

API_URL = os.environ.get("API_URL", "http://api:8000")
ESPERA = 30
app = FastAPI(title="Interfaz del asistente laboral")

PAGINA = """<!doctype html>
<meta charset="utf-8">
<title>Asistente laboral</title>
<h1>Asistente laboral</h1>
<input id="q" size="40" placeholder="Escribe tu consulta laboral">
<button onclick="preguntar()">Preguntar</button>
<pre id="r"></pre>
<script>
async function preguntar() {
  const q = encodeURIComponent(document.getElementById("q").value);
  const r = await fetch("/preguntar?texto=" + q);
  document.getElementById("r").textContent =
    JSON.stringify(await r.json(), null, 2);
}
</script>"""


@app.get("/", response_class=HTMLResponse)
def inicio():
    return PAGINA


@app.get("/salud")
def salud():
    return {"estado": "ok", "api": API_URL}


@app.get("/preguntar")
def preguntar(texto: str):
    datos = json.dumps({"pregunta": texto}).encode()
    peticion = urllib.request.Request(
        API_URL + "/consultas",
        data=datos,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(peticion, timeout=ESPERA) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        return JSONResponse(json.loads(e.read()), status_code=e.code)
    except OSError:
        return JSONResponse(
            {
                "codigo": "api_no_disponible",
                "mensaje": "No se pudo contactar a la API.",
            },
            status_code=502,
        )
