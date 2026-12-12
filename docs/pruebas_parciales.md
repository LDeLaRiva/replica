# Plan de pruebas parciales

Una fila por componente de la cadena con lógica propia, como pide la
actividad del Bloque 39. Los componentes son los de este proyecto, y
servicio/cadena.py los reúne con estos nombres. Cada defecto se
introdujo en una copia del proyecto con verificar_defectos.py, que
nunca cambia los archivos reales. La fila del cálculo se agregó en el
Gate 3. No es parte de la cadena, pero tiene lógica propia y no llama
al modelo.

| Componente | Entrada | Salida | Doble | Archivo | Defecto introducido | Detectado |
|---|---|---|---|---|---|---|
| recuperar | pregunta (texto) | lista de documentos | índice falso en lugar de Chroma | tests/parciales/test_recuperar.py | pide 1 fragmento en lugar de 3 | sí |
| filtrar | lista de documentos | limpios y descartados | documentos escritos a mano | tests/parciales/test_filtrar.py | el filtro ya no descarta nada | sí |
| construir_prompt | documentos y pregunta | contexto numerado y mapa de citas | documentos escritos a mano | tests/parciales/test_prompt.py | la numeración empieza en 0 | sí |
| generar (texto del modelo) | respuesta del modelo | texto | respuestas escritas a mano | tests/parciales/test_modelo.py | devuelve el mensaje entero en lugar del texto | sí |
| empaquetar | texto y mapa de citas | fuentes citadas sin repetir | textos escritos a mano | tests/parciales/test_empaquetar.py | repite las fuentes | sí |
| configuración | variables de entorno | entorno y si el modelo está configurado | monkeypatch con valores falsos | tests/parciales/test_config.py | con una sola de las dos variables el modelo cuenta como configurado | sí |
| cálculo | antigüedad y remuneración | monto, detalle, respaldo y avisos | ninguno, es una función sin red ni entorno | tests/parciales/test_calculo.py | los seis meses exactos suman un año | sí |

No hay fila de estado de envíos, porque este proyecto no maneja
pedidos.

## Cómo se vuelve a comprobar cada defecto

Desde la raíz, uno por componente. Cada comando tiene que terminar en
DETECTADO.

```bash
python verificar_defectos.py servicio_rag.py 'def recuperar(pregunta: str, k: int = RECUPERADOS' 'def recuperar(pregunta: str, k: int = 1' tests/parciales/test_recuperar.py
python verificar_defectos.py src/logging_rag.py 'if coincidencias:' 'if False:' tests/parciales/test_filtrar.py
python verificar_defectos.py src/recuperacion.py 'enumerate(chunks_recuperados, start=1)' 'enumerate(chunks_recuperados, start=0)' tests/parciales/test_prompt.py
python verificar_defectos.py src/logging_rag.py 'return contenido' 'return respuesta' tests/parciales/test_modelo.py
python verificar_defectos.py src/recuperacion.py 'numeros = tuple(dict.fromkeys(numeros))' 'numeros = tuple(numeros)' tests/parciales/test_empaquetar.py
python verificar_defectos.py servicio/config.py 'return all(' 'return any(' tests/parciales/test_config.py
python verificar_defectos.py servicio/calculo.py '(1 if meses > FRACCION_QUE_SUMA' '(1 if meses >= FRACCION_QUE_SUMA' tests/parciales/test_calculo.py
```

Los textos de los defectos no llevan comillas dobles, porque Windows
PowerShell puede quitarlas al pasarlas a Python.
