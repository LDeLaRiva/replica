"""Presupuesto de alcance en horas (Bloque 33).

Toma la lista de funcionalidades del proyecto con sus horas estimadas
y la recorta contra el tiempo disponible. Informa qué entra en el
MVP, qué queda fuera con su motivo, y si las capas obligatorias
quedaron cubiertas.

Se corre desde la carpeta presupuesto con
`python presupuesto_alcance.py`.

No consume API ni usa librerías externas.

Las cuatro reglas

  una tarea con tecnología nueva cuenta por 1,5
  el 30 % del tiempo se reserva para pruebas, documentación y defensa
  el 20 % se reserva para imprevistos
  entran primero los imprescindibles y, dentro de cada grupo, los
  más baratos, y lo que exige datos o sistemas reales queda fuera

Qué lista trae?

Los nueve RF de la sección 2 de docs/ficha_diseno_funcional.md, con
los mismos identificadores. El campo tipo distingue solo
imprescindible y deseable, así que los dos RF que la ficha deja fuera
de alcance van aquí como deseables, y el script los saca por su
cuenta, igual que en el ejemplo de la lección. Antes de reemplazarla,
este archivo corrió la lista del ejemplo, y su salida coincidió con
el resultado esperado línea por línea.

Las horas son estimaciones. FastAPI y Docker van con novedad, porque
son nuevos en el proyecto y el entorno de desarrollo es una de las
brechas declaradas en la Ficha de Alineación. No se les suma un
margen propio, porque el 20 % de imprevistos ya se descuenta aparte.

Por qué 27 horas?

  clases del 30 de noviembre al 15 de diciembre, sin el 8      11
  por clase, 2 horas de laboratorio y 1 después               3 h
  horas brutas                                                33 h
  menos los bloques 33 a 35, que quedaron pendientes        unas 6 h
  disponibles                                                 27 h

Con un estimación aproximada hasta la finalización del curso.
Las tres horas por clase están dentro del rango declarado, de 1,5 a 2 horas de
laboratorio y de 1 a 2 después, y no cuentan trasnoches ni fines de
semana, que quedan como reserva. Las 6 horas del atraso de activ son una
estimación también. El total no se redondea hacia abajo, porque el margen de
imprevistos ya cubre ese riesgo.

Qué no decide?

El orden por costo es una heurística. El script puede dejar entrar
un deseable barato mientras un imprescindible queda fuera, y solo
avisa si con eso una capa obligatoria quedó sin cubrir. Qué hacer con
ese aviso lo decide una persona.

Lo que el informe lista bajo FUERA DE ALCANCE es todo lo que no entró
en el MVP con estas horas, y no siempre coincide con el cajón de la
ficha. El RF-06 sale con "no cabe en el presupuesto", porque con su
factor de novedad cuesta 15 horas, más que todo el presupuesto neto.
En la ficha queda como deseable, porque se puede construir con datos
públicos y con lo que incluye el programa, y es el paso siguiente
del proyecto. Lo que lo deja fuera de este módulo es el tiempo. Los
dos RF de fuera de alcance, en cambio, no entrarían con más horas.

Tampoco conoce todos los motivos. Distingue solo dos, que no cabe y
que exige datos reales. El RF-07 sale con "no cabe en el
presupuesto", y en la ficha su motivo es que el programa no incluye
una unidad de interfaz web. Es la misma diferencia que tiene el
ejemplo de la lección con su interfaz web.

Por qué vive en su propia carpeta?

La lección pide una carpeta presupuesto para estos scripts. Las dos
variantes importan este archivo como módulo vecino, así que los tres
tienen que estar juntos y correrse desde aquí.
"""
# Tareas con tecnologia que nunca usaste cuestan mas de lo que parece
FACTOR_NOVEDAD = 1.5
# Horas de laboratorio y evidencia que quedan en el modulo. La cuenta
# que lleva a este valor esta en el docstring, en Por que 27 horas.
HORAS_DISPONIBLES = 27
# Parte reservada para pruebas, documentacion y ensayo de la defensa
RESERVA_PRUEBAS_DOCS = 0.30
# Parte reservada para imprevistos
MARGEN_IMPREVISTOS = 0.20
CAPAS_OBLIGATORIAS = {"api", "rag", "contenedor"}

funcionalidades = [
    {"id": "RF-01", "horas": 2, "capa": "api",
     "nombre": "Endpoint de consulta con respuesta en JSON",
     "tipo": "imprescindible", "novedad": True, "sistema_real": False},
    {"id": "RF-02", "horas": 1, "capa": "rag",
     "nombre": "Cita al menos un articulo del que sale la respuesta",
     "tipo": "imprescindible", "novedad": False, "sistema_real": False},
    {"id": "RF-03", "horas": 1, "capa": "rag",
     "nombre": "Declara cuando lo recuperado no alcanza",
     "tipo": "imprescindible", "novedad": False, "sistema_real": False},
    {"id": "RF-04", "horas": 3, "capa": "contenedor",
     "nombre": "Contenedor que levanta el servicio con un comando",
     "tipo": "imprescindible", "novedad": True, "sistema_real": False},
    {"id": "RF-05", "horas": 3, "capa": "otra",
     "nombre": "Indemnizacion de un contrato simulado, calculada en Python",
     "tipo": "deseable", "novedad": False, "sistema_real": False},
    {"id": "RF-06", "horas": 10, "capa": "rag",
     "nombre": "Codigo del Trabajo completo indexado",
     "tipo": "deseable", "novedad": True, "sistema_real": False},
    {"id": "RF-07", "horas": 12, "capa": "otra",
     "nombre": "Interfaz web con inicio de sesion",
     "tipo": "deseable", "novedad": True, "sistema_real": False},
    {"id": "RF-08", "horas": 10, "capa": "otra",
     "nombre": "Contratos y remuneraciones desde el sistema de la empresa",
     "tipo": "deseable", "novedad": True, "sistema_real": True},
    {"id": "RF-09", "horas": 1, "capa": "otra",
     "nombre": "Aprobacion humana antes de activar un prompt nuevo",
     "tipo": "deseable", "novedad": False, "sistema_real": False},
]


def horas_reales(f):
    """Devuelve las horas de una funcionalidad, con el factor de novedad."""
    return f["horas"] * (FACTOR_NOVEDAD if f["novedad"] else 1)


def presupuesto():
    """Devuelve las horas netas que quedan para construir.

    Descuenta la reserva y el margen del total disponible. El round
    evita que un error de decimales de punto flotante deje fuera una
    tarea que cabe justo.
    """
    neto = 1 - RESERVA_PRUEBAS_DOCS - MARGEN_IMPREVISTOS
    return round(HORAS_DISPONIBLES * neto, 2)


def recortar(lista):
    """Reparte la lista entre lo que entra al MVP y lo que queda fuera.

    Devuelve las que entran, las que quedan fuera con su motivo, y
    las horas usadas. La clave de orden es una tupla. El primer valor
    es False para los imprescindibles, que por eso van antes, y el
    segundo ordena por costo creciente dentro de cada grupo.
    """
    limite = presupuesto()
    usado = 0.0
    dentro, fuera = [], []
    orden = sorted(
        lista,
        key=lambda f: (f["tipo"] != "imprescindible", horas_reales(f)),
    )
    for f in orden:
        h = horas_reales(f)
        if f["sistema_real"]:
            fuera.append((f, "requiere datos o sistemas reales"))
        elif usado + h <= limite:
            dentro.append(f)
            usado += h
        else:
            fuera.append((f, "no cabe en el presupuesto"))
    return dentro, fuera, usado


def informe(lista):
    """Imprime el resultado en una forma que se puede pegar en la ficha."""
    pedido = sum(horas_reales(f) for f in lista)
    dentro, fuera, usado = recortar(lista)
    print(
        f"Pedido: {pedido:.1f} h | Presupuesto: {presupuesto():.1f} h "
        f"({pedido / presupuesto():.1f} veces lo disponible)"
    )
    print(f"\nDENTRO DEL MVP ({usado:.1f} h):")
    for f in dentro:
        print(
            f"  {f['id']} {f['nombre']} [{f['capa']}, {horas_reales(f):.1f} h]"
        )
    print("\nFUERA DE ALCANCE:")
    for f, motivo in fuera:
        print(f"  {f['id']} {f['nombre']} -> {motivo}")
    faltantes = CAPAS_OBLIGATORIAS - {f["capa"] for f in dentro}
    if faltantes:
        print(
            "\nATENCION: capas obligatorias sin cubrir:",
            ", ".join(sorted(faltantes)),
        )
    else:
        print("\nLas tres capas obligatorias estan cubiertas.")


if __name__ == "__main__":
    informe(funcionalidades)
