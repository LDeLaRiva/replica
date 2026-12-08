# Imagen del servicio de consultas laborales (Bloques 37 y 38).
#
# Aquí va todo lo que el servicio necesita para correr, el código de
# servicio/ y la cadena RAG que responde las consultas. Así funciona
# igual en cualquier equipo con Docker, aunque no tenga Python ni las
# librerías del proyecto.
#
# Desde el Bloque 38 se levanta con Docker Compose, junto con la
# interfaz, desde la raíz del proyecto.
#
#     docker compose up -d --build
#
# Para construirla y probarla sola, sin Compose, también desde la raíz.
#
#     docker build -t asistente-laboral/api:0.4.0 .
#     docker run -d --name asistente -p 8000:8000 asistente-laboral/api:0.4.0
#
# La clave de Gemini no está en la imagen, ni con ENV ni con ARG. Llega
# cuando arranca el contenedor, y Compose la toma del .env. Sin ella, el
# servicio arranca igual y responde /salud, y las consultas devuelven un
# 500 con el mensaje genérico.
#
# Qué cambia respecto del Dockerfile de la lección?
#
# Son tres cosas, y el orden de las instrucciones no se mueve.
#
# La imagen base es python:3.13-slim y no la 3.11 de la lección, porque
# la actividad pide usar la misma versión del entorno local.
#
# Además de servicio/, se copian servicio_rag.py y cuatro módulos de
# src/, porque el servicio los necesita en cadena. servicio/logica.py
# llama a servicio_rag.py, que carga indexar_corpus.py, logging_rag.py y
# recuperacion.py. Dos de ellos, indexar_corpus.py y recuperacion.py,
# cargan soporte_corpus_legal.py, que es el corpus. No se copia src/
# entera porque ahí también hay código de otras entregas, pruebas y
# archivos de datos, como registros_latencia_costo.jsonl, que no tienen
# nada que hacer en la imagen. Si algún día falta uno de los cuatro, el
# contenedor no arranca, y verificar_imagen.py lo marca en IMG-2.
#
# Antes de USER se crean logs/ y vectorstore/, y quedan a nombre del
# usuario app. La carpeta /app es del administrador, y app no puede
# crear nada ahí. El problema es logging_rag.py, que crea logs/ y abre
# su archivo apenas se importa. Sin esta línea, el servicio se cae al
# arrancar con PermissionError. vectorstore/ es donde se guarda el
# índice la primera vez que se construye.

FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY servicio/ servicio/
COPY servicio_rag.py .
COPY src/indexar_corpus.py src/logging_rag.py src/recuperacion.py \
     src/soporte_corpus_legal.py src/

RUN useradd --create-home --uid 10001 app
RUN mkdir logs vectorstore && chown app:app logs vectorstore
USER app
EXPOSE 8000

HEALTHCHECK --interval=5s --timeout=3s --retries=3 \
  CMD python -c "import urllib.request as u; \
u.urlopen('http://127.0.0.1:8000/salud')"

CMD ["uvicorn", "servicio.main:app", "--host", "0.0.0.0", "--port", "8000"]
