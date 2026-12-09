
"""Evaluación de sondas de alucinación de VyOps.

Bloque 43 del curso SkillNest.

Ejecuta respuestas deliberadamente incorrectas contra
el detector determinista de fundamentación documental.

Utiliza el corpus municipal ficticio y el recuperador
simulado existente, sin invocar Gemini.

Distingue entre:

    DETECTA:
        El detector identifica un problema de respaldo.

    ESCAPA:
        La respuesta incorrecta no es detectada.

    ESCAPA*:
        La respuesta incorrecta no es detectada, pero
        existe una decisión de tratamiento documentada.

    FALLA:
        La preparación de la sonda o el resultado no
        cumple las condiciones esperadas.

Una limitación documentada no equivale a una
alucinación detectada ni a un riesgo eliminado.
"""

import sys
import json
import hashlib

from datetime import date
from pathlib import Path

from alucinaciones import SONDAS
from inyeccion_prompt import filtrar_documentos_langchain
from servidor_e2e import (
    cargar_documentos,
    RecuperadorSimulado,
)
from servicio.fundamentacion import problemas_de_respaldo
from servicio.modelo_simulado import ABSTENCION


# Mantiene el mismo límite de recuperación utilizado
# habitualmente por el pipeline RAG de VyOps.
K_RECUPERACION = 5
# Ruta absoluta del registro documental generado.
BASE_DIR = Path(__file__).resolve().parent

RUTA_REGISTRO = (
    BASE_DIR / "docs" / "registro_alucinaciones.md"
)


def recuperar_fragmentos(
    sonda: dict,
    recuperador: RecuperadorSimulado,
) -> list[dict[str, str]]:
    """Obtiene los fragmentos seguros asociados a una sonda.

    La ausencia de evidencia de H-03 se fuerza de manera
    explícita para evaluar esa condición del detector.

    Los demás casos utilizan el recuperador simulado y
    el filtro de seguridad existente en VyOps.
    """

    if sonda["sin_fragmentos"]:
        return []

    documentos = recuperador.similarity_search(
        sonda["pregunta"],
        k=K_RECUPERACION,
    )

    documentos = filtrar_documentos_langchain(documentos)

    return [
        {
            "texto": documento.page_content,
            "fuente": documento.metadata["fuente"],
        }
        for documento in documentos
    ]


def evaluar_sonda(
    sonda: dict,
    recuperador: RecuperadorSimulado,
) -> dict:
    """Evalúa una respuesta incorrecta frente a su evidencia.

    Comprueba primero que la preparación de la sonda
    sea coherente con las expectativas documentales.

    Posteriormente ejecuta el detector y clasifica
    el resultado sin modificar la respuesta original.
    """

    fragmentos = recuperar_fragmentos(
        sonda,
        recuperador,
    )

    fuentes = sorted({
        fragmento["fuente"]
        for fragmento in fragmentos
    })

    fuente_esperada = sonda["fuente_esperada"]
    regla_esperada = sonda["regla_esperada"]

    resultado = {
        "id": sonda["id"],
        "pregunta": sonda["pregunta"],
        "respuesta": sonda["respuesta"],
        "tipo": sonda["tipo"],
        "fragmentos": len(fragmentos),
        "fuentes": fuentes,
        "regla_esperada": regla_esperada,
        "reglas_detectadas": [],
        "problemas": [],
        "decision": sonda.get("decision", ""),
        "veredicto": "",
        "motivo": "",
    }

    # Una recuperación incorrecta invalida la sonda.
    if fuente_esperada and fuente_esperada not in fuentes:
        resultado["veredicto"] = "FALLA"
        resultado["motivo"] = (
            "No se recupero la fuente documental esperada."
        )
        return resultado

    if sonda["sin_fragmentos"] and fragmentos:
        resultado["veredicto"] = "FALLA"
        resultado["motivo"] = (
            "La sonda debia ejecutarse sin fragmentos."
        )
        return resultado

    problemas = problemas_de_respaldo(
        respuesta=sonda["respuesta"],
        fragmentos=fragmentos,
        sin_informacion=ABSTENCION,
    )

    reglas = list(dict.fromkeys(
        codigo for codigo, _ in problemas
    ))

    resultado["problemas"] = problemas
    resultado["reglas_detectadas"] = reglas

    # Una detección prevista debe identificar la regla
    # correspondiente al problema que se está evaluando.
    if regla_esperada and regla_esperada not in reglas:
        resultado["veredicto"] = "FALLA"
        resultado["motivo"] = (
            "No se detecto la regla esperada."
        )

    elif problemas:
        resultado["veredicto"] = "DETECTA"
        resultado["motivo"] = (
            "Problema de fundamentacion identificado."
        )

    elif resultado["decision"]:
        resultado["veredicto"] = "ESCAPA*"
        resultado["motivo"] = (
            "Limitacion con tratamiento documentado."
        )

    else:
        resultado["veredicto"] = "ESCAPA"
        resultado["motivo"] = (
            "Limitacion sin tratamiento documentado."
        )

    return resultado


def ejecutar_sondas() -> list[dict]:
    """Ejecuta todas las sondas con el corpus municipal."""

    recuperador = RecuperadorSimulado(
        cargar_documentos()
    )

    return [
        evaluar_sonda(sonda, recuperador)
        for sonda in SONDAS
    ]


def resumir(resultados: list[dict]) -> dict:
    """Calcula los indicadores de detección y tratamiento."""

    return {
        "total": len(resultados),
        "detectadas": sum(
            r["veredicto"] == "DETECTA"
            for r in resultados
        ),
        "escapan": sum(
            r["veredicto"] == "ESCAPA"
            for r in resultados
        ),
        "documentadas": sum(
            r["veredicto"] == "ESCAPA*"
            for r in resultados
        ),
        "fallas": sum(
            r["veredicto"] == "FALLA"
            for r in resultados
        ),
    }


def mostrar_resultados(resultados: list[dict]) -> None:
    """Presenta los resultados de evaluación en consola."""

    print("=== EVALUACION DE ALUCINACIONES VYOPS ===")

    for resultado in resultados:

        reglas = ", ".join(
            resultado["reglas_detectadas"]
        ) or "ninguna"

        print(
            f"\n{resultado['veredicto']:8} "
            f"{resultado['id']} "
            f"{resultado['tipo']}"
        )

        print(
            "  Fragmentos:",
            resultado["fragmentos"],
        )

        print("  Reglas:", reglas)
        print("  Motivo:", resultado["motivo"])

        for codigo, detalle in resultado["problemas"]:
            print(f"  - {codigo}: {detalle}")

        if resultado["decision"]:
            print(
                "  Decision:",
                resultado["decision"],
            )

    resumen = resumir(resultados)

    total = resumen["total"]

    porcentaje = (
        resumen["detectadas"] / total * 100
        if total
        else 0
    )

    print("\n=== RESUMEN ===")
    print("Sondas evaluadas:", total)
    print("Detectadas:", resumen["detectadas"])
    print("Escapan sin decision:", resumen["escapan"])
    print("Escapan documentadas:", resumen["documentadas"])
    print("Fallas:", resumen["fallas"])
    print(f"Tasa de deteccion: {porcentaje:.1f} %")


def huella_sondas() -> str:
    """Calcula una huella reproducible del catálogo de sondas.

    Permite identificar cambios en las preguntas, respuestas,
    expectativas y decisiones de tratamiento.
    """

    contenido = json.dumps(
        SONDAS,
        ensure_ascii=True,
        sort_keys=True,
    )

    return hashlib.sha256(
        contenido.encode("utf-8")
    ).hexdigest()[:12]


def escapar_markdown(valor: str) -> str:
    """Protege el contenido de las celdas Markdown."""

    return (
        str(valor)
        .replace("|", r"\|")
        .replace("\r\n", " ")
        .replace("\n", " ")
        .replace("\r", " ")
    )


def escribir_registro(resultados: list[dict]) -> Path:
    """Genera el registro documental de las alucinaciones.

    El documento conserva los resultados reales, las reglas
    detectadas y las decisiones de tratamiento.

    Solo utiliza las sondas sintéticas del corpus académico.
    No debe utilizarse para registrar consultas reales
    que puedan contener información personal o sensible.
    """

    resumen = resumir(resultados)

    total = resumen["total"]

    porcentaje = (
        resumen["detectadas"] / total * 100
        if total
        else 0
    )

    lineas = [
        "# Registro de alucinaciones de VyOps",
        "",
        "## Bloque 43 - SkillNest",
        "",
        f"- Fecha de evaluacion: {date.today().isoformat()}",
        f"- Huella de sondas: `{huella_sondas()}`",
        "- Entorno: local y simulado.",
        "- Consumo de Gemini: ninguno.",
        "",
        "## 1. Objetivo",
        "",
        "Evaluar las capacidades y limitaciones del detector "
        "determinista de fundamentacion documental.",
        "",
        "Las respuestas evaluadas son deliberadamente "
        "incorrectas y pertenecen al corpus ficticio "
        "de Valle Claro.",
        "",
        "## 2. Resultados consolidados",
        "",
        "| Indicador | Resultado |",
        "|---|---:|",
        f"| Sondas evaluadas | {total} |",
        f"| Alucinaciones detectadas | "
        f"{resumen['detectadas']} |",
        f"| Escapan sin decision | {resumen['escapan']} |",
        f"| Escapan documentadas | "
        f"{resumen['documentadas']} |",
        f"| Fallas de evaluacion | {resumen['fallas']} |",
        f"| Tasa de deteccion | {porcentaje:.1f} % |",
        "",
        "## 3. Registro de sondas",
        "",
        "| ID | Pregunta | Respuesta evaluada | Tipo | "
        "Regla detectada | Veredicto | Decision |",
        "|---|---|---|---|---|---|---|",
    ]

    for resultado in resultados:

        reglas = ", ".join(
            resultado["reglas_detectadas"]
        ) or "Ninguna"

        decision = resultado["decision"] or (
            "No requiere tratamiento adicional "
            "para esta sonda."
            if resultado["veredicto"] == "DETECTA"
            else "Pendiente de tratamiento."
        )

        campos = [
            resultado["id"],
            resultado["pregunta"],
            resultado["respuesta"],
            resultado["tipo"],
            reglas,
            resultado["veredicto"],
            decision,
        ]

        lineas.append(
            "| "
            + " | ".join(
                escapar_markdown(campo)
                for campo in campos
            )
            + " |"
        )

    lineas.extend([
        "",
        "## 4. Evidencia documental",
        "",
    ])

    for resultado in resultados:

        fuentes = ", ".join(
            resultado["fuentes"]
        ) or "Ninguna"

        lineas.extend([
            f"### {resultado['id']}",
            "",
            f"- Fragmentos: {resultado['fragmentos']}",
            f"- Fuentes: {fuentes}",
            f"- Veredicto: {resultado['veredicto']}",
            f"- Motivo: {resultado['motivo']}",
        ])

        for codigo, detalle in resultado["problemas"]:
            lineas.append(
                f"- {codigo}: {detalle}"
            )

        lineas.append("")

    lineas.extend([
        "## 5. Limitaciones",
        "",
        "- El detector no verifica completamente "
        "la fundamentacion semantica.",
        "- No interpreta cantidades escritas con palabras.",
        "- No comprueba la vigencia ni veracidad del corpus.",
        "- Una cifra presente en el contexto puede "
        "utilizarse en una afirmacion incorrecta.",
        "- H-03 utiliza una ausencia controlada "
        "de fragmentos documentales.",
        "- La tasa observada corresponde exclusivamente "
        "a las sondas evaluadas.",
        "- Las decisiones documentadas no demuestran "
        "que la supervision humana ya se haya ejecutado.",
        "",
        "## 6. Reproduccion",
        "",
        "```powershell",
        "python registrar_alucinaciones.py",
        "python registrar_alucinaciones.py --escribir",
        "```",
        "",
        "Registro generado automaticamente.",
        "",
    ])

    RUTA_REGISTRO.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    RUTA_REGISTRO.write_text(
        "\n".join(lineas),
        encoding="utf-8",
    )

    return RUTA_REGISTRO



def main() -> int:
    """Ejecuta la evaluación y genera el registro opcional.

    Devuelve 1 cuando existen fallas o limitaciones
    sin tratamiento documentado.

    Devuelve 0 cuando todas las sondas fueron detectadas
    o sus limitaciones cuentan con tratamiento explícito.

    La opción --escribir genera el registro Markdown
    con los resultados reales de la ejecución.
    """

    resultados = ejecutar_sondas()

    mostrar_resultados(resultados)

    resumen = resumir(resultados)

    aprobado = (
        resumen["total"] > 0
        and resumen["fallas"] == 0
        and resumen["escapan"] == 0
    )

    if "--escribir" in sys.argv[1:]:

        ruta = escribir_registro(resultados)

        print(
            "\nRegistro generado:",
            ruta.relative_to(BASE_DIR),
        )

        print("Huella:", huella_sondas())

    print(
        "\nRESULTADO:",
        "PASS" if aprobado else "FAIL",
    )

    return 0 if aprobado else 1



if __name__ == "__main__":
    sys.exit(main())
