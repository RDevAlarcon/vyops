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
        "modalidad": t.MODALIDAD,
        "modalidades": t.MODALIDADES,
        "homelab": t.HOMELAB,
        "evidencias_homelab": t.EVIDENCIAS_HOMELAB,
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
        f"- Preguntas al autor en modalidad independiente: {t.META['preguntas']}.",
        f"- Modalidad activa: {t.MODALIDAD}.",
        "- Modalidades disponibles: independiente y homelab.",
        "- Homelab: metodologia tecnica adaptada a VyOps.",
        "- Independiente: conserva los requisitos originales.",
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

    h = t.HOMELAB
    respaldo = h["respaldo"]

    lineas += [
        "",
        "## Criterios de transferencia tecnica en homelab",
        "",
        "La modalidad homelab exige el cumplimiento de los diez criterios.",
        "Su evaluacion se realiza mediante verificar_transferencia.py.",
        "",
        fila("ID", "Criterio", "Evidencia registrada"),
        fila("---", "---", "---"),
        fila(
            "HT-01",
            "Dos entornos limpios",
            h["entornos_limpios"],
        ),
        fila(
            "HT-02",
            "Instalaciones desde cero",
            h["instalaciones_desde_cero"],
        ),
        fila(
            "HT-03",
            "Primera respuesta en maximo 30 minutos",
            ", ".join(
                str(p["segundos"]) + " segundos"
                for p in t.PASADAS
            ),
        ),
        fila(
            "HT-04",
            "Suite de pruebas aprobada",
            ", ".join(
                str(p["pruebas_aprobadas"]) + " pruebas"
                for p in t.PASADAS
            ),
        ),
        fila(
            "HT-05",
            "Reproducibilidad de escenarios",
            "Comparacion individual de las seis tareas",
        ),
        fila(
            "HT-06",
            "Correcciones documentales",
            ", ".join(h["correcciones"]),
        ),
        fila(
            "HT-07",
            "Integridad del respaldo registrado",
            f"{respaldo['archivos_verificados']} archivos verificados",
        ),
        fila(
            "HT-08",
            "Limitaciones trazables",
            ", ".join(sorted(h["limitaciones"])),
        ),
        fila(
            "HT-09",
            "Observaciones sin pendientes",
            f"{sum(o['estado'] == 'pendiente' for o in t.OBSERVACIONES)} pendientes",
        ),
        fila(
            "HT-10",
            "Limpieza del entorno",
            "Registro de recursos, puertos y contenedores",
        ),
        "",
        "## Reproducibilidad de escenarios",
        "",
        fila("Escenario", "Pasada 1", "Pasada 2"),
        fila("---", "---", "---"),
    ]

    for tarea, resultado_1 in h["escenarios"][1].items():
        lineas.append(
            fila(
                tarea,
                resultado_1,
                h["escenarios"][2][tarea],
            )
        )

    lineas += [
        "",
        "La reproducibilidad no equivale a exito funcional.",
        "Los resultados parciales y fallidos se conservan.",
        "",
        "## Respaldo e integridad de evidencias",
        "",
        f"- Fecha de validacion: {h['fecha_validacion']}.",
        f"- Manifiesto: {respaldo['manifiesto']}.",
        f"- SHA-256 del manifiesto: {respaldo['sha256']}.",
        f"- Archivos verificados: {respaldo['archivos_verificados']}.",
        f"- Archivos incorrectos: {respaldo['archivos_incorrectos']}.",
        f"- Archivos totales: {respaldo['archivos_totales']}.",
        "",
        "Las evidencias originales se conservan fuera del repositorio.",
        "La verificacion del registro no recalcula los archivos externos.",
        "",
        fila("Archivo", "SHA-256 registrado"),
        fila("---", "---"),
    ]

    for archivo, huella_archivo in sorted(
        t.EVIDENCIAS_HOMELAB.items()
    ):
        lineas.append(
            fila(archivo, huella_archivo)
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
            f"- Evidencias verificadas acumuladas hasta esta pasada: {p['evidencias_verificadas']}.",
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
        "- La modalidad homelab corresponde a una adaptacion de VyOps.",
        "- No se ha confirmado su aceptacion academica externa.",
        "- La limpieza y el aislamiento son registros historicos.",
        "- Las pruebas no certifican el estado actual del homelab.",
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
