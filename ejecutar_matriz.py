"""Ejecuta una matriz de pruebas sobre la API de VyOps.

Sin --url utiliza la aplicacion en memoria con proveedores
simulados. Con --url utiliza un servicio HTTP en ejecucion.
"""

import hashlib
import importlib
import json
import sys
import time

from contextlib import contextmanager
from datetime import date
from pathlib import Path
from unittest.mock import patch


CLASIFICACIONES = (
    "defecto",
    "expectativa",
    "limitacion",
    "entorno",
)


def cargar(nombre="matriz_pruebas"):
    """Importa el modulo que define MATRIZ."""
    return importlib.import_module(nombre).MATRIZ


def registro_de(nombre):
    """Determina la ruta del registro de la matriz."""
    return Path("docs") / f"{nombre}.md"


@contextmanager
def abrir_cliente(url=None):
    """Abre un cliente HTTP en memoria o por red."""

    if url:
        import httpx2

        with httpx2.Client(
            base_url=url,
            timeout=10,
        ) as cliente:
            yield cliente

        return

    from fastapi.testclient import TestClient
    from servicio.main import app
    from servidor_e2e import dependencias_simuladas

    # Reutiliza los proveedores simulados de VyOps,
    # evitando llamadas externas y consumo de Gemini.
    with patch.dict("os.environ", {
        "MODELO": "simulado",
        "GEMINI_API_KEY": "",
        "PERMITIR_RESPALDO": "0",
    }):
        with dependencias_simuladas():
            with TestClient(app) as cliente:
                yield cliente


def motivos_de_falla(esperado, respuesta):
    """Devuelve los motivos por los que no se cumple lo esperado."""

    motivos = []

    if respuesta.status_code != esperado["estado"]:
        motivos.append(
            f"estado {respuesta.status_code}, "
            f"se esperaba {esperado['estado']}"
        )

    for texto in esperado.get("contiene", []):
        if texto not in respuesta.text:
            motivos.append(f"falta {texto!r}")

    for texto in esperado.get("no_contiene", []):
        if texto in respuesta.text:
            motivos.append(
                f"no debia aparecer {texto!r}"
            )

    if "fuentes" in esperado:
        try:
            fuentes = respuesta.json().get("fuentes")

        except ValueError:
            fuentes = None

        if fuentes != esperado["fuentes"]:
            motivos.append(
                f"fuentes {fuentes}, "
                f"se esperaba {esperado['fuentes']}"
            )

    return motivos


def ejecutar(cliente, matriz):
    """Ejecuta cada escenario y devuelve su resultado."""

    resultados = []

    for e in matriz:
        p = e["peticion"]
        inicio = time.perf_counter()

        try:
            r = cliente.request(
                p["metodo"],
                p["ruta"],
                json=p.get("json"),
            )

            motivos = motivos_de_falla(
                e["esperado"],
                r,
            )

            estado = r.status_code

        except Exception as error:
            motivos = [
                f"sin respuesta: {type(error).__name__}"
            ]
            estado = 0

        ms = round(
            (time.perf_counter() - inicio) * 1000
        )

        resultados.append(
            {
                "id": e["id"],
                "tipo": e["tipo"],
                "estado": estado,
                "ms": ms,
                "resultado": (
                    "PASA" if not motivos else "FALLA"
                ),
                "motivos": motivos,
                "hallazgo": e.get("hallazgo"),
            }
        )

    return resultados


def huella(matriz):
    """Identifica la matriz y detecta cambios en sus escenarios."""

    texto = json.dumps(
        matriz,
        sort_keys=True,
        ensure_ascii=True,
    )

    return hashlib.sha256(
        texto.encode()
    ).hexdigest()[:12]


def resumen(resultados):
    """Devuelve la cantidad de escenarios aprobados y totales."""

    pasan = sum(
        1 for r in resultados
        if r["resultado"] == "PASA"
    )

    return pasan, len(resultados)


def imprimir(resultados):
    """Presenta los resultados y motivos de falla."""

    for r in resultados:
        print(
            f"{r['resultado']:5} {r['id']} "
            f"{r['tipo']:8} {r['estado']:3} "
            f"{r['ms']:4} ms"
        )

        for motivo in r["motivos"]:
            print(f"      -> {motivo}")

    pasan, total = resumen(resultados)

    print(
        f"\nEscenarios: {pasan} de {total} cumplidos"
    )

def describir_peticion(p):
    """Resume la petición para el registro Markdown."""
    cuerpo = ""

    if "json" in p:
        cuerpo = " " + json.dumps(
            p["json"],
            ensure_ascii=False,
        )

    texto = f"{p['metodo']} {p['ruta']}{cuerpo}"

    return texto if len(texto) <= 60 else texto[:57] + "..."


def describir_esperado(e):
    """Resume todas las condiciones esperadas del escenario."""
    partes = [str(e["estado"])]

    for texto in e.get("contiene", []):
        partes.append(f"contiene {texto!r}")

    # Incluye las condiciones de ausencia de contenido
    # para conservar la fidelidad del registro de pruebas.
    for texto in e.get("no_contiene", []):
        partes.append(f"no contiene {texto!r}")

    if "fuentes" in e:
        partes.append(f"fuentes {e['fuentes']}")

    return "; ".join(partes)


def escribir_registro(resultados, matriz, ruta):
    """Genera el registro Markdown de la ejecución."""
    pasan, total = resumen(resultados)
    por_id = {e["id"]: e for e in matriz}

    lineas = [
        "# Matriz de Pruebas",
        "",
        f"Fecha: {date.today().isoformat()}",
        f"Huella de la matriz: {huella(matriz)}",
        f"Escenarios: {pasan} de {total} cumplidos",
        "",
        "| ID | Tipo | Escenario | Peticion | Esperado | Cubre "
        "| Resultado | Hallazgo |",
        "|---|---|---|---|---|---|---|---|",
    ]

    for r in resultados:
        e = por_id[r["id"]]
        h = r["hallazgo"]
        hallazgo = ""

        if h:
            hallazgo = f"{h['clasificacion']}: {h['decision']}"

        lineas.append(
            f"| {r['id']} | {r['tipo']} | {e['escenario']} "
            f"| `{describir_peticion(e['peticion'])}` "
            f"| {describir_esperado(e['esperado'])} "
            f"| {', '.join(e['cubre'])} "
            f"| {r['resultado']} | {hallazgo} |"
        )

    ruta.parent.mkdir(exist_ok=True)

    ruta.write_text(
        "\n".join(lineas) + "\n",
        encoding="utf-8",
    )

def valor(argumentos, opcion, por_omision=None):
    """Obtiene el valor asociado a una opcion."""

    if opcion in argumentos:
        return argumentos[
            argumentos.index(opcion) + 1
        ]

    return por_omision


def main(argumentos):
    """Ejecuta la matriz y genera su registro si se solicita."""
    nombre = valor(argumentos, "--matriz", "matriz_pruebas")
    matriz = cargar(nombre)

    with abrir_cliente(valor(argumentos, "--url")) as cliente:
        resultados = ejecutar(cliente, matriz)

    imprimir(resultados)

    if "--escribir" in argumentos:
        ruta = registro_de(nombre)
        escribir_registro(resultados, matriz, ruta)
        print(f"Registro escrito en {ruta}")

    pasan, total = resumen(resultados)

    return 0 if pasan == total else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))