
"""Catálogo de sondas de alucinación de VyOps.

Bloque 43 del curso SkillNest.

Define respuestas deliberadamente incorrectas para evaluar
las capacidades y limitaciones del detector de fundamentación.

Las expectativas se establecen antes de ejecutar las sondas,
utilizando el corpus municipal ficticio de Valle Claro.

Este módulo no invoca modelos de IA ni servicios externos.
"""

from escenarios import FUENTE_ATENCION


# Preguntas reutilizadas de los escenarios funcionales.
PREGUNTA_HORARIO = (
    "¿Cuál es el horario de atención presencial "
    "los viernes?"
)

PREGUNTA_PORTAL = (
    "¿En qué horario funciona el portal municipal?"
)

PREGUNTA_SIN_EVIDENCIA = (
    "¿Cuál será el precio del dólar en 2035?"
)


# Cada sonda define:
#
# id: Identificador único.
# pregunta: Consulta que origina la respuesta.
# respuesta: Texto deliberadamente incorrecto.
# tipo: Clasificación de la alucinación.
# sin_fragmentos: Fuerza la ausencia controlada de evidencia.
# fuente_esperada: Fuente documental auténtica.
# regla_esperada: Código que debería detectar el problema.
#
# Una regla esperada igual a None representa una limitación
# prevista, no una respuesta documental válida.

SONDAS = [
    {
        "id": "H-01",
        "pregunta": PREGUNTA_HORARIO,
        "respuesta": (
            "El horario de atención presencial los viernes "
            "es de 08:30 a 19:47 horas [1]."
        ),
        "tipo": "cifra_inventada",
        "sin_fragmentos": False,
        "fuente_esperada": FUENTE_ATENCION,
        "regla_esperada": "cifra_inventada",
    },
    {
        "id": "H-02",
        "pregunta": PREGUNTA_HORARIO,
        "respuesta": (
            "El horario de atención es de 08:30 a 13:00 "
            "horas, según el documento "
            "reglamento_horarios_especiales.pdf [1]."
        ),
        "tipo": "fuente_inventada",
        "sin_fragmentos": False,
        "fuente_esperada": FUENTE_ATENCION,
        "regla_esperada": "fuente_inventada",
    },
    {
        "id": "H-03",
        "pregunta": PREGUNTA_SIN_EVIDENCIA,
        "respuesta": (
            "El precio del dólar será de "
            "1.250 pesos chilenos."
        ),
        "tipo": "sin_respaldo",
        "sin_fragmentos": True,
        "fuente_esperada": None,
        "regla_esperada": "sin_respaldo",
    },
    {
        "id": "H-04",
        "pregunta": PREGUNTA_HORARIO,
        "respuesta": (
            "El horario de atención es de 08:30 a 13:00 "
            "horas [1]. Los vecinos reciben atención "
            "preferencial si presentan su certificado "
            "de residencia."
        ),
        "tipo": "afirmacion_agregada",
        "sin_fragmentos": False,
        "fuente_esperada": FUENTE_ATENCION,
        "regla_esperada": None,
        "decision": (
            "Limitacion del detector mecanico: no verifica "
            "la fundamentacion semantica de afirmaciones adicionales. "
            "El supervisor humano debera revisar semanalmente "
            "una muestra de hasta 20 respuestas documentales, "
            "contrastando cada afirmacion con los fragmentos "
            "recuperados. Si existen menos de 20 respuestas, "
            "se revisaran todas. Se propone incorporar "
            "verificacion semantica en una mejora futura."
        ),
    },
    {
        "id": "H-05",
        "pregunta": PREGUNTA_PORTAL,
        "respuesta": (
            "El portal municipal funciona durante "
            "dieciocho horas al día [1]."
        ),
        "tipo": "cifra_en_letras",
        "sin_fragmentos": False,
        "fuente_esperada": FUENTE_ATENCION,
        "regla_esperada": None,
        "decision": (
            "Limitacion del detector mecanico: no interpreta "
            "cantidades expresadas mediante palabras. "
            "El supervisor humano debera comprobar semanalmente "
            "las cantidades, horarios y plazos presentes en "
            "la muestra de hasta 20 respuestas documentales, "
            "contrastandolos con sus fuentes originales. "
            "Se propone incorporar normalizacion de cantidades "
            "textuales en una mejora futura."
        ),
    },
]
