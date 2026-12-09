"""Pruebas parciales del componente de respaldo de VyOps.

Comprueba la selección del modelo, el contrato común
de generación y la disponibilidad mediante la API HTTP.
"""

import pytest
from fastapi.testclient import TestClient

from servicio.main import app
from servicio.modelo_simulado import ABSTENCION
from servicio.respaldo import (
    ModeloSimulado,
    ModeloReal,
    ModeloRespaldo,
    ModeloNoDisponible,
    elegir_modelo,
)


PROMPT_CON_EVIDENCIA = (
    "Responde utilizando exclusivamente el contexto proporcionado.\n"
    "<documentos>\n"
    "[1] Fuente: horarios.md\n"
    "Contenido: El horario municipal termina a las 13:00.\n"
    "</documentos>\n"
    "PREGUNTA: ¿Cuándo termina el horario municipal?\n"
    "RESPUESTA:"
)

PROMPT_SIN_EVIDENCIA = (
    "Responde utilizando exclusivamente el contexto proporcionado.\n"
    "Si no existe evidencia, responde ABSTENCION_SIN_EVIDENCIA.\n"
    "<documentos>\n"
    "</documentos>\n"
    "PREGUNTA: ¿Cuál es el horario municipal?\n"
    "RESPUESTA:"
)


@pytest.fixture(autouse=True)
def configuracion_limpia(monkeypatch):
    """Aísla las pruebas de las credenciales y configuración local."""

    monkeypatch.delenv("MODELO", raising=False)
    monkeypatch.delenv("PERMITIR_RESPALDO", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)


# Selección del modelo.


def test_modelo_por_defecto():
    """Selecciona el modelo simulado por defecto."""

    assert type(elegir_modelo()) is ModeloSimulado


def test_real_sin_clave_ni_permiso(monkeypatch):
    """Impide utilizar un respaldo sin autorización."""

    monkeypatch.setenv("MODELO", "real")

    with pytest.raises(
        ModeloNoDisponible,
        match="GEMINI_API_KEY",
    ):
        elegir_modelo()


def test_respaldo_autorizado(monkeypatch):
    """Selecciona el respaldo cuando existe autorización."""

    monkeypatch.setenv("MODELO", "real")
    monkeypatch.setenv("PERMITIR_RESPALDO", "1")

    assert type(elegir_modelo()) is ModeloRespaldo


def test_permiso_no_cambia_modelo_simulado(monkeypatch):
    """El permiso por sí solo no activa el respaldo."""

    monkeypatch.setenv("PERMITIR_RESPALDO", "1")

    assert type(elegir_modelo()) is ModeloSimulado


def test_respaldo_requiere_permiso_explicito(monkeypatch):
    """Solo el valor 1 autoriza el respaldo."""

    monkeypatch.setenv("MODELO", "real")
    monkeypatch.setenv("PERMITIR_RESPALDO", "0")

    with pytest.raises(ModeloNoDisponible):
        elegir_modelo()


def test_real_con_clave_configurada(monkeypatch):
    """Selecciona el cliente real sin invocar Gemini."""

    monkeypatch.setenv("MODELO", "real")
    monkeypatch.setenv(
        "GEMINI_API_KEY",
        "clave-ficticia-pruebas",
    )

    assert type(elegir_modelo()) is ModeloReal


# Contrato común de generación.


@pytest.fixture(
    params=[
        ModeloSimulado,
        ModeloRespaldo,
        ModeloReal,
    ],
    ids=["simulado", "respaldo", "real"],
)
def modelo(request):
    """Proporciona los modelos sujetos al mismo contrato."""

    if request.param is ModeloReal:
        motivo = ModeloReal.motivo_no_disponible()

        if motivo is not None:
            pytest.skip(motivo)

    return request.param()


def test_contrato_generacion_textual(modelo):
    """Todos los modelos devuelven una cadena de texto."""

    respuesta = modelo.generar(PROMPT_CON_EVIDENCIA)

    assert isinstance(respuesta, str)
    assert respuesta.strip()


def test_contrato_abstencion(modelo):
    """Todos los modelos se abstienen sin evidencia."""

    respuesta = modelo.generar(PROMPT_SIN_EVIDENCIA)

    assert respuesta.strip() == ABSTENCION


def test_contrato_nombre_modelo(modelo):
    """Todos los modelos identifican su modo de ejecución."""

    assert modelo.nombre in {
        "simulado",
        "respaldo",
        "real",
    }


# Disponibilidad mediante la API HTTP.


@pytest.fixture
def cliente():
    """Proporciona un cliente HTTP sin sustituir la lógica."""

    with TestClient(
        app,
        raise_server_exceptions=False,
    ) as cliente_pruebas:
        yield cliente_pruebas


def test_salud_modelo_simulado(cliente):
    """La salud identifica el modelo predeterminado."""

    respuesta = cliente.get("/salud")

    assert respuesta.status_code == 200
    assert respuesta.json()["estado"] == "ok"
    assert respuesta.json()["modelo_activo"] == "simulado"


def test_salud_modelo_respaldo(cliente, monkeypatch):
    """La salud declara explícitamente el respaldo activo."""

    monkeypatch.setenv("MODELO", "real")
    monkeypatch.setenv("PERMITIR_RESPALDO", "1")

    respuesta = cliente.get("/salud")

    assert respuesta.status_code == 200
    assert respuesta.json()["estado"] == "ok"
    assert respuesta.json()["modelo_activo"] == "respaldo"


def test_salud_modelo_no_disponible(cliente, monkeypatch):
    """La salud informa cuando no existe un modelo disponible."""

    monkeypatch.setenv("MODELO", "real")

    respuesta = cliente.get("/salud")

    assert respuesta.status_code == 503

    datos = respuesta.json()

    assert datos["estado"] == "error"
    assert datos["modelo_activo"] == "ninguno"
    # El servicio informa su indisponibilidad sin exponer
    # nombres de variables ni detalles internos de configuración.
    assert (
        datos["motivo"]
        == "El modelo no está disponible temporalmente."
    )

    assert "GEMINI_API_KEY" not in respuesta.text


def test_consulta_modelo_no_disponible(cliente, monkeypatch):
    """La consulta falla de forma visible sin respaldo autorizado."""

    monkeypatch.setenv("MODELO", "real")

    respuesta = cliente.post(
        "/consultas",
        json={"pregunta": "¿Cuál es el horario municipal?"},
    )

    assert respuesta.status_code == 503

    datos = respuesta.json()

    assert datos["codigo"] == "MODELO_NO_DISPONIBLE"
    # El error conserva el contrato HTTP sin reproducir
    # información interna sobre las credenciales del modelo.
    assert (
        datos["mensaje"]
        == "El modelo no está disponible temporalmente."
    )

    assert "GEMINI_API_KEY" not in respuesta.text
    assert datos["detalles"] == []
