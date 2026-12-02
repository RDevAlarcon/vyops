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


@pytest.mark.parametrize("limite", [1, 2, 3])
def test_respeta_limite_recuperacion(buscador, documentos, limite):
    """REC-03: transmite distintos límites solicitados al buscador."""

    buscador.return_value = documentos[:limite]

    pregunta = "¿Cuál es el horario municipal?"

    resultado = recuperar_documentos(pregunta, k=limite)

    buscador.assert_called_once_with(pregunta, k=limite)

    assert resultado == documentos[:limite]


def test_contrato_documentos_recuperados(buscador, documentos):
    """REC-04: verifica el contrato con y sin coincidencias."""

    for fragmentos in (documentos, documentos[:1], []):
        buscador.return_value = fragmentos

        resultado = recuperar_documentos(
            "Consulta documental municipal"
        )

        assert isinstance(resultado, list)

        for documento in resultado:
            assert isinstance(documento, Document)

            assert isinstance(documento.page_content, str)
            assert documento.page_content.strip()

            assert isinstance(documento.metadata, dict)
            assert "fuente" in documento.metadata

            assert isinstance(documento.metadata["fuente"], str)
            assert documento.metadata["fuente"].strip()