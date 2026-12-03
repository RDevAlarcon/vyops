"""Pruebas parciales de la capa de servicio de VyOps.

Comprueba la delegacion de consultas y el contrato
de respuesta sin ejecutar la cadena RAG real.
"""

from unittest.mock import patch

import pytest

from servicio.logica import responder
from servicio.respaldo import ModeloSimulado


@pytest.fixture
def resultado_rag():
    """Proporciona una respuesta documental simulada."""

    return {
        "trace_id": "trace-prueba",
        "respuesta": "La atencion termina a las 13:00 [1].",
        "fuentes": ["horarios.md"],
        "estado": "respuesta_generada",
    }


def test_responder_delega_consulta(resultado_rag):
    """LOG-01: transmite la pregunta y el modelo al servicio RAG."""

    pregunta = "Cual es el horario municipal?"
    modelo = ModeloSimulado()

    with (
        patch(
            "servicio.logica.elegir_modelo",
            return_value=modelo,
        ) as selector,
        patch(
            "servicio_vyops_rag.ejecutar_consulta",
            return_value=resultado_rag,
        ) as consulta,
    ):
        resultado = responder(pregunta)

        selector.assert_called_once_with()

        consulta.assert_called_once_with(
            pregunta,
            modelo=modelo,
        )

    assert resultado == resultado_rag


def test_responder_abstencion(resultado_rag):
    """LOG-02: conserva una abstencion sin fuentes."""

    resultado_rag["estado"] = "abstencion_segura"
    resultado_rag["respuesta"] = "Informacion insuficiente."
    resultado_rag["fuentes"] = []

    with patch(
        "servicio_vyops_rag.ejecutar_consulta",
        return_value=resultado_rag,
    ):
        resultado = responder("Consulta sin evidencia")

    assert resultado["estado"] == "abstencion_segura"
    assert resultado["fuentes"] == []
    assert resultado["respuesta"] == resultado_rag["respuesta"]


def test_contrato_responder(resultado_rag):
    """LOG-03: conserva exclusivamente los campos publicos."""

    for estado in ("respuesta_generada", "abstencion_segura"):
        entrada = {
            **resultado_rag,
            "estado": estado,
            "fuentes": (
                [] if estado == "abstencion_segura"
                else ["horarios.md"]
            ),
            "datos_internos": "contenido-no-publico",
        }

        with patch(
            "servicio_vyops_rag.ejecutar_consulta",
            return_value=entrada,
        ):
            resultado = responder("Consulta municipal")

        assert isinstance(resultado, dict)

        assert set(resultado) == {
            "trace_id",
            "respuesta",
            "fuentes",
            "estado",
        }

        assert isinstance(resultado["trace_id"], str)
        assert isinstance(resultado["respuesta"], str)
        assert isinstance(resultado["estado"], str)
        assert isinstance(resultado["fuentes"], list)

        assert all(
            isinstance(fuente, str)
            for fuente in resultado["fuentes"]
        )

        assert resultado["estado"] == estado
        assert resultado["fuentes"] == entrada["fuentes"]