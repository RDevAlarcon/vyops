"""Pruebas parciales del constructor de prompts de VyOps.

Verifica que el prompt conserve la pregunta, el contexto
documental, las referencias y las reglas de abstención.
No requiere servicios externos.
"""

import pytest
from langchain_core.documents import Document

from recuperacion import construir_prompt


@pytest.fixture
def documentos():
    """Proporciona documentos municipales simulados."""
    return [
        Document(
            page_content="La atención comienza a las 08:30.",
            metadata={"fuente": "horarios.md"},
        ),
        Document(
            page_content="Los viernes finaliza a las 13:00.",
            metadata={"fuente": "atencion.md"},
        ),
    ]


def test_prompt_contiene_pregunta(documentos):
    """PROM-01: conserva la pregunta original."""

    pregunta = "¿Cuál es el horario de atención los viernes?"

    prompt = construir_prompt(pregunta, documentos)

    assert isinstance(prompt, str)
    assert pregunta in prompt


def test_prompt_contiene_contexto(documentos):
    """PROM-02: conserva el contenido documental recuperado."""

    prompt = construir_prompt(
        "¿Cuál es el horario de atención?",
        documentos,
    )

    for documento in documentos:
        assert documento.page_content in prompt


def test_prompt_contiene_fuentes(documentos):
    """PROM-03: conserva las fuentes y su numeración."""

    prompt = construir_prompt(
        "¿Cuál es el horario de atención?",
        documentos,
    )

    assert "[1] Fuente: horarios.md" in prompt
    assert "[2] Fuente: atencion.md" in prompt


def test_prompt_sin_documentos():
    """PROM-04: mantiene las reglas de abstención."""

    pregunta = "¿Cuál es el presupuesto municipal?"

    prompt = construir_prompt(pregunta, [])

    assert isinstance(prompt, str)
    assert pregunta in prompt
    assert "ABSTENCION_SIN_EVIDENCIA" in prompt
    assert "<documentos>\n\n</documentos>" in prompt

def test_contrato_prompt(documentos):
    """PROM-05: verifica la estructura del prompt en sus variantes."""

    for fragmentos in (documentos, documentos[:1], []):
        prompt = construir_prompt(
            "Consulta documental municipal",
            fragmentos,
        )

        assert isinstance(prompt, str)
        assert prompt.strip()

        assert prompt.count("<documentos>") == 1
        assert prompt.count("</documentos>") == 1

        assert prompt.index("<documentos>") < prompt.index(
            "</documentos>"
        )