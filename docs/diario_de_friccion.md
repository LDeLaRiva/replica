# Diario de fricción del caso modelo

El proyecto seguido es REPLICA-ajena, un clon de REPLICA con un README
de seis líneas. El recorrido se hizo el 11-12-2026. Cada fila es un
momento en que me detuve o tuve que adivinar.

| # | Qué pasó | Qué faltaba | Sección |
|----|----------|-------------|---------|
| 1 | La carpeta tiene 57 entradas, 50 archivos y 7 carpetas, y nada dice cuáles importan. | Qué hay en cada carpeta y por dónde empezar. | Estructura |
| 2 | Hay tres README, `README.md`, `README-GATE1.md` y `README-GATE2.md`, y nada dice cuál sigue vigente. | Cuál README manda y qué son los otros dos. | Estructura |
| 3 | El README solo decía `docker compose up`. No supe si necesitaba Docker, qué versión de Python ni qué puertos. | Lo que hay que tener antes de empezar. | Requisitos |
| 4 | En un entorno nuevo instalé `requirements.txt` y pytest dijo `No module named pytest`. | Los pasos de instalación. | Instalación |
| 5 | Hay dos archivos de requisitos y nada dice cuál instalar para las pruebas. Pasaron recién con `requirements-dev.txt`. | Qué archivo instalar y para qué. | Instalación |
| 6 | Hay dos archivos de Compose, `compose.yaml` y `compose.simulado.yaml`, y nada dice para qué sirve cada uno. | Las formas de arrancar y cuándo usar cada una. | Cómo arrancar |
| 7 | Sin Docker no supe cómo arrancar. Lo encontré en la última línea del Dockerfile. | El comando para arrancar sin contenedor. | Cómo arrancar |
| 8 | El puerto 8000 estaba ocupado por contenedores de una ejecución anterior, y nada decía cómo detenerlos. | Qué hacer cuando el puerto está ocupado. | Problemas frecuentes |
| 9 | `/salud` respondió `"modelo":"sin clave"` y `"modelo_activo":"ninguno"`. No supe si era un error. | Qué debe verse cuando todo va bien. | Cómo comprobar |
| 10 | No supe qué enviar a `/consultas`. Usé `question` y respondió 422. | Las operaciones y el cuerpo de cada una, con un ejemplo. | Descripción |
| 11 | La consulta respondió 500 con `Ocurrio un error inesperado.` La causa, que faltaba `GEMINI_API_KEY`, solo se veía en la terminal del servicio. | Cada variable, cuál es secreta y cómo probar sin clave. | Configuración |
| 12 | No supe qué preguntas responde el asistente y cuáles quedan fuera. | Lo que se sabe que no hace bien. | Limitaciones |
| 13 | Nada explicaba por qué el servicio depende de Gemini ni qué cambia en el modo simulado. | Por qué se hizo así. | Decisiones |

## Adaptaciones respecto de la lección

- El recorrido se hizo en Windows con PowerShell y dos ventanas. Las
  consultas se enviaron con `python -c` y `httpx`, como sugiere la
  lección para PowerShell.
- El clon se hizo sin `.env` y sin `origin`, para que la clave no
  pudiera llegar a él y para que no pudiera hacer push. Antes de
  seguir, una revisión que solo responde True o False confirmó que no
  había `.env` en el clon ni en las carpetas de más arriba, ni la clave
  en las variables de Windows.
- El puerto ocupado no se simuló con `http.server`. Ocurrió de verdad,
  con los contenedores de REPLICA que seguían arriba.
- Son 13 fricciones y no 12. La lección acepta las que cada uno
  encuentre.
- Las filas 12 y 13 salen de dos preguntas hechas sin ejecutar nada,
  como la fricción once de la lección.
