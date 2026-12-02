"""Pruebas de integración parcial de la cadena RAG de VyOps.

Comprueba la comunicación entre los componentes reales
utilizando dependencias externas simuladas.
"""

from unittest.mock import MagicMock, patch

import pytest
from langchain_core.documents import Document

from recuperacion import (
    recuperar_documentos,
    construir_prompt,
)
from servicio_vyops_rag import ejecutar_consulta


@pytest.fixture
def documentos():
    """Proporciona fragmentos municipales controlados."""
    return [
        Document(
            page_content=(
                "Los viernes la atención presencial "
                "finaliza a las 13:00."
            ),
            metadata={
                "fuente": "atencion_ciudadana/canales_horarios.md"
            },
        ),
    ]


@pytest.fixture
def pregunta():
    """Proporciona una consulta documental."""
    return "¿A qué hora termina la atención los viernes?"


@pytest.fixture
def dependencias(monkeypatch, documentos):
    """Sustituye servicios externos sin reemplazar la cadena."""

    monkeypatch.setenv(
        "GEMINI_API_KEY",
        "clave-ficticia-pruebas",
    )

    respuesta = MagicMock()

    respuesta.content_blocks = [
        {
            "type": "text",
            "text": "La atención termina a las 13:00 [1].",
        },
    ]

    respuesta.usage_metadata = {
        "input_tokens": 100,
        "output_tokens": 20,
        "total_tokens": 120,
        "input_token_details": {
            "cache_read": 0,
        },
        "output_token_details": {
            "reasoning": 0,
        },
    }

    respuesta.response_metadata = {
        "model_name": "gemini-3.5-flash-lite",
    }

    with (
        patch("recuperacion.load_dotenv"),
        patch("registro_rag.load_dotenv"),
        patch("recuperacion.GoogleGenerativeAIEmbeddings"),
        patch("recuperacion.Chroma") as chroma,
        patch("registro_rag.ChatGoogleGenerativeAI") as modelo,
        patch("registro_rag.contar_tokens_embedding", return_value=10),
        patch("servicio_vyops_rag.verificar_indice") as indice,
    ):
        chroma.return_value.similarity_search.return_value = documentos

        modelo.return_value.invoke.return_value = respuesta

        indice.return_value = {
            "ids_unicos": True,
        }

        yield modelo.return_value


def test_recuperador_conecta_con_prompt(
    dependencias,
    pregunta,
    documentos,
):
    """CAD-01: el prompt recibe los documentos recuperados."""

    recuperados = recuperar_documentos(pregunta)

    prompt = construir_prompt(pregunta, recuperados)

    assert recuperados == documentos
    assert pregunta in prompt
    assert documentos[0].page_content in prompt
    assert documentos[0].metadata["fuente"] in prompt


def test_modelo_recibe_contexto_documental(
    dependencias,
    pregunta,
    documentos,
):
    """CAD-02: el modelo recibe el contexto recuperado."""

    ejecutar_consulta(pregunta)

    dependencias.invoke.assert_called_once()

    prompt = dependencias.invoke.call_args.args[0]

    assert isinstance(prompt, str)
    assert pregunta in prompt
    assert documentos[0].page_content in prompt


def test_cadena_completa(
    dependencias,
    pregunta,
    documentos,
):
    """CAD-03: ejecuta la cadena real con servicios simulados."""

    resultado = ejecutar_consulta(pregunta)

    assert resultado["respuesta"] == (
        "La atención termina a las 13:00 [1]."
    )

    assert resultado["estado"] == "respuesta_generada"

    assert resultado["fuentes"] == [
        documentos[0].metadata["fuente"],
    ]

    assert isinstance(resultado["trace_id"], str)
    assert resultado["trace_id"]

    assert resultado["validacion_citas"]["numeracion_valida"]