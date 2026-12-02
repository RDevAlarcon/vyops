"""Pruebas de normalización léxica del simulador E2E."""

import pytest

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