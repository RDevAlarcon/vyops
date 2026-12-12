"""Pruebas parciales del empaquetador de respuestas de VyOps.

Comprueba la preparación de la respuesta pública,
las fuentes documentales y el contrato de salida.
"""

import pytest

from servicio_vyops_rag import empaquetar_respuesta


@pytest.fixture
def resultado_rag():
    """Proporciona un resultado documental controlado."""
    return {
        "trace_id": "trace-prueba",
        "respuesta": "La atención comienza a las 08:30 [1].",
        "fuentes": ["horarios.md", "atencion.md"],
        "estado": "respuesta_generada",
        "validacion_citas": {
            "numeracion_valida": True,
        },
    }


def test_empaqueta_respuesta_y_fuentes(resultado_rag):
    """EMP-01: conserva la respuesta y sus fuentes."""

    resultado = empaquetar_respuesta(resultado_rag)

    assert resultado["respuesta"] == resultado_rag["respuesta"]
    assert resultado["trace_id"] == resultado_rag["trace_id"]
    assert resultado["estado"] == "respuesta_generada"

    assert resultado["fuentes"] == ["horarios.md"]


def test_elimina_fuentes_duplicadas(resultado_rag):
    """EMP-02: elimina duplicados y ajusta las citas."""

    resultado_rag["respuesta"] = "Horario [3], atencion [2], horario [1]."
    resultado_rag["fuentes"] = [
        "horarios.md",
        "atencion.md",
        "horarios.md",
    ]

    resultado = empaquetar_respuesta(resultado_rag)

    assert resultado["fuentes"] == ["horarios.md", "atencion.md"]
    assert resultado["respuesta"] == "Horario [1], atencion [2], horario [1]."


def test_abstencion_sin_fuentes(resultado_rag):
    """EMP-03: no entrega fuentes durante una abstención."""

    resultado_rag["estado"] = "abstencion_segura"
    resultado_rag["respuesta"] = (
        "No dispongo de información suficiente."
    )

    resultado = empaquetar_respuesta(resultado_rag)

    assert resultado["fuentes"] == []
    assert resultado["estado"] == "abstencion_segura"
    assert resultado["respuesta"] == resultado_rag["respuesta"]


def test_contrato_empaquetado(resultado_rag):
    """EMP-04: verifica campos y tipos en ambas variantes."""

    for estado in ("respuesta_generada", "abstencion_segura"):
        entrada = {
            **resultado_rag,
            "estado": estado,
        }

        resultado = empaquetar_respuesta(entrada)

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

        if estado == "abstencion_segura":
            assert resultado["fuentes"] == []

def test_rechaza_cita_fuera_de_rango(resultado_rag):
    """EMP-05: rechaza referencias inexistentes."""
    resultado_rag["respuesta"] = "Horario [9]."

    with pytest.raises(RuntimeError, match="fuera de rango"):
        empaquetar_respuesta(resultado_rag)


def test_rechaza_respuesta_sin_citas(resultado_rag):
    """EMP-06: exige citas en respuestas documentales."""
    resultado_rag["respuesta"] = "Horario de atencion."

    with pytest.raises(RuntimeError, match="sin citas"):
        empaquetar_respuesta(resultado_rag)


def test_rechaza_validacion_incorrecta(resultado_rag):
    """EMP-07: respeta la validacion previa del pipeline."""
    resultado_rag["validacion_citas"]["numeracion_valida"] = False

    with pytest.raises(RuntimeError, match="citas invalidas"):
        empaquetar_respuesta(resultado_rag)
