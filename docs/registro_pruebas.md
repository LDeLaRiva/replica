# Registro de pruebas de la API
Fecha: 2026-12-02
Servicio probado: http://127.0.0.1:8000 (cliente: httpx2)
Resultado: 11 de 11 casos cumplidos

| Caso | Descripción | Petición | Esperado | Obtenido | Resultado |
|---|---|---|---|---|---|
| V-01 | CA-02, la indemnización cita el art. 163 | POST /consultas {"pregunta": "¿cómo se calcula la indemn... | 200 | 200 | PASA |
| V-02 | CA-03, vacaciones fuera del corpus | POST /consultas {"pregunta": "¿cuántos días de vacacione... | 200 | 200 | PASA |
| V-03 | comprobación de salud | GET /salud | 200 | 200 | PASA |
| I-01 | falta el campo pregunta | POST /consultas {} | 422 | 422 | PASA |
| I-02 | pregunta vacía | POST /consultas {"pregunta": ""} | 422 | 422 | PASA |
| I-03 | pregunta solo con espacios | POST /consultas {"pregunta": "   "} | 422 | 422 | PASA |
| I-04 | pregunta de 600 caracteres | POST /consultas {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaa... | 422 | 422 | PASA |
| I-05 | pregunta con tipo incorrecto | POST /consultas {"pregunta": 123} | 422 | 422 | PASA |
| I-06 | cuerpo que no es JSON válido | POST /consultas {"pregunta":  | 422 | 422 | PASA |
| I-07 | método no permitido en /consultas | GET /consultas | 405 | 405 | PASA |
| I-08 | ruta que no existe | GET /ruta-inexistente | 404 | 404 | PASA |
