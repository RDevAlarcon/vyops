"""Pruebas parciales de la generación de respuestas de VyOps.

Utiliza un modelo simulado para comprobar la invocación
y la extracción textual sin consumir Gemini.
"""

from unittest.mock import MagicMock

from registro_rag import (
    invocar_modelo,
    extraer_texto_respuesta,
)


def test_modelo_recibe_prompt():
    """MOD-01: transmite el prompt y conserva la respuesta."""

    modelo = MagicMock()
    respuesta = MagicMock()

    modelo.invoke.return_value = respuesta

    prompt = "¿Cuál es el horario municipal?"

    resultado = invocar_modelo(prompt, modelo)

    modelo.invoke.assert_called_once_with(prompt)

    assert resultado is respuesta


def test_extrae_contenido_textual():
    """MOD-02: extrae el texto e ignora otros bloques."""

    respuesta = MagicMock()

    respuesta.content_blocks = [
        {
            "type": "text",
            "text": "La atención comienza a las 08:30 [1].",
        },
        {
            "type": "reasoning",
            "reasoning": "Contenido no destinado al usuario.",
        },
        {
            "type": "text",
            "text": "Los viernes termina a las 13:00 [2].",
        },
    ]

    resultado = extraer_texto_respuesta(respuesta)

    assert resultado == (
        "La atención comienza a las 08:30 [1].\n"
        "Los viernes termina a las 13:00 [2]."
    )

    assert isinstance(resultado, str)


def test_conserva_marcador_abstencion():
    """MOD-03: conserva el marcador de falta de evidencia."""

    modelo = MagicMock()
    respuesta = MagicMock()

    respuesta.content_blocks = [
        {
            "type": "text",
            "text": "ABSTENCION_SIN_EVIDENCIA",
        },
    ]

    modelo.invoke.return_value = respuesta

    resultado = extraer_texto_respuesta(
        invocar_modelo("Consulta sin evidencia", modelo)
    )

    assert isinstance(resultado, str)
    assert resultado == "ABSTENCION_SIN_EVIDENCIA"

def test_contrato_respuesta_modelo():
    """MOD-04: verifica el contrato textual de la respuesta."""

    casos = [
        (
            [{"type": "text", "text": "Respuesta municipal."}],
            "Respuesta municipal.",
        ),
        (
            [
                {"type": "text", "text": "Primer fragmento."},
                {"type": "text", "text": "Segundo fragmento."},
            ],
            "Primer fragmento.\nSegundo fragmento.",
        ),
        (
            [{"type": "reasoning", "reasoning": "Contenido interno."}],
            "",
        ),
        (
            [],
            "",
        ),
    ]

    for bloques, esperado in casos:
        respuesta = MagicMock()
        respuesta.content_blocks = bloques

        resultado = extraer_texto_respuesta(respuesta)

        assert isinstance(resultado, str)
        assert resultado == esperado