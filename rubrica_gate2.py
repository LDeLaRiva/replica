"""Promedio ponderado del Gate 2 y autoevaluación de este proyecto.

Qué hace? Las dos funciones de la rúbrica, el promedio ponderado y
la evaluación con los criterios no compensables, y después la
autoevaluación de este proyecto con su propia estimación.

Cómo se corre? desde la raíz del proyecto.

    python rubrica_gate2.py

No llama a la API y no necesita la clave. Usa solo la biblioteca
estándar.

Las dos funciones y los tres casos de ejemplo van tal como los da la
lección, sin cambios, porque son la rúbrica y no una decisión de
este proyecto. Lo que se agrega abajo es la autoevaluación, que la
actividad pide:
    Antes de la corrida final, aplícate a ti mismo la función de la
    primera lección de esta unidad. Reemplaza cada puntaje con tu
    propia estimación honesta, dimensión por dimensión, y confirma
    los cuatro criterios no compensables por separado, no como parte
    del promedio.

Los puntajes de abajo son una estimación y cada uno lleva al lado la
evidencia en la que se apoya. Quien los revise puede subirlos o
bajarlos, y para eso están escritos con su razón y no sueltos.

"""


# *** La rubrica, tal como la da la leccion ***

def promedio_ponderado(puntajes: dict[str, float],
                       pesos: dict[str, float]) -> float:
    return sum(puntajes[d] * pesos[d] for d in pesos)


pesos = {
    "pipeline_funcional": 0.25,
    "recuperacion_citacion": 0.15,
    "costo_latencia": 0.10,
    "personalizacion": 0.15,
    "observabilidad": 0.15,
    "seguridad_gobernanza": 0.20,
}


def evaluar_gate(puntajes: dict[str, float], no_compensables_ok: bool,
                 umbral: int = 80) -> tuple[float, bool]:
    promedio = promedio_ponderado(puntajes, pesos)
    aprueba = promedio >= umbral and no_compensables_ok
    return promedio, aprueba


# *** La autoevaluacion de este proyecto ***

# Cada puntaje con la evidencia que lo sostiene. Son una estimacion
# propia y estan para revisarse, no para creerse.
mi_puntaje: dict[str, float] = {

    # El indice persiste en vectorstore/, se reconecta sin
    # reindexar, y los ids explicitos hacen que volver a indexar
    # sobrescriba en vez de duplicar. servicio_rag.py corre de punta
    # a punta y lo indexa solo si no esta. Verificado en la corrida
    # real y en test_1 y test_5.
    "pipeline_funcional": 95,

    # Precision 0.271 y recall 0.857 medidos sobre las 16 preguntas
    # propias, con la curva de k completa en
    # src/resultados_evaluacion.txt. El k=3 esta justificado por un
    # limite legal y no por el promedio. Baja porque la pregunta 11
    # sigue en recall 0.00 y dos mas en 0.50.
    "recuperacion_citacion": 85,

    # Corridas reales en src/registros_latencia_costo.jsonl, con
    # tiempos por etapa, tokens reales y la comparacion de k=3
    # contra k=6 que muestra el efecto del hiperparametro. El
    # desglose por etapa esta en docs/limites_bloque28.md.
    "costo_latencia": 90,

    # docs/decision_personalizacion.md con las cinco respuestas
    # sustentadas, dos de ellas medidas, el analisis de
    # sensibilidad y el costo de ejecutar la tecnica elegida en
    # horas de etiquetado.
    "personalizacion": 92,

    # Logging JSON con trace_id correlacionado de punta a punta,
    # consumo exacto de tokens, carpeta logs/ poblada por las
    # corridas y sin PII. Verificado en test_3 y test_3b.
    "observabilidad": 92,

    # Filtro de catorce patrones medido contra 48 textos legitimos,
    # registro de versiones de prompts con su huella, matriz de seis
    # riesgos con supervision en los tres ALTO, y el grafo con
    # interrupt corriendo. Baja porque las capas de separacion de
    # roles y delimitacion del contexto siguen ausente y parcial,
    # las dos medidas y documentadas.
    "seguridad_gobernanza": 85,
}

# Los cuatro, confirmados por separado y no como parte del promedio.
# Los nombres de las claves son los de la actividad, sin cambios,
# para que se puedan cruzar con ella de un vistazo. Al lado de cada
# uno va la prueba de test_gate2.py que lo verifica.
no_compensables: dict[str, bool] = {
    "pipeline_corre_de_punta_a_punta": True,   # test_1, test_5
    "respuestas_citan_fuente": True,           # test_2, test_2b
    "logs_sin_contenido_crudo": True,          # test_3, test_3b
    "supervision_humana_funciona": True,       # test_4
}


if __name__ == "__main__":
    print("suma de pesos:", sum(pesos.values()))
    print()

    # Los tres casos de la leccion, que muestran por que un
    # promedio alto no alcanza.
    print("*** los tres casos de la leccion ***")
    puntajes = {
        "pipeline_funcional": 95, "recuperacion_citacion": 90,
        "costo_latencia": 85, "personalizacion": 88,
        "observabilidad": 92, "seguridad_gobernanza": 80,
    }
    promedio_1, aprueba_1 = evaluar_gate(
        puntajes, no_compensables_ok=False)
    print(f"caso 1: promedio {promedio_1:.1f}, no compensables OK? "
          f"False -> aprueba? {aprueba_1}")
    promedio_2, aprueba_2 = evaluar_gate(
        puntajes, no_compensables_ok=True)
    print(f"caso 2: promedio {promedio_2:.1f}, no compensables OK? "
          f"True -> aprueba? {aprueba_2}")
    puntajes_bajos = {k: v - 15 for k, v in puntajes.items()}
    promedio_3, aprueba_3 = evaluar_gate(
        puntajes_bajos, no_compensables_ok=True)
    print(f"caso 3: promedio {promedio_3:.1f}, no compensables OK? "
          f"True -> aprueba? {aprueba_3}")

    print()
    print("*** la autoevaluacion de este proyecto ***")
    print()
    print(f"  {'dimension':<24}{'peso':>6}{'puntaje':>9}"
          f"{'aporta':>9}")
    print("  " + "-" * 48)
    for dimension, peso in pesos.items():
        puntaje = mi_puntaje[dimension]
        print(f"  {dimension:<24}{peso:>6.2f}{puntaje:>9}"
              f"{puntaje * peso:>9.2f}")

    todos_ok = all(no_compensables.values())
    promedio = promedio_ponderado(mi_puntaje, pesos)

    print()
    print("  los cuatro no compensables, por separado")
    for criterio, cumple in no_compensables.items():
        print(f"    {'OK ' if cumple else 'NO '} {criterio}")

    print()
    print(f"  promedio ponderado        {promedio:.1f}")
    print(f"  umbral                    80.0")
    print(f"  no compensables todos OK  {todos_ok}")

    promedio_final, aprueba = evaluar_gate(mi_puntaje, todos_ok)
    print()
    print(f"  resultado estimado        "
          f"{'APRUEBA' if aprueba else 'NO APRUEBA'}")

    if not todos_ok:
        faltan = [c for c, ok in no_compensables.items() if not ok]
        print()
        print("  Hay un no compensable en False, asi que el promedio")
        print("  no importa. Lo que falta:")
        for criterio in faltan:
            print(f"    {criterio}")
    elif promedio < 80:
        print()
        print("  Los cuatro no compensables estan cubiertos, pero el")
        print("  promedio no llega al umbral. Es el caso 3 de arriba.")

    print()
    print("  Esta es una estimacion propia y no la nota. Cada")
    print("  puntaje lleva su evidencia escrita al lado, en el")
    print("  codigo de este archivo, para que se pueda revisar.")
