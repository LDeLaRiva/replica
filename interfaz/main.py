"""La interfaz mínima del asistente laboral (Bloque 38 y Gate 3).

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

Qué agregó el Gate 3?

Una segunda sección para calcular la indemnización por años de
servicio. Envía la antigüedad y la remuneración a
/calculos/indemnizacion de la API y muestra lo que la API contestó, con
el monto, su detalle, su respaldo y sus avisos. La parte de la consulta
no cambia. La página suma además una regla de estilo para que las
respuestas largas se ajusten al ancho de la pantalla, en las dos
secciones. La remuneración y la UF aceptan los montos escritos como se
escriben en Chile, y una nota bajo los campos explica el tope de 90 UF.

El enlace "¿Cómo se calcula?" escribe en el campo de la consulta la
pregunta de CA-01 y la envía como cualquier otra. La respuesta recorre
los siete pasos de la API con el modelo, y no está escrita de antemano.

Por qué la remuneración y la UF son campos de texto?

En Chile los montos llevan puntos de miles, como 850.000, y la UF lleva
coma decimal, como 41.525,97. Un campo numérico del navegador lee esos
puntos como decimales, y 850.000 llegaría a la API como 850. Por eso
esos dos campos son de texto, y cifra() pasa el monto al formato que lee
Python antes de enviarlo. Quita el signo $ y los espacios, quita los
puntos o comas que separan grupos de tres cifras, y en la UF lee la coma
como decimal. Si no reconoce el formato, no adivina. Deja el texto como
está, y la API lo rechaza con su propio error.

Por qué /calcular reenvía los valores sin validarlos?

La validación es del contrato de la API, en servicio/esquemas.py. Si la
interfaz validara por su cuenta, un error saldría con el formato de
FastAPI y no con el formato común de servicio/errores.py. Por eso
convierte a número lo que puede y reenvía el resto tal como llegó, para
que la API lo rechace con su propio mensaje.
"""

import json
import os
import re
import urllib.error
import urllib.request

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse

API_URL = os.environ.get("API_URL", "http://api:8000")
ESPERA = 30
MILES = re.compile(r"\d{1,3}([.,])\d{3}(\1\d{3})*")
COMA_DECIMAL = re.compile(r"(\d{1,3}(\.\d{3})+|\d+),\d+")
app = FastAPI(title="Interfaz del asistente laboral")

PAGINA = """<!doctype html>
<meta charset="utf-8">
<title>Asistente laboral</title>
<style>pre { white-space: pre-wrap; max-width: 60em; }</style>
<h1>Asistente laboral</h1>
<input id="q" size="40" placeholder="Escribe tu consulta laboral">
<button onclick="preguntar()">Preguntar</button>
<pre id="r"></pre>
<h2>Calcular la indemnización por años de servicio</h2>
<p>Con la antigüedad y la última remuneración mensual. Si la
remuneración es variable, se escribe el promedio de los últimos tres
meses. Los montos se pueden escribir con puntos o sin ellos, como
850.000 o 850000.</p>
<label>Años <input id="anios" type="number" min="0" size="4"></label>
<label>Meses <input id="meses" type="number" min="0" max="11"
size="4"></label>
<label>Remuneración mensual <input id="remuneracion" inputmode="numeric"
size="12"></label>
<label>Valor de la UF, opcional <input id="uf" inputmode="decimal"
size="12"></label>
<button onclick="calcular()">Calcular</button>
<a href="#" onclick="explicar(); return false;">¿Cómo se calcula?</a>
<p><small>La UF sirve para el tope del artículo 172. Si la remuneración
supera 90 UF del último día del mes anterior al pago, la indemnización
se calcula con esas 90 UF. El valor se escribe como lo publican el
Servicio de Impuestos Internos y el Banco Central, por ejemplo
41.525,97. Con él, la respuesta dice cuánto es el tope y si la
remuneración lo supera. Sin él, se calcula con la remuneración
completa, y la respuesta lo avisa.</small></p>
<pre id="c"></pre>
<script>
async function preguntar() {
  const q = encodeURIComponent(document.getElementById("q").value);
  const r = await fetch("/preguntar?texto=" + q);
  document.getElementById("r").textContent =
    JSON.stringify(await r.json(), null, 2);
}
async function calcular() {
  const datos = new URLSearchParams();
  for (const campo of ["anios", "meses", "remuneracion", "uf"]) {
    datos.set(campo, document.getElementById(campo).value);
  }
  const r = await fetch("/calcular?" + datos.toString());
  document.getElementById("c").textContent =
    JSON.stringify(await r.json(), null, 2);
}
function explicar() {
  document.getElementById("q").value =
    "¿cómo se calcula la indemnización por años de servicio?";
  preguntar();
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


def cifra(texto, con_decimales=False):
    """Pasa un monto escrito a la chilena al formato que lee Python."""
    limpio = re.sub(r"[\s$]", "", texto)
    if MILES.fullmatch(limpio):
        return limpio.replace(".", "").replace(",", "")
    if con_decimales and COMA_DECIMAL.fullmatch(limpio):
        return limpio.replace(".", "").replace(",", ".")
    return limpio


def numero(texto):
    """Convierte el texto en número si puede, y si no lo deja igual."""
    for tipo in (int, float):
        try:
            return tipo(texto)
        except ValueError:
            pass
    return texto


@app.get("/calcular")
def calcular(anios: str = "", meses: str = "", remuneracion: str = "",
             uf: str = ""):
    cuerpo = {
        "anios": numero(anios),
        "meses": numero(meses),
        "remuneracion_mensual": numero(cifra(remuneracion)),
    }
    uf = cifra(uf, con_decimales=True)
    if uf:
        cuerpo["valor_uf"] = numero(uf)
    peticion = urllib.request.Request(
        API_URL + "/calculos/indemnizacion",
        data=json.dumps(cuerpo).encode(),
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
