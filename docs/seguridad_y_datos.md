# Seguridad de la clave y datos que salen a Google

Este documento detalla la sección
[Seguridad y datos personales](../README.md#seguridad-y-datos-personales)
del README. Reúne lo que hace el proyecto para que la clave no quede
escrita en nada que se comparta, las reglas para quien opera la
solución y lo que pasa con los datos de cada consulta.

## Cómo se protege la clave

- **La imagen se construye sin la clave.** El `.dockerignore` deja
  fuera el `.env`, y los Dockerfile no tienen ENV ni ARG con la clave.
  Lo comprueban DF-5 y DF-6 de `verificar_dockerfile.py`, IMG-4 de
  `verificar_imagen.py` y SEC-5 de `buscar_secretos.py`, que revisa la
  imagen ya construida.
- **La clave entra solo cuando arranca el contenedor.** Compose la
  toma del `.env` y se la pasa a la API, junto con las otras dos
  variables que usa. La interfaz recibe solo la dirección de la API.
  Con `compose.simulado.yaml`, la clave queda vacía dentro del
  contenedor.
- **El repositorio no la guarda.** El `.env` está en `.gitignore`, y
  `.env.example` trae los nombres sin valores. Lo comprueban SEC-2,
  SEC-3 y SEC-4.
- **El código la lee recién cuando la necesita.** El servicio arranca
  sin leerla, y `servicio_rag.py` la pide en la primera consulta.
  `/salud` dice si hay clave, pero nunca cuál es.
- **Los errores no la muestran.** Quien consulta recibe un mensaje
  genérico, y los registros del servicio no la escriben.
- **La respuesta sale limpia.** `servicio/seguridad.py` cambia por una
  etiqueta cualquier texto con forma de clave que devuelva el modelo,
  como las de Google, antes de responder. Lo comprueban F-02 de
  `verificar_mitigaciones.py` y A-03 de `ataques.py`.
- **`buscar_secretos.py` revisa el repositorio y la imagen.** Reconoce
  una clave escrita junto a su nombre, en cualquier formato. Una clave
  suelta la reconoce solo por su formato, y conoce los dos de Google,
  el antiguo, que empieza con AIza, y el nuevo, que empieza con AQ. Si
  el proyecto cambia de proveedor, hay que agregar el formato de su
  clave.

## Reglas para quien opera la solución

La clave puede quedar a la vista por un comando o una captura, aunque el
código no la escriba. Estas reglas evitan esos caminos.

- **La clave no se escribe en un comando.** Va solo en el `.env`.
- **El `.env` no se muestra.** No se abre en la terminal, y mientras
  está abierto en un editor no se sacan capturas de pantalla.
- **Algunos comandos de Docker la muestran.** Con la clave en el
  `.env`, la composición se revisa solo con
  `docker compose config --quiet`. Sin `--quiet`, el comando la
  imprime. Tampoco se usan `docker inspect`, `docker exec` con `env` ni
  la pestaña Inspect de Docker Desktop, que muestran las variables del
  contenedor.
- **Cada salida se revisa antes de compartirla.** Un registro, una
  captura o un texto copiado de la terminal pueden traerla.
- **Si la clave se filtra, se revoca primero.** Se revoca en el panel
  de Google, después se pone la nueva en el `.env` y al final se limpia
  lo que la mostró.

## Qué datos de la consulta salen a Google

Cada consulta con Gemini sale a Google dos veces, para el embedding de
la búsqueda y para la respuesta del modelo. REPLICA usa el plan gratuito
de la API de Gemini. Sus términos, vigentes desde el 23-03-2026 y
consultados el 10-12-2026 en https://ai.google.dev/gemini-api/terms ,
dicen que con el plan gratuito Google usa lo que se envía para mejorar
sus productos, que personas revisoras pueden leerlo, y piden no enviar
información sensible, confidencial ni personal. Con el plan pagado
Google no usa las consultas para mejorar sus productos, y las registra
por un tiempo limitado para detectar usos prohibidos y cumplir
exigencias legales.

Por eso `servicio/datos_personales.py` quita de la pregunta, antes de
la búsqueda y del modelo, cuatro datos con forma fija, el RUT con
guion, el correo, el celular chileno y el fijo con 56, y la respuesta
avisa qué se quitó. No reconoce nombres, direcciones ni historias
personales, así que conviene escribir la consulta sin datos que
identifiquen a la persona.

- **Sirve con cualquier modelo.** Actúa antes de llamar a Google, sin
  depender del modelo que responda.
- **Depende del país.** Los formatos son los de Chile. En otro país hay
  que cambiar las reglas.
- **Se revisa si cambia el plan o el proveedor.** El riesgo es R-12 de
  `riesgos.py`. Una empresa que adopte REPLICA debería usar el plan
  pagado, que es la mitigación más fuerte.

En el modo simulado no sale nada a Google.
