"""Verifica la deteccion de defectos mediante pruebas parciales.

Introduce una modificacion controlada en una copia temporal
del proyecto, sin alterar los archivos originales.
"""

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


RAIZ = Path(__file__).resolve().parent

# Excluye credenciales, indices locales y archivos innecesarios.
IGNORAR = shutil.ignore_patterns(
    ".git",
    ".venv",
    "venv",
    ".env",
    ".env.*",
    ".vscode",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "*.pyc",
    "*.bak",
    "vectorstore*",
    "resultados_rag.jsonl",
)


def main():
    """Introduce un defecto y comprueba si las pruebas lo detectan."""

    if len(sys.argv) != 5:
        print(
            "Uso: python verificar_defectos.py "
            "ARCHIVO TEXTO_ACTUAL TEXTO_NUEVO PRUEBA"
        )
        return 2

    archivo, texto_actual, texto_nuevo, prueba = sys.argv[1:]

    ruta_archivo = (RAIZ / archivo).resolve()
    ruta_prueba = (RAIZ / prueba).resolve()

    if not (
        ruta_archivo.is_relative_to(RAIZ)
        and ruta_prueba.is_relative_to(RAIZ)
    ):
        print("ERROR: las rutas deben pertenecer al proyecto.")
        return 2

    if not ruta_archivo.is_file():
        print(f"ERROR: no existe {archivo}")
        return 2

    if not ruta_prueba.is_file():
        print(f"ERROR: no existe {prueba}")
        return 2

    if not texto_actual or texto_actual == texto_nuevo:
        print("ERROR: el defecto debe modificar el texto original.")
        return 2

    contenido = ruta_archivo.read_text(encoding="utf-8")
    coincidencias = contenido.count(texto_actual)

    if coincidencias != 1:
        print(
            "ERROR: el texto original debe aparecer "
            f"exactamente una vez. Encontrado: {coincidencias}"
        )
        return 2

    with tempfile.TemporaryDirectory(
        prefix="vyops-defecto-"
    ) as temporal:

        copia = Path(temporal) / "vyops"

        shutil.copytree(
            RAIZ,
            copia,
            ignore=IGNORAR,
        )

        archivo_copia = copia / ruta_archivo.relative_to(RAIZ)

        archivo_copia.write_text(
            contenido.replace(texto_actual, texto_nuevo, 1),
            encoding="utf-8",
        )

        print(f"Archivo: {archivo}")
        print(f"Original: {texto_actual}")
        print(f"Defecto: {texto_nuevo}")
        print(f"Pruebas: {prueba}")

        proceso = subprocess.run(
            [
                sys.executable,
                "-m",
                "pytest",
                str(ruta_prueba.relative_to(RAIZ)),
                "-q",
                "--tb=no",
                "--color=no",
            ],
            cwd=copia,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

        salida = proceso.stdout + proceso.stderr

        print(salida)

        fallidas = re.findall(
            r"^FAILED\s+(\S+)",
            salida,
            flags=re.MULTILINE,
        )

        if proceso.returncode == 1 and fallidas:
            print("RESULTADO: DEFECTO DETECTADO")
            print(f"Pruebas fallidas: {len(fallidas)}")

            for nombre in fallidas:
                print(f"- {nombre}")

            return 0

        if proceso.returncode == 0:
            print("RESULTADO: DEFECTO NO DETECTADO")
            return 1

        print("ERROR: no se pudo completar la ejecucion de pruebas.")
        return 2


if __name__ == "__main__":
    sys.exit(main())