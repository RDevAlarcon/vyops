"""Pruebas parciales del recuperador documental de VyOps.

Comprueba la recuperación y su contrato de salida sin
consultar Gemini ni acceder a un índice ChromaDB real.
"""

from unittest.mock import patch

import pytest
from langchain_core.documents import Document

from recuperacion import recuperar_documentos


@pytest.fixture
def documentos():
    """Proporciona fragmentos documentales simulados."""
    return [
        Document(
            page_content="La atención presencial comienza a las 08:30.",
            metadata={"fuente": "horarios.md"},
        ),
        Document(
            page_content="Los viernes la atención termina a las 13:00.",
            metadata={"fuente": "horarios.md"},
        ),
    ]


@pytest.fixture
def buscador(monkeypatch):
    """Sustituye las dependencias externas del recuperador."""

    monkeypatch.setenv(
        "GEMINI_API_KEY",
        "clave-ficticia-pruebas",
    )

    with (
        patch("recuperacion.load_dotenv"),
        patch("recuperacion.GoogleGenerativeAIEmbeddings"),
        patch("recuperacion.Chroma") as chroma,
    ):
        yield chroma.return_value.similarity_search


def test_recupera_documentos(buscador, documentos):
    """REC-01: devuelve los fragmentos encontrados."""

    buscador.return_value = documentos

    resultado = recuperar_documentos(
        "¿Cuál es el horario de atención?"
    )

    assert resultado == documentos
    assert len(resultado) == 2


def test_recuperacion_sin_coincidencias(buscador):
    """REC-02: devuelve una lista vacía sin coincidencias."""

    buscador.return_value = []

    resultado = recuperar_documentos(
        "Consulta sin coincidencias"
    )

    assert resultado == []


def test_respeta_limite_recuperacion(buscador, documentos):
    """REC-03: transmite el límite solicitado al buscador."""

    buscador.return_value = documentos[:1]

    pregunta = "¿Cuál es el horario municipal?"

    resultado = recuperar_documentos(pregunta, k=1)

    buscador.assert_called_once_with(pregunta, k=1)

    assert len(resultado) == 1


def test_contrato_documentos_recuperados(buscador, documentos):
    """REC-04: verifica la estructura de los fragmentos."""

    buscador.return_value = documentos

    resultado = recuperar_documentos(
        "¿Cuál es el horario de atención?"
    )

    assert isinstance(resultado, list)
    assert resultado

    for documento in resultado:
        assert isinstance(documento, Document)

        assert isinstance(documento.page_content, str)
        assert documento.page_content.strip()

        assert "fuente" in documento.metadata
        assert isinstance(documento.metadata["fuente"], str)
        assert documento.metadata["fuente"].strip()