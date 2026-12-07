# Diagnósticos de integración

Una nota por cada fallo de integración que se diagnosticó, con cinco
campos, como pide la segunda lección del Bloque 39.

## Fallo 1: 500 con una pregunta vacía

- Síntoma: la API respondió 500 con el mensaje genérico a una pregunta
  vacía, en vez de un 422.
- Dónde se rompió: entre el esquema de la API y la cadena. La pregunta
  vacía llegó al flujo RAG, y Gemini la rechazó con
  GoogleGenerativeAIError.
- Causa: en la prueba de romper a propósito del Bloque 36 se quitó
  min_length del campo pregunta en servicio/esquemas.py.
- Arreglo: min_length volvió al esquema, y la API vuelve a responder
  422 antes de llamar a la cadena.
- Qué lo evita: los casos I-02 e I-03 de casos.py, que fallaron en esa
  prueba, y desde el Bloque 39 exigir() en las fronteras de la cadena y
  test_contratos.py.
