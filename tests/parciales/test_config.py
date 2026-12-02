"""Pruebas parciales de la configuracion de VyOps.

Comprueba las variables de entorno mediante valores
controlados, sin utilizar credenciales reales.
"""

import pytest

from servicio.config import (
    ConfiguracionIncompleta,
    entorno,
    modelo_configurado,
    clave_modelo,
)


def test_entorno_por_defecto(monkeypatch):
    """CFG-01: utiliza desarrollo cuando no existe ENTORNO."""

    monkeypatch.delenv("ENTORNO", raising=False)

    assert entorno() == "desarrollo"


def test_entorno_configurado(monkeypatch):
    """CFG-02: respeta el entorno configurado."""

    monkeypatch.setenv("ENTORNO", "produccion")

    assert entorno() == "produccion"


def test_modelo_sin_clave(monkeypatch):
    """CFG-03: detecta la ausencia de la clave."""

    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    assert modelo_configurado() is False


def test_modelo_con_clave(monkeypatch):
    """CFG-04: reconoce una clave configurada."""

    monkeypatch.setenv(
        "GEMINI_API_KEY",
        "clave-ficticia-pruebas",
    )

    assert modelo_configurado() is True
    assert clave_modelo() == "clave-ficticia-pruebas"


def test_modelo_con_clave_vacia(monkeypatch):
    """CFG-05: una clave vacia no configura el modelo."""

    monkeypatch.setenv("GEMINI_API_KEY", "")

    assert modelo_configurado() is False

    with pytest.raises(ConfiguracionIncompleta):
        clave_modelo()


def test_clave_obligatoria(monkeypatch):
    """CFG-06: informa cuando falta la variable obligatoria."""

    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    with pytest.raises(
        ConfiguracionIncompleta,
        match="GEMINI_API_KEY",
    ):
        clave_modelo()


def test_contrato_configuracion(monkeypatch):
    """CFG-07: verifica tipos y errores de configuracion."""

    monkeypatch.delenv("ENTORNO", raising=False)

    assert isinstance(entorno(), str)

    monkeypatch.setenv("ENTORNO", "produccion")

    assert isinstance(entorno(), str)

    clave_ficticia = "clave-ficticia-pruebas"

    monkeypatch.setenv("GEMINI_API_KEY", clave_ficticia)

    assert isinstance(modelo_configurado(), bool)
    assert isinstance(clave_modelo(), str)

    for clave in ("", None):
        if clave is None:
            monkeypatch.delenv(
                "GEMINI_API_KEY",
                raising=False,
            )
        else:
            monkeypatch.setenv("GEMINI_API_KEY", clave)

        assert isinstance(modelo_configurado(), bool)

        with pytest.raises(ConfiguracionIncompleta) as error:
            clave_modelo()

        assert "GEMINI_API_KEY" in str(error.value)
        assert clave_ficticia not in str(error.value)