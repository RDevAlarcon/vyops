"""Genera el registro Markdown de la transferencia de VyOps.

Uso:
    python registrar_transferencia.py
    python registrar_transferencia.py --escribir

El registro se genera desde los datos de transferencia.py.
No debe modificarse manualmente.
"""

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

import transferencia as t


BASE_DIR = Path(__file__).resolve().parent
REGISTRO = BASE_DIR / "docs" / "prueba_transferencia.md"


def huella():
    """Calcula una huella reproducible de los datos registrados."""
    datos = {
        "lector": t.LECTOR,
        "meta": t.META,
        "causas": t.CAUSAS,
        "estados": t.ESTADOS,
        "pasadas": t.PASADAS,
        "observaciones": t.OBSERVACIONES,
    }

    texto = json.dumps(
        datos,
        sort_keys=True,
        ensure_ascii=True,
    )

    return hashlib.sha256(
        texto.encode("utf-8")
    ).hexdigest()[:12]


def cumple_tiempo(pasada):
    """Comprueba la llegada a una respuesta dentro de la meta."""
    return (
        pasada["llego_a_respuesta"]
        and pasada["minutos"] <= t.META["minutos"]
    )


def cumple(pasada):
    """Comprueba la meta completa de transferencia independiente."""
    preguntas = pasada["preguntas_al_autor"]

    return (
        cumple_tiempo(pasada)
        and preguntas is not None
        and 0 <= preguntas <= t.META["preguntas"]
        and pasada.get("independiente", False)
        and not pasada.get("asistida", True)
    )


def resultado(pasada):
    """Distingue cumplimiento, incumplimiento y falta de medicion."""
    if not cumple_tiempo(pasada):
        return "No cumple la meta temporal"

    if (
        pasada["preguntas_al_autor"] is None
        or pasada.get("asistida", True)
        or not pasada.get("independiente", False)
    ):
        return "Meta temporal cumplida; autonomia no evaluada"

    if cumple(pasada):
        return "Cumple la meta completa"

    return "No cumple la meta completa"


def preguntas_de(pasada):
    """Representa una medicion ausente sin convertirla en cero."""
    preguntas = pasada["preguntas_al_autor"]

    if preguntas is None:
        return "No evaluadas"

    return str(preguntas)


def resumen():
    """Resume las pasadas y el estado de las observaciones."""
    lineas = []

    for p in t.PASADAS:
        lineas.append(
            f"Pasada {p['numero']}: "
            f"{p['minutos']:.2f} min, "
            f"preguntas: {preguntas_de(p)}, "
            f"{resultado(p)}"
        )

    estados = Counter(
        o["estado"] for o in t.OBSERVACIONES
    )

    lineas.append(
        f"{len(t.OBSERVACIONES)} observaciones: "
        f"{estados['resuelta']} resueltas, "
        f"{estados['declarada']} declaradas, "
        f"{estados['pendiente']} pendientes"
    )

    return lineas


def celda(valor):
    """Protege el contenido de las celdas Markdown."""
    if valor is None:
        return "Pendiente"

    return (
        str(valor)
        .replace("|", r"\|")
        .replace("\r", "")
        .replace("\n", " ")
    )


def fila(*valores):
    """Construye una fila Markdown."""
    return "| " + " | ".join(
        celda(v) for v in valores
    ) + " |"


def documento():
    """Construye el informe completo de forma determinista."""
    fecha = max(p["fecha"] for p in t.PASADAS)

    lineas = [
        "# Prueba de transferencia",
        "",
        "Documento generado desde transferencia.py.",
        "No editar manualmente.",
        "",
        f"Fecha: {fecha}",
        f"Lector: {t.LECTOR}",
        f"Huella del registro: {huella()}",
        "",
        "## Meta y metodologia",
        "",
        f"- Tiempo maximo: {t.META['minutos']} minutos.",
        f"- Preguntas al autor: {t.META['preguntas']}.",
        "- Modalidad: transferencia tecnica en homelab.",
        "- La ejecucion asistida no acredita autonomia.",
        "- No se realizo una transferencia humana independiente.",
        "- Las mediciones ausentes no equivalen a cero.",
        "",
        "## Pasadas",
        "",
        fila(
            "Pasada", "Fecha", "Minutos",
            "Preguntas al autor", "Asistida",
            "Independiente", "Resultado",
        ),
        fila(*(["---"] * 7)),
    ]

    for p in t.PASADAS:
        lineas.append(
            fila(
                p["numero"],
                p["fecha"],
                f"{p['minutos']:.2f}",
                preguntas_de(p),
                "Si" if p["asistida"] else "No",
                "Si" if p["independiente"] else "No",
                resultado(p),
            )
        )

    lineas += ["", "## Evidencia de ejecucion", ""]

    for p in t.PASADAS:
        lineas += [
            f"### Pasada {p['numero']}",
            "",
            f"- Sistema: {p['sistema']}.",
            f"- Python: {p['python']}.",
            f"- Commit: `{p['commit']}`.",
            f"- Inicio: {p['inicio']}.",
            f"- Primera respuesta: {p['primera_respuesta']}.",
            f"- Tiempo: {p['segundos']} segundos.",
            f"- Alcance: {p['alcance_tiempo']}",
            f"- Pruebas aprobadas: {p['pruebas_aprobadas']}.",
            f"- Pruebas omitidas: {p['pruebas_omitidas']}.",
            f"- Subpruebas: {p['subpruebas_aprobadas']}.",
            f"- Escenarios aprobados: {p['escenarios_aprobados']}.",
            f"- Escenarios parciales: {p['escenarios_parciales']}.",
            f"- Escenarios fallidos: {p['escenarios_fallidos']}.",
            f"- Evidencias verificadas: {p['evidencias_verificadas']}.",
            "",
        ]

    lineas += [
        "## Observaciones",
        "",
        fila(
            "ID", "Pasada", "Momento", "Origen",
            "Que paso", "Pregunto", "Causa",
            "Arreglo", "Estado",
        ),
        fila(*(["---"] * 9)),
    ]

    for o in t.OBSERVACIONES:
        lineas.append(
            fila(
                o["id"],
                o["pasada"],
                o["momento"],
                o["origen"],
                o["que_paso"],
                "Si" if o["pregunto"] else "No",
                o["causa"],
                o["arreglo"],
                o["estado"],
            )
        )

    lineas += [
        "",
        "## Verificacion de correcciones y limitaciones",
        "",
        fila(
            "ID", "Archivo", "Verificacion",
            "Limitacion", "Evidencia",
        ),
        fila(*(["---"] * 5)),
    ]

    for o in t.OBSERVACIONES:
        archivo, frase = o.get(
            "verificacion", ("No aplica", "No aplica")
        )

        lineas.append(
            fila(
                o["id"],
                archivo,
                frase,
                o.get("ref", "No aplica"),
                o.get("evidencia", "No aplica"),
            )
        )

    lineas += [
        "",
        "## Resumen",
        "",
    ]

    lineas.extend(
        f"- {linea}" for linea in resumen()
    )

    lineas += [
        "",
        "## Alcance y limitaciones de la prueba",
        "",
        "- El recuperador utilizado es simulado.",
        "- Los resultados no certifican la calidad del RAG real.",
        "- Una cita documental no garantiza pertinencia.",
        "- Una fuente correcta no garantiza contexto suficiente.",
        "- Los hallazgos de revision documental se distinguen "
        "de los fallos observados durante la ejecucion.",
        "- No se acredita comprension por un lector independiente.",
        "- Las observaciones con pregunto=No no certifican "
        "ausencia de asistencia.",
    ]

    return "\n".join(lineas).rstrip() + "\n"


def escribir_registro():
    """Escribe el informe generado en UTF-8."""
    REGISTRO.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    REGISTRO.write_text(
        documento(),
        encoding="utf-8",
    )


def main(argumentos):
    """Ejecuta el resumen o la generacion del informe."""
    if argumentos not in ([], ["--escribir"]):
        print(
            "Uso: python registrar_transferencia.py [--escribir]",
            file=sys.stderr,
        )
        return 2

    for linea in resumen():
        print(linea)

    if argumentos == ["--escribir"]:
        escribir_registro()
        print("Registro escrito en docs/prueba_transferencia.md")

    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
