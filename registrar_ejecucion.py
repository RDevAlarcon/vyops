"""Genera docs/registro_ejecucion.md con la evidencia de una corrida.

Uso:
    python registrar_ejecucion.py

Escribe solo la zona automatica (entre AUTO:INICIO y AUTO:FIN).
Lo que escribas fuera de esa zona se conserva.
"""

import datetime
import json
import platform
import re
import subprocess
import sys
from pathlib import Path

import httpx2

import ejecutar_escenarios as ee
from buscar_secretos import contiene_secreto
from escenarios import ESCENARIOS


REGISTRO = Path("docs/registro_ejecucion.md")
BITACORA = Path("docs/bitacora_ajustes.md")

INICIO = "<!-- AUTO:INICIO -->"
FIN = "<!-- AUTO:FIN -->"


# Declaración explícita de los componentes utilizados.
COMPONENTES = [
    (
        "Interfaz web",
        "real",
        "contenedor vyops/interfaz:0.1",
    ),
    (
        "API",
        "real",
        "contenedor vyops:0.4",
    ),
    (
        "Recuperación",
        "simulado",
        "RecuperadorSimulado en servidor_e2e.py",
    ),
    (
        "Corpus documental",
        "simulado",
        "Documentación municipal ficticia de Valle Claro",
    ),
]


PARTE_MANUAL = """## Qué se observó

[COMPLETAR] Lo que viste al ejecutar y que las cifras no dicen.

## Qué no se probó

[COMPLETAR] Lo que esta ejecución no demuestra, en una o dos frases.

## Siguiente paso

[COMPLETAR] Una sola acción concreta para la próxima iteración.
"""


def comando(*args):
    """Ejecuta un comando y devuelve su codigo de salida y texto."""
    r = subprocess.run(args, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()


def commit_del_codigo():
    """Identifica el commit y los cambios pendientes del repositorio."""
    codigo, hash_corto = comando(
        "git", "rev-parse", "--short", "HEAD"
    )

    if codigo != 0:
        return "sin repositorio git"

    _, cambios = comando(
        "git", "status", "--porcelain", "--", ".", f":!{REGISTRO}"
    )

    estado = (
        "con cambios sin confirmar" if cambios else "sin cambios"
    )

    return f"{hash_corto} ({estado})"


def imagenes():
    """Obtiene las imagenes y estados de los servicios Docker."""
    _, texto = comando(
        "docker", "compose", "ps", "--format", "json"
    )

    filas = [json.loads(ln) for ln in texto.splitlines() if ln]

    return ", ".join(
        f"{f['Image']} ({f['Health'] or f['State']})" for f in filas
    )


def pruebas():
    """Ejecuta pytest y obtiene las cifras de pruebas aprobadas y fallidas."""
    _, texto = comando(sys.executable, "-m", "pytest", "-q")

    pasan = re.search(r"(\d+) passed", texto)
    fallan = re.search(r"(\d+) failed", texto)

    return (
        int(pasan.group(1)) if pasan else 0,
        int(fallan.group(1)) if fallan else 0,
    )


def iteraciones():
    """Cuenta las iteraciones registradas y conservadas."""
    if not BITACORA.exists():
        return 0, 0

    filas = [
        ln
        for ln in BITACORA.read_text(encoding="utf-8").splitlines()
        if ln.startswith("| ") and ln[2].isdigit()
    ]

    conservadas = sum(1 for ln in filas if "| conservar |" in ln)

    return len(filas), conservadas

def modelo_activo():
    """Consulta a la API qué modelo atiende las solicitudes."""
    try:
        datos = httpx2.get(
            ee.DESTINOS["api"] + "/salud",
            timeout=5,
        ).json()

    except (httpx2.HTTPError, ValueError):
        return "desconocido"

    return datos.get("modelo_activo", "desconocido")


DETALLE_MODELO = {
    "simulado": "ModeloSimulado, sin red ni clave",
    "respaldo": "ModeloRespaldo, porque el modelo real no está disponible",
    "real": "Modelo real de Gemini",
    "ninguno": "Ningún modelo disponible",
}

def zona_automatica():
    """Recoge la evidencia y construye la zona automatica en Markdown."""
    resultados = ee.correr("interfaz")

    cumplidos = sum(1 for r in resultados if not r["motivos"])

    pasan, fallan = pruebas()
    hechas, conservadas = iteraciones()

    ahora = datetime.datetime.now(datetime.timezone.utc)

    lineas = [
        "## Ejecución",
        "",
        "| Campo | Valor |",
        "|---|---|",
        f"| Fecha (UTC) | {ahora:%Y-%m-%d %H:%M:%S} |",
        f"| Commit del código | {commit_del_codigo()} |",
        f"| Python | {platform.python_version()} |",
        f"| Imágenes | {imagenes()} |",
        "",
        "## Componentes",
        "",
        "| Componente | Modo | Detalle |",
        "|---|---|---|",
    ]

    modelo = modelo_activo()
    detalle = DETALLE_MODELO.get(
        modelo,
        "No se pudo consultar",
    )

    filas = COMPONENTES + [
        ("Modelo", modelo, detalle),
    ]

    lineas += [f"| {c} | {m} | {d} |" for c, m, d in filas]

    lineas += [
        "",
        "## Resultados",
        "",
        f"- Escenarios: {cumplidos} de {len(resultados)} cumplidos "
        "(por la interfaz).",
        f"- Pruebas automáticas: {pasan} pasan, {fallan} fallan.",
        f"- Ajustes: {hechas} iteraciones, {conservadas} conservadas "
        "(ver docs/bitacora_ajustes.md).",
        "",
        "| Escenario | Categoría | Resultado |",
        "|---|---|---|",
    ]

    for r in resultados:
        veredicto = (
            "pasa" if not r["motivos"] else "; ".join(r["motivos"])
        )

        lineas.append(
            f"| {r['id']} | {r['categoria']} | {veredicto} |"
        )

    return "\n".join(lineas)


def con_forma_de_secreto(texto):
    """Comprueba secretos en el texto y las celdas Markdown."""
    if contiene_secreto(texto):
        return True

    # Evalua individualmente las celdas de las tablas Markdown.
    for linea in texto.splitlines():
        if linea.startswith("|"):
            for celda in linea.split("|"):
                if contiene_secreto(celda.strip()):
                    return True

    return False


def armar(zona, previo):
    """Reemplaza la zona automatica y conserva las secciones manuales."""
    if previo and INICIO in previo and FIN in previo:
        antes, _, resto = previo.partition(INICIO)
        _, _, despues = resto.partition(FIN)

        return f"{antes}{INICIO}\n{zona}\n{FIN}{despues}"

    return (
        "# Registro de ejecución\n\n"
        f"{INICIO}\n{zona}\n{FIN}\n\n{PARTE_MANUAL}"
    )


def main():
    """Genera el registro si la solucion responde y no contiene secretos."""
    try:
        httpx2.get(ee.DESTINOS["interfaz"] + "/salud", timeout=5)

    except httpx2.HTTPError:
        print(
            "La solución no responde: ejecuta docker compose up -d"
        )
        return 1

    zona = zona_automatica()

    previo = (
        REGISTRO.read_text(encoding="utf-8")
        if REGISTRO.exists()
        else ""
    )

    texto = armar(zona, previo)

    if con_forma_de_secreto(texto):
        print("El registro tiene forma de secreto: no se escribio.")
        return 1

    REGISTRO.write_text(texto, encoding="utf-8")

    print(f"Registro escrito en {REGISTRO}")

    return 0


if __name__ == "__main__":
    sys.exit(main())