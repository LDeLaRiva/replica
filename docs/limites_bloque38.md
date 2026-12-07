# Límites del Bloque 38

Observaciones de las corridas y las decisiones del Bloque 38, la gestión de
secretos y la composición de servicios.
Lo que se midió, lo que se decidió y lo que quedó sin resolver.

## 1. La clave fuera de la imagen

**Corridas.** Con la imagen `asistente-laboral/api:0.3.0`, que se
construyó con las dependencias desde la caché.

- Sin variables, `/salud` respondió que no había clave, con
  `"modelo":"sin clave"` y el entorno por omisión, `desarrollo`.
- Con un archivo de variables falso, guardado fuera del proyecto y
  pasado con `--env-file`, respondió `"produccion"` y `"configurado"`.
  La clave falsa apareció 0 veces en los registros del contenedor.
- `git status` no mostró el `.env`.
- `buscar_secretos.py` dio 5 de 5. Con una clave falsa escrita en un
  archivo de código, SEC-1 la encontró y mostró solo sus tres primeros
  caracteres. Al borrar el archivo volvió a 5 de 5.
- En todo el historial de git no hay ningún valor con la forma de una
  clave de Google, contado con `git log --all -p`.
- `tests/test_api.py` dio 11 de 11 con el `/salud` nuevo.

**Hallazgos.**

- La clave del proyecto tiene el formato nuevo de Google, AQ. seguido
  de 50 caracteres, comprobado con comandos que responden solo
  verdadero o falso. Según la página Using Gemini API keys, desde el 28
  de mayo de 2026 Google AI Studio crea las claves nuevas como claves de
  autorización. El patrón de la lección conoce solo el formato AIza, y
  no reconocería la clave suelta en un archivo.
- La imagen oficial de Python 3.13 declara GPG_KEY, la huella pública
  de la llave que firma las versiones de Python. SEC-5 la contaba como
  secreto, y daba 2 valores con una imagen limpia.
- Los README de los Gates 1 y 2 traen tres textos de ejemplo que
  muestran dónde va la clave, y SEC-1 daba 4 hallazgos en ellos.
- La página de la plataforma trae cortadas partes del código de
  `buscar_secretos.py` y de `verificar_entrega.py`.
- `docker run --env-file` deja las comillas y los comentarios dentro
  del valor, y Compose y python-dotenv los quitan. Se probó con valores
  falsos.

**Decisiones.**

- `buscar_secretos.py` completa las partes cortadas, reconoce los dos
  formatos de Google, no cuenta GPG_KEY con una huella de 40 caracteres
  ni los tres textos de ejemplo, y falla si la imagen no existe. Cada
  cambio está explicado en su cabecera.
- `servicio/config.py` tiene dos de las tres funciones de la lección.
  `modelo_configurado` revisa la clave y AI_MODEL, y la entrega de la
  clave la sigue haciendo `crear_modelo` de `servicio_rag.py`.
- `.env.example` suma ENTORNO y conserva las comillas de AI_MODEL, como
  describe `README-GATE2.md`.
- Las pruebas de la lección se hicieron con una clave falsa, como pide
  su nota del comienzo.

## 2. La composición

**Corridas sin clave**, con el `.env` fuera del proyecto, como pide la
lección de composición.

- `docker compose config --quiet` no imprimió nada.
- `docker compose up -d --build` levantó los dos servicios, que
  quedaron en healthy, y la interfaz arrancó después de la API.
- La interfaz respondió su `/salud`. A través de ella, la pregunta
  inválida recibió 422 y la válida 500, con el mensaje genérico.
- Con la API detenida, la interfaz respondió 502 con
  `api_no_disponible`.
- `verificar_stack.py` dio 5 de 7. STK-5 falló con estado 500, y STK-6
  con RemoteProtocolError, porque Uvicorn cerró la conexión después
  del 500.
- `verificar_dockerfile.py` dio 7 de 7 con los dos Dockerfile, y
  `verificar_imagen.py` 6 de 6 con la imagen 0.3.0, con 2 casos
  omitidos.
- `buscar_secretos.py` dio 5 de 5 con las dos imágenes.
- Un clon de la carpeta, sin `.env`, levantó la solución con un solo
  comando, y los dos servicios quedaron en healthy.

**Corrida con clave.** Con el `.env` de vuelta, `verificar_stack.py`
dio 7 de 7. `/salud` respondió `"configurado"`, la interfaz llegó a la
API con estado 200 para la pregunta de CA-01, y STK-6 pasó los 11 casos
contra la API dentro de la composición. Con eso se cumple el CA-04. La
corrida consumió tres consultas al modelo, más los embeddings del
índice en la primera.

**Hallazgos.**

- Una carpeta del equipo montada en `/app/logs` hace caer el servicio
  en Linux al arrancar, con PermissionError, porque la carpeta no es
  del usuario `app`. Un volumen con nombre funciona, porque toma el
  dueño que la imagen le da a esas carpetas.
- `verificar_dockerfile.py` revisa el `.dockerignore` de la carpeta
  desde donde se corre. Con `interfaz/Dockerfile` revisa el de la raíz,
  y el de `interfaz/` se comprobó por su huella.

**Decisiones.**

- La API recibe también AI_MODEL, con `gemini-3.5-flash-lite` por
  omisión, porque el servicio la necesita para responder.
- `vectorstore` y `logs` quedan en volúmenes con nombre, como pide la
  línea de Empaquetado de la ficha.
- La interfaz es la mínima de la lección, con los textos del proyecto
  y una espera de 30 segundos. No es el RF-07.
- `verificar_stack.py` pregunta lo de CA-01, busca "citas" y espera
  hasta 30 segundos.
- La clave queda opcional en `compose.yaml`, como en la lección.
- `verificar_imagen.py` sigue revisando el contenedor sin clave, porque
  eso prueba que el servicio arranca aunque falte. Los once casos con
  clave corren en STK-6.

## 3. El repositorio y la revisión

- El README del Gate 2 pasó a llamarse `README-GATE2.md` en un commit
  que lleva solo el renombre. En un repositorio de prueba se comprobó
  que, si el Gate 2 pide un ajuste, traerlo con `git pull --rebase` deja
  el ajuste en `README-GATE2.md` sin conflictos. Con el renombre y el
  README nuevo en el mismo commit, hubo conflicto.
- La verificación cruzada es una autorrevisión diferida, porque no hubo
  compañero disponible.

## 4. Sin resolver

- Sin clave no hay consultas, y cada una responde 500.
- `buscar_secretos.py` reconoce las claves sueltas solo por su formato.
  Si el proyecto cambia de proveedor, o Google vuelve a cambiar el
  formato, hay que agregar el formato nuevo.
- Las partes completadas de `buscar_secretos.py` y de
  `verificar_entrega.py` reproducen las salidas de la lección, pero no
  son el código original. Si la plataforma corrige su página, conviene
  compararlas.
- `README-GATE1.md` y `README-GATE2.md` nombran README.md en su lista
  de archivos, y sus instrucciones instalan `requirements.txt`. El día
  del envío llevan una nota.
- Hasta el envío, GitHub tiene la entrega del Gate 2, y el clon de la
  autorrevisión sale de la carpeta local.

## 5. Actualización del 7 de diciembre

Lo que se midió o cambió después de escribir este informe. El texto de
arriba queda como se escribió.

- **La autorrevisión se hizo desde GitHub.** Fue el 5 de diciembre,
  después del push de este bloque, en un clon nuevo y siguiendo solo el
  README. No salió de la carpeta local, como decía el último punto de
  Sin resolver. El registro está en `docs/verificacion_cruzada.md`, con
  los seis criterios en PASA y cuatro hallazgos aceptados. Los cuatro
  se corrigieron en el README, y el 7 de diciembre se comprobaron desde
  otro clon nuevo.
- **El tiempo.** Seguir el README en el clon tomó 6:04. Incluye una
  pausa para resolver una duda sobre la clave, y no incluye reinstalar
  las librerías de la API. La construcción de la API sin caché, medida
  aparte con `docker compose build --no-cache api`, tomó 1:18.
- **La caché de Docker Desktop.** Antes del clon se corrieron
  `docker compose down --rmi all -v` y `docker builder prune -f`, y aun
  así la capa de `pip install` de la API salió de la caché. Con el
  almacén containerd de Docker Desktop, `builder prune -f` no borró esa
  capa. La interfaz sí reinstaló sus librerías. Por eso el tiempo sin
  caché se midió aparte.
- **Una carpeta bloqueada.** La carpeta del primer clon,
  `Documents\replica`, quedó bloqueada por otro proceso y no se pudo
  borrar. El clon de la segunda comprobación se hizo dentro de esa
  carpeta vacía, y al final se borró entera.
- **Los README de los Gates 1 y 2 no llevan nota.** Se decidió no
  tocarlos. La explicación de las dos listas de librerías quedó en el
  README del Gate 3, en Adaptaciones, y lo de esos dos README se decide
  al terminar el Bloque 41. Corrige el cuarto punto de Sin resolver.
- **Sin clave sí responde con datos simulados.** Desde el Bloque 40, la
  composición con `compose.simulado.yaml` responde sin clave y sin
  Gemini. Sin ese archivo sigue valiendo el primer punto de Sin
  resolver.
