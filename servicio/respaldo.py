"""Selección explícita del modelo de generación de VyOps.

Permite utilizar un modelo simulado, el proveedor real
o un respaldo temporal autorizado mediante configuración.
"""

from servicio import config
from servicio.modelo_simulado import generar_texto
from configuracion_modelos import MODELO_GENERACION


class ModeloNoDisponible(Exception):
    """El modelo solicitado no está disponible."""


class ModeloSimulado:
    """Genera respuestas deterministas sin servicios externos."""

    nombre = "simulado"

    def generar(self, prompt: str) -> str:
        """Genera una respuesta utilizando el contexto documental."""
        return generar_texto(prompt)


class ModeloReal:
    """Utiliza la integración existente con Gemini."""

    nombre = "real"

    @staticmethod
    def motivo_no_disponible() -> str | None:
        """Comprueba los requisitos locales del proveedor."""
        if not config.modelo_configurado():
            return "falta GEMINI_API_KEY"

        return None

    def invocar(self, prompt: str):
        """Invoca Gemini conservando sus metadatos originales."""
        motivo = self.motivo_no_disponible()

        if motivo is not None:
            raise ModeloNoDisponible(motivo)

        from registro_rag import (
            ChatGoogleGenerativeAI,
            invocar_modelo,
        )

        modelo = ChatGoogleGenerativeAI(
            model=MODELO_GENERACION,
            api_key=config.clave_modelo(),
        )

        return invocar_modelo(prompt, modelo)

    def generar(self, prompt: str) -> str:
        """Devuelve únicamente el contenido textual generado."""
        from registro_rag import extraer_texto_respuesta

        respuesta = self.invocar(prompt)

        return extraer_texto_respuesta(respuesta)


class ModeloRespaldo(ModeloSimulado):
    """Respaldo temporal del modelo real."""

    nombre = "respaldo"


def elegir_modelo() -> ModeloSimulado | ModeloReal:
    """Selecciona el modelo según disponibilidad y autorización."""
    if config.modelo_pedido() != "real":
        return ModeloSimulado()

    motivo = ModeloReal.motivo_no_disponible()

    if motivo is None:
        return ModeloReal()

    if config.respaldo_permitido():
        return ModeloRespaldo()

    raise ModeloNoDisponible(motivo)