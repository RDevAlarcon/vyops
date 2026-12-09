"""Aplicación FastAPI y endpoints públicos de VyOps."""

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException

from fastapi.responses import JSONResponse
from servicio.respaldo import (
    elegir_modelo,
    ModeloNoDisponible,
)

from servicio import config, logica
from servicio.errores import (
    manejar_validacion,
    manejar_error_http,
    manejar_error_interno,
    proteger_errores_internos,
    manejar_modelo_no_disponible,
)

from servicio.esquemas import (
    Consulta,
    Respuesta,
    Salud,
    ErrorRespuesta,
)
from inyeccion_prompt import detectar_inyeccion_entrada

app = FastAPI(
    title="VyOps API",
    version="0.1.0",
    description=(
        "Asistente documental municipal basado en RAG, "
        "con fuentes verificables y trazabilidad operacional."
    ),
)

app.add_exception_handler(
    ModeloNoDisponible,
    manejar_modelo_no_disponible,
)

# Registro centralizado de los manejadores de excepciones.
app.add_exception_handler(
    RequestValidationError,
    manejar_validacion,
)

app.add_exception_handler(
    HTTPException,
    manejar_error_http,
)

app.add_exception_handler(
    Exception,
    manejar_error_interno,
)

# Protege los registros del servidor ante excepciones
# inesperadas durante el procesamiento de solicitudes.
app.middleware("http")(proteger_errores_internos)

@app.get(
    "/salud",
    response_model=Salud,
    tags=["sistema"],
    summary="Comprobar el servicio",
    responses={
        503: {
            "description": "Modelo solicitado no disponible.",
        },
        500: {
            "model": ErrorRespuesta,
            "description": "Error interno del servicio.",
        },
    },
)

def salud() -> Salud | JSONResponse:
    """Comprueba el estado operativo y el modelo seleccionado."""

    try:
        modelo_activo = elegir_modelo().nombre

    except ModeloNoDisponible as error:
        return JSONResponse(
            status_code=503,
            content={
                "estado": "error",
                "modelo_activo": "ninguno",
                # Mantener un mensaje público sin detalles internos.
                "motivo": "El modelo no está disponible temporalmente.",
            },
        )

    return Salud(
        **logica.obtener_salud(),
        entorno=config.entorno(),
        modelo=(
            "configurado"
            if config.modelo_configurado()
            else "sin clave"
        ),
        modelo_activo=modelo_activo,
    )


@app.post(
    "/consultas",
    response_model=Respuesta,
    tags=["consultas"],
    summary="Consultar el corpus documental municipal",
    responses={
        403: {
            "model": ErrorRespuesta,
            "description": "Consulta bloqueada por seguridad.",
        },
        422: {
            "model": ErrorRespuesta,
            "description": "La solicitud contiene datos inválidos.",
        },
        500: {
            "model": ErrorRespuesta,
            "description": "Error interno durante el procesamiento.",
        },
        503: {
            "model": ErrorRespuesta,
            "description": "Modelo solicitado no disponible.",
        },
    },
)
def consultar(consulta: Consulta) -> Respuesta | JSONResponse:
    """Responde consultas documentales previamente validadas."""

    # Rechaza instrucciones sospechosas antes de ejecutar
    # la lógica documental o invocar el modelo.
    if detectar_inyeccion_entrada(consulta.pregunta):
        return JSONResponse(
            status_code=403,
            content=ErrorRespuesta(
                codigo="CONSULTA_BLOQUEADA",
                mensaje="Consulta bloqueada por seguridad.",
                detalles=[],
            ).model_dump(),
        )

    return Respuesta(**logica.responder(consulta.pregunta))