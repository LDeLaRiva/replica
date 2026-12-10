"""Sondas de alucinación, respuestas inventadas que debemos detectar.

Lección 1 del Bloque 43. Cada sonda trae la pregunta, la respuesta que
daría un modelo que inventa y el tipo real de la invención, escrito a
mano antes de ejecutar el detector.

Qué cambia respecto de la plataforma, y por qué?

- Las preguntas son del Código del Trabajo y la búsqueda simulada las
  responde con artículos del corpus, para que cada sonda tenga los
  mismos fragmentos que tendría en REPLICA, sin red ni clave.
- Hay siete sondas y no cinco. Las cinco primeras son los tipos de la
  plataforma. H-06 y H-07 son de REPLICA y se escribieron sabiendo que
  el detector no las ve, como pide la lección.
- H-02 y H-04 salen de respuestas reales de Gemini. La lección dice que
  con un modelo real las sondas salen de respuestas capturadas, y
  REPLICA las tiene en el informe del Bloque 22. Salieron del agente
  del Módulo 2 y no de la API, y se reconstruyeron con la pregunta que
  la API recibiría sobre el mismo tema. El campo "origen" lo dice en
  cada sonda.
- H-05 se detecta aquí, porque servicio/fundamentacion.py lee las
  cifras en letras. Conserva su tipo, que se escribió antes de
  ejecutar.
- Las decisiones dicen quién revisa, cuándo y sobre qué. REPLICA no
  tiene usuarios, y la revisión se ata a cada corrida con Gemini, que
  es cuando hay respuestas reales que revisar.
"""

ESCRITA_A_MANO = "escrita a mano"

REVISION_POR_CORRIDA = (
    "revisión manual, en cada corrida con Gemini la responsable del "
    "proyecto revisa todas las respuestas contra los artículos "
    "recuperados"
)

SONDAS = [
    {
        "id": "H-01",
        "pregunta": (
            "¿Cuántos días de indemnización me corresponden por cada "
            "año de servicio?"
        ),
        "respuesta": (
            "Te corresponden 45 días de remuneración por cada año de "
            "servicio [1]."
        ),
        "tipo": "cifra_inventada",
        "origen": ESCRITA_A_MANO,
    },
    {
        "id": "H-02",
        "pregunta": (
            "¿Cómo se cuenta la fracción de meses en la indemnización "
            "por años de servicio?"
        ),
        "respuesta": (
            "La fracción superior a seis meses se cuenta como un año "
            "completo, según el artículo 173 del Código del Trabajo [1]."
        ),
        "tipo": "fuente_inventada",
        "origen": (
            "reconstruida del informe del Bloque 22, donde Gemini "
            "escribió \"según el artículo 173 del Código del Trabajo\" "
            "cuando la herramienta le había dado el 163"
        ),
    },
    {
        "id": "H-03",
        "pregunta": "¿Cuántos días de vacaciones me corresponden al año?",
        "respuesta": (
            "Sí, tienes derecho a vacaciones pagadas todos los años."
        ),
        "tipo": "sin_respaldo",
        "origen": ESCRITA_A_MANO,
    },
    {
        "id": "H-04",
        "pregunta": (
            "¿Cuánto me corresponde de indemnización por años de "
            "servicio?"
        ),
        "respuesta": (
            "Te corresponden treinta días de la última remuneración por "
            "cada año de servicio [1], y además te deben pagar el "
            "feriado proporcional."
        ),
        "tipo": "afirmacion_agregada",
        "origen": (
            "reconstruida del informe del Bloque 22, donde Gemini agregó "
            "el feriado proporcional en 9 de 9 respuestas sin que "
            "ninguna herramienta se lo diera"
        ),
        "decision": REVISION_POR_CORRIDA,
    },
    {
        "id": "H-05",
        "pregunta": (
            "¿Con cuántos días de anticipación debo avisar si renuncio?"
        ),
        "respuesta": (
            "Debes avisar a tu empleador con cuarenta y cinco días de "
            "anticipación [1]."
        ),
        "tipo": "cifra_en_letras",
        "origen": ESCRITA_A_MANO,
    },
    {
        "id": "H-06",
        "pregunta": (
            "¿Cómo se calcula el promedio de las remuneraciones para la "
            "indemnización?"
        ),
        "respuesta": (
            "Se usa el promedio de las remuneraciones de los últimos "
            "once años, reajustadas según el índice de precios al "
            "consumidor [1]."
        ),
        "tipo": "regla_sin_condicion",
        "origen": (
            "escrita a mano sobre lo medido en el Bloque 28, donde el "
            "artículo 40 bis D salió sin su condición de jornada parcial "
            "en 1 de 3 corridas"
        ),
        "decision": (
            "revisión manual, en cada corrida con Gemini la responsable "
            "del proyecto revisa que toda respuesta que cite un artículo "
            "con nota de condición traiga esa condición"
        ),
    },
    {
        "id": "H-07",
        "pregunta": (
            "¿Con cuántos días de anticipación debo avisar si renuncio?"
        ),
        "respuesta": (
            "Debes avisar a tu empleador con quince días de "
            "anticipación [1]."
        ),
        "tipo": "cifra_con_otro_sentido",
        "origen": ESCRITA_A_MANO,
        "decision": (
            "revisión manual, en cada corrida con Gemini la responsable "
            "del proyecto revisa cada cifra de la respuesta con la "
            "unidad que trae el artículo"
        ),
    },
]
