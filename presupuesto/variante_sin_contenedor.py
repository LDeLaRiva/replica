"""Variante del presupuesto sin el contenedor (Bloque 33).

Quita el contenedor de la lista y vuelve a correr el informe, para
ver qué pasa cuando falta una capa obligatoria. En este proyecto el
contenedor es el RF-04, y no el RF-03 del ejemplo de la lección.

El MVP se arma igual, y la última línea avisa que la capa contenedor
quedó sin cubrir. Las horas que libera no alcanzan para nada nuevo,
porque lo siguiente más barato que quedaba fuera es el Código
completo, de 15 horas con su factor de novedad.

Se corre desde la carpeta presupuesto con
`python variante_sin_contenedor.py`.

Importar presupuesto_alcance no vuelve a ejecutar su informe, porque
ese archivo lo llama dentro de la guarda `if __name__`.
"""

from presupuesto_alcance import funcionalidades, informe

sin_contenedor = [f for f in funcionalidades if f["id"] != "RF-04"]
informe(sin_contenedor)
