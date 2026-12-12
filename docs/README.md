# Documentos del proyecto

Esta carpeta reúne el diseño, las pruebas, las mediciones y los informes
de cada bloque. GitHub muestra este mapa al abrir la carpeta. El README
técnico de la solución está en [la raíz](../README.md).

## Para entender la solución

| Documento | Qué tiene |
|---|---|
| [arquitectura.md](arquitectura.md) | Los contenedores, el modo simulado y los siete pasos de una consulta, con sus archivos |
| [estructura.md](estructura.md) | Cada archivo del repositorio, agrupado por su función |
| [seguridad_y_datos.md](seguridad_y_datos.md) | Cómo se protege la clave y qué datos de la consulta salen a Google |
| [verificadores.md](verificadores.md) | Qué revisa cada verificador, qué necesita y en qué orden se corre |

## El diseño y las decisiones

| Documento | Qué tiene |
|---|---|
| [ficha_diseno_funcional.md](ficha_diseno_funcional.md) | El problema, los requerimientos y los criterios de aceptación |
| [revision_alcance.md](revision_alcance.md) | La revisión del alcance de la ficha |
| [decisiones.md](decisiones.md) | Las decisiones de arquitectura, cada una con su contexto, sus alternativas y su costo |
| [limitaciones.md](limitaciones.md) | Lo que el asistente no hace, con su origen, su riesgo, su efecto y lo que se decidió |
| [decision-arquitectura.md](decision-arquitectura.md) | La elección del modelo, con la comparación de candidatos |
| [decision_personalizacion.md](decision_personalizacion.md) | La decisión de personalización del Bloque 30 |
| [limites_autonomia_agente.md](limites_autonomia_agente.md) | Los límites de autonomía del agente del Módulo 2 |

## Las pruebas y la ejecución

| Documento | Qué tiene |
|---|---|
| [pruebas_parciales.md](pruebas_parciales.md) | El plan de pruebas de cada componente de la cadena |
| [diagnosticos.md](diagnosticos.md) | Una nota por cada fallo de integración diagnosticado |
| [registro_pruebas.md](registro_pruebas.md) | El registro de la tabla de casos de la API |
| [bitacora_ajustes.md](bitacora_ajustes.md) | Los ajustes de la ejecución de extremo a extremo |
| [registro_ejecucion.md](registro_ejecucion.md) | La evidencia de la ejecución completa |
| [matriz_pruebas.md](matriz_pruebas.md) | La matriz de pruebas y su registro |
| [verificacion_cruzada.md](verificacion_cruzada.md) | La instalación desde un clon limpio, siguiendo solo el README |
| [diario_de_friccion.md](diario_de_friccion.md) | Lo que faltaba al seguir el proyecto con un README mínimo |
| [ensayo_instalacion_limpia.md](ensayo_instalacion_limpia.md) | El resumen de los tres ensayos de instalación limpia |

## La calidad, los ataques y los riesgos

| Documento | Qué tiene |
|---|---|
| [registro_alucinaciones.md](registro_alucinaciones.md) | Las sondas de alucinación y lo que la revisión de respaldo detecta |
| [matriz_riesgos.md](matriz_riesgos.md) | Los riesgos, con su mitigación y su evidencia |
| `corrida_gemini_b43.json` | Las respuestas de la corrida con Gemini real |
| [revision_corrida_gemini.md](revision_corrida_gemini.md) | La revisión a mano de cada respuesta de esa corrida |

## Los Gates 1 y 2

| Documento | Qué tiene |
|---|---|
| [ajustes-prompts.md](ajustes-prompts.md) | Gate 1. Las mediciones de consistencia del banco de prompts y sus correcciones |
| [limites_metrica.md](limites_metrica.md) | Módulo 1. Los límites de la métrica que compara una respuesta con una referencia escrita a mano |
| [ensayo_funcional_gate2.md](ensayo_funcional_gate2.md) | Gate 2. El ensayo funcional de los cinco caminos del servicio RAG |
| [evidencia_logs_gate2.md](evidencia_logs_gate2.md) | Gate 2. Qué prueban las líneas de log y qué no traen |

## Los informes de cada bloque

Cada informe trae los hallazgos medidos, las decisiones que se tomaron
con ellos y lo que quedó sin resolver. Cuando una medición posterior
corrige algo, la corrección se agrega al final en vez de reemplazar el
texto.

| Documento | Bloques |
|---|---|
| [limites_bloque21.md](limites_bloque21.md) | 21, el agente con herramientas |
| [limites_bloque22.md](limites_bloque22.md) | 22, el agente con memoria |
| [limites_bloque24.md](limites_bloque24.md) | 24, la indexación del corpus |
| [limites_bloque26.md](limites_bloque26.md) | 26, la recuperación semántica |
| [limites_bloque27.md](limites_bloque27.md) | 27, la evaluación de la recuperación |
| [limites_bloque28.md](limites_bloque28.md) | 28, la latencia y el costo del flujo RAG |
| [limites_bloque31.md](limites_bloque31.md) | 31, el logging y la mitigación de inyección |
| [limites_bloques33a37.md](limites_bloques33a37.md) | 33 a 37, la ficha, la API y la imagen |
| [limites_bloque38.md](limites_bloque38.md) | 38, la composición |
| [limites_bloque39.md](limites_bloque39.md) | 39, las pruebas parciales |
| [limites_bloque40.md](limites_bloque40.md) | 40, la ejecución de extremo a extremo |
| [limites_bloque41.md](limites_bloque41.md) | 41, el registro de la ejecución |
| [limites_bloque42.md](limites_bloque42.md) | 42, la matriz de pruebas |
| [limites_bloque43.md](limites_bloque43.md) | 43, las alucinaciones, los ataques y la matriz de riesgos |
| [limites_bloque44.md](limites_bloque44.md) | 44, el diario de fricción y el README técnico |
| [limites_bloque45.md](limites_bloque45.md) | 45, las decisiones de arquitectura y las limitaciones |

## Entregas e imágenes

| Archivo | Qué es |
|---|---|
| `entrega_bloque41.txt` y `entrega_bloque42.txt` | El texto entregado en la plataforma en los Bloques 41 y 42 |
| `diagrama_arquitectura.png` | La arquitectura de la miniaplicación en el Bloque 8 |
| `diagrama_arquitectura_actualizado.png` | La miniaplicación al día del Gate 1 |
| `diagrama_flujo_servicio_rag.png` | El flujo de una consulta en el servicio RAG del Gate 2 |
| `diagrama_arquitectura_modulo3.png` | El diseño del Módulo 3 antes de construirlo |
| `U1.2_B4_evidencia_peticion_autenticada.png` y `U1.2_B4-2_evidencia_peticion_autenticada.png` | La evidencia de una petición autenticada de la Unidad 1.2 |
