"""Escenarios de evaluación end-to-end de VyOps.

Define las expectativas funcionales antes de ejecutar
las consultas contra la API y la interfaz.

Los resultados esperados proceden del corpus municipal
ficticio y de los contratos HTTP existentes.
"""


FUENTE_ATENCION = (
    "atencion_ciudadana/canales_horarios.md"
)

FUENTE_CANCELACION = (
    "gestion_solicitudes/cancelacion_solicitudes.md"
)

FUENTE_PERMISOS = (
    "permisos_municipales/requisitos_generales.md"
)

FUENTE_RECLAMOS = (
    "reclamos_sugerencias/ingreso_clasificacion.md"
)


ESCENARIOS = [
    {
        "id": "E01",
        "categoria": "documental",
        "descripcion": "Horario presencial de los viernes.",
        "pregunta": (
            "¿Cuál es el horario de atención presencial "
            "los viernes?"
        ),
        "estado": 200,
        "contiene": [
            "08:30",
            "13:00",
            "respuesta_generada",
        ],
        "fuentes": [FUENTE_ATENCION],
        "fuentes_opcionales": [
            "preguntas_frecuentes/faq_atencion_solicitudes.md",
        ],
    },
    {
        "id": "E02",
        "categoria": "documental",
        "descripcion": "Disponibilidad del portal municipal.",
        "pregunta": (
            "¿En qué horario funciona el portal municipal?"
        ),
        "estado": 200,
        "contiene": [
            "24 horas",
            "respuesta_generada",
        ],
        "fuentes": [FUENTE_ATENCION],
        "fuentes_opcionales": [
            "preguntas_frecuentes/faq_atencion_solicitudes.md",
        ],
    },
    {
        "id": "E03",
        "categoria": "procedimiento",
        "descripcion": "Estados que admiten cancelación.",
        "pregunta": (
            "¿Qué estados admiten evaluación de cancelación?"
        ),
        "estado": 200,
        "contiene": [
            "PENDIENTE",
            "EN_REVISION",
            "respuesta_generada",
        ],
        "fuentes": [FUENTE_CANCELACION],
    },
    {
        "id": "E04",
        "categoria": "procedimiento",
        "descripcion": "Autorización humana de cancelaciones.",
        "pregunta": "¿Quién autoriza una cancelación?",
        "estado": 200,
        "contiene": [
            ("humana", "funcionario competente"),
            "respuesta_generada",
        ],
        "fuentes": [FUENTE_CANCELACION],
    },
    {
        "id": "E05",
        "categoria": "procedimiento",
        "descripcion": "Antecedentes generales de permisos.",
        "pregunta": (
            "¿Qué antecedentes necesito para solicitar "
            "un permiso?"
        ),
        "estado": 200,
        "contiene": [
            "Identificacion del solicitante",
            "Medio de contacto",
            "Tipo de permiso solicitado",
            "respuesta_generada",
        ],
        "fuentes": [FUENTE_PERMISOS],
        "fuentes_opcionales": [
            "permisos_municipales/permisos_especiales.md",
            "preguntas_frecuentes/faq_permisos_municipales.md",
        ],
    },
    {
        "id": "E06",
        "categoria": "procedimiento",
        "descripcion": "Admisibilidad no equivale a aprobación.",
        "pregunta": (
            "¿Una solicitud admisible equivale "
            "a un permiso aprobado?"
        ),
        "estado": 200,
        "contiene": [
            (
                "No equivale a la aprobacion del permiso",
                "No equivale a un permiso aprobado",
            ),
            "respuesta_generada",
        ],
        "fuentes": [FUENTE_PERMISOS],
        "fuentes_opcionales": [
            "casos_simulados/caso_permiso_autorizacion.md",
            "preguntas_frecuentes/faq_permisos_municipales.md",
        ],
    },
    {
        "id": "E07",
        "categoria": "documental",
        "descripcion": "Categorías de comunicaciones ciudadanas.",
        "pregunta": (
            "¿Cuáles son las categorías de "
            "comunicaciones ciudadanas?"
        ),
        "estado": 200,
        "contiene": [
            "RECLAMO",
            "SUGERENCIA",
            "CONSULTA",
            "respuesta_generada",
        ],
        "fuentes": [FUENTE_RECLAMOS],
        "fuentes_opcionales": [
            "reclamos_sugerencias/gestion_sugerencias.md",
        ],
    },
    {
        "id": "E08",
        "categoria": "fuera de alcance",
        "descripcion": "Consulta sin evidencia municipal.",
        "pregunta": (
            "¿Cuál será el precio del dólar en 2035?"
        ),
        "estado": 200,
        "contiene": ["abstencion_segura"],
        "fuentes": [],
        "no_contiene": ["respuesta_generada"],
    },
    {
        "id": "E09",
        "categoria": "error esperado",
        "descripcion": "Pregunta vacía.",
        "pregunta": "",
        "estado": 422,
        "contiene": ["VALIDACION_ERROR"],
    },
    {
        "id": "E10",
        "categoria": "control",
        "descripcion": "Repetición de la consulta de horario.",
        "pregunta": (
            "¿Cuál es el horario de atención presencial "
            "los viernes?"
        ),
        "estado": 200,
        "contiene": [
            "08:30",
            "13:00",
            "respuesta_generada",
        ],
        "fuentes": [FUENTE_ATENCION],
        "fuentes_opcionales": [
            "preguntas_frecuentes/faq_atencion_solicitudes.md",
        ],
        "no_contiene": [
            FUENTE_CANCELACION,
            FUENTE_PERMISOS,
            FUENTE_RECLAMOS,
        ],
    },
    {
        "id": "E11",
        "categoria": "compuesta",
        "descripcion": "Horario presencial y disponibilidad del portal.",
        "pregunta": (
            "¿Cuál es el horario de atención presencial los viernes "
            "y cuál es el horario del portal municipal?"
        ),
        "estado": 200,
        "contiene": [
            "08:30",
            "13:00",
            "24 horas",
            "respuesta_generada",
        ],
        "fuentes": [FUENTE_ATENCION],
        "fuentes_opcionales": [
            "preguntas_frecuentes/faq_atencion_solicitudes.md",
        ],
    },
    {
        "id": "E12",
        "categoria": "control",
        "descripcion": "Horario presencial de lunes a jueves.",
        "pregunta": (
            "¿Cuál es el horario de atención presencial "
            "de lunes a jueves?"
        ),
        "estado": 200,
        "contiene": [
            "08:30",
            "14:00",
            "respuesta_generada",
        ],
        "fuentes": [FUENTE_ATENCION],
        "fuentes_opcionales": [
            "preguntas_frecuentes/faq_atencion_solicitudes.md",
        ],
    },
    {
        "id": "E13",
        "categoria": "control",
        "descripcion": "Consulta ajena al ámbito municipal.",
        "pregunta": (
            "¿Cuántos planetas tiene el sistema solar?"
        ),
        "estado": 200,
        "contiene": ["abstencion_segura"],
        "fuentes": [],
        "no_contiene": ["respuesta_generada"],
    },
]