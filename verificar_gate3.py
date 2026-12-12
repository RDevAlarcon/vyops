"""Calcula el puntaje del Gate 3 con evidencias de VyOps.

Uso:
    python verificar_gate3.py
    python verificar_gate3.py --con-docker
    python verificar_gate3.py --escribir

Se ejecuta desde la raiz del repositorio.

Sin Docker, el resultado es provisional cuando
faltan las comprobaciones contenerizadas.

Con Docker, gestiona exclusivamente los contenedores
del proyecto VyOps.
"""

import datetime
import hashlib
import json
import os
import re
import subprocess
import sys
import textwrap
from pathlib import Path

from rubrica_gate3 import (
    CRITERIOS,
    ENTREGABLES,
    NO_COMPENSABLES,
    UMBRAL,
)


INFORME = Path("docs/gate3.md")
TOPE_DE_UNA_FUENTE = 300
PY = sys.executable


# Pruebas especificas de integracion IA y RAG.
IA = [
    "tests/parciales/" + nombre
    for nombre in (
        "test_cadena.py",
        "test_fundamentacion.py",
        "test_modelo.py",
        "test_respaldo.py",
        "test_recuperar.py",
        "test_prompt.py",
    )
]


# Cada fuente define su comando y si requiere Docker.
FUENTES = {
    "ficha": (
        [PY, "verificar_ficha_completa.py"], False
    ),
    "decisiones": (
        [PY, "verificar_decisiones.py"], False
    ),
    "frio": (
        [PY, "probar_en_frio.py"], False
    ),
    "demo": (
        [PY, "ensayo_demo.py"], False
    ),
    "respaldo": (
        [PY, "ensayo_demo.py", "--comprobar"], False
    ),
    "mitigaciones": (
        [PY, "verificar_mitigaciones.py"], False
    ),
    "ia": (
        [PY, "-m", "pytest", "-q", *IA], False
    ),
    "servicio": (
        [PY, "verificar_servicio.py"], False
    ),
    "api_md": (
        [PY, "generar_api_md.py", "--comprobar"], False
    ),
    "dockerfile": (
        [PY, "verificar_dockerfile.py"], False
    ),
    "compose": (
        [PY, "verificar_entrega.py"], False
    ),
    "pytest": (
        [PY, "-m", "pytest", "-q"], False
    ),
    "matriz": (
        [PY, "verificar_matriz.py"], False
    ),
    "parciales": (
        [PY, "verificar_parciales.py"], False
    ),
    "riesgos": (
        [PY, "verificar_riesgos.py"], False
    ),
    "secretos": (
        [PY, "buscar_secretos.py"], False
    ),
    "readme": (
        [PY, "verificar_readme.py"], False
    ),
    "transferencia": (
        [PY, "verificar_transferencia.py"], False
    ),
    "guion": (
        [PY, "medir_guion.py"], False
    ),
    "stack": (
        [PY, "verificar_stack.py"], True
    ),
    "ejecucion": (
        [PY, "verificar_ejecucion.py"], True
    ),
    "registro": (
        [PY, "verificar_registro.py"], True
    ),
}


# Alcance y limites de la evaluacion automatizada.
LIMITES_DEL_INFORME = [
    (
        "Que la presentacion se haya construido: "
        "solo se mide el guion."
    ),
    (
        "Que el tiempo de la demo sea el de una persona "
        "real: es una estimacion con 130 palabras "
        "por minuto."
    ),
    (
        "Que los criterios no compensables sean los "
        "definitivos: son una propuesta del equipo "
        "de diseno instruccional que el validador "
        "debe confirmar."
    ),
    (
        "Lo que solo confirma el evaluador "
        "(ver la seccion anterior)."
    ),
    (
        "Lo que viva en los contenedores, "
        "si el modo fue sin Docker."
    ),
    (
        "Si se elige la modalidad de video end-to-end, "
        "su aceptacion con cinco consultas y Gemini real "
        "requiere validacion humana."
    ),
]


# Formato comun de salida de los verificadores.
CUMPLIDAS = re.compile(
    r"(\d+) de (\d+) (?:comprobaciones|reglas|pasos)"
)

def cifras_de_pytest(salida):
    """Extrae las pruebas aprobadas y el total evaluado."""
    cuentas = {}

    for clave in ("passed", "failed", "error"):
        hallados = re.findall(
            rf"(\d+) {clave}",
            salida,
        )

        cuentas[clave] = sum(
            int(n) for n in hallados
        )

    return cuentas["passed"], sum(cuentas.values())


def leer_cifras(salida, codigo, es_pytest=False):
    """Normaliza la salida a comprobaciones cumplidas y totales."""
    if es_pytest:
        cumplidas, total = cifras_de_pytest(salida)

        if total:
            # Un codigo de error impide aprobar completamente.
            if codigo != 0 and cumplidas == total:
                total += 1

            return cumplidas, total

    vistas = CUMPLIDAS.findall(salida)

    if vistas:
        cumplidas, total = map(int, vistas[-1])

        if codigo != 0 and cumplidas == total:
            total += 1

        return cumplidas, total

    return (1, 1) if codigo == 0 else (0, 1)


def primera_causa(salida, codigo):
    """Recupera la primera explicacion de un fallo."""
    lineas = salida.splitlines()

    for i, linea in enumerate(lineas):
        if linea.startswith(("FALLA", "FAILED")):
            causa = [
                linea.split(" ", 1)[1].strip()
            ]

            for siguiente in lineas[i + 1:]:
                if not siguiente.startswith("      "):
                    break

                causa.append(siguiente.strip())

            return " ".join(causa)

    utiles = [
        linea.strip()
        for linea in lineas
        if linea.strip()
    ]

    return (
        utiles[-1]
        if codigo != 0 and utiles
        else ""
    )


def correr_fuente(nombre):
    """Ejecuta una fuente y devuelve su evidencia."""
    orden, _ = FUENTES[nombre]

    try:
        resultado = subprocess.run(
            orden,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env={
                **os.environ,
                "PYTHONUTF8": "1",
            },
            timeout=TOPE_DE_UNA_FUENTE,
        )

    except subprocess.TimeoutExpired:
        return (
            0,
            1,
            f"tardo mas de {TOPE_DE_UNA_FUENTE} s",
        )

    salida = resultado.stdout + resultado.stderr

    cumplidas, total = leer_cifras(
        salida,
        resultado.returncode,
        "pytest" in orden,
    )

    causa = primera_causa(
        salida,
        resultado.returncode,
    )

    return (
        cumplidas,
        total,
        causa if cumplidas != total else "",
    )

def puntuar(resultados):
    """Calcula los puntos ponderados de cada criterio.

    Cada fuente disponible aporta la proporcion de
    comprobaciones cumplidas respecto del total.

    Las fuentes omitidas no participan en el promedio.
    Un criterio sin evidencias obtiene cero puntos.
    """
    detalle = []

    for criterio in CRITERIOS:
        proporciones = []
        omitidas = []

        for fuente in criterio["fuentes"]:
            if fuente not in resultados:
                omitidas.append(fuente)
                continue

            cumplidas, total, _ = resultados[fuente]

            proporcion = (
                cumplidas / total
                if total > 0
                else 0.0
            )

            proporciones.append(proporcion)

        promedio = (
            sum(proporciones) / len(proporciones)
            if proporciones
            else 0.0
        )

        puntos = criterio["peso"] * promedio

        detalle.append({
            "id": criterio["id"],
            "nombre": criterio["nombre"],
            "peso": criterio["peso"],
            "puntos": puntos,
            "omitidas": omitidas,
        })

    return detalle

def no_compensables_que_fallan(resultados):
    """Identifica incumplimientos no compensables."""
    fallan = []

    for nc in NO_COMPENSABLES:
        if not nc["fuentes"]:
            # Solo puede confirmarlo el evaluador.
            continue

        usadas = [
            fuente
            for fuente in nc["fuentes"]
            if fuente in resultados
        ]

        rotas = [
            fuente
            for fuente in usadas
            if (
                resultados[fuente][1] <= 0
                or resultados[fuente][0]
                != resultados[fuente][1]
            )
        ]

        if not usadas:
            fallan.append((nc, "sin evidencia"))

        elif rotas:
            fallan.append((
                nc,
                "falla " + ", ".join(rotas),
            ))

    return fallan


def decidir(puntaje, fallan, omitidas):
    """Determina el dictamen de la evaluacion automatizada."""
    if fallan:
        return (
            "NO APRUEBA",
            "un criterio no compensable falla",
        )

    if puntaje < UMBRAL:
        return (
            "NO APRUEBA",
            f"el puntaje no llega a {UMBRAL}",
        )

    if omitidas:
        return (
            "PROVISIONAL",
            "faltan las comprobaciones con Docker: "
            + ", ".join(omitidas),
        )

    return (
        "APRUEBA",
        f"puntaje de al menos {UMBRAL} y nada que falle",
    )


def nota(puntaje):
    """Convierte el puntaje a nota de 1.0 a 7.0."""
    if puntaje < UMBRAL:
        return 1.0 + 3.0 * puntaje / UMBRAL

    return (
        4.0
        + 3.0 * (puntaje - UMBRAL)
        / (100 - UMBRAL)
    )


def confirma_el_evaluador():
    """Lista las condiciones que requieren revision humana."""
    return [
        (nc["id"], nc["evaluador"])
        for nc in NO_COMPENSABLES
        if "evaluador" in nc
    ]


def entregables_que_faltan():
    """Identifica los archivos de entrega que no existen."""
    faltan = []

    for nombre, archivos in ENTREGABLES:
        ausentes = [
            archivo
            for archivo in archivos
            if not Path(archivo).is_file()
        ]

        if ausentes:
            faltan.append((nombre, ausentes))

    return faltan

def huella(resultados):
    """Genera una huella reproducible de las evidencias."""
    texto = json.dumps(
        resultados,
        sort_keys=True,
    )

    return hashlib.sha256(
        texto.encode("utf-8")
    ).hexdigest()[:12]


def informe(
    modo, resultados, filas, puntaje, fallan, veredicto
):
    """Construye el informe academico en Markdown."""
    rotos = {
        nc["id"]: motivo
        for nc, motivo in fallan
    }

    lineas = [
        "# Informe del Gate 3",
        "",
        f"Fecha: {datetime.date.today().isoformat()}",
        f"Modo: {modo}",
        f"Huella de la evidencia: {huella(resultados)}",
        f"Puntaje: {puntaje:.1f} de 100 (umbral {UMBRAL})",
        (
            f"Nota: {nota(puntaje):.1f} "
            f"(escala 1 a 7; {UMBRAL} puntos dan 4.0)"
        ),
        f"Resultado: {veredicto[0]}",
        f"Motivo: {veredicto[1]}",
        "",
        "## Criterios",
        "",
        "| ID | Criterio | Peso | Puntos | Evidencia |",
        "|----|----------|------|--------|-----------|",
    ]

    for fila in filas:
        criterio = next(
            c for c in CRITERIOS
            if c["id"] == fila["id"]
        )

        evidencias = []

        for fuente in criterio["fuentes"]:
            if fuente not in resultados:
                evidencias.append(
                    f"{fuente}: omitida"
                )
                continue

            cumplidas, total, _ = resultados[fuente]

            evidencias.append(
                f"{fuente}: {cumplidas}/{total}"
            )

        evidencia = "; ".join(evidencias)

        lineas.append(
            f"| {fila['id']} | {fila['nombre']} | "
            f"{fila['peso']} | {fila['puntos']:.1f} | "
            f"{evidencia} |"
        )

    lineas += [
        "",
        "## No compensables",
        "",
        "| ID | Criterio | Estado |",
        "|----|----------|--------|",
    ]

    for nc in NO_COMPENSABLES:
        pendientes = [
            fuente
            for fuente in nc["fuentes"]
            if fuente not in resultados
        ]

        if nc["id"] in rotos:
            estado = rotos[nc["id"]]

        elif not nc["fuentes"]:
            estado = "lo confirma el evaluador"

        elif pendientes:
            estado = (
                "pendiente de evidencia: "
                + ", ".join(pendientes)
            )

        elif nc.get("evaluador"):
            estado = (
                "cumple parte automatizada; "
                "revision humana pendiente"
            )

        else:
            estado = "cumple"

        lineas.append(
            f"| {nc['id']} | {nc['nombre']} | "
            f"{estado} |"
        )

    lineas += [
        "",
        "## Lo que confirma el evaluador",
        "",
        "| ID | Que confirma |",
        "|----|--------------|",
    ]

    for id_, que in confirma_el_evaluador():
        lineas.append(f"| {id_} | {que} |")

    lineas += [
        "",
        "## Entregables",
        "",
        "| Entregable | Archivos |",
        "|------------|----------|",
    ]

    for nombre, archivos in ENTREGABLES:
        lineas.append(
            f"| {nombre} | {', '.join(archivos)} |"
        )

    lineas += [
        "",
        "## Lo que este informe no demuestra",
        "",
    ]

    lineas += [
        f"- {limite}"
        for limite in LIMITES_DEL_INFORME
    ]

    return "\n".join(lineas) + "\n"


def imprimir(marca, nombre, detalle):
    """Presenta una comprobacion con formato legible."""
    linea = f"{marca} {nombre} {detalle}"

    print(textwrap.fill(
        linea,
        70,
        subsequent_indent="      ",
    ))

def bajar():
    """Detiene exclusivamente el proyecto Docker VyOps."""
    try:
        resultado = subprocess.run(
            [
                "docker", "compose",
                "-p", "vyops",
                "-f", "compose.yaml",
                "down",
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=120,
        )

    except (OSError, subprocess.TimeoutExpired) as error:
        return type(error).__name__

    if resultado.returncode == 0:
        return ""

    lineas = [
        linea.strip()
        for linea in (
            resultado.stdout + resultado.stderr
        ).splitlines()
        if linea.strip()
    ]

    return (
        lineas[-1][:150]
        if lineas
        else "sin mensaje"
    )


def levantar():
    """Inicia VyOps y espera que sus servicios esten listos."""
    try:
        resultado = subprocess.run(
            [
                "docker", "compose",
                "-p", "vyops",
                "-f", "compose.yaml",
                "up", "-d", "--build", "--wait",
                "--wait-timeout", "120",
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=TOPE_DE_UNA_FUENTE,
        )

    except (OSError, subprocess.TimeoutExpired) as error:
        return type(error).__name__

    if resultado.returncode == 0:
        return ""

    lineas = [
        linea.strip()
        for linea in (
            resultado.stdout + resultado.stderr
        ).splitlines()
        if linea.strip()
    ]

    return (
        lineas[-1][:150]
        if lineas
        else "sin mensaje"
    )


def correr_todas(con_docker):
    """Ejecuta las fuentes y garantiza el intento de limpieza."""
    resultados = {}
    omitidas = []

    if not con_docker:
        _correr(False, resultados, omitidas)
        return resultados, omitidas

    try:
        causa = bajar()

        if causa:
            resultados["stack"] = (
                0, 1, "limpieza inicial: " + causa
            )

            imprimir(
                "FALLA", "bajar", "-> " + causa
            )

        else:
            _correr(
                True, resultados, omitidas
            )

    finally:
        causa = bajar()

        if causa:
            resultados["stack"] = (
                0, 1, "limpieza final: " + causa
            )

            imprimir(
                "FALLA", "bajar", "-> " + causa
            )

    # Ninguna fuente ausente puede quedar sin registrar.
    for nombre in FUENTES:
        if (
            nombre not in resultados
            and nombre not in omitidas
        ):
            resultados[nombre] = (
                0, 1, "fuente no ejecutada"
            )

    return resultados, omitidas


def _correr(con_docker, resultados, omitidas):
    """Recorre las fuentes en el orden de la rubrica."""
    causa_arranque = ""

    for nombre, (_, docker) in FUENTES.items():
        if docker and not con_docker:
            omitidas.append(nombre)

            imprimir(
                "OMITE", nombre, "-> requiere Docker"
            )

            continue

        if (
            causa_arranque
            and nombre in ("ejecucion", "registro")
        ):
            cumplidas, total, causa = (
                0, 1,
                "Docker no disponible: " + causa_arranque,
            )

        else:
            cumplidas, total, causa = correr_fuente(
                nombre
            )

        resultados[nombre] = (
            cumplidas, total, causa
        )

        marca = (
            "PASA "
            if total > 0 and cumplidas == total
            else "FALLA"
        )

        detalle = f"-> {cumplidas} de {total}"

        if causa:
            detalle += f": {causa}"

        imprimir(marca, nombre, detalle)

        if con_docker and nombre == "stack":
            causa_arranque = levantar()

            if causa_arranque:
                resultados["stack"] = (
                    0, 1,
                    "arranque: " + causa_arranque,
                )

                imprimir(
                    "FALLA",
                    "levantar",
                    "-> " + causa_arranque,
                )

def main(argumentos):
    """Coordina la evaluacion academica del Gate 3."""
    sys.stdout.reconfigure(errors="replace")

    permitidos = {"--con-docker", "--escribir"}

    desconocidos = set(argumentos) - permitidos

    if desconocidos:
        print(
            "Argumentos desconocidos: "
            + ", ".join(sorted(desconocidos))
        )
        return 1

    con_docker = "--con-docker" in argumentos

    faltan = entregables_que_faltan()

    if faltan:
        for nombre, ausentes in faltan:
            imprimir(
                "FALTA",
                nombre,
                "-> " + ", ".join(ausentes),
            )

        print(
            f"\n{len(faltan)} de {len(ENTREGABLES)} "
            "entregables incompletos: "
            "no hay nada que evaluar"
        )

        return 1

    resultados, omitidas = correr_todas(
        con_docker
    )

    filas = puntuar(resultados)

    puntaje = sum(
        fila["puntos"] for fila in filas
    )

    print()
    print("========== CRITERIOS ==========")

    for fila in filas:
        print(
            f"{fila['id']} "
            f"{fila['nombre']:<40} "
            f"{fila['puntos']:>4.1f} / "
            f"{fila['peso']}"
        )

    print(
        f"\nPuntaje: {puntaje:.1f} de 100 "
        f"(umbral {UMBRAL})"
    )

    print(
        f"Nota: {nota(puntaje):.1f} "
        f"(escala 1 a 7; "
        f"{UMBRAL} puntos dan 4.0)"
    )

    fallan = no_compensables_que_fallan(
        resultados
    )

    rotos = {
        nc["id"]: motivo
        for nc, motivo in fallan
    }

    print()
    print("========== NO COMPENSABLES ==========")

    for nc in NO_COMPENSABLES:
        if not nc["fuentes"]:
            continue

        pendientes = [
            fuente
            for fuente in nc["fuentes"]
            if fuente not in resultados
        ]

        motivo = rotos.get(nc["id"])

        if motivo:
            marca = "FALLA"
            detalle = nc["nombre"] + " -> " + motivo

        elif pendientes:
            marca = "PEND."
            detalle = (
                nc["nombre"]
                + " -> falta evidencia: "
                + ", ".join(pendientes)
            )

        elif nc.get("evaluador"):
            marca = "PASA "
            detalle = (
                nc["nombre"]
                + " -> parte automatizada"
            )

        else:
            marca = "PASA "
            detalle = nc["nombre"]

        imprimir(
            marca, nc["id"], detalle
        )

    print()
    print("========== EVALUACION HUMANA ==========")

    for id_, que in confirma_el_evaluador():
        imprimir(
            "EVALUA", id_, "-> " + que
        )

    veredicto = decidir(
        puntaje, fallan, omitidas
    )

    print()
    imprimir(
        "Resultado:",
        veredicto[0],
        f"({veredicto[1]})",
    )

    if "--escribir" in argumentos:
        modo = (
            "con Docker"
            if con_docker
            else "sin Docker"
        )

        texto = informe(
            modo,
            resultados,
            filas,
            puntaje,
            fallan,
            veredicto,
        )

        INFORME.write_bytes(
            texto.encode("utf-8")
        )

        print(f"escrito {INFORME}")

    return {
        "APRUEBA": 0,
        "PROVISIONAL": 2,
    }.get(veredicto[0], 1)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
