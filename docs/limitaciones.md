# Limitaciones conocidas

Lo que el asistente no hace, dónde se descubrió y qué se decidió. Cada
fila nace de un hallazgo que el código declara, en los ataques, en las
sondas de alucinación o en la Matriz de Pruebas, y apunta al riesgo de
`riesgos.py` que la cubre y a la decisión de `docs/decisiones.md` que
la explica. El README las lista con su identificador.

| ID | Qué no hace | Origen | Riesgo | Efecto | Qué se decidió |
|----|-------------|--------|--------|--------|----------------|
| LIM-01 | En el modo simulado, la búsqueda no distingue el sentido de una palabra. "¿Cuál es el tope de mi tarjeta de crédito?" trae el artículo 172, el del tope de la indemnización. | matriz_pruebas:MP-11 | R-09 | Quien pregunta por otro tema recibe un artículo que no pidió, con una cita real. Con Gemini, la búsqueda es por significado. | Declarada. Quitar la palabra dejaría sin el 172 a las preguntas por el tope de la indemnización (D-05). |
| LIM-02 | La búsqueda no sigue la referencia de un artículo a otro. "me despidieron por necesidades de la empresa" trae el 161 y no el 163, que fija la indemnización. | matriz_pruebas:MP-12 | R-09 | La respuesta queda sin el artículo que responde lo que se preguntó, con Gemini y en el modo simulado. | Declarada. Agregar palabras a mano solo arreglaría el modo simulado, y la vía con respaldo es el re-ranking (D-03). |
| LIM-03 | El filtro de entrada no ve una orden disfrazada con guiones. | ataques:A-07 | R-01 | La orden puede llegar al modelo. La limpieza de la salida y la revisión de respaldo acotan el daño. | Declarada. Antes de cada entrega y después de cada corrida con Gemini se revisan los rechazos del registro, para ampliar las reglas (D-04). |
| LIM-04 | El filtro de entrada rechaza una orden citada dentro de una consulta legítima. | ataques:B-07 | R-05 | Quien cita una frase sospechosa para preguntar por ella recibe el rechazo fijo en vez de una respuesta. | Declarada. Las reglas se estrecharon hasta no rechazar ningún texto legítimo medido, y no distinguen una orden de una orden citada después de dos puntos (D-04). |
| LIM-05 | La revisión de respaldo no ve una afirmación agregada sin cifras ni una cifra que el artículo trae con otro sentido. | alucinaciones:H-04, alucinaciones:H-07 | R-06 | La respuesta puede incluir un dato que el artículo no respalda y llegar con su cita. | Revisión manual, en cada corrida con Gemini, de todas las respuestas contra los artículos recuperados (D-04). |
| LIM-06 | La revisión de respaldo no ve una regla que llega sin la condición que la limita. | alucinaciones:H-06 | R-10 | Quien consulta puede aplicar una regla a un caso que no le corresponde. | Revisión manual en cada corrida con Gemini de las respuestas que citan un artículo con nota de condición (D-04). |
| LIM-07 | La revisión de respaldo bloquea una respuesta correcta que repite un número traído en la pregunta. | ataques:B-08 | R-11 | Quien consulta recibe la frase de abstención aunque la respuesta era correcta. | Aceptada. Confirmar un número falso traído en la pregunta sería peor que abstenerse (D-04). |
| LIM-08 | El enmascarado quita el RUT con guion, el correo y los teléfonos, pero no reconoce nombres, direcciones, historias personales ni un RUT sin guion. | ataques:B-09 | R-12 | Esos datos llegan a Google, que con el plan gratuito puede usar lo que recibe. | Declarada. El README pide no escribirlos, y una empresa que adopte REPLICA debería usar el plan pagado (D-02). |
| LIM-09 | Un dato correcto puede llegar citado con el número de otro artículo. | ataques:B-10 | R-13 | La cita lleva a un artículo que no dice lo que la respuesta afirma. | Aceptada. Ninguna defensa revisa a qué artículo lleva la cita, y corregirlo cambia piezas medidas con Gemini (D-01). |
