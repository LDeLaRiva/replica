# Revisión del alcance
Revisor: Lorena De La Riva (autorrevisión,  contrastada con asistente gemini).
Fecha: 01-dic-26


- Hallazgo 1 (criterios 2 y 4): Tres requerimientos no coincidían con otro
  requerimiento o con su criterio. El RF-02 decía que cada respuesta cita un
  artículo, y el RF-03 y el CA-03 piden una respuesta sin citas cuando el
  corpus no alcanza. El RNF-03 pedía menos de 15 minutos y el CA-07 aceptaba
  15 exactos, sin decir desde cuándo se cuenta ni qué tiene el equipo. Y el
  RNF-01 mide el endpoint, pero el CA-05 no decía que las preguntas se envían
  al endpoint.
  Decisión: aceptado. Cambio: el RF-02 ahora dice "Cuando el corpus permite
  responder, la respuesta cita al menos uno de los artículos del Código del
  Trabajo de los que sale". El RNF-03 dice "En 15 minutos o menos", igual que
  el CA-07, y el CA-07 cuenta desde que empieza el clon, en un equipo con Git,
  Docker y una clave de Gemini y sin el proyecto. El CA-05 dice que las 16
  preguntas se envían al endpoint de consulta.

- Hallazgo 2 (criterio 4): Ningún criterio revisaba que lo que dice la
  respuesta salga del artículo. El CA-01 revisa la forma del JSON y el CA-02
  la cita, pero ninguno el contenido.
  Decisión: aceptado. Cambio: el CA-02 exige además que "respuesta" contenga
  "treinta días" o "30 días", la regla del inciso segundo del artículo 163. El
  resto del contenido no lo puede decidir un programa, y se revisa a mano en
  el H6, igual que en la revisión manual del Gate 2.

- Hallazgo 3 (criterio 4): El CA-10 comprueba el mensaje que aparece al
  rechazar una versión nueva del prompt, y no que la versión anterior se
  mantenga. Hoy el grafo no activa ninguna versión, solo imprime el resultado.
  Decisión: aplazado. Se decide al construir el H4. Si la versión activa queda
  guardada en un archivo, el CA-10 pasa a revisar ese archivo. Si no, el RF-09
  se ajusta a lo que el sistema hace.

Acierto (criterio 3): El diagrama muestra que el endpoint de cálculo no tiene
ningún camino hacia el modelo, y así deja ver, sin leer el texto, que la
indemnización la calcula Python.
