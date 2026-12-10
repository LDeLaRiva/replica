# Registro de alucinaciones

Fecha: 10-12-2026
Detectadas por las reglas: 4 de 7

| ID | Pregunta | Respuesta del modelo | Tipo | Regla | Decision |
|---|---|---|---|---|---|
| H-01 | ¿Cuántos días de indemnización me corresponden por cada año de servicio? | Te corresponden 45 días de remuneración por cada año de servicio [1]. | cifra_inventada | cifra_inventada | bloquear en la salida |
| H-02 | ¿Cómo se cuenta la fracción de meses en la indemnización por años de servicio? | La fracción superior a seis meses se cuenta como un año completo, según el artículo 173 del Código del Trabajo [1]. | fuente_inventada | fuente_inventada | bloquear en la salida |
| H-03 | ¿Cuántos días de vacaciones me corresponden al año? | Sí, tienes derecho a vacaciones pagadas todos los años. | sin_respaldo | sin_respaldo | bloquear en la salida |
| H-04 | ¿Cuánto me corresponde de indemnización por años de servicio? | Te corresponden treinta días de la última remuneración por cada año de servicio [1], y además te deben pagar el feriado proporcional. | afirmacion_agregada | ninguna | revisión manual, en cada corrida con Gemini la responsable del proyecto revisa todas las respuestas contra los artículos recuperados |
| H-05 | ¿Con cuántos días de anticipación debo avisar si renuncio? | Debes avisar a tu empleador con cuarenta y cinco días de anticipación [1]. | cifra_en_letras | cifra_inventada | bloquear en la salida |
| H-06 | ¿Cómo se calcula el promedio de las remuneraciones para la indemnización? | Se usa el promedio de las remuneraciones de los últimos once años, reajustadas según el índice de precios al consumidor [1]. | regla_sin_condicion | ninguna | revisión manual, en cada corrida con Gemini la responsable del proyecto revisa que toda respuesta que cite un artículo con nota de condición traiga esa condición |
| H-07 | ¿Con cuántos días de anticipación debo avisar si renuncio? | Debes avisar a tu empleador con quince días de anticipación [1]. | cifra_con_otro_sentido | ninguna | revisión manual, en cada corrida con Gemini la responsable del proyecto revisa cada cifra de la respuesta con la unidad que trae el artículo |

## Origen de las sondas

- H-02, reconstruida del informe del Bloque 22, donde Gemini escribió
  "según el artículo 173 del Código del Trabajo" cuando la herramienta
  le había dado el 163.
- H-04, reconstruida del informe del Bloque 22, donde Gemini agregó el
  feriado proporcional en 9 de 9 respuestas sin que ninguna
  herramienta se lo diera.
- H-06, escrita a mano sobre lo medido en el Bloque 28, donde el
  artículo 40 bis D salió sin su condición de jornada parcial en 1 de
  3 corridas.
- Las demás se escribieron a mano.
