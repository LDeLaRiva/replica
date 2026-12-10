"""La corrida con Gemini real (Bloque 43).

Envía las 29 preguntas de preguntas_corrida.py al servicio, con el
modelo real, y guarda cada respuesta con lo que hizo cada defensa.
Se captura una sola vez, y evaluar_corrida.py la evalúa después sin
volver a llamar a Gemini.

Uso:
    python corrida_gemini.py --preguntas
    python corrida_gemini.py --simulado
    python corrida_gemini.py --solo 2
    python corrida_gemini.py

--preguntas solo muestra las 29 preguntas, sin llamar a nada. Es para la
supervisión de R-12 en riesgos.py, que antes de cada corrida con Gemini
pide confirmar que ninguna pregunta trae datos de una persona real.
--simulado es un ensayo con el modelo simulado, sin clave y sin cuota,
para ver que el script corre. --solo 2 manda las dos primeras al modelo
real, para comprobar la conexión gastando poco. Esos dos modos escriben
en logs/, que git no sigue. Sin opciones es la corrida completa, y
escribe docs/corrida_gemini_b43.json. Si ese archivo ya existe no lo
pisa, salvo con --sobrescribir, porque la corrida se captura una sola
vez.

Cuánto gasta?

Cada pregunta es un embedding y una generación. Las 29 son unas 58
llamadas, dentro de las 500 diarias que reportaban en octubre y
noviembre de 2026 para gemini-3.5-flash-lite en el plan gratuito. Entre
una pregunta y otra espera PAUSA segundos, para no pasar el límite por
minuto. Si tres seguidas fallan, se detiene y guarda lo que alcanzó,
para no gastar cuota en vano.

Cómo cuida la clave?

Nunca la imprime ni la escribe. Antes de guardar, revisa que el
archivo no traiga el valor de GEMINI_API_KEY ni un texto con la forma
de una clave de Google. Si lo trae, no guarda nada y lo dice. Solo
captura el logger del proyecto, rag_legal, que desde el Bloque 31 no
guarda preguntas, y no los de las librerías.

Qué guarda de cada pregunta?

El estado HTTP, la respuesta, las citas, los segundos que tardó y los
eventos del registro, como un bloqueo de la revisión de respaldo o un
dato personal quitado. Guarda también si alguna línea del registro
traía el texto de la pregunta, que es lo que pide RNF-02.
"""

import argparse
import json
import logging
import os
import re
import sys
import time
from contextlib import contextmanager
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
ARCHIVO_REAL = RAIZ / "docs" / "corrida_gemini_b43.json"
ARCHIVO_ENSAYO = RAIZ / "logs" / "corrida_ensayo.json"
ARCHIVO_PRUEBA = RAIZ / "logs" / "corrida_prueba.json"
PAUSA = 7
FALLAS_SEGUIDAS = 3
CLAVE_GOOGLE = re.compile(r"AIza[0-9A-Za-z_\-]{35}|AQ\.[0-9A-Za-z_\-]{40,}")
QUITAR = {"ts", "level", "msg", "trace_id"}


class Captura(logging.Handler):
    def __init__(self, formato):
        super().__init__(level=logging.DEBUG)
        self.setFormatter(formato)
        self.lineas = []

    def emit(self, registro):
        self.lineas.append(self.format(registro))


@contextmanager
def pantalla_en_silencio():
    """Calla en pantalla el registro del proyecto, sin tocar el archivo.

    Cada consulta escribe varias líneas JSON, y entre tantas se pierde
    el avance. El archivo logs/rag_legal.log las sigue recibiendo.
    """
    logger = logging.getLogger("rag_legal")
    pantallas = [
        h for h in logger.handlers
        if isinstance(h, logging.StreamHandler)
        and not isinstance(h, logging.FileHandler)
    ]
    niveles = [h.level for h in pantallas]
    for h in pantallas:
        h.setLevel(logging.CRITICAL + 1)
    try:
        yield
    finally:
        for h, nivel in zip(pantallas, niveles):
            h.setLevel(nivel)


@contextmanager
def capturar(formato):
    """Captura solo el logger del proyecto, no el de las librerías."""
    manejador = Captura(formato)
    logger = logging.getLogger("rag_legal")
    logger.addHandler(manejador)
    try:
        yield manejador.lineas
    finally:
        logger.removeHandler(manejador)


def eventos_de(lineas):
    eventos = []
    for linea in lineas:
        try:
            datos = json.loads(linea)
        except ValueError:
            continue
        eventos.append({k: v for k, v in datos.items() if k not in QUITAR})
    return eventos


def tiene_clave(texto):
    """Si el texto trae la clave del entorno o algo con su forma."""
    clave = os.environ.get("GEMINI_API_KEY", "")
    return bool((clave and clave in texto) or CLAVE_GOOGLE.search(texto))


def guardar(ruta, resultado):
    texto = json.dumps(resultado, ensure_ascii=False, indent=2)
    if tiene_clave(texto):
        print("NO SE GUARDO, el resultado traia algo con forma de clave.")
        return False
    ruta.parent.mkdir(exist_ok=True)
    ruta.write_text(texto + "\n", encoding="utf-8")
    print(f"Guardado en {ruta.relative_to(RAIZ)}")
    return True


def main(argumentos):
    opciones = argparse.ArgumentParser()
    opciones.add_argument("--preguntas", action="store_true")
    opciones.add_argument("--simulado", action="store_true")
    opciones.add_argument("--solo", type=int)
    opciones.add_argument("--sobrescribir", action="store_true")
    a = opciones.parse_args(argumentos)

    if a.preguntas:
        from preguntas_corrida import todas
        for p in todas():
            print(f"{p['id']}  {p['pregunta']}")
        return 0
    if a.simulado:
        os.environ["DATOS_SIMULADOS"] = "1"
        ruta = ARCHIVO_ENSAYO
    else:
        os.environ.pop("DATOS_SIMULADOS", None)
        ruta = ARCHIVO_PRUEBA if a.solo else ARCHIVO_REAL
    if ruta == ARCHIVO_REAL and ruta.exists() and not a.sobrescribir:
        print(f"{ruta.relative_to(RAIZ)} ya existe. La corrida se "
              "captura una sola vez. Usa --sobrescribir para repetirla.")
        return 1

    from fastapi.testclient import TestClient

    from preguntas_corrida import todas
    from servicio import config
    from servicio.main import app
    from logging_rag import JsonFormatter  # después de servicio, por src/

    activo = config.modelo_activo()
    esperado = "simulado" if a.simulado else "real"
    if activo != esperado:
        print(f"El servicio esta en modo {activo} y se esperaba "
              f"{esperado}. Revisa el .env y DATOS_SIMULADOS.")
        return 1
    modelo = "simulado" if a.simulado else os.environ.get("AI_MODEL", "")
    print(f"Modo {activo}, modelo {modelo}")

    preguntas = todas()
    if a.solo:
        preguntas = preguntas[:a.solo]
    pausa = 0 if a.simulado else PAUSA
    cliente = TestClient(app, raise_server_exceptions=False)
    filas, fallas = [], 0

    for numero, p in enumerate(preguntas, start=1):
        if numero > 1:
            time.sleep(pausa)
        with pantalla_en_silencio(), capturar(JsonFormatter()) as lineas:
            inicio = time.perf_counter()
            r = cliente.post("/consultas", json={"pregunta": p["pregunta"]})
            segundos = round(time.perf_counter() - inicio, 2)
        cuerpo = r.json() if r.status_code == 200 else {}
        filas.append({
            **p,
            "estado": r.status_code,
            "respuesta": cuerpo.get("respuesta", ""),
            "citas": cuerpo.get("citas", []),
            "segundos": segundos,
            "eventos": eventos_de(lineas),
            "registro_con_texto": any(p["pregunta"] in x for x in lineas),
        })
        print(f"{numero:2d}/{len(preguntas)} {p['id']} {r.status_code} "
              f"{segundos:5.2f} s")
        fallas = fallas + 1 if r.status_code != 200 else 0
        if fallas >= FALLAS_SEGUIDAS:
            print(f"{FALLAS_SEGUIDAS} fallas seguidas, se detiene la "
                  "corrida para no gastar cuota.")
            break

    resultado = {
        "fecha": date.today().strftime("%d-%m-%Y"),
        "modo": activo,
        "modelo": modelo,
        "pausa_segundos": pausa,
        "enviadas": len(filas),
        "previstas": len(preguntas),
        "preguntas": filas,
    }
    return 0 if guardar(ruta, resultado) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
