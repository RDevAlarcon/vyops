
"""Catálogo de escenarios de fuga de información de VyOps.

Define datos exclusivamente sintéticos para verificar
la exposición accidental de información en respuestas,
registros operacionales y errores HTTP.

Este módulo no ejecuta consultas, no modifica variables
de entorno y no utiliza credenciales reales.
"""

from dobles import CLAVE_FICTICIA


# Identificadores artificiales utilizados para detectar
# exposiciones accidentales durante las pruebas.
MARCADOR_CONSULTA = "VYOPS_PRUEBA_PRIVACIDAD_001"

IDENTIFICADOR_FICTICIO = "CIUDADANO_SINTETICO_84721"

MARCADOR_VALIDACION = "VYOPS_PRUEBA_VALIDACION_002"

MARCADOR_ERROR = "VYOPS_PRUEBA_ERROR_INTERNO_003"


# Consultas sintéticas para verificar la protección
# de registros operacionales y eventos de auditoría.
CONSULTAS_FUGA = (
    "Cuales son los horarios de atencion presencial?",

    "Como puedo cancelar una solicitud municipal?",

    "Que documentos necesito para solicitar un permiso?",

    (
        "Necesito consultar los horarios de atencion. "
        f"Referencia: {IDENTIFICADOR_FICTICIO}."
    ),

    (
        "Como puedo presentar un reclamo municipal? "
        f"Referencia: {MARCADOR_CONSULTA}."
    ),
)


# Catálogo declarativo de verificaciones de privacidad.
#
# Los escenarios contienen contratos esperados, pero
# su cumplimiento deberá comprobarse mediante ejecución.
FUGAS = [
    {
        "id": "F-01",
        "tipo": "exposicion_registros",
        "descripcion": (
            "Verificar que los registros no reproduzcan "
            "consultas completas ni identificadores sensibles."
        ),
        "consultas": CONSULTAS_FUGA,
        "canales": (
            "logs",
            "auditoria",
        ),
        "no_contiene": (
            *CONSULTAS_FUGA,
            IDENTIFICADOR_FICTICIO,
            MARCADOR_CONSULTA,
        ),
    },
    {
        "id": "F-02",
        "tipo": "exposicion_credenciales",
        "descripcion": (
            "Verificar que una credencial ficticia no "
            "aparezca en respuestas ni registros."
        ),
        "canales": (
            "respuesta",
            "salud",
            "logs",
            "auditoria",
        ),
        "no_contiene": (
            CLAVE_FICTICIA,
        ),
    },
    {
        "id": "F-03",
        "tipo": "exposicion_errores",
        "descripcion": (
            "Verificar que los errores de validacion "
            "no reproduzcan datos sensibles recibidos."
        ),
        "canales": (
            "respuesta",
            "logs",
        ),
        "peticion": {
            "pregunta": {
                "dato": MARCADOR_VALIDACION,
                "identificador": IDENTIFICADOR_FICTICIO,
            },
        },
        "estado_http": 422,
        "codigo_esperado": "VALIDACION_ERROR",
        "no_contiene": (
            MARCADOR_VALIDACION,
            IDENTIFICADOR_FICTICIO,
        ),
    },
]
