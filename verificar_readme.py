"""Verifica la coherencia tecnica del README de VyOps.

Uso:
    python verificar_readme.py
    python verificar_readme.py --readme ruta/README.md

Devuelve 0 si cumple las ocho reglas y 1 si alguna falla.
"""

import argparse
import ast
import re
import subprocess
import sys
import textwrap
from pathlib import Path

import buscar_secretos
from contar_friccion import normal, secciones


BASE_DIR = Path(__file__).resolve().parent
README = BASE_DIR / "README.md"

INICIO_GUIA = "<!-- INICIO_GUIA_TECNICA -->"
FIN_GUIA = "<!-- FIN_GUIA_TECNICA -->"

SECCIONES = {
    "requisitos": "Requisitos",
    "instalacion": "Instalacion",
    "configuracion": "Configuracion",
    "arrancar": "Como arrancar",
    "comprobar": "Como comprobar",
    "pruebas": "Pruebas",
    "decisiones": "Decisiones",
    "limitaciones": "Limitaciones",
    "estructura": "Estructura",
    "problemas": "Problemas frecuentes",
}

MODULOS = {"pytest", "venv", "uvicorn", "pip"}
PERMITIDAS = {".env", ".venv"}
EXTENSIONES = (
    ".py", ".md", ".yaml", ".yml", ".txt",
    ".png", ".json", ".toml",
)


def leer(ruta):
    """Lee archivos de texto compatibles con Windows y Linux."""
    return Path(ruta).read_text(encoding="utf-8-sig")


def guia_tecnica(texto):
    """Extrae la guia vigente y conserva el soporte para README antiguos."""
    if INICIO_GUIA not in texto and FIN_GUIA not in texto:
        return texto

    if texto.count(INICIO_GUIA) != 1 or texto.count(FIN_GUIA) != 1:
        raise ValueError("Marcadores de guia invalidos")

    inicio = texto.index(INICIO_GUIA) + len(INICIO_GUIA)
    fin = texto.index(FIN_GUIA)

    if fin <= inicio or not texto[inicio:fin].strip():
        raise ValueError("Guia tecnica vacia o mal delimitada")

    return texto[inicio:fin]


def cuerpo_de(texto, clave):
    """Obtiene el contenido de una seccion por su titulo normalizado."""
    for titulo, cuerpo in secciones(guia_tecnica(texto)).items():
        if normal(clave) in titulo:
            return cuerpo
    return ""


def candidatos(texto):
    """Extrae comandos de bloques de codigo y codigo en linea."""
    texto = guia_tecnica(texto)
    comandos = []

    for bloque in re.findall(r"```[^\n]*\n(.*?)```", texto, re.S):
        comandos.extend(bloque.splitlines())

    sin_bloques = re.sub(r"```.*?```", "", texto, flags=re.S)
    comandos.extend(re.findall(r"`([^`\n]+)`", sin_bloques))

    return [
        c.strip()
        for c in comandos
        if c.strip() and not c.strip().startswith("#")
    ]


def resultado(problemas, evidencia):
    """Construye un resultado uniforme para las comprobaciones."""
    if problemas:
        return False, "; ".join(sorted(set(problemas)))
    return True, evidencia


def secciones_presentes(texto):
    """README-1: comprueba las diez secciones obligatorias."""
    titulos = list(secciones(guia_tecnica(texto)))

    faltan = [
        nombre
        for clave, nombre in SECCIONES.items()
        if not any(clave in titulo for titulo in titulos)
    ]

    if faltan:
        return False, "faltan las secciones: " + ", ".join(faltan)

    return True, f"{len(SECCIONES)} secciones presentes"


def variables_del_codigo():
    """Detecta lecturas literales de variables en Python versionado."""
    proceso = subprocess.run(
        ["git", "ls-files", "-z", "--", "*.py"],
        cwd=BASE_DIR,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )

    encontradas = set()

    for nombre in proceso.stdout.split("\0"):
        if not nombre or nombre.startswith("tests/"):
            continue

        ruta = BASE_DIR / nombre

        if not ruta.is_file():
            raise FileNotFoundError(nombre)

        arbol = ast.parse(leer(ruta), filename=nombre)

        for nodo in ast.walk(arbol):
            clave = None

            if isinstance(nodo, ast.Call) and nodo.args:
                funcion = ast.unparse(nodo.func)

                if funcion in {
                    "os.getenv",
                    "os.environ.get",
                    "environ.get",
                    "getenv",
                }:
                    clave = nodo.args[0]

            elif isinstance(nodo, ast.Subscript):
                if (
                    isinstance(nodo.ctx, ast.Load)
                    and ast.unparse(nodo.value)
                    in {"os.environ", "environ"}
                ):
                    clave = nodo.slice

            if (
                isinstance(clave, ast.Constant)
                and isinstance(clave.value, str)
                and re.fullmatch(r"[A-Z][A-Z0-9_]*", clave.value)
            ):
                encontradas.add(clave.value)

    return encontradas


def variables(texto):
    """README-2: cruza plantilla, codigo y documentacion."""
    plantilla = leer(BASE_DIR / ".env.example")

    nombres = re.findall(
        r"^([A-Z][A-Z0-9_]*)\s*=",
        plantilla,
        re.M,
    )

    declaradas = set(nombres)
    leidas = variables_del_codigo()

    compose = leer(BASE_DIR / "compose.yaml")
    leidas.update(
        re.findall(r"\$\{([A-Z][A-Z0-9_]*)", compose)
    )

    cuerpo = cuerpo_de(texto, "configuracion")
    documentadas = {}

    for linea in cuerpo.splitlines():
        for nombre in re.findall(r"`([A-Z][A-Z0-9_]*)`", linea):
            documentadas.setdefault(nombre, []).append(linea)

    problemas = []

    if not declaradas:
        problemas.append("plantilla sin variables")

    if len(nombres) != len(declaradas):
        problemas.append("variables duplicadas en .env.example")

    for nombre in leidas - declaradas:
        problemas.append(f"{nombre} se usa y no esta en .env.example")

    for nombre in declaradas - set(documentadas):
        problemas.append(f"{nombre} no esta documentada")

    for nombre in set(documentadas) - declaradas:
        problemas.append(f"{nombre} no existe en .env.example")

    for nombre, lineas in documentadas.items():
        clasificacion = (
            "secreto"
            if buscar_secretos.PATRON_NOMBRE_SECRETO.search(nombre)
            else "configuracion"
        )

        if not any(
            f"({clasificacion})" in normal(linea)
            for linea in lineas
        ):
            problemas.append(
                f"{nombre} requiere etiqueta ({clasificacion})"
            )

    return resultado(
        problemas,
        f"{len(declaradas)} variables documentadas",
    )


def modulo_valido(nombre):
    """Reconoce modulos autorizados, estandar y locales."""
    if nombre in MODULOS:
        return True

    if nombre in sys.stdlib_module_names:
        return True

    if not re.fullmatch(r"[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*", nombre):
        return False

    ruta = BASE_DIR.joinpath(*nombre.split("."))

    return (
        ruta.with_suffix(".py").is_file()
        or (ruta / "__main__.py").is_file()
    )


def comandos_validos(texto):
    """README-3: comprueba referencias de comandos reconocidos."""
    problemas = []
    vistos = 0

    for comando in candidatos(texto):
        comando = comando.replace("\\", "/")

        coincidencia = re.match(
            r"^python3?\s+-m\s+([\w.]+)",
            comando,
        )

        if coincidencia:
            vistos += 1
            modulo = coincidencia.group(1)

            if not modulo_valido(modulo):
                problemas.append(f"modulo desconocido: {modulo}")

        coincidencia = re.match(
            r"^python3?\s+(\S+\.py)(?:\s|$)",
            comando,
        )

        if coincidencia:
            vistos += 1
            ruta = coincidencia.group(1)

            if not (BASE_DIR / ruta).is_file():
                problemas.append(f"no existe {ruta}")

        coincidencia = re.match(
            r"^(?:python3?\s+-m\s+)?pip\s+install\b.*?"
            r"(?:-r|--requirement)\s+(\S+)",
            comando,
        )

        if coincidencia:
            vistos += 1
            ruta = coincidencia.group(1).strip("'\"")

            if not (BASE_DIR / ruta).is_file():
                problemas.append(f"no existe {ruta}")

        coincidencia = re.match(
            r"^(?:cp|Copy-Item)\s+(\S+)\s+\S+",
            comando,
            re.I,
        )

        if coincidencia:
            vistos += 1
            ruta = coincidencia.group(1).strip("'\"")

            if not (BASE_DIR / ruta).is_file():
                problemas.append(f"no existe {ruta}")

    if not vistos:
        problemas.append("no hay comandos reconocidos")

    return resultado(
        problemas,
        f"{vistos} referencias de comandos verificadas",
    )


def rutas_validas(texto):
    """README-4: comprueba las rutas documentadas del proyecto."""
    problemas = []
    vistas = set()

    for ruta in re.findall(r"`([^`\s]+)`", guia_tecnica(texto)):
        ruta = ruta.replace("\\", "/")

        if ruta.startswith(("/", "http://", "https://")):
            continue

        if ruta in PERMITIDAS:
            continue

        if ruta.startswith((".venv/", ".env/")):
            continue

        if re.search(r"[{}*<>=]", ruta):
            continue

        # Una extension aislada no representa un archivo.
        if ruta in EXTENSIONES:
            continue

        # Expresiones del lenguaje e identificadores del proveedor.
        if ruta == "try/except":
            continue

        if re.fullmatch(r"models/gemini-[A-Za-z0-9._-]+", ruta):
            continue

        if "/" in ruta or ruta.endswith(EXTENSIONES):
            vistas.add(ruta)

            if not (BASE_DIR / ruta.rstrip("/")).exists():
                problemas.append(f"no existe {ruta}")

    if not vistas:
        problemas.append("no hay rutas del proyecto documentadas")

    return resultado(
        problemas,
        f"{len(vistas)} rutas verificadas",
    )


def puertos(texto):
    """README-5: compara los puertos publicados por Compose."""
    compose = leer(BASE_DIR / "compose.yaml")

    reales = set(
        re.findall(
            r"""["'](?:[\d.]+:)?(\d+):\d+["']""",
            compose,
        )
    )

    citados = set(
        re.findall(
            r"(?:127\.0\.0\.1|localhost):(\d+)",
            guia_tecnica(texto),
        )
    )

    problemas = []

    if not reales:
        problemas.append("no se detectaron puertos publicados")

    for puerto in reales - citados:
        problemas.append(f"falta el puerto {puerto} de Compose")

    for puerto in citados - reales:
        problemas.append(f"puerto {puerto} no publicado por Compose")

    return resultado(
        problemas,
        "puertos verificados: " + ", ".join(sorted(reales)),
    )


def sin_secretos(texto):
    """README-6: revisa todo el README sin revelar secretos."""
    hallazgos = []

    for numero, linea in enumerate(texto.splitlines(), start=1):
        contenido = linea.replace("`", "").strip()

        if buscar_secretos.contiene_secreto(contenido):
            hallazgos.append(f"posible secreto en linea {numero}")

    return resultado(
        hallazgos,
        "ninguna clave ni valor de secreto detectado",
    )


def version_de_python(texto):
    """README-7: compara la version exacta de ambas imagenes."""
    versiones = set()

    for nombre in ("Dockerfile", "interfaz/Dockerfile"):
        contenido = leer(BASE_DIR / nombre)

        coincidencia = re.search(
            r"^FROM\s+python:(\d+\.\d+\.\d+)",
            contenido,
            re.M,
        )

        if not coincidencia:
            return False, f"version no reconocida en {nombre}"

        versiones.add(coincidencia.group(1))

    if len(versiones) != 1:
        return False, "las imagenes usan versiones diferentes"

    version = next(iter(versiones))

    citadas = set(
        re.findall(
            r"Python\s+(\d+\.\d+\.\d+)",
            guia_tecnica(texto),
            re.I,
        )
    )

    if version not in citadas:
        return False, f"el README debe documentar Python {version}"

    return True, f"Python {version} coincide con ambas imagenes"


def pruebas_ejecutan(texto):
    """README-8: ejecuta pytest con el interprete activo."""
    cuerpo = cuerpo_de(texto, "pruebas")

    if "python -m pytest -q" not in candidatos(cuerpo):
        return False, "falta el comando python -m pytest -q"

    proceso = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-x"],
        cwd=BASE_DIR,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=300,
        check=False,
    )

    if proceso.returncode != 0:
        return False, f"pytest termino con codigo {proceso.returncode}"

    return True, "pytest termino correctamente con codigo 0"


def main(argumentos=None):
    """Ejecuta las ocho reglas y devuelve el resultado global."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--readme", type=Path, default=README)
    opciones = parser.parse_args(argumentos)

    try:
        texto = leer(opciones.readme)
        guia_tecnica(texto)
    except (OSError, ValueError) as error:
        print(f"No se pudo leer la guia: {type(error).__name__}")
        return 1

    comprobaciones = [
        ("README-1", "secciones", secciones_presentes),
        ("README-2", "variables", variables),
        ("README-3", "comandos", comandos_validos),
        ("README-4", "rutas", rutas_validas),
        ("README-5", "puertos", puertos),
        ("README-6", "secretos", sin_secretos),
        ("README-7", "version de Python", version_de_python),
        ("README-8", "pruebas", pruebas_ejecutan),
    ]

    cumplidas = 0

    print("=== VERIFICACION TECNICA DEL README VYOPS ===")

    for codigo, nombre, comprobar in comprobaciones:
        try:
            aprobado, evidencia = comprobar(texto)
        except Exception as error:
            aprobado = False
            evidencia = (
                "No fue posible completar la comprobacion: "
                + type(error).__name__
            )

        cumplidas += int(aprobado)
        marca = "PASA" if aprobado else "FALLA"

        print(
            textwrap.fill(
                f"{marca} {codigo} {nombre} -> {evidencia}",
                width=76,
                subsequent_indent="      ",
            )
        )

    total = len(comprobaciones)

    print(f"\n{cumplidas} de {total} comprobaciones cumplidas")
    print("RESULTADO:", "PASS" if cumplidas == total else "FAIL")

    return 0 if cumplidas == total else 1


if __name__ == "__main__":
    sys.exit(main())
