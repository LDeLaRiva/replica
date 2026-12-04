# Imagen de la interfaz mínima del asistente laboral (Bloque 38).
#
# Es el segundo servicio de la composición. Docker Compose la construye
# desde esta carpeta, con build: ./interfaz, así que lo que está fuera
# de interfaz/ no existe para esta construcción. Por eso la interfaz
# tiene aquí su propio requirements.txt.
#
# Se levanta desde la raíz del proyecto, junto con la API.
#
#     docker compose up -d --build
#
# No recibe la clave de Gemini. Solo recibe API_URL, la dirección de la
# API dentro de la red de Compose.
#
# Qué cambia respecto del Dockerfile de la lección?
#
# La imagen base es python:3.13-slim y no la 3.11 de la lección, por la
# misma razón que en el Dockerfile de la API. La actividad pide usar la
# misma versión del entorno local.

FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY main.py interfaz/main.py

RUN useradd --create-home --uid 10001 app
USER app
EXPOSE 8000

HEALTHCHECK --interval=5s --timeout=3s --retries=3 \
  CMD python -c "import urllib.request as u; \
u.urlopen('http://127.0.0.1:8000/salud')"

CMD ["uvicorn", "interfaz.main:app", "--host", "0.0.0.0", "--port", "8000"]
