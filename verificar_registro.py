"""Verifica el registro de la ejecución completa de VyOps.

Uso:
    python verificar_registro.py
"""

import re
import subprocess
import sys
from pathlib import Path

from escenarios import ESCENARIOS
from registrar_ejecucion import con_forma_de_secreto


REGISTRO = Path("docs/registro_ejecucion.md")

INICIO = "<!-- AUTO:INICIO -->"
FIN = "<!-- AUTO:FIN -->"

SECCIONES = [
    "Qué se observó",
    "Qué no se probó",
    "Siguiente paso",
]

MINIMO_CARACTERES = 40

COMMIT = re.compile(
    r"\| Commit del código \| ([0-9a-f]{7,40}) \(([^)]*)\) \|"
)

CIFRA = re.compile(
    r"Escenarios: (\d+) de (\d+) cumplidos"
)

FILA = re.compile(
    r"^\| (E\d+) \| [^|]+ \| ([^|]+) \|$",
    re.M,
)

PRUEBAS = re.compile(
    r"Pruebas automáticas: (\d+) pasan, (\d+) fallan"
)


def leer():
    """Lee el registro si existe."""
    if not REGISTRO.exists():
        return None

    return REGISTRO.read_text(encoding="utf-8")


def seccion(texto, titulo):
    """Extrae el contenido de una sección manual."""
    patron = rf"^## {re.escape(titulo)}\n(.*?)(?=^## |\Z)"

    coincidencia = re.search(
        patron,
        texto,
        re.M | re.S,
    )

    return (
        coincidencia.group(1).strip()
        if coincidencia
        else None
    )


def git(*args):
    """Ejecuta un comando Git y devuelve su resultado."""
    resultado = subprocess.run(
        ["git", *args],
        capture_output=True,
        text=True,
    )

    return resultado.returncode, resultado.stdout.strip()


def estructura(texto):
    """REG-1: comprueba la estructura del registro."""
    if INICIO not in texto or FIN not in texto:
        return False, "faltan las marcas AUTO:INICIO / AUTO:FIN"

    faltan = [
        titulo
        for titulo in SECCIONES
        if seccion(texto, titulo) is None
    ]

    if faltan:
        return False, f"faltan las secciones {faltan}"

    return True, "zona automática y tres secciones manuales"


def manual_completo(texto):
    """REG-2: verifica el contenido de las secciones manuales."""
    problemas = []

    for titulo in SECCIONES:
        cuerpo = seccion(texto, titulo) or ""

        if "[COMPLETAR]" in cuerpo:
            problemas.append(
                f"'{titulo}' sigue sin completar"
            )

        elif len(cuerpo) < MINIMO_CARACTERES:
            problemas.append(
                f"'{titulo}' es demasiado breve"
            )

    if problemas:
        return False, "; ".join(problemas)

    return True, "las tres secciones están escritas"


def commit_vigente(texto):
    """REG-3: verifica que el registro corresponda al código actual."""
    coincidencia = COMMIT.search(texto)

    if not coincidencia:
        return False, "el registro no trae un commit del código"

    hash_, estado = coincidencia.groups()

    if estado != "sin cambios":
        return False, f"se ejecutó {estado}"

    codigo, _ = git(
        "cat-file",
        "-e",
        f"{hash_}^{{commit}}",
    )

    if codigo != 0:
        return False, f"el commit {hash_} no existe"

    _, cambios = git(
        "diff",
        "--name-only",
        hash_,
        "HEAD",
    )

    # Los cambios exclusivamente documentales no invalidan
    # la evidencia de ejecución del código.
    de_codigo = [
        archivo
        for archivo in cambios.splitlines()
        if not archivo.startswith("docs/")
    ]

    if de_codigo:
        return False, (
            f"el código cambió después de {hash_}: "
            f"{de_codigo[:3]}"
        )

    return True, f"{hash_} sigue siendo el código actual"


def cifras_coherentes(texto):
    """REG-4: contrasta las cifras con la tabla de escenarios."""
    coincidencia = CIFRA.search(texto)
    pruebas = PRUEBAS.search(texto)

    if not (coincidencia and pruebas):
        return False, "faltan las cifras de escenarios o pruebas"

    cumplidos, total = map(
        int,
        coincidencia.groups(),
    )

    filas = FILA.findall(texto)

    pasan = sum(
        1
        for _, resultado in filas
        if resultado.strip() == "pasa"
    )

    problemas = []

    if total != len(ESCENARIOS):
        problemas.append(
            f"dice {total} escenarios y escenarios.py "
            f"tiene {len(ESCENARIOS)}"
        )

    if (len(filas), pasan) != (total, cumplidos):
        problemas.append(
            f"la tabla suma {pasan} de {len(filas)}, "
            f"la cifra dice {cumplidos} de {total}"
        )

    if int(pruebas.group(2)) != 0:
        problemas.append(
            f"hay {pruebas.group(2)} pruebas que fallan"
        )

    if problemas:
        return False, "; ".join(problemas)

    return True, (
        f"{cumplidos} de {total}; "
        f"{pruebas.group(1)} pruebas pasan"
    )


def respaldos_declarados(texto):
    """REG-5: verifica que el respaldo esté declarado."""
    coincidencia = re.search(
        r"\| ([^|]+) \| respaldo \|",
        texto,
    )

    if not coincidencia:
        return True, "no se usó ningún respaldo"

    componente = coincidencia.group(1).strip()

    limites = seccion(
        texto,
        "Qué no se probó",
    ) or ""

    falta = [
        palabra
        for palabra in (componente.lower(), "respaldo")
        if palabra not in limites.lower()
    ]

    if falta:
        return False, (
            f"'{componente}' corrió con respaldo y "
            f"'Qué no se probó' no nombra {falta}"
        )

    return True, (
        f"'{componente}' con respaldo, declarado en el registro"
    )


def sin_secretos(texto):
    """REG-6: verifica que el registro no exponga secretos."""
    # Reutiliza el detector existente de VyOps, incluyendo
    # la detección de secretos en celdas Markdown.
    if con_forma_de_secreto(texto):
        return False, "el registro tiene forma de secreto"

    _, versionados = git("ls-files", ".env")

    if versionados:
        return False, ".env está en el repositorio"

    return True, "ningún valor con forma de secreto"


COMPROBACIONES = [
    ("REG-1", "estructura del registro", estructura),
    ("REG-2", "secciones manuales escritas", manual_completo),
    ("REG-3", "commit vigente", commit_vigente),
    ("REG-4", "cifras coherentes con la tabla", cifras_coherentes),
    ("REG-5", "respaldos declarados", respaldos_declarados),
    ("REG-6", "sin secretos", sin_secretos),
]


def ejecutar():
    """Ejecuta las seis comprobaciones y presenta sus resultados."""
    texto = leer()

    if texto is None:
        print(f"FALLA REG-1 no existe {REGISTRO}")
        return False

    cumplidas = 0

    for id_, descripcion, prueba in COMPROBACIONES:
        try:
            ok, evidencia = prueba(texto)

        except Exception as error:
            ok, evidencia = False, f"error: {error!r}"

        estado = "PASA " if ok else "FALLA"

        print(
            f"{estado} {id_} {descripcion} -> {evidencia}"
        )

        cumplidas += 1 if ok else 0

    total = len(COMPROBACIONES)

    print(
        f"\n{cumplidas} de {total} comprobaciones cumplidas"
    )

    return cumplidas == total


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)