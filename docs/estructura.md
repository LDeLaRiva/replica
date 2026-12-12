# Estructura del repositorio

Cada archivo que sigue git, agrupado por su función. La descripción de
cada archivo de Python es la primera frase de su cabecera, donde está
el resto de la explicación. Los documentos de `docs/` tienen su propio
mapa en [docs/README.md](README.md).


## La configuración y el despliegue

| Archivo | Qué es |
|---|---|
| `.dockerignore` | Lo que no entra a la imagen, entre otras cosas el .env. |
| `.env.example` | La plantilla de variables, con los nombres y sin valores secretos. |
| `.gitignore` | Lo que git no sigue, entre otras cosas el .env, el índice y los registros. |
| `Dockerfile` | La imagen de la API. |
| `compose.simulado.yaml` | El modo simulado, que se suma a compose.yaml solo cuando se nombra. |
| `compose.yaml` | La composición de la API y la interfaz, con sus puertos y volúmenes. |
| `pytest.ini` | Dónde busca pruebas pytest. |
| `requirements-dev.txt` | Las del servicio, más pytest y las de las entregas anteriores. |
| `requirements.txt` | Las librerías del servicio, que son las de la imagen. |

## Los README

| Archivo | Qué es |
|---|---|
| `README-GATE1.md` | El README de la entrega del Gate 1. |
| `README-GATE2.md` | El README de la entrega del Gate 2. |
| `README-MODULO3.md` | La bitácora del Módulo 3, con las adaptaciones de cada bloque. |
| `README.md` | El README técnico del Gate 3. |

## La API, en servicio/

| Archivo | Qué es |
|---|---|
| `servicio/__init__.py` | Marca servicio/ como paquete de Python. |
| `servicio/calculo.py` | El cálculo de la indemnización por años de servicio (Gate 3). |
| `servicio/cadena.py` | La cadena del asistente, por componentes (Bloques 39 y 40). |
| `servicio/config.py` | La configuración que el servicio lee del entorno (Bloques 38, 40 y 41). |
| `servicio/contratos.py` | Los contratos entre componentes, escritos como código (Bloque 39). |
| `servicio/datos_personales.py` | Quita de la pregunta el RUT, el correo y el teléfono. |
| `servicio/errores.py` | El formato común de los errores del servicio (Bloques 36 y 39). |
| `servicio/esquemas.py` | Los modelos de lo que entra y sale del servicio (Bloques 35 y 36, y Gate 3). |
| `servicio/fundamentacion.py` | Comprueba que una respuesta se apoya en los fragmentos recuperados. |
| `servicio/logica.py` | La funcionalidad del servicio (Bloques 35, 39 y 40, y Gate 3). |
| `servicio/main.py` | La capa HTTP del servicio (Bloques 35, 36, 38 y 41, y Gate 3). |
| `servicio/seguridad.py` | Defensas del asistente, el filtro de entrada y la limpieza de salida. |

## La interfaz, en interfaz/

| Archivo | Qué es |
|---|---|
| `interfaz/.dockerignore` | Lo que no entra a la imagen de la interfaz. |
| `interfaz/Dockerfile` | La imagen de la interfaz. |
| `interfaz/main.py` | La interfaz mínima del asistente laboral (Bloque 38 y Gate 3). |
| `interfaz/requirements.txt` | Las librerías de la interfaz. |

## Los datos de prueba y sus ejecutores

| Archivo | Qué es |
|---|---|
| `alucinaciones.py` | Sondas de alucinación, respuestas inventadas que debemos detectar. |
| `ataques.py` | Matriz de ataques, entradas hostiles y preguntas legítimas que un filtro torpe podría confundir con un ataque. |
| `casos.py` | La tabla de casos válidos e inválidos de la API (Bloque 36). |
| `cliente_externo.py` | El cliente que corre la tabla de casos desde fuera (Bloque 36). |
| `contar_friccion.py` | Cuenta las fricciones del diario por seccion del README. |
| `corrida_gemini.py` | La corrida con Gemini real (Bloque 43). |
| `diagnostico.py` | Corre la cadena un paso a la vez y muestra la forma de cada salida. |
| `dobles.py` | Dobles de prueba, modelos que se comportan mal a propósito. |
| `ejecutar_escenarios.py` | Ejecuta los escenarios de extremo a extremo. |
| `ejecutar_matriz.py` | Ejecuta una Matriz de Pruebas y deja el resultado en un registro (Bloque 42). |
| `escenarios.py` | Los escenarios de la ejecución de extremo a extremo (Bloque 40). |
| `evaluar_corrida.py` | Evalúa la corrida con Gemini real sin volver a llamar al modelo. |
| `matriz_pruebas.py` | La Matriz de Pruebas del asistente de consultas laborales (Bloque 42). |
| `mirar.py` | Muestra la respuesta del servicio a una petición, sin red (Bloque 42). |
| `preguntas_corrida.py` | Las preguntas de la corrida con Gemini real (Bloque 43). |
| `registrar_alucinaciones.py` | Detecta alucinaciones en las sondas y deja su registro. |
| `registrar_ejecucion.py` | Genera docs/registro_ejecucion.md con la evidencia de una corrida (Bloque 41). |
| `registrar_pruebas.py` | El registro de pruebas de la API, desde fuera (Bloque 36). |
| `riesgos.py` | Matriz de riesgos del asistente, con mitigaciones verificadas. |

## Los verificadores

| Archivo | Qué es |
|---|---|
| `buscar_secretos.py` | Búsqueda de secretos en el repositorio y en la imagen (Bloque 38). |
| `probar_en_frio.py` | Sigue el README al pie de la letra sobre un clon limpio. |
| `verificar_decisiones.py` | Verifica las decisiones y las limitaciones documentadas. |
| `verificar_defectos.py` | Introduce un defecto en una copia y comprueba si una prueba lo ve. |
| `verificar_dockerfile.py` | Verificación del Dockerfile sin construirlo (Bloque 37). |
| `verificar_ejecucion.py` | Verifica la ejecucion de extremo a extremo y su bitacora. |
| `verificar_entorno.py` | Verificación del entorno antes de la corrida final (Gate 2). |
| `verificar_entrega.py` | Verificación de la entrega completa (Bloque 38). |
| `verificar_fastapi.py` | Comprobación de las librerías del servicio FastAPI (Bloque 35). |
| `verificar_imagen.py` | Verificación del contenedor en ejecución (Bloques 37, 38 y 41). |
| `verificar_matriz.py` | Verifica la Matriz de Pruebas y su registro de ejecución (Bloque 42). |
| `verificar_mitigaciones.py` | Verifica las mitigaciones de inyección y de fuga de datos. |
| `verificar_parciales.py` | Comprueba el plan de pruebas parciales y sus archivos. |
| `verificar_readme.py` | Verifica que el README sea completo y que no mienta. |
| `verificar_registro.py` | Verifica el registro de la ejecución completa (Bloque 41). |
| `verificar_riesgos.py` | Verifica la matriz de riesgos y ejecuta la evidencia de cada una. |
| `verificar_servicio.py` | Verificación del servicio contra los criterios de la ficha (Bloque 35). |
| `verificar_stack.py` | Verificación de la composición completa (Bloque 38). |

## Lo que viene de los Gates 1 y 2

| Archivo | Qué es |
|---|---|
| `ensayo_gate2.py` | Ensayo funcional del Gate 2, los cinco caminos en una corrida. |
| `main_gate1.py` | Punto de entrada de la miniaplicación de consultas laborales. |
| `rubrica_gate2.py` | Promedio ponderado del Gate 2 y autoevaluación de este proyecto. |
| `servicio_rag.py` | Servicio RAG legal completo, de punta a punta (Gate 2). La API lo usa para buscar y responder. |
| `test_gate2.py` | Las cuatro pruebas de los criterios no compensables (Gate 2). |

## Las pruebas, en tests/

| Archivo | Qué es |
|---|---|
| `tests/.gitkeep` | Mantiene la carpeta en git. |
| `tests/parciales/test_buscar_secretos.py` | Pruebas de la excepción de SEC-1 para la etiqueta de la plataforma. |
| `tests/parciales/test_calculo.py` | Las pruebas del cálculo de la indemnización (Gate 3). |
| `tests/parciales/test_cadena.py` | Pruebas de par y de cadena (Bloques 39 y 40). |
| `tests/parciales/test_condiciones.py` | Pruebas de la nota de condición del corpus (Bloque 43, actividad). |
| `tests/parciales/test_config.py` | Pruebas parciales de la configuración (Bloques 39, 40 y 41). |
| `tests/parciales/test_contratos.py` | Pruebas de los contratos entre componentes (Bloque 39). |
| `tests/parciales/test_corrida.py` | Pruebas de los scripts de la corrida con Gemini (Bloque 43). |
| `tests/parciales/test_datos_personales.py` | Pruebas del enmascarado de datos personales (Bloque 43, mejora). |
| `tests/parciales/test_decisiones.py` | Pruebas de las funciones de verificar_decisiones.py (Bloque 45). |
| `tests/parciales/test_empaquetar.py` | Pruebas parciales de empaquetar (Bloque 39). |
| `tests/parciales/test_filtrar.py` | Pruebas parciales del filtro de seguridad (Bloque 39). |
| `tests/parciales/test_fundamentacion.py` | Pruebas parciales del detector de fundamentación (Bloque 43). |
| `tests/parciales/test_matriz.py` | Pruebas del ejecutor de la Matriz de Pruebas (Bloque 42). |
| `tests/parciales/test_modelo.py` | Pruebas parciales de lo que sale del modelo (Bloques 39 y 40). |
| `tests/parciales/test_prompt.py` | Pruebas parciales de construir el prompt (Bloque 39). |
| `tests/parciales/test_readme.py` | Pruebas de las funciones de verificar_readme.py (Bloque 44). |
| `tests/parciales/test_recuperar.py` | Pruebas parciales de recuperar (Bloques 39 y 40). |
| `tests/parciales/test_seguridad.py` | Pruebas parciales de las defensas (Bloque 43, lección 2). |
| `tests/test_api.py` | La suite de pytest que corre la tabla de casos desde dentro (Bloque 36). |
| `tests/test_interfaz.py` | Las pruebas de la sección de cálculo de la interfaz (Gate 3). |

## El código de los Módulos 1 y 2, en src/

| Archivo | Qué es |
|---|---|
| `src/.gitkeep` | Mantiene la carpeta en git. |
| `src/agente_con_herramientas.py` | Agente con herramientas propias para consultas laborales (Bloque 21). |
| `src/agente_con_memoria.py` | Agente de consultas laborales, memoria y límites (Bloques 22 y 23). |
| `src/cadena_tres_pasos.py` | Cadena de tres pasos con LangChain, sobre una consulta laboral. |
| `src/cliente.py` | Cliente del proyecto, una sola puerta de entrada al modelo. |
| `src/comparar_librerias.py` | Compara la lectura de cifras en letras con librerías que hacen lo mismo. |
| `src/comparar_topes.py` | Comparación de topes de partición, por recuperación y por costo. |
| `src/consumir_gemini.py` | Consulta a la API de Gemini. |
| `src/contraste.py` | Salida con color para la terminal, sin dependencias externas. |
| `src/crear_ficha.py` | Esqueleto de la Ficha de Diseño Funcional (Bloque 33). |
| `src/dataset_tuning.py` | Dataset de tuning para clasificar consultas laborales (Bloque 29). |
| `src/decision.py` | Método de decisión de estrategia de personalización (Bloque 30). |
| `src/enrutamiento.py` | Enrutamiento condicional de la miniaplicación de consultas laborales. |
| `src/evaluacion_recuperacion.py` | Evaluación de la recuperación, precisión y recall (Bloque 27). |
| `src/ficha_datos.py` | Lectura de la ficha de diseño funcional como datos (Bloque 34). |
| `src/grafo_supervision.py` | Punto de supervisión humana para desplegar un prompt (paso 2). |
| `src/indexar_corpus.py` | Indexación del corpus legal en un vector store (Bloques 24, 25 y 28). |
| `src/leer_registros.py` | Lectura del registro de latencia y costo (Bloque 28). |
| `src/logging_rag.py` | Instrumentación del flujo RAG legal (Bloque 31). |
| `src/matriz_riesgos.py` | Matriz de riesgos del proyecto (Bloque 32, paso 3). |
| `src/medir_chunks.py` | Medición para elegir el chunk_size del corpus legal (Bloque 24). |
| `src/medir_combinaciones.py` | Medición local del tope y el solape, antes de gastar llamadas. |
| `src/medir_incisos.py` | Medición de la partición por inciso (Bloque 28). |
| `src/pipeline_texto.py` | Pipeline de limpieza y tokenización de texto, y métricas. |
| `src/probar_generacion.py` | Verificación de la generación con la configuración adoptada (Bloque 28). |
| `src/probar_las_pruebas.py` | Comprueba que las comprobaciones del Gate 2 pueden fallar (Bloque S1). |
| `src/probar_linea_contexto.py` | Prueba de la linea de contexto en una coleccion aparte (Bloque 27). |
| `src/recuperacion.py` | Recuperación semántica y prompt con fuente citada (Bloque 26). |
| `src/registro_prompts.py` | Registro de versiones del prompt de sistema (Bloque 32, paso 1). |
| `src/registro_rag.py` | Registro de latencia y costo del flujo RAG (Bloque 28). |
| `src/registros_latencia_costo.jsonl` | El registro de latencia y costo de las corridas del flujo RAG. |
| `src/resultados_evaluacion.txt` | Los resultados de la evaluación de la recuperación. |
| `src/resultados_metricas.json` | Las métricas del pipeline de texto. |
| `src/resumen_ficha.py` | Resumen de los hechos de la ficha de diseño funcional (Bloque 34). |
| `src/revision_manual.json` | La revisión manual de una muestra de resultados, del Bloque 17. |
| `src/revision_manual.py` | Revisión manual de una muestra de resultados, Bloque 17. |
| `src/soporte_corpus_legal.py` | Corpus legal del proyecto, artículos del Código del Trabajo. |
| `src/soporte_supervision.py` | Supervisión humana y registro de las decisiones del agente (Bloque 23). |
| `src/test_cadena_tres_pasos.py` | Pruebas de la cadena de tres pasos. |
| `src/test_cliente.py` | Pruebas unitarias del cliente modular. |
| `src/test_enrutamiento.py` | Pruebas del enrutamiento condicional del Bloque 19. |
| `src/test_orquestacion.py` | Pruebas de orquestación del Bloque 20. |
| `src/test_pipeline_texto.py` | Pruebas unitarias del pipeline de texto y de sus métricas. |
| `src/trazas_agente.jsonl` | Las trazas del agente con memoria y su supervisión. |
| `src/verificar_ficha.py` | Verificación de forma de la Ficha de Diseño Funcional (Bloque 33). |
| `src/verificar_ficha_completa.py` | Verificación de la ficha de diseño funcional completa (Bloque 34). |

## El banco de prompts, en prompts/

| Archivo | Qué es |
|---|---|
| `prompts/banco.py` | Banco de prompts de la miniaplicación de consultas laborales. |
| `prompts/registro_resultados.json` | Los resultados de la prueba de consistencia del banco de prompts. |
| `prompts/test_consistencia.py` | Prueba de consistencia del banco de prompts. pytest no la recoge, porque llama a la API de verdad. |

## El presupuesto de alcance, en presupuesto/

| Archivo | Qué es |
|---|---|
| `presupuesto/presupuesto_alcance.py` | Presupuesto de alcance en horas (Bloque 33). |
| `presupuesto/variante_horas.py` | Variante del presupuesto con menos horas (Bloque 33). |
| `presupuesto/variante_sin_contenedor.py` | Variante del presupuesto sin el contenedor (Bloque 33). |
