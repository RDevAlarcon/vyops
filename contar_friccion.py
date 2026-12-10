"""Cuenta las fricciones del diario por seccion del README.

Uso:
    python contar_friccion.py
    python contar_friccion.py --readme README.md

Con --readme comprueba que el README incluya las secciones
identificadas durante el experimento de documentacion.
"""

import argparse
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path


DIARIO = Path("docs/diario_de_friccion.md")


def normal(texto):
    """Normaliza texto para comparar sin tildes ni mayusculas."""
    base = unicodedata.normalize("NFKD", texto).casefold()
    return "".join(
        c for c in base
        if not unicodedata.combining(c)
    ).strip()


def secciones(texto):
    """Devuelve los encabezados normalizados y sus contenidos."""
    partes = re.split(
        r"^(#{1,3}) +(.+)$",
        texto,
        flags=re.M,
    )

    resultado = {}

    for i in range(1, len(partes), 3):
        titulo = normal(partes[i + 1])
        cuerpo = partes[i + 2]

        resultado[titulo] = cuerpo

    return resultado


def leer_diario(ruta=DIARIO):
    """Extrae la seccion de cada fila numerada del diario."""
    filas = []
    identificadores = set()

    contenido = ruta.read_text(encoding="utf-8-sig")

    for numero_linea, linea in enumerate(
        contenido.splitlines(),
        start=1,
    ):
        # Solo las filas numeradas representan fricciones.
        if not re.match(r"^\s*\|\s*\d+\s*\|", linea):
            continue

        celdas = [
            c.strip()
            for c in linea.strip().strip("|").split("|")
        ]

        if len(celdas) != 4 or not all(celdas):
            raise ValueError(
                f"Fila invalida en la linea {numero_linea}"
            )

        identificador = int(celdas[0])

        if identificador in identificadores:
            raise ValueError(
                f"Friccion duplicada: {identificador}"
            )

        identificadores.add(identificador)
        filas.append(celdas[3])

    if not filas:
        raise ValueError(
            "El diario no contiene fricciones validas"
        )

    return filas


def falta_en(readme, seccion):
    """Determina si falta una seccion requerida en el README."""
    contenido = readme.read_text(encoding="utf-8-sig")
    partes = secciones(contenido)

    if normal(seccion) == "descripcion":
        primero = next(iter(partes.values()), "")

        return len([
            linea
            for linea in primero.splitlines()
            if linea.strip()
        ]) < 3

    return not any(
        normal(seccion) in titulo
        for titulo in partes
    )


def main(argumentos=None):
    """Ejecuta el recuento y la comprobacion opcional."""
    parser = argparse.ArgumentParser(
        description="Cuenta las fricciones del diario."
    )

    parser.add_argument(
        "--readme",
        type=Path,
        help="README que se desea comprobar.",
    )

    args = parser.parse_args(argumentos)

    try:
        filas = leer_diario()
        cuentas = Counter(filas)

        orden = sorted(
            cuentas.items(),
            key=lambda elemento: (
                -elemento[1],
                normal(elemento[0]),
            ),
        )

        for seccion, cantidad in orden:
            print(f"{seccion:<24}{cantidad}")

        print(
            f"\n{len(filas)} fricciones "
            f"en {len(cuentas)} secciones"
        )

        if args.readme is None:
            return 0

        faltan = [
            seccion
            for seccion in cuentas
            if falta_en(args.readme, seccion)
        ]

        for seccion in faltan:
            print(f"FALTA la seccion {seccion}")

        if faltan:
            return 1

        print(
            f"{args.readme} tiene las "
            f"{len(cuentas)} secciones del diario"
        )

        return 0

    except (OSError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
