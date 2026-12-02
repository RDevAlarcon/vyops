"""Verifica el cumplimiento del plan de pruebas parciales de VyOps.

Implementa las cinco comprobaciones de la actividad práctica
del Bloque 39 de SkillNest.
"""

import re
import subprocess
import sys
from pathlib import Path


RAIZ = Path(__file__).resolve().parent
PLAN = RAIZ / "docs" / "pruebas_parciales.md"


def leer_plan():
    """Obtiene las filas de la tabla principal del plan."""

    if not PLAN.is_file():
        return []

    filas = []

    for linea in PLAN.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()

        if not linea.startswith("|"):
            continue

        campos = [
            campo.strip()
            for campo in linea.strip("|").split("|")
        ]

        if len(campos) != 7:
            continue

        if campos[0] == "Componente":
            continue

        if all(
            set(campo) <= {"-", ":", " "}
            for campo in campos
        ):
            continue

        filas.append(campos)

    return filas


def verificar_plan():
    """PAR-1: comprueba la existencia y estructura del plan."""

    if not PLAN.is_file():
        return False, "No existe docs/pruebas_parciales.md."

    filas = leer_plan()

    if len(filas) < 4:
        return False, "El plan debe contener al menos cuatro componentes."

    for fila in filas:
        if not all(fila[:5]):
            return False, f"Campos incompletos en {fila[0]}."

        archivo = RAIZ / fila[4]

        if not archivo.is_file():
            return False, f"No existe {fila[4]}."

    return True, f"{len(filas)} componentes documentados."


def verificar_cantidad_pruebas():
    """PAR-2: comprueba las pruebas mínimas y de contrato."""

    filas = leer_plan()

    if not filas:
        return False, "No hay componentes en el plan."

    for fila in filas:
        archivo = RAIZ / fila[4]

        if not archivo.is_file():
            return False, f"No existe {fila[4]}."

        contenido = archivo.read_text(encoding="utf-8")

        pruebas = re.findall(
            r"^def (test_\w+)\(",
            contenido,
            flags=re.MULTILINE,
        )

        if len(pruebas) < 3:
            return False, f"{fila[4]} tiene menos de tres pruebas."

        if not any(
            prueba.startswith("test_contrato")
            for prueba in pruebas
        ):
            return False, f"{fila[4]} no tiene prueba de contrato."

    return True, f"{len(filas)} componentes cumplen el mínimo."


def verificar_dependencias():
    """PAR-3: busca dependencias prohibidas en las pruebas."""

    patrones = {
        "Red o procesos externos": (
            r"^\s*(?:import|from)\s+"
            r"(?:httpx|requests|socket|urllib|subprocess)\b"
        ),
        "Docker": r"^\s*(?:import|from)\s+docker\b",
        "Cliente HTTP": r"\bTestClient\b",
        "Aplicación HTTP": (
            r"\bservicio\.main\b|"
            r"from servicio import .*\bmain\b"
        ),
        "Acceso directo al entorno": (
            r"\bos\.environ\b|\bos\.getenv\b|\bdotenv\b"
        ),
    }

    filas = leer_plan()

    if not filas:
        return False, "No hay componentes en el plan."

    for fila in filas:
        archivo = RAIZ / fila[4]

        if not archivo.is_file():
            return False, f"No existe {fila[4]}."

        lineas = archivo.read_text(
            encoding="utf-8"
        ).splitlines()

        for numero, linea in enumerate(lineas, start=1):
            for descripcion, patron in patrones.items():
                if re.search(patron, linea):
                    return False, (
                        f"{fila[4]}:{numero}: {descripcion}."
                    )

    return True, "Sin dependencias prohibidas detectadas."


def verificar_ejecucion():
    """PAR-4: ejecuta las pruebas de cada componente."""

    filas = leer_plan()

    if not filas:
        return False, "No hay componentes en el plan."

    total = 0

    for fila in filas:
        archivo = RAIZ / fila[4]

        if not archivo.is_file():
            return False, f"No existe {fila[4]}."

        proceso = subprocess.run(
            [
                sys.executable,
                "-m",
                "pytest",
                str(archivo),
                "-q",
                "--tb=no",
                "--color=no",
            ],
            cwd=RAIZ,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

        if proceso.returncode != 0:
            return False, (
                f"Fallaron las pruebas de {fila[4]}.\n"
                f"{proceso.stdout}{proceso.stderr}"
            )

        lineas = proceso.stdout.strip().splitlines()

        coincidencia = re.search(
            r"(\d+) passed",
            lineas[-1] if lineas else "",
        )

        if not coincidencia:
            return False, (
                f"No se pudo comprobar el resultado de {fila[4]}."
            )

        total += int(coincidencia.group(1))

    return True, (
        f"{total} pruebas aprobadas en "
        f"{len(filas)} componentes."
    )


def verificar_defectos():
    """PAR-5: comprueba el registro de defectos detectados."""

    filas = leer_plan()

    if not filas:
        return False, "No hay componentes en el plan."

    for fila in filas:
        defecto = fila[5]
        detectado = fila[6].lower()

        if not defecto:
            return False, f"{fila[0]} no tiene defecto registrado."

        if detectado not in ("si", "sí"):
            return False, f"{fila[0]} tiene un defecto no detectado."

    return True, (
        f"{len(filas)} componentes con defectos detectados."
    )


COMPROBACIONES = [
    ("PAR-1", "Plan de pruebas", verificar_plan),
    ("PAR-2", "Pruebas mínimas y contratos", verificar_cantidad_pruebas),
    ("PAR-3", "Dependencias permitidas", verificar_dependencias),
    ("PAR-4", "Ejecución de pruebas", verificar_ejecucion),
    ("PAR-5", "Detección de defectos", verificar_defectos),
]


def main():
    """Ejecuta las cinco comprobaciones y resume los resultados."""

    aprobadas = 0

    print("VERIFICADOR DE PRUEBAS PARCIALES — VYOPS")
    print()

    for identificador, descripcion, comprobar in COMPROBACIONES:
        correcto, evidencia = comprobar()

        estado = "PASA" if correcto else "FALLA"

        print(
            f"{identificador} | {estado} | "
            f"{descripcion}: {evidencia}"
        )

        if correcto:
            aprobadas += 1

    print()
    print(f"RESULTADO: {aprobadas}/{len(COMPROBACIONES)}")

    return 0 if aprobadas == len(COMPROBACIONES) else 1


if __name__ == "__main__":
    sys.exit(main())