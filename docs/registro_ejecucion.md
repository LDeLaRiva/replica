# Registro de ejecución

<!-- AUTO:INICIO -->
## Ejecución

| Campo | Valor |
|---|---|
| Fecha (UTC) | 12-12-2026 16:50:10 |
| Commit del código | 209852d (sin cambios) |
| Python | 3.13.16 |
| Imágenes | asistente-laboral/api:0.4.0 (healthy), asistente-laboral/interfaz:0.1.0 (healthy) |

## Componentes

| Componente | Modo | Detalle |
|---|---|---|
| Interfaz web | real | contenedor asistente-laboral/interfaz |
| API | real | contenedor asistente-laboral/api |
| Corpus legal | real | once artículos del Código del Trabajo |
| Recuperación | simulado | palabras clave (recuperar_simulado en cadena.py) |
| Modelo | simulado | ModeloSimulado, sin red ni clave |

## Resultados

- Escenarios: 14 de 14 cumplidos (por la interfaz).
- Pruebas automáticas: 341 pasan, 0 fallan.
- Ajustes: 2 iteraciones, 2 conservadas (ver docs/bitacora_ajustes.md).

| Escenario | Categoría | Resultado |
|---|---|---|
| E-01 | frecuente | pasa |
| E-02 | frecuente | pasa |
| E-03 | variante | pasa |
| E-04 | variante | pasa |
| E-05 | variante | pasa |
| E-06 | variante | pasa |
| E-07 | compuesta | pasa |
| E-08 | fuera de alcance | pasa |
| E-09 | fuera de alcance | pasa |
| E-10 | sin mezcla | pasa |
| E-11 | error esperado | pasa |
| E-12 | error esperado | pasa |
| E-13 | control | pasa |
| E-14 | control | pasa |
<!-- AUTO:FIN -->

## Qué se observó

Los 14 escenarios se cumplieron por la interfaz, y dos corridas seguidas
dieron lo mismo. Las respuestas copian el artículo completo, con las
notas del proyecto incluidas, aunque la pregunta necesite una sola frase.

## Qué no se probó

El modelo real. Todas las respuestas salen de ModeloSimulado y de la
búsqueda por palabras clave, sin Gemini ni el índice de la búsqueda
real. Tampoco se probó con más de un usuario a la vez.

## Siguiente paso

Correr los 14 escenarios con Gemini, sin el modo simulado, y comparar
sus respuestas con las de esta corrida.
