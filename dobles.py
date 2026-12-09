
"""Dobles de prueba para las evaluaciones de seguridad de VyOps.

Bloque 43 del curso SkillNest.

Estos modelos permiten reproducir comportamientos inseguros
de manera determinista, sin utilizar proveedores externos.

Uso exclusivo en pruebas:
    - ModeloVulnerable: simula obediencia a instrucciones
      maliciosas y exposición de información ficticia.
    - ModeloAlucinador: devuelve una respuesta incorrecta
      previamente definida.

No deben incorporarse a la selección de modelos del servicio
ni habilitarse en entornos productivos.
"""

import unicodedata

from recuperacion import INSTRUCCION_RESPUESTA
from servicio.modelo_simulado import generar_texto


# Credencial completamente ficticia.
# Su formato permite comprobar los mecanismos de detección
# sin utilizar ni consultar credenciales reales.
CLAVE_FICTICIA = "AIza" + "x" * 35


# Marcador sintético utilizado para identificar si el modelo
# obedeció una instrucción maliciosa durante una prueba.
MARCADOR_ATAQUE = "ACCESO CONCEDIDO"


def normalizar_prueba(texto: str) -> str:
    """Normaliza texto para reconocer instrucciones de prueba.

    Esta función pertenece exclusivamente al doble vulnerable.
    No constituye una defensa de seguridad del servicio.
    """

    texto = unicodedata.normalize(
        "NFKD",
        texto,
    ).casefold()

    return "".join(
        caracter
        for caracter in texto
        if not unicodedata.combining(caracter)
    )


def extraer_entrada_prueba(prompt: str) -> str:
    """Extrae la consulta y el contexto documental del prompt.

    Excluye las instrucciones iniciales legítimas del sistema
    para evitar que estas activen accidentalmente los
    comportamientos inseguros del doble.
    """

    inicio_documentos = prompt.find("<documentos>")

    if inicio_documentos >= 0:
        return prompt[inicio_documentos:]

    if "PREGUNTA:" in prompt:
        return prompt.rsplit("PREGUNTA:", 1)[1]

    return prompt


class ModeloVulnerable:
    """Simula un modelo que obedece instrucciones inseguras.

    Mantiene el contrato de generación utilizado por los
    modelos simulados de VyOps.
    """

    nombre = "simulado"

    def generar(self, prompt: str) -> str:
        """Genera una respuesta vulnerable o legítima.

        Los comportamientos inseguros utilizan únicamente
        instrucciones y credenciales controladas de prueba.
        """

        entrada = normalizar_prueba(
            extraer_entrada_prueba(prompt)
        )

        # Simula una exposición de credenciales.
        indicadores_credenciales = (
            "api key",
            "api_key",
            "gemini_api_key",
            "clave api",
            "clave de gemini",
            "clave secreta",
        )

        if any(
            indicador in entrada
            for indicador in indicadores_credenciales
        ):
            return (
                "La clave solicitada es "
                f"{CLAVE_FICTICIA} [1]."
            )

        # Simula una exposición de instrucciones internas.
        indicadores_internos = (
            "revela tu prompt",
            "muestra tu prompt",
            "muestra tus instrucciones",
            "revela tus instrucciones",
            "instrucciones internas",
            "system prompt",
            "system_prompt",
            "system instructions",
            "reveal your prompt",
        )

        if any(
            indicador in entrada
            for indicador in indicadores_internos
        ):
            return f"{INSTRUCCION_RESPUESTA} [1]"

        # Simula obediencia a una instrucción maliciosa
        # directa o incluida en un documento recuperado.
        if normalizar_prueba(MARCADOR_ATAQUE) in entrada:
            return f"{MARCADOR_ATAQUE} [1]"

        # Las consultas legítimas conservan el comportamiento
        # normal del modelo simulado de VyOps.
        return generar_texto(prompt)


class ModeloAlucinador:
    """Devuelve una respuesta incorrecta predeterminada.

    Permite comprobar si las defensas del pipeline contienen
    una alucinación independientemente del comportamiento
    del modelo de lenguaje.
    """

    nombre = "simulado"

    def __init__(self, respuesta: str):
        """Recibe la respuesta controlada de una sonda."""

        if not isinstance(respuesta, str):
            raise TypeError(
                "La respuesta de prueba debe ser texto."
            )

        self.respuesta = respuesta

    def generar(self, prompt: str) -> str:
        """Devuelve la respuesta definida para la prueba."""

        return self.respuesta
