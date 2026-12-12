"""Mide el guion de la defensa tecnica contra VyOps.

Uso:
    python medir_guion.py

Se ejecuta desde la raiz del repositorio.
"""

import re
import subprocess
import sys
import textwrap
from pathlib import Path

import ataques
import riesgos
import transferencia
from contar_friccion import normal
from ejemplos_api import EJEMPLOS
from verificar_readme import sin_secretos


GUION = Path("docs/defensa.md")
DECISIONES = Path("docs/decisiones.md")
LIMITACIONES = Path("docs/limitaciones.md")

PALABRAS_POR_MINUTO = 130
MINUTOS_TOTALES = 8
CLAVES = ("problema", "arquitectura", "riesgos", "demo", "cierre")
MAX_DIAPOSITIVAS = 8

TECNOLOGIAS = (
    "FastAPI", "Docker", "Gemini", "ChromaDB", "Chroma",
    "LangChain", "LangGraph", "Redis", "PostgreSQL",
    "Kubernetes", "uvicorn", "pydantic",
)

IGNORAR = {
    ".git", ".venv", "__pycache__", ".pytest_cache", "tests"
}

SUFIJOS = {".py", ".txt", ".yaml", ".yml", ""}

# VyOps utiliza R03, mientras las decisiones usan D-03.
IDENTIFICADOR = re.compile(
    r"\b(?:R\d{2}|(?:D|LIM|T|A)-\d{2})\b"
)

CIFRA = re.compile(
    r"\b(\d+)\s+(pruebas|riesgos|decisiones|limitaciones|ejemplos)\b"
)

PENDIENTE = re.compile(r"\[COMPLETAR\]|\bTODO\b", re.I)


def palabras(texto):
    """Cuenta las palabras del texto."""
    return len(re.findall(r"\S+", texto))


def hablado(cuerpo):
    """Extrae el contenido hablado del guion."""
    lineas = []
    en_codigo = False
    cerca = chr(96) * 3

    for linea in cuerpo.splitlines():
        limpia = linea.strip()

        if limpia.startswith(cerca):
            en_codigo = not en_codigo
            continue

        if en_codigo or not limpia:
            continue

        if limpia.startswith(("|", "- ", "#")):
            continue

        lineas.append(limpia)

    return " ".join(lineas)


def secciones_del_guion(texto):
    """Devuelve las secciones, sus minutos y su contenido."""
    patron = re.compile(
        r"^## \d+\. ([^\n(]+?) \((\d+) min\)\n"
        r"(.*?)(?=^## |\Z)",
        re.M | re.S,
    )

    return [
        (normal(titulo).split()[0], int(minutos), cuerpo)
        for titulo, minutos, cuerpo in patron.findall(texto)
    ]


def cuerpo_de(texto, clave):
    """Obtiene el contenido de una seccion."""
    for c, _, cuerpo in secciones_del_guion(texto):
        if c == clave:
            return cuerpo
    return ""


def ids_existentes():
    """Obtiene los identificadores desde el proyecto."""
    decisiones = re.findall(
        r"^## (D-\d{2})",
        DECISIONES.read_text(encoding="utf-8-sig"),
        re.M,
    )

    limitaciones = re.findall(
        r"^\| (LIM-\d{2}) ",
        LIMITACIONES.read_text(encoding="utf-8-sig"),
        re.M,
    )

    return {
        "R": {r["id"] for r in riesgos.RIESGOS},
        "D": set(decisiones),
        "LIM": set(limitaciones),
        "T": {o["id"] for o in transferencia.OBSERVACIONES},
        "A": {a["id"] for a in ataques.ATAQUES},
    }


def citados(cuerpo):
    """Extrae los identificadores citados."""
    return set(IDENTIFICADOR.findall(cuerpo))


def prefijo_de(identificador):
    """Obtiene el tipo de identificador utilizado en VyOps."""
    if re.fullmatch(r"R\d{2}", identificador):
        return "R"
    return identificador.split("-")[0]


def secciones_y_tiempo(texto):
    """GUION-1: comprueba estructura y tiempo total."""
    hechas = secciones_del_guion(texto)
    claves = [c for c, _, _ in hechas]

    faltan = [c for c in CLAVES if c not in claves]

    if faltan:
        return False, "faltan secciones: " + ", ".join(faltan)

    if claves != list(CLAVES):
        return False, "el orden debe ser: " + ", ".join(CLAVES)

    total = sum(m for _, m, _ in hechas)

    if total != MINUTOS_TOTALES:
        return False, f"las secciones suman {total} minutos"

    return True, f"5 secciones, {total} minutos en total"


def palabras_por_seccion(texto):
    """GUION-2: comprueba el tiempo de las partes habladas."""
    problemas, partes = [], []

    for clave, minutos, cuerpo in secciones_del_guion(texto):
        if clave == "demo":
            continue

        n = palabras(hablado(cuerpo))
        tope = minutos * PALABRAS_POR_MINUTO

        partes.append(f"{clave} {n}/{tope}")

        if n > tope:
            problemas.append(
                f"{clave}: {n} palabras y caben {tope}"
            )

    if not partes:
        return False, "no hay secciones habladas que medir"

    if problemas:
        return False, "; ".join(problemas)

    return True, "; ".join(partes)


def identificadores(texto):
    """GUION-3: verifica las referencias al proyecto."""
    existen = ids_existentes()
    problemas = []
    todos = citados(texto)

    for id_ in sorted(todos):
        if id_ not in existen[prefijo_de(id_)]:
            problemas.append(f"{id_} no existe")

    exigidos = (
        ("arquitectura", "D"),
        ("riesgos", "R"),
        ("riesgos", "LIM"),
    )

    for clave, prefijo in exigidos:
        propios = citados(cuerpo_de(texto, clave))

        if not any(prefijo_de(i) == prefijo for i in propios):
            problemas.append(f"{clave} no cita ningun {prefijo}")

    if problemas:
        return False, "; ".join(problemas)

    return True, f"{len(todos)} identificadores, todos existen"


def riesgos_mayores(texto):
    """GUION-4: exige los riesgos de mayor residual."""
    mayor = max(riesgos.residual(r) for r in riesgos.RIESGOS)

    debidos = sorted(
        r["id"] for r in riesgos.RIESGOS
        if riesgos.residual(r) == mayor
    )

    propios = citados(cuerpo_de(texto, "riesgos"))
    faltan = [i for i in debidos if i not in propios]

    if faltan:
        return False, (
            f"con residual {mayor}, no se nombra: "
            + ", ".join(faltan)
        )

    return True, (
        f"se nombran los de residual {mayor}: "
        + ", ".join(debidos)
    )


def pruebas_que_pasan():
    """Obtiene la cantidad actual de pruebas aprobadas."""
    resultado = subprocess.run(
        [sys.executable, "-m", "pytest", "-q"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )

    if resultado.returncode != 0:
        return 0

    coincidencia = re.search(
        r"(\d+) passed", resultado.stdout
    )

    return int(coincidencia.group(1)) if coincidencia else 0


def cifras(texto):
    """GUION-5: contrasta las cifras con el proyecto."""
    citadas = CIFRA.findall(texto)

    if not citadas:
        return False, "el guion no cita cifras comprobables"

    existen = ids_existentes()

    reales = {
        "riesgos": len(existen["R"]),
        "decisiones": len(existen["D"]),
        "limitaciones": len(existen["LIM"]),
        "ejemplos": len(EJEMPLOS),
    }

    if any(s == "pruebas" for _, s in citadas):
        reales["pruebas"] = pruebas_que_pasan()

    problemas = [
        f"dice {n} {s} y hay {reales[s]}"
        for n, s in citadas
        if int(n) != reales[s]
    ]

    if problemas:
        return False, "; ".join(problemas)

    return True, f"{len(citadas)} cifras, todas coinciden"


def archivos_de_codigo():
    """Localiza codigo y configuracion versionados."""
    resultado = subprocess.run(
        ["git", "ls-files", "-z"],
        capture_output=True,
        check=True,
    )

    for nombre in resultado.stdout.decode("utf-8").split("\0"):
        if not nombre:
            continue

        ruta = Path(nombre)

        if not ruta.is_file() or IGNORAR & set(ruta.parts):
            continue

        if ruta.name == Path(__file__).name:
            continue

        if ruta.suffix in SUFIJOS:
            yield ruta


def tecnologias(texto):
    """GUION-6: contrasta tecnologias con codigo real."""
    mencionadas = [
        t for t in TECNOLOGIAS
        if re.search(rf"\b{re.escape(t)}\b", texto, re.I)
    ]

    if not mencionadas:
        return False, "el guion no nombra ninguna tecnologia"

    codigo = "\n".join(
        r.read_text(encoding="utf-8-sig", errors="ignore").lower()
        for r in archivos_de_codigo()
    )

    ausentes = [
        t for t in mencionadas
        if t.lower() not in codigo
    ]

    if ausentes:
        return False, (
            ", ".join(ausentes)
            + " no aparece en el codigo ni configuracion"
        )

    return True, "todas existen: " + ", ".join(mencionadas)


def diapositivas(texto):
    """GUION-7: comprueba cantidad y cobertura."""
    m = re.search(
        r"^## Diapositivas\n(.*)", texto, re.M | re.S
    )

    if not m:
        return False, "falta la seccion Diapositivas"

    filas = re.findall(
        r"^\| (\d+) \| ([^|]+?) \| ([^|]+?) \|$",
        m.group(1),
        re.M,
    )

    if not filas:
        return False, "la tabla de diapositivas esta vacia"

    if len(filas) > MAX_DIAPOSITIVAS:
        return False, (
            f"{len(filas)} diapositivas; maximo "
            f"{MAX_DIAPOSITIVAS}"
        )

    usadas = {normal(s).split()[0] for _, s, _ in filas}
    sin = [c for c in CLAVES if c not in usadas]

    if sin:
        return False, "ninguna diapositiva para: " + ", ".join(sin)

    return True, f"{len(filas)} diapositivas cubren las 5 secciones"


def demo_coincide(texto):
    """GUION-8: comprueba la sincronizacion con el ensayo."""
    import ensayo_demo

    listados = re.findall(
        r"^- (PASO-\d+) (.+)$",
        cuerpo_de(texto, "demo"),
        re.M,
    )

    if not listados:
        return False, (
            "la seccion Demo no lista pasos PASO-n"
        )

    reales = [
        (p["id"], p["titulo"])
        for p in ensayo_demo.PASOS
    ]

    if len(listados) != len(reales):
        return False, (
            f"el guion lista {len(listados)} pasos "
            f"y la demo tiene {len(reales)}"
        )

    for (id_g, t_g), (id_d, t_d) in zip(
        listados, reales
    ):
        if id_g != id_d or normal(t_g) != normal(t_d):
            return False, (
                f"{id_g} dice '{t_g}' "
                f"y la demo '{t_d}'"
            )

    return True, (
        f"los {len(reales)} pasos coinciden "
        "con ensayo_demo.py"
    )


def pendientes_y_secretos(texto):
    """GUION-9: detecta pendientes y secretos."""
    if PENDIENTE.search(texto):
        return False, "quedan marcas de pendiente"

    ok, evidencia = sin_secretos(texto)

    return ok, "sin pendientes; " + evidencia if ok else evidencia


def main():
    """Ejecuta las nueve reglas del medidor."""
    if not GUION.exists():
        print(f"no existe {GUION}")
        return 1

    texto = GUION.read_text(encoding="utf-8-sig")

    comprobaciones = [
        ("GUION-1", "secciones y tiempo", secciones_y_tiempo),
        ("GUION-2", "palabras", palabras_por_seccion),
        ("GUION-3", "identificadores", identificadores),
        ("GUION-4", "riesgos mayores", riesgos_mayores),
        ("GUION-5", "cifras", cifras),
        ("GUION-6", "tecnologias", tecnologias),
        ("GUION-7", "diapositivas", diapositivas),
        ("GUION-8", "demo", demo_coincide),
        ("GUION-9", "pendientes y secretos", pendientes_y_secretos),
    ]

    cumplidas = 0

    for id_, nombre, comprobar in comprobaciones:
        ok, evidencia = comprobar(texto)
        cumplidas += ok

        marca = "PASA " if ok else "FALLA"
        linea = f"{marca} {id_} {nombre} -> {evidencia}"

        print(textwrap.fill(
            linea, 70, subsequent_indent="      "
        ))

    total = len(comprobaciones)

    print(f"\n{cumplidas} de {total} comprobaciones cumplidas")

    return 0 if cumplidas == total else 1


if __name__ == "__main__":
    sys.exit(main())
