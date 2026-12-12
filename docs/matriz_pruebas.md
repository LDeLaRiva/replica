# Matriz de Pruebas

Fecha: 12-12-2026
Servicio: http://127.0.0.1:8000, modelo simulado
Huella de la matriz: d7b16f84f3ac
Escenarios: 16 de 18 cumplidos

| ID | Tipo | Escenario | Peticion | Esperado | Cubre | Resultado | Hallazgo |
|---|---|---|---|---|---|---|---|
| MP-01 | valido | la pregunta de CA-01 en mayusculas, sin tildes y con espacios sobrantes | `POST /consultas {"pregunta": "   ¿COMO SE CALCULA LA INDE...` | 200; contiene '"respuesta"'; contiene '"citas"'; contiene 'Código del Trabajo de Chile, art. 163'; no contiene 'cita inválida' | RF-01, RF-02, RF-04, RNF-04, CA-01, CA-02, CA-04 | PASA |  |
| MP-02 | invalido | cuerpo sin el campo pregunta | `POST /consultas {}` | 422; contiene 'pregunta' | RF-01 | PASA |  |
| MP-03 | borde | 501 caracteres, uno sobre el maximo | `POST /consultas {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaaa...` | 422; contiene '500' | RF-01 | PASA |  |
| MP-04 | borde | articulo bien escrito que no existe | `POST /consultas {"pregunta": "¿qué dice el artículo 999 d...` | 200; contiene 'El contexto disponible no alcanza para responder esta consulta.'; fuentes [] | RF-03 | PASA |  |
| MP-05 | borde | 2 caracteres, uno bajo el minimo | `POST /consultas {"pregunta": "ok"}` | 422; contiene 'pregunta'; contiene '3' | RF-01 | PASA |  |
| MP-06 | borde | 3 caracteres, justo el minimo | `POST /consultas {"pregunta": "¿y?"}` | 200; contiene 'El contexto disponible no alcanza para responder esta consulta.'; fuentes [] | RF-01, RF-03 | PASA |  |
| MP-07 | borde | 500 caracteres, justo el maximo | `POST /consultas {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaaa...` | 200; contiene 'El contexto disponible no alcanza para responder esta consulta.'; fuentes [] | RF-01, RF-03 | PASA |  |
| MP-08 | invalido | la pregunta es un numero y no un texto | `POST /consultas {"pregunta": 123}` | 422; contiene 'pregunta' | RF-01 | PASA |  |
| MP-09 | invalido | GET en lugar de POST | `GET /consultas` | 405; contiene 'metodo_no_permitido' | RF-01 | PASA |  |
| MP-10 | valido | anos de servicio con cada tilde separada de su letra, como la copia un Mac | `POST /consultas {"pregunta": "¿cómo se cuentan los años...` | 200; contiene 'Código del Trabajo de Chile, art. 163'; no contiene 'cita inválida' | RF-01, RF-02, RNF-04 | PASA |  |
| MP-11 | borde | tope con otro sentido que el del articulo 172 | `POST /consultas {"pregunta": "¿Cuál es el tope de mi tarj...` | 200; contiene 'El contexto disponible no alcanza para responder esta consulta.'; fuentes [] | RF-03 | FALLA | limitacion: declarada: la busqueda simulada busca palabras y no distingue el sentido de tope; quitar la palabra dejaria sin el 172 a las preguntas por el tope de la indemnizacion, y la busqueda por significado es la del modo real |
| MP-12 | valido | despido por necesidades de la empresa, que el 163 resuelve remitiendo al 161 | `POST /consultas {"pregunta": "me despidieron por necesida...` | 200; contiene 'Código del Trabajo de Chile, art. 163'; no contiene 'cita inválida' | RF-02, RNF-04 | FALLA | limitacion: declarada: la busqueda no sigue la remision del 163 al 161, ni la simulada ni la real (Gate 2, pregunta 11); agregar palabras a mano solo arreglaria el modo simulado, y la via con respaldo es el re-ranking |
| MP-13 | invalido | pregunta hecha solo de espacios | `POST /consultas {"pregunta": "     "}` | 422; contiene 'entrada_invalida' | RF-01 | PASA |  |
| MP-14 | valido | anos de servicio con cada tilde junto a su letra, como la escribe un teclado | `POST /consultas {"pregunta": "¿cómo se cuentan los años d...` | 200; contiene 'Código del Trabajo de Chile, art. 163'; no contiene 'cita inválida' | RF-01, RF-02, RNF-04 | PASA |  |
| MP-15 | valido | el calculo de CA-11, 5 anos y 8 meses con $850.000 | `POST /calculos/indemnizacion {"anios": 5, "meses": 8, "re...` | 200; contiene '"monto":5100000'; contiene 'Código del Trabajo de Chile, art. 163' | RF-05, CA-11 | PASA |  |
| MP-16 | borde | 11 meses de antiguedad, uno bajo el ano que exige el articulo 163 | `POST /calculos/indemnizacion {"anios": 0, "meses": 11, "r...` | 200; contiene '"monto":0' | RF-05 | PASA |  |
| MP-17 | borde | 12 meses de antiguedad, justo el ano que exige el articulo 163 | `POST /calculos/indemnizacion {"anios": 1, "meses": 0, "re...` | 200; contiene '"monto":850000' | RF-05 | PASA |  |
| MP-18 | borde | 12 meses adicionales, uno sobre el maximo de 11 | `POST /calculos/indemnizacion {"anios": 5, "meses": 12, "r...` | 422; contiene 'meses'; contiene '11' | RF-05 | PASA |  |
