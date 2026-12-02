"""Pruebas parciales de las guardias de contrato de VyOps."""

from unittest.mock import patch

import pytest
from langchain_core.documents import Document

from diagnostico import PREGUNTA, dependencias_simuladas
from registro_rag import ejecutar_rag_medido
from servicio.contratos import (
    ContratoIncumplido,
    Fragmento,
    exigir,
)


def test_acepta_documentos_validos():
    """La guardia acepta documentos que cumplen el contrato."""

    documentos = [
        Document(
            page_content="Horario de atención municipal.",
            metadata={"fuente": "horarios.md"},
        )
    ]

    exigir(
        list[Fragmento],
        documentos,
        "recuperar_documentos",
    )


def test_rechaza_estructura_incorrecta():
    """El incumplimiento identifica al componente responsable."""

    documentos = [
        {
            "fuente": "horarios.md",
            "contenido": "Horario municipal.",
        }
    ]

    with pytest.raises(
        ContratoIncumplido,
        match="recuperar_documentos",
    ):
        exigir(
            list[Fragmento],
            documentos,
            "recuperar_documentos",
        )


def test_error_no_expone_valores():
    """Los mensajes de contrato no revelan datos recibidos."""

    dato_reservado = "DATO_RESERVADO_PRUEBA_123"

    with pytest.raises(ContratoIncumplido) as error:
        exigir(
            str,
            {"respuesta": dato_reservado},
            "extraer_texto_respuesta",
        )

    mensaje = str(error.value)

    assert dato_reservado not in mensaje
    assert "extraer_texto_respuesta" in mensaje


def test_cadena_rechaza_recuperacion_incorrecta():
    """La cadena detecta el incumplimiento del recuperador."""

    with dependencias_simuladas():
        with patch(
            "registro_rag.recuperar_documentos",
            return_value=[
                {
                    "fuente": "horarios.md",
                    "contenido": "Horario municipal.",
                }
            ],
        ):
            with pytest.raises(
                ContratoIncumplido,
                match="recuperar_documentos",
            ):
                ejecutar_rag_medido(PREGUNTA)


def test_cadena_rechaza_respuesta_no_textual():
    """La cadena detecta una salida textual incorrecta."""

    with dependencias_simuladas():
        with patch(
            "registro_rag.extraer_texto_respuesta",
            return_value={"respuesta": "Texto incorrecto"},
        ):
            with pytest.raises(
                ContratoIncumplido,
                match="extraer_texto_respuesta",
            ):
                ejecutar_rag_medido(PREGUNTA)