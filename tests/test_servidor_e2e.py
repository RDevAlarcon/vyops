"""Pruebas de normalización léxica del simulador E2E."""

import pytest
from langchain_core.documents import Document
from servidor_e2e import RecuperadorSimulado
from servidor_e2e import palabras


@pytest.mark.parametrize(
    "texto, esperado",
    [
        ("cancelación", {"cancelacion"}),
        ("categorías", {"categorias"}),
        ("ATENCIÓN", {"atencion"}),
        ("¿Cuál es la atención?", {"atencion"}),
    ],
)
def test_normalizacion_lexica(texto, esperado):
    """Comprueba la equivalencia de términos con y sin tildes."""
    assert palabras(texto) == esperado

def test_recuperacion_excluye_fragmentos_de_baja_relevancia():
    """Excluye fragmentos cuya relevancia relativa es insuficiente."""
    documentos = [
        Document(
            page_content="Horario atencion presencial viernes",
            metadata={"fuente": "principal.md"},
        ),
        Document(
            page_content="Horario atencion presencial",
            metadata={"fuente": "complementaria.md"},
        ),
        Document(
            page_content="Horario atencion",
            metadata={"fuente": "secundaria.md"},
        ),
        Document(
            page_content="Requisitos permisos municipales",
            metadata={"fuente": "irrelevante.md"},
        ),
    ]

    recuperador = RecuperadorSimulado(documentos)

    resultado = recuperador.similarity_search(
        "Horario atencion presencial viernes",
        k=5,
    )

    assert [
        documento.metadata["fuente"]
        for documento in resultado
    ] == [
        "principal.md",
        "complementaria.md",
    ]