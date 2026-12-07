# Verificación cruzada del despliegue

Revisor: Lorena De La Riva (autorrevisión)
Repositorio revisado: https://github.com/LDeLaRiva/replica (rama main)
Fecha: 2026-12-05, con la verificación de los arreglos el 2026-12-07
Se siguió únicamente: README.md

Fue una autorrevisión diferida, porque no hubo compañero disponible. Se
hizo días después de terminar el README, en una terminal nueva y en un
clon desde GitHub. Antes se corrió `docker compose down --rmi all -v` en
la carpeta de trabajo, para que el clon no usara las imágenes ni el
índice ya construidos, y `docker builder prune -f`.

## Resultado por criterio

- VC-1 (clon limpio): PASA - el clon desde GitHub construyó las dos
  imágenes sin archivos locales. Tras corregir el hallazgo 1, el clon
  nuevo también.
- VC-2 (configuración documentada): PASA - .env.example lista
  AI_API_KEY, GEMINI_API_KEY, AI_MODEL y ENTORNO, y el README explica
  cada una. docker compose config --quiet no imprimió nada. Tras
  corregir el hallazgo 2, el README dice con qué abrir el .env.
- VC-3 (arranque con un comando): PASA - docker compose up -d --build
  levantó los dos servicios.
- VC-4 (servicios sanos y alcanzables): PASA - api e interfaz en healthy
  tras esperar unos segundos, como avisa el README desde el arreglo del
  hallazgo 3. /salud respondió "configurado" en el puerto 8000, y la
  interfaz, en el 8080, respondió la pregunta de CA-01 citando el
  art. 163.
- VC-5 (comportamiento verificable): PASA - python verificar_stack.py
  cumple 7 de 7, con 11 de 11 casos. Tras corregir el hallazgo 4, el
  entorno virtual se creó con los comandos del README.
- VC-6 (sin secretos y apagado limpio): PASA - buscar_secretos.py da 5
  de 5, y después de docker compose down, docker ps -a no muestra
  contenedores del proyecto.

## Hallazgos

- Hallazgo 1 (VC-1): antes de clonar, el README no decía dónde situarse.
  Decisión: aceptado - el paso 1 lo dice, y que no exista otra replica.
- Hallazgo 2 (VC-2): el README no decía con qué abrir el .env.
  Decisión: aceptado - el paso 3 nombra notepad y nano.
- Hallazgo 3 (VC-4): la interfaz apareció en health: starting a los 3 s.
  Decisión: aceptado - el README avisa que hay que esperar y repetir.
- Hallazgo 4 (VC-5): el README no decía cómo crear ni activar el entorno.
  Decisión: aceptado - el paso 4 trae los comandos y Set-ExecutionPolicy.

Los cuatro arreglos están en el commit. El 2026-12-07 se
verificaron desde un clon nuevo, siguiendo solo el README. Al activar el
entorno, PowerShell dijo que la ejecución de scripts estaba
deshabilitada, y el comando que indica el README lo resolvió.
