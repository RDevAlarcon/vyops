"""Pruebas de normalización léxica del simulador E2E."""

import pytest
from langchain_core.documents import Document
from servidor_e2e import RecuperadorSimulado
from servidor_e2e import palabras
from recuperacion import construir_prompt
from servidor_e2e import generar_texto
from servidor_e2e import puntuacion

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

def test_pregunta_compuesta_responde_todas_las_partes():
    """Responde todas las partes respaldadas por el contexto."""
    documentos = [
        Document(
            page_content=(
                "Horario de atencion presencial: "
                "viernes de 08:30 a 13:00."
            ),
            metadata={"fuente": "horarios.md"},
        ),
        Document(
            page_content=(
                "El portal municipal esta disponible "
                "las 24 horas."
            ),
            metadata={"fuente": "horarios.md"},
        ),
    ]

    pregunta = (
        "¿Cuál es el horario de atención presencial "
        "los viernes y cuál es el horario del portal municipal?"
    )

    prompt = construir_prompt(pregunta, documentos)
    respuesta = generar_texto(prompt)

    assert "08:30" in respuesta
    assert "13:00" in respuesta
    assert "24 horas" in respuesta
    assert "[1]" in respuesta
    assert "[2]" in respuesta

def test_normalizacion_variantes_autorizacion():
    """Reconoce variantes morfologicas de autorizacion."""
    variantes = (
        "autoriza",
        "autorización",
        "autorizar",
        "autorizada",
        "autorizado",
    )

    for variante in variantes:
        assert palabras(variante) == {"autorizacion"}

def test_prioriza_responsable_en_preguntas_quien():
    """Prioriza fragmentos que identifican al responsable."""
    pregunta = "¿Quién autoriza una operación?"

    objetivo = (
        "Establecer el procedimiento para autorizar "
        "una operacion."
    )

    responsable = (
        "El funcionario competente autoriza "
        "la operacion."
    )

    assert puntuacion(
        pregunta, responsable
    ) > puntuacion(
        pregunta, objetivo
    )