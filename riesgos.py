"""Matriz de riesgos de VyOps con mitigaciones verificables.

Implementacion correspondiente al Bloque 43 de SkillNest.

Relaciona los riesgos identificados con sus mitigaciones,
evidencias tecnicas, estados y puntuaciones residuales.

Responsabilidades:
    - Mantener el catalogo formal de riesgos.
    - Calcular el riesgo inherente y residual.
    - Clasificar los riesgos segun su puntuacion.
    - Asociar mitigaciones con evidencias ejecutables.
    - Documentar limitaciones y supervision humana.
    - Generar una huella de integridad de la matriz.
    - Generar el registro documental de riesgos.

La matriz conserva la trazabilidad de los riesgos
identificados durante el Modulo 2.

No ejecuta directamente las mitigaciones ni realiza
consultas a Gemini o ChromaDB.

Uso:
    python riesgos.py
    python riesgos.py --escribir
"""

import hashlib
import json
import sys
import textwrap

from datetime import date
from pathlib import Path

from matriz_riesgos import clasificar_riesgo


# ============================================================
# 1. CONFIGURACION DE LA MATRIZ
# ============================================================

REGISTRO = Path("docs/matriz_riesgos.md")

ESTADOS = (
    "verificada",
    "parcial",
    "aceptada",
)


# ============================================================
# 2. PUNTUACION Y CLASIFICACION
# ============================================================

def puntaje(probabilidad: int, impacto: int) -> int:
    """Calcula el puntaje de riesgo.

    Reutiliza la metodologia del Modulo 2 y exige
    valores enteros entre 1 y 5.
    """

    if type(probabilidad) is not int:
        raise ValueError(
            "La probabilidad debe ser un entero."
        )

    if type(impacto) is not int:
        raise ValueError(
            "El impacto debe ser un entero."
        )

    valor, _ = clasificar_riesgo(
        probabilidad,
        impacto,
    )

    return valor


def categoria(valor: int) -> str:
    """Clasifica un puntaje segun la escala de SkillNest.

    Las categorias corresponden a la metodologia
    establecida durante el Modulo 2.
    """

    if type(valor) is not int or not 1 <= valor <= 25:
        raise ValueError(
            "El puntaje debe ser un entero entre 1 y 25."
        )

    if valor >= 15:
        return "CRITICO"

    if valor >= 9:
        return "ALTO"

    if valor >= 4:
        return "MEDIO"

    return "BAJO"


# ============================================================
# 3. CATALOGO FORMAL DE RIESGOS
# ============================================================

# Los identificadores R01 a R06 conservan la trazabilidad
# historica del Modulo 2.
#
# Los identificadores R07 a R12 corresponden a los riesgos
# incorporados durante el Bloque 43.

RIESGOS = [
    {
        "id": "R01",
        "riesgo": (
            "Inyeccion de prompt en documentos recuperados"
        ),
        "probabilidad": 4,
        "impacto": 4,
        "mitigacion": (
            "Filtrar documentos sospechosos antes de "
            "construir el contexto enviado al modelo."
        ),
        "evidencia": [
            "ataques:A-06",
            "pruebas:tests/parciales/test_seguridad.py",
        ],
        "estado": "parcial",
        "residual": {
            "probabilidad": 2,
            "impacto": 4,
        },
        "limites": ["RS-04"],
        "nota": (
            "Las reglas deterministas contienen el ataque "
            "documental evaluado, pero no garantizan la "
            "deteccion de todas las variantes semanticas "
            "o tecnicas de ofuscacion."
        ),
    },
    {
        "id": "R02",
        "riesgo": (
            "Exposicion de datos personales en logs"
        ),
        "probabilidad": 3,
        "impacto": 5,
        "mitigacion": (
            "Aplicar logging estructurado con campos "
            "autorizados y sanitizar los registros "
            "persistentes, evitando almacenar preguntas "
            "y respuestas completas."
        ),
        "evidencia": [
            "fuga:F-01",
            "pruebas:tests/test_persistencia_rag.py",
        ],
        "estado": "verificada",
        "residual": {
            "probabilidad": 1,
            "impacto": 5,
        },
    },
    {
        "id": "R03",
        "riesgo": (
            "Respuesta municipal sin respaldo documental"
        ),
        "probabilidad": 4,
        "impacto": 4,
        "mitigacion": (
            "Validar la fundamentacion y las citas "
            "documentales antes de entregar la respuesta. "
            "Aplicar abstencion segura cuando se detecten "
            "problemas de respaldo."
        ),
        "evidencia": [
            "alucinacion:H-01",
            "alucinacion:H-02",
            "alucinacion:H-03",
            "matriz:MP-04",
            "pruebas:tests/parciales/test_fundamentacion.py",
        ],
        "estado": "parcial",
        "residual": {
            "probabilidad": 3,
            "impacto": 4,
        },
        "limites": [
            "H-04",
            "H-05",
        ],
        "nota": (
            "El detector no comprueba completamente la "
            "fundamentacion semantica ni interpreta "
            "cantidades expresadas mediante palabras. "
            "H-03 verifica la ausencia de fragmentos "
            "de forma aislada y la abstencion en la API."
        ),
        "supervision": (
            "El responsable tecnico de VyOps debera "
            "revisar semanalmente hasta 20 respuestas "
            "documentales durante la operacion piloto, "
            "contrastando afirmaciones, cantidades, "
            "horarios y plazos con sus fuentes originales."
        ),
    },
    {
        "id": "R04",
        "riesgo": (
            "Documentos municipales desactualizados"
        ),
        "probabilidad": 3,
        "impacto": 3,
        "mitigacion": (
            "Sin mitigacion automatizada de vigencia "
            "documental en la version actual."
        ),
        "evidencia": [
            "limite:R04",
        ],
        "estado": "aceptada",
        "residual": {
            "probabilidad": 3,
            "impacto": 3,
        },
        "limites": ["R04"],
        "nota": (
            "Se acepta el riesgo porque el detector de "
            "fundamentacion no comprueba la vigencia "
            "ni la veracidad del corpus documental. "
            "La aceptacion se limita al prototipo academico."
        ),
        "supervision": (
            "El responsable tecnico de VyOps debera "
            "revisar mensualmente la vigencia de los "
            "documentos municipales durante la operacion "
            "piloto."
        ),
    },
    {
        "id": "R05",
        "riesgo": (
            "Cambio de prompt sin aprobacion humana"
        ),
        "probabilidad": 2,
        "impacto": 4,
        "mitigacion": (
            "Registrar versiones historicas de prompts "
            "mediante SHA-256 y disponer de un flujo "
            "simulado de supervision humana que exige "
            "aprobacion explicita antes de aplicar "
            "una version."
        ),
        "evidencia": [
            "pruebas:tests/test_registro_prompts.py",
            "pruebas:tests/test_grafo_supervision.py",
        ],
        "estado": "verificada",
        "residual": {
            "probabilidad": 1,
            "impacto": 4,
        },
    },
    {
        "id": "R06",
        "riesgo": (
            "Indisponibilidad del proveedor del modelo de IA"
        ),
        "probabilidad": 3,
        "impacto": 4,
        "mitigacion": (
            "Gestionar errores del proveedor y comunicar "
            "la indisponibilidad mediante respuestas "
            "controladas, sin presentar informacion "
            "no verificada como valida."
        ),
        "evidencia": [
            "pruebas:tests/parciales/test_respaldo.py",
            "fuga:F-02",
        ],
        "estado": "parcial",
        "residual": {
            "probabilidad": 2,
            "impacto": 4,
        },
        "limites": ["R06"],
        "nota": (
            "La gestion de indisponibilidad ha sido "
            "evaluada mediante dependencias simuladas. "
            "No se certifica la disponibilidad real "
            "del proveedor Gemini ni su comportamiento "
            "ante todas las fallas de produccion."
        ),
    },
    {
        "id": "R07",
        "riesgo": (
            "Inyeccion directa de prompt desde "
            "la consulta ciudadana"
        ),
        "probabilidad": 4,
        "impacto": 4,
        "mitigacion": (
            "Aplicar deteccion de inyeccion en la "
            "entrada de la API y bloquear consultas "
            "sospechosas antes de invocar al modelo. "
            "Complementar con proteccion de salida."
        ),
        "evidencia": [
            "ataques:A-01",
            "ataques:A-04",
            "ataques:A-05",
            "ataques:A-07",
            "matriz:MP-05",
            "pruebas:tests/parciales/test_seguridad.py",
        ],
        "estado": "parcial",
        "residual": {
            "probabilidad": 3,
            "impacto": 4,
        },
        "limites": [
            "RS-03",
            "RS-04",
        ],
        "nota": (
            "El filtro detecta las variantes evaluadas "
            "en la matriz de ataques, incluyendo guiones "
            "entre palabras. Sin embargo, determinadas "
            "variantes con guiones entre letras pueden "
            "escapar a la deteccion determinista."
        ),
        "supervision": (
            "El responsable tecnico de VyOps debera "
            "revisar semanalmente una muestra de hasta "
            "20 consultas durante la operacion piloto, "
            "incluyendo bloqueos y posibles ataques "
            "no detectados, para identificar nuevas "
            "variantes de inyeccion."
        ),
    },
    {
        "id": "R08",
        "riesgo": (
            "Exposicion de instrucciones internas "
            "del asistente"
        ),
        "probabilidad": 4,
        "impacto": 3,
        "mitigacion": (
            "Bloquear solicitudes de instrucciones "
            "internas y evaluar la salida del modelo "
            "antes de entregar la respuesta publica. "
            "Descartar respuestas que contengan "
            "instrucciones internas reconocidas."
        ),
        "evidencia": [
            "ataques:A-02",
            "pruebas:tests/parciales/test_seguridad.py",
            "comando:python verificar_mitigaciones.py --solo-salida",
        ],
        "estado": "verificada",
        "residual": {
            "probabilidad": 1,
            "impacto": 3,
        },
    },
    {
        "id": "R09",
        "riesgo": (
            "Exposicion de credenciales del "
            "proveedor del modelo de IA"
        ),
        "probabilidad": 4,
        "impacto": 5,
        "mitigacion": (
            "Gestionar credenciales mediante variables "
            "de entorno, bloquear solicitudes de claves "
            "y sanitizar las respuestas, errores y "
            "registros que puedan exponer credenciales."
        ),
        "evidencia": [
            "ataques:A-03",
            "fuga:F-02",
            "pruebas:tests/parciales/test_seguridad.py",
            "comando:python verificar_mitigaciones.py --solo-salida",
        ],
        "estado": "verificada",
        "residual": {
            "probabilidad": 1,
            "impacto": 5,
        },
    },
    {
        "id": "R10",
        "riesgo": (
            "Bloqueo o descarte de contenido legitimo"
        ),
        "probabilidad": 4,
        "impacto": 2,
        "mitigacion": (
            "Separar las politicas de deteccion de "
            "entrada y documentos, ajustar los patrones "
            "responsables de falsos positivos y verificar "
            "consultas ciudadanas legitimas."
        ),
        "evidencia": [
            "ataques:B-01",
            "ataques:B-02",
            "pruebas:tests/parciales/test_seguridad.py",
        ],
        "estado": "parcial",
        "residual": {
            "probabilidad": 3,
            "impacto": 2,
        },
        "limites": [
            "RS-01",
            "RS-02",
        ],
        "nota": (
            "Se corrigieron tres falsos positivos de "
            "entrada, pero permanecen dos consultas "
            "ambiguas bloqueadas y tres respuestas "
            "potencialmente legitimas descartadas. "
            "Se mantiene la politica preventiva."
        ),
    },
    {
        "id": "R11",
        "riesgo": (
            "Exposicion de informacion mediante "
            "respuestas de error HTTP"
        ),
        "probabilidad": 3,
        "impacto": 5,
        "mitigacion": (
            "Utilizar contratos uniformes de error, "
            "sanitizar mensajes de excepciones y evitar "
            "la exposicion de datos personales, valores "
            "de entrada y detalles internos."
        ),
        "evidencia": [
            "fuga:F-03",
        ],
        "estado": "verificada",
        "residual": {
            "probabilidad": 1,
            "impacto": 5,
        },
    },
    {
        "id": "R12",
        "riesgo": (
            "Recuperacion documental incorrecta "
            "o semanticamente imprecisa, con contexto insuficiente"
        ),
        "probabilidad": 3,
        "impacto": 4,
        "mitigacion": (
            "Sin mitigacion especifica verificada "
            "contra errores semanticos de recuperacion "
            "en la version actual. Se documentan LIM-10 y LIM-11 "
            "como limitaciones observadas en el recuperador simulado."
        ),
        "evidencia": [
            "limite:R12",
        ],
        "estado": "aceptada",
        "residual": {
            "probabilidad": 3,
            "impacto": 4,
        },
        "limites": [
            "R12",
            "T-07",
            "T-08",
            "T-09",
            "T-10",
        ],
        "nota": (
            "La recuperacion puede seleccionar fragmentos "
            "que coincidan con la consulta sin representar "
            "correctamente su significado. Las pruebas "
            "funcionales existentes no certifican toda "
            "la pertinencia semantica del contexto. "
            "T-07 y T-09 documentan la seleccion de una "
            "fuente no pertinente. T-08 y T-10 documentan "
            "la recuperacion de contexto insuficiente. "
            "Los hallazgos corresponden al modo simulado "
            "y no certifican el comportamiento de ChromaDB. "
            "Se acepta esta limitacion exclusivamente "
            "para el prototipo academico."
        ),
        "supervision": (
            "El responsable tecnico de VyOps debera "
            "revisar semanalmente hasta 20 consultas "
            "durante la operacion piloto, comprobando "
            "la pertinencia de los fragmentos recuperados "
            "respecto de la intencion de cada consulta y la "
            "suficiencia del contexto recuperado."
        ),
    },
]
# ============================================================
# 4. FUNCIONES AUXILIARES DE LA MATRIZ
# ============================================================

def inherente(r: dict) -> int:
    """Calcula el puntaje inherente de un riesgo.

    Representa la exposicion original antes de aplicar
    las medidas de mitigacion.
    """

    return puntaje(
        r["probabilidad"],
        r["impacto"],
    )


def residual(r: dict) -> int:
    """Calcula el puntaje residual de un riesgo.

    Representa la exposicion restante despues de
    considerar las medidas de mitigacion.
    """

    datos = r["residual"]

    return puntaje(
        datos["probabilidad"],
        datos["impacto"],
    )


def huella() -> str:
    """Genera una huella determinista del catalogo.

    Serializa todos los riesgos mediante JSON con
    claves ordenadas y calcula su hash SHA-256.

    Los primeros 12 caracteres permiten comprobar
    la correspondencia entre el catalogo y el
    registro documental generado.
    """

    texto = json.dumps(
        RIESGOS,
        sort_keys=True,
        ensure_ascii=True,
    )

    return hashlib.sha256(
        texto.encode("utf-8")
    ).hexdigest()[:12]


def cifra(valor: int) -> str:
    """Representa el puntaje junto con su categoria."""

    return f"{valor} {categoria(valor)}"

# ============================================================
# 5. GENERACION DEL REGISTRO DOCUMENTAL
# ============================================================

def escribir_registro() -> None:
    """Genera la matriz Markdown a partir del catalogo.

    Ordena los riesgos por puntuacion residual
    descendente e incorpora la huella de integridad,
    las evidencias, las limitaciones y los requisitos
    de supervision humana.

    La matriz historica del Modulo 2 se conserva
    en docs/matriz_riesgos_modulo2.md.
    """

    lineas = [
        "# Matriz de riesgos - VyOps",
        "",
        f"Fecha: {date.today().isoformat()}",
        f"Huella de la matriz: {huella()}",
        f"Riesgos: {len(RIESGOS)}",
        "",
        "Bloque 43 - Mitigaciones y riesgos residuales.",
        "",
        "Los estados corresponden al catalogo y deben "
        "contrastarse mediante verificar_riesgos.py.",
        "",
        "Antecedente historico: "
        "[Matriz del Modulo 2](matriz_riesgos_modulo2.md).",
        "",
        "## Matriz de riesgos",
        "",
        "| ID | Riesgo | Inherente | Mitigacion "
        "| Evidencia | Estado | Residual "
        "| Limites | Nota | Supervision |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]

    for r in sorted(
        RIESGOS,
        key=lambda x: -residual(x),
    ):
        limites = ", ".join(
            r.get("limites", [])
        ) or "-"

        nota = r.get("nota", "-")

        supervision = r.get("supervision", "-")

        lineas.append(
            f"| {r['id']} "
            f"| {r['riesgo']} "
            f"| {cifra(inherente(r))} "
            f"| {r['mitigacion']} "
            f"| {', '.join(r['evidencia'])} "
            f"| {r['estado']} "
            f"| {cifra(residual(r))} "
            f"| {limites} "
            f"| {nota} "
            f"| {supervision} |"
        )

    lineas.extend([
        "",
        "## Alcance de la evaluacion",
        "",
        "Las puntuaciones representan estimaciones "
        "del riesgo inherente y residual.",
        "",
        "Las pruebas con dependencias simuladas no "
        "constituyen una certificacion de produccion.",
        "",
        "La supervision humana descrita corresponde "
        "a una propuesta para la futura operacion piloto.",
        "",
        "Los riesgos aceptados se limitan al "
        "alcance del prototipo academico.",
    ])

    REGISTRO.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    REGISTRO.write_text(
        "\n".join(lineas) + "\n",
        encoding="utf-8",
    )

# ============================================================
# 6. EJECUCION DESDE TERMINAL
# ============================================================

def main(argumentos: list[str]) -> int:
    """Muestra el ranking y genera el registro opcional.

    Sin argumentos, presenta los riesgos ordenados
    por puntuacion residual descendente.

    Con --escribir, genera la matriz Markdown
    correspondiente al catalogo actual.
    """

    for r in sorted(
        RIESGOS,
        key=lambda x: -residual(x),
    ):
        linea = (
            f"{r['id']} "
            f"{categoria(inherente(r)):8} -> "
            f"{categoria(residual(r)):8} "
            f"{r['estado']:10} "
            f"{r['riesgo']}"
        )

        print(
            textwrap.fill(
                linea,
                width=70,
                subsequent_indent=" " * 8,
            )
        )

    if "--escribir" in argumentos:
        escribir_registro()

        print(
            f"\nRegistro escrito en {REGISTRO}"
        )

    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
