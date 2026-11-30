"""Variante del presupuesto con menos horas (Bloque 33).

Baja las horas disponibles de 27 a 21,5 y vuelve a correr el informe
sobre la misma lista. Es el piso del rango declarado, 2,5 horas por
clase en vez de 3, y responde qué se pierde si no se alcanza la media
hora extra por día.

Con 10,75 horas netas, que el informe imprime con un decimal como
10.8, los cuatro imprescindibles y la supervisión siguen dentro, y
queda fuera el cálculo de indemnización, el RF-05.
Ninguna capa obligatoria queda sin cubrir.

La lección usa 15 horas, que son una reducción del ejemplo de la
tienda. Aquí el supuesto sale de las horas del proyecto.

Se corre desde la carpeta presupuesto con
`python variante_horas.py`.

Cambia la constante en el módulo ya importado y no en el archivo, de
modo que presupuesto_alcance.py queda como está.
"""

import presupuesto_alcance as pa

pa.HORAS_DISPONIBLES = 21.5
pa.informe(pa.funcionalidades)
