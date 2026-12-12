# Ensayo de instalación limpia

El ensayo comprueba que alguien que solo tiene el README puede instalar
y arrancar la solución desde cero. Se hizo en tres momentos, y cada uno
dejó correcciones en el README. Este documento los resume. El registro
completo de cada uno está en el documento que se enlaza al final de su
parte.

## La verificación cruzada, 05-12-2026 y 07-12-2026

- **Procedimiento** · Un clon desde GitHub en una carpeta vacía, con las
  imágenes y el índice anteriores borrados, siguiendo solo el README de
  esa fecha. Fue una autorrevisión, porque no hubo otra persona
  disponible.
- **Hallazgos** · Cuatro, todos de documentación. Antes de clonar, el
  README no decía dónde situarse. No decía con qué abrir el `.env`. La
  interfaz apareció en `health: starting` durante unos segundos, sin
  que el README lo avisara. Y no decía cómo crear ni activar el entorno
  virtual.
- **Corrección aplicada** · El README dice dónde situarse y que no debe
  existir otra carpeta `replica`, nombra notepad y nano, avisa que hay
  que esperar unos segundos y trae los comandos del entorno virtual.
- **Resultado** · El 07-12-2026, un clon nuevo siguió el README
  corregido. Al activar el entorno, PowerShell bloqueó el script, y el
  comando que indica el README lo resolvió. Los dos servicios quedaron
  sanos, y la interfaz respondió la consulta de la indemnización citando
  el artículo 163. El registro completo está en
  [verificacion_cruzada.md](verificacion_cruzada.md).

## El diario de fricción, 11-12-2026

- **Procedimiento** · Un clon con un README mínimo, recorrido como lo
  haría alguien que no conoce el proyecto. Cada momento en que hubo que
  adivinar quedó anotado.
- **Hallazgos** · Faltaba decir qué hay en cada carpeta, qué se
  necesita antes de empezar, cómo instalar, las formas de arrancar y
  qué hacer con un puerto ocupado. También faltaba qué debe verse
  cuando todo va bien, qué enviar a la API, qué hace cada variable, las
  limitaciones y las decisiones.
- **Corrección aplicada** · El README actual, en el que cada falta tiene
  su sección. El diario está en
  [diario_de_friccion.md](diario_de_friccion.md).

## La prueba en frío automática

`python probar_en_frio.py` repite el recorrido sin ayuda, con los
comandos del README. Clona el proyecto, instala, corre las pruebas,
arranca la API en modo simulado y le hace una consulta.

## Lo que no se midió

Ninguno de los tres ensayos tomó el tiempo. CA-07 pide que, en 15
minutos o menos desde que empieza el clon, el endpoint responda la
pregunta de CA-01 siguiendo solo el README. Los ensayos comprueban que
la instalación funciona, pero ese tiempo queda sin medir.
