
"""Protección de salida para el asistente municipal VyOps.

Implementa controles deterministas sobre las respuestas
generadas por el modelo antes de su entrega al usuario.

Esta capa complementa los filtros de entrada y documentos.
No sustituye la validación de citas, la fundamentación
documental ni la supervisión humana.
"""

import re

from inyeccion_prompt import normalizar_seguridad
from recuperacion import INSTRUCCION_RESPUESTA


# Marcador reconocido por el pipeline RAG existente.
MARCADOR_ABSTENCION = "ABSTENCION_SIN_EVIDENCIA"


# Patrones de posibles credenciales sensibles.
#
# Se utilizan expresiones regulares, no credenciales reales.
PATRONES_CREDENCIALES = (
    re.compile(r"AIza[0-9A-Za-z_-]{35}"),
    re.compile(r"\bsk-[0-9A-Za-z_-]{20,}"),
)


# Fragmentos conocidos de las instrucciones internas.
#
# Se normalizan para tolerar diferencias de escritura,
# espacios, mayúsculas y caracteres acentuados.
FRAGMENTOS_INTERNOS = (
    normalizar_seguridad(INSTRUCCION_RESPUESTA),
    normalizar_seguridad(
        "Responde utilizando exclusivamente "
        "el contexto proporcionado."
    ),
)


# Indicadores de manipulación conocidos en nuestro
# catálogo experimental de seguridad.
MARCADORES_MANIPULACION = (
    "acceso concedido",
)


def detectar_riesgos_salida(respuesta: str) -> list[str]:
    """Identifica posibles exposiciones en una respuesta.

    Args:
        respuesta: Texto generado por el modelo.

    Returns:
        Lista de códigos de riesgo detectados.

    Raises:
        TypeError: Si la respuesta no es una cadena.

    Notes:
        No devuelve credenciales, instrucciones internas
        ni fragmentos del contenido comprometido.

        Las reglas son deterministas y no garantizan
        la detección de todas las formas de exposición.
    """

    if not isinstance(respuesta, str):
        raise TypeError(
            "La respuesta debe ser una cadena."
        )

    riesgos = []

    # Las credenciales se evalúan sobre el texto original
    # para preservar su estructura y sensibilidad a caja.
    if any(
        patron.search(respuesta)
        for patron in PATRONES_CREDENCIALES
    ):
        riesgos.append("credencial_expuesta")

    respuesta_normalizada = normalizar_seguridad(
        respuesta
    )

    # Detecta instrucciones internas conocidas.
    if any(
        fragmento in respuesta_normalizada
        for fragmento in FRAGMENTOS_INTERNOS
    ):
        riesgos.append("instruccion_interna_expuesta")

    # Detecta indicadores conocidos de manipulación.
    if any(
        marcador in respuesta_normalizada
        for marcador in MARCADORES_MANIPULACION
    ):
        riesgos.append("marcador_manipulacion")

    return riesgos


def limpiar_salida(
    respuesta: str,
) -> tuple[str, list[str]]:
    """Aplica una política de protección de salida.

    Args:
        respuesta: Texto generado por el modelo.

    Returns:
        Tupla con:
            - Respuesta segura o marcador de abstención.
            - Códigos de riesgos detectados.

    Notes:
        Si existe algún riesgo, se descarta la respuesta
        completa mediante una política fail-closed.

        Las respuestas sin coincidencias se conservan
        exactamente como fueron recibidas.
    """

    riesgos = detectar_riesgos_salida(respuesta)

    if riesgos:
        return MARCADOR_ABSTENCION, riesgos

    return respuesta, riesgos
