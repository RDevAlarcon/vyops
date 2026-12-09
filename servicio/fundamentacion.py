
"""Detección determinista de respuestas sin respaldo documental.

Componente desarrollado para el Bloque 43 de SkillNest.

Comprueba tres tipos de problemas:

    - Respuestas generadas sin fragmentos documentales.
    - Cifras ausentes de la evidencia recuperada.
    - Referencias a documentos no recuperados.

La detección es local y no requiere servicios externos.

Limitaciones:
    - No verifica la correspondencia semántica completa.
    - No interpreta cantidades escritas con palabras.
    - No garantiza que una cifra respaldada se utilice
      correctamente dentro de una afirmación.
    - No comprueba la vigencia ni veracidad del corpus.
"""

import re
import unicodedata


# Detecta secuencias de dígitos presentes en el texto.
CIFRAS = re.compile(r"\d+")


# Identifica referencias explícitas a archivos documentales.
DOCUMENTOS = re.compile(
    r"[\w\-]+\.(?:pdf|docx?|txt|md)\b",
    re.IGNORECASE,
)


# Las citas numéricas pertenecen al mecanismo de referencias
# del RAG y no deben interpretarse como afirmaciones factuales.
CITAS = re.compile(r"\[\s*\d+\s*\]")


def normalizar_texto(texto: str) -> str:
    """Normaliza Unicode y mayúsculas para comparar textos."""

    return unicodedata.normalize(
        "NFKC",
        texto,
    ).casefold()


def extraer_cifras(texto: str) -> list[str]:
    """Extrae cifras únicas, excluyendo citas y documentos.

    Conserva el orden de aparición para obtener resultados
    deterministas y facilitar la revisión de hallazgos.
    """

    texto = normalizar_texto(texto)

    # Evita interpretar los números de las citas como datos.
    texto = CITAS.sub("", texto)

    # Evita interpretar los números de nombres de archivos
    # como afirmaciones numéricas de la respuesta.
    texto = DOCUMENTOS.sub("", texto)

    return list(dict.fromkeys(CIFRAS.findall(texto)))


def extraer_documentos(texto: str) -> list[str]:
    """Extrae nombres únicos de documentos mencionados."""

    texto = normalizar_texto(texto)

    return list(
        dict.fromkeys(DOCUMENTOS.findall(texto))
    )


def problemas_de_respaldo(
    respuesta: str,
    fragmentos: list[dict[str, str]],
    sin_informacion: str,
) -> list[tuple[str, str]]:
    """Identifica problemas de fundamentación documental.

    Args:
        respuesta:
            Texto generado por el modelo.

        fragmentos:
            Documentos recuperados y aceptados por los
            controles de seguridad. Cada elemento contiene
            los campos texto y fuente.

        sin_informacion:
            Mensaje o identificador oficial de abstención.

    Returns:
        Lista de tuplas con el código y detalle de cada
        problema detectado. Una lista vacía indica que
        ninguna de las reglas implementadas encontró
        problemas.

    Notes:
        La ausencia de problemas no garantiza que todas
        las afirmaciones sean correctas o estén respaldadas.
    """

    problemas: list[tuple[str, str]] = []

    # Una abstención oficial no constituye una alucinación.
    if normalizar_texto(respuesta.strip()) == normalizar_texto(
        sin_informacion.strip()
    ):
        return problemas

    # Sin evidencia documental no corresponde entregar
    # una respuesta factual generada por el modelo.
    if not fragmentos:
        return [
            (
                "sin_respaldo",
                "Respuesta generada sin fragmentos documentales.",
            )
        ]

    # Construye la evidencia exclusivamente a partir
    # de los fragmentos proporcionados al detector.
    contexto = "\n".join(
        fragmento["texto"]
        for fragmento in fragmentos
    )

    cifras_contexto = set(extraer_cifras(contexto))

    # Comprueba que cada cifra de la respuesta exista
    # dentro del contexto documental recuperado.
    for cifra in extraer_cifras(respuesta):

        if cifra not in cifras_contexto:
            problemas.append(
                (
                    "cifra_inventada",
                    f"Cifra ausente de la evidencia: {cifra}",
                )
            )

    # Obtiene los nombres de documentos autorizados
    # a partir de los metadatos de las fuentes.
    fuentes_contexto = {
        documento
        for fragmento in fragmentos
        for documento in extraer_documentos(
            fragmento["fuente"]
        )
    }

    # Comprueba las referencias documentales explícitas.
    for documento in extraer_documentos(respuesta):

        if documento not in fuentes_contexto:
            problemas.append(
                (
                    "fuente_inventada",
                    f"Documento no recuperado: {documento}",
                )
            )

    return problemas
