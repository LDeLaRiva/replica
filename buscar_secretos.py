"""Búsqueda de secretos en el repositorio y en la imagen (Bloque 38).

Hace cinco comprobaciones, de SEC-1 a SEC-5. Ningún archivo que git
puede subir tiene un valor con forma de secreto, el .env está ignorado
por git, git no lo sigue, el .env.example existe sin secretos con
valor, y la imagen no guarda valores de secretos en sus variables ni en
su historial. Imprime una línea por comprobación y termina con código
0 solo si se cumplen las cinco. Cada hallazgo muestra solo los tres
primeros caracteres del valor, para que el script no escriba la clave
en la terminal.

Se corre desde la raíz del proyecto, con Docker Desktop abierto, con
`python buscar_secretos.py asistente-laboral/api:0.3.0`. Sin argumento,
SEC-5 no revisa ninguna imagen y lo dice en su evidencia.

No consume API. Lee archivos y le pregunta a git y a Docker.

Por qué vive en la raíz?

La actividad lo corre por su nombre desde la raíz, igual que
verificar_dockerfile.py y verificar_imagen.py en el Bloque 37.

Por qué está, si en la clase se dijo que se podía omitir?

La actividad del bloque lo pide entre los archivos que se entregan. El
registro de la verificación cruzada lo usa como evidencia de VC-6, y
verificar_entrega.py lo ejecuta en ENT-7. Además revisa justo lo que
este proyecto más cuida, que la clave no quede en ningún archivo ni en
la imagen. La página de la plataforma trae cortada una parte de su
código, y esas partes se completaron, como explica la primera de las
diferencias que siguen.

En la explicación del bloque, el profesor Matías también trabajó
este script. Mostró una versión propia que revisa los archivos del
proyecto, el .env en el .gitignore y en el .dockerignore, el
.env.example, y que el Dockerfile y compose.yaml no traigan claves, y
en su presentación lo puso como parte de la validación final del
despliegue. Esa explicación se tuvo en cuenta como referencia. Este
script sigue la versión de la plataforma, y lo que revisa la del
profesor Matías queda cubierto entre este script y verificar_dockerfile.py.

Qué cambia respecto del script de la lección?

Son cinco cosas.

Primera. La página de la plataforma trae cortada una parte del código.
Faltan las expresiones que reconocen un nombre de secreto y una
asignación, y las funciones archivos y ocultar. Se completaron para
que el script dé las salidas que muestra la lección. Un nombre de
secreto va en mayúsculas y contiene KEY, TOKEN, SECRET o PASSWORD. Una
asignación es ese nombre seguido de un signo igual o de dos puntos y de
un valor que no empieza con $. Así ${GEMINI_API_KEY:-} de compose.yaml
cuenta como referencia y no como valor. En los archivos de Python el
valor tiene que ir entre comillas, para no confundir una variable del
programa con un valor. archivos recorre lo que git puede subir, que es
lo que ya sigue y lo nuevo que no está ignorado, sin el .env. Quedan
fuera .git, .venv, vectorstore/, logs/ y trabajo/, que nunca llegan al
repositorio. ocultar deja los tres primeros caracteres y agrega ***.

Segunda. CLAVE_GOOGLE reconoce también el formato nuevo de las claves
de Gemini. Desde el 28 de mayo de 2026, Google AI Studio crea las
claves nuevas como claves de autorización, que empiezan con AQ. y no
con AIza, según la página Using Gemini API keys de la documentación de
la API. La clave de este proyecto tiene ese formato, AQ. seguido de 50
caracteres, y el patrón de la lección, que solo conoce AIza, no la
reconocería suelta en un archivo. El patrón nuevo pide 40 caracteres o
más después de AQ., para seguir reconociéndola si Google cambia el
largo.

Tercera. SEC-5 no cuenta GPG_KEY cuando su valor es una huella de 40
caracteres hexadecimales. La imagen oficial de Python 3.13 declara esa
variable con la huella pública de la llave que firma las versiones de
Python, y sirve para comprobar la descarga. No es un secreto, pero su
nombre contiene KEY. La lección no la encontró porque se escribió con
una imagen local de reemplazo, y sin esta excepción SEC-5 fallaría con
cualquier imagen construida sobre python:3.13-slim. Para que la
excepción no tape otro valor, SEC-5 revisa cada línea entera y no solo
la primera asignación que encuentra.

Cuarta. SEC-1 no cuenta tres textos de ejemplo de los README de los
Gates 1 y 2, que muestran dónde va la clave sin traerla. Son
clave_real_aqui, la_misma_clave_real y definida, que es lo que imprime
la verificación del entorno del Gate 2. Esos README no se modifican, y
sin esta excepción SEC-1 fallaría por ellos. Cualquier otro valor, como
la clave falsa de la lección, se sigue contando.

Quinta. SEC-5 falla si Docker no encuentra la imagen. En la lección, un
nombre mal escrito deja vacías las variables y el historial, y SEC-5
pasaría sin haber revisado nada.

Qué no detecta?

Una clave suelta, sin su nombre al lado, se reconoce solo por su
formato, y CLAVE_GOOGLE conoce únicamente los dos formatos de Google.
Si el proyecto cambia de proveedor, o si Google vuelve a cambiar el
formato, hay que agregar el formato nuevo a CLAVE_GOOGLE. Una clave
guardada con un nombre que no contiene KEY, TOKEN, SECRET ni PASSWORD
tampoco se detecta. Como dice la lección, el script es una red de
seguridad y no reemplaza revisar los cambios antes de cada commit.

Qué cambió en el Bloque 43?

EJEMPLOS tiene un cuarto texto, [secreto omitido]. Es el valor de la
constante SECRETO de servicio/seguridad.py, que viene tal cual del
código de la plataforma en la lección 2 del Bloque 43. Es la etiqueta
que el servicio muestra en lugar de una clave cuando la borra de una
respuesta. No es una credencial, y está a la vista en el código.

NOMBRE reconoce un nombre de secreto porque contiene KEY, TOKEN, SECRET
o PASSWORD, y SECRETO contiene SECRET. Sin la excepción, SEC-1 fallaría
por una línea que no trae ningún secreto. NOMBRE es una de las
expresiones que la página de la plataforma traía cortadas y que se
completaron en este script, como explica la primera diferencia. El
choque nace de esa parte completada y no del código de la plataforma.
La actividad del Bloque 43 usa este mismo script como evidencia del
riesgo de fuga de la clave, junto a la constante SECRETO, así que la
plataforma espera que los dos convivan.

Por qué una excepción y no otro nombre?

Un nombre sin esas cuatro palabras, como CLAVE_OCULTA, también haría
pasar SEC-1, pero por la limitación que declara la sección anterior.
SEC-1 dejaría de mirar esa línea por su nombre, y cualquier valor que
se pusiera ahí pasaría sin aviso. Con la excepción, SEC-1 sigue
mirando la línea y se conserva el nombre de la plataforma. Es el mismo
mecanismo de la cuarta diferencia, que ahora cuenta cuatro textos.

Qué deja pasar la excepción, y qué no?

- Compara el valor completo con ese texto, con sus corchetes,
  mayúsculas y espacios. "secreto", "[Secreto omitido]" o el mismo
  texto con un espacio al final se siguen contando, igual que
  cualquier otro valor asignado a SECRETO.
- Mira el valor y no el nombre. Otro nombre con ese texto exacto
  también pasa, y no es un riesgo, porque ese texto no puede ser una
  clave.
- No toca la búsqueda por formato. CLAVE_GOOGLE recorre cada línea
  entera antes de mirar las asignaciones, así que una clave de Google
  se cuenta aunque vaya en la misma línea que la etiqueta. Otra
  asignación en esa línea también se cuenta.
- Solo sirve en los archivos de Python. En los demás, ASIGNACION corta
  el valor en el primer espacio, y la misma línea copiada en un .md se
  contaría. Por eso la documentación nombra esa línea sin copiarla.
- SEC-4 y SEC-5 no usan EJEMPLOS, y el .env.example y la imagen se
  revisan igual que antes. registrar_ejecucion.py y
  verificar_registro.py importan de aquí ASIGNACION y CLAVE_GOOGLE, no
  EJEMPLOS, y tampoco cambian.
- Si algún día cambia el texto de la etiqueta, SEC-1 vuelve a fallar
  hasta que se actualice esta lista. Es una falla que se ve, no una
  que se esconde.

tests/parciales/test_buscar_secretos.py comprueba cada uno de estos
puntos.
"""

import re
import subprocess
import sys
from pathlib import Path

CLAVE_GOOGLE = re.compile(
    r"AIza[0-9A-Za-z_\-]{35}|AQ\.[0-9A-Za-z_\-]{40,}"
)
NOMBRE = (
    r"(?<![A-Za-z0-9_${])[A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD)[A-Z0-9_]*"
)
NOMBRE_SECRETO = re.compile(NOMBRE)
ASIGNACION = re.compile(NOMBRE + r"\s*[=:]\s*['\"]?([^\s$'\"]+)")
ASIGNACION_PY = re.compile(NOMBRE + r"\s*=\s*['\"]([^'\"]+)['\"]")
HUELLA_GPG = re.compile(r"GPG_KEY=[0-9A-F]{40}")
EJEMPLOS = (
    "clave_real_aqui",
    "la_misma_clave_real",
    "definida",
    # el valor de la constante SECRETO de servicio/seguridad.py
    "[secreto omitido]",
)


def ocultar(valor):
    return valor[:3] + "***"


def archivos():
    """Lo que git puede subir, lo que ya sigue y lo nuevo no ignorado."""
    _, listado = git(
        "ls-files", "-z", "--cached", "--others", "--exclude-standard"
    )
    for nombre in listado.split("\0"):
        ruta = Path(nombre)
        if nombre and ruta.name != ".env" and ruta.is_file():
            yield ruta


def buscar_en_archivos():
    hallazgos = []
    for ruta in archivos():
        texto = ruta.read_text(encoding="utf-8", errors="ignore")
        for n, linea in enumerate(texto.splitlines(), start=1):
            for m in CLAVE_GOOGLE.finditer(linea):
                hallazgos.append(f"{ruta}:{n} {ocultar(m.group())}")
            regla = (
                ASIGNACION_PY if ruta.suffix == ".py" else ASIGNACION
            )
            for m in regla.finditer(linea):
                if m.group(1) in EJEMPLOS:
                    continue
                valor = ocultar(m.group(1))
                hallazgos.append(f"{ruta}:{n} valor {valor}")
    return hallazgos


def git(*args):
    r = subprocess.run(["git", *args], capture_output=True, text=True)
    return r.returncode, r.stdout.strip()


def archivos_limpios():
    hallazgos = buscar_en_archivos()
    if hallazgos:
        return False, f"{len(hallazgos)} hallazgos: {hallazgos[:3]}"
    return True, "ningun valor con forma de secreto"


def env_ignorado():
    codigo, _ = git("check-ignore", "-q", ".env")
    return codigo == 0, ".env figura en .gitignore"


def env_no_versionado():
    _, listado = git("ls-files", ".env")
    return listado == "", "git no sigue el archivo .env"


def ejemplo_sin_valores():
    ruta = Path(".env.example")
    if not ruta.exists():
        return False, "no existe .env.example"
    con_valor = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        nombre, _, valor = linea.partition("=")
        if NOMBRE_SECRETO.search(nombre) and valor.strip():
            con_valor.append(nombre)
    if con_valor:
        return False, f"secretos con valor: {con_valor}"
    return True, ".env.example existe y no trae secretos"


def imagen_limpia():
    if len(sys.argv) < 2:
        return True, "sin imagen indicada: no se reviso"
    imagen = sys.argv[1]
    codigo, entorno = docker_salida(
        "image",
        "inspect",
        "-f",
        "{{range .Config.Env}}{{println .}}{{end}}",
        imagen,
    )
    if codigo != 0:
        return False, f"Docker no encuentra la imagen {imagen}"
    _, historial = docker_salida(
        "history", "--no-trunc", "--format", "{{.CreatedBy}}", imagen
    )
    sospechosos = []
    for linea in (entorno + "\n" + historial).splitlines():
        for m in ASIGNACION.finditer(linea):
            if not HUELLA_GPG.fullmatch(m.group(0)):
                sospechosos.append(ocultar(m.group(1)))
    if sospechosos:
        return False, f"{imagen} guarda {len(sospechosos)} valores"
    return True, f"{imagen} no guarda valores de secretos"


def docker_salida(*args):
    r = subprocess.run(
        ["docker", *args], capture_output=True, text=True
    )
    return r.returncode, r.stdout.strip()


COMPROBACIONES = [
    ("SEC-1", "archivos sin secretos", archivos_limpios),
    ("SEC-2", ".env ignorado por git", env_ignorado),
    ("SEC-3", ".env fuera del repositorio", env_no_versionado),
    ("SEC-4", ".env.example sin secretos", ejemplo_sin_valores),
    ("SEC-5", "imagen sin secretos", imagen_limpia),
]


def ejecutar():
    cumplidas = 0
    for id_, descripcion, prueba in COMPROBACIONES:
        ok, evidencia = prueba()
        estado = "PASA " if ok else "FALLA"
        print(f"{estado} {id_} {descripcion} -> {evidencia}")
        cumplidas += 1 if ok else 0
    total = len(COMPROBACIONES)
    print(f"\n{cumplidas} de {total} comprobaciones cumplidas")
    return cumplidas == total


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
