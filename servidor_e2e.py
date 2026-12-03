"""Servidor end-to-end de VyOps con proveedores simulados.

Conserva la API y la cadena RAG real, sustituyendo únicamente
las dependencias externas necesarias para las pruebas.

No requiere credenciales ni realiza llamadas a Gemini.
"""

import re
import os
from types import SimpleNamespace
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import MagicMock, patch
import uvicorn
from langchain_core.documents import Document

from configuracion_modelos import MODELO_GENERACION
from servicio.modelo_simulado import (
    ABSTENCION,
    palabras,
    puntuacion,
    generar_texto,
)

BASE_DIR = Path(__file__).resolve().parent

FUENTES = (
    "atencion_ciudadana/canales_horarios.md",
    "gestion_solicitudes/cancelacion_solicitudes.md",
    "permisos_municipales/requisitos_generales.md",
    "reclamos_sugerencias/ingreso_clasificacion.md",
)


UMBRAL_RELEVANCIA = 0.75


def cargar_documentos() -> list[Document]:
    """Carga secciones del corpus municipal seleccionado."""

    documentos = []

    for fuente in FUENTES:
        ruta = BASE_DIR / "corpus" / fuente
        contenido = ruta.read_text(encoding="utf-8")

        secciones = re.split(
            r"(?m)^## ",
            contenido,
        )

        for seccion in secciones[1:]:
            titulo = seccion.splitlines()[0]

            # Excluir referencias y preguntas de ejemplo,
            # porque no constituyen respuestas documentales.
            if (
                "Referencias internas" in titulo
                or "Preguntas que permite responder" in titulo
            ):
                continue

            documentos.append(
                Document(
                    page_content=seccion.strip(),
                    metadata={"fuente": fuente},
                )
            )

    return documentos


class RecuperadorSimulado:
    """Sustituye la búsqueda vectorial por búsqueda determinista."""

    def __init__(self, documentos: list[Document]):
        self.documentos = documentos

    def similarity_search(
        self,
        pregunta: str,
        k: int = 4,
    ) -> list[Document]:
        """Recupera fragmentos según su relevancia léxica relativa.

        Conserva los documentos que alcanzan el umbral respecto
        de la puntuación máxima, respetando el límite solicitado.

        Si no existen coincidencias, conserva el comportamiento
        original para permitir la abstención segura del modelo.
        """
        puntuados = sorted(
            [
                (
                    puntuacion(pregunta, documento.page_content),
                    documento,
                )
                for documento in self.documentos
            ],
            key=lambda elemento: elemento[0],
            reverse=True,
        )

        if not puntuados:
            return []

        maxima = puntuados[0][0]
        minima = maxima * UMBRAL_RELEVANCIA

        seleccionados = [
            documento
            for puntos, documento in puntuados
            if puntos >= minima
        ][:k]

        return [
            Document(
                page_content=documento.page_content,
                metadata=dict(documento.metadata),
            )
            for documento in seleccionados
        ]



def invocar_simulado(prompt: str):
    """Construye una respuesta compatible con el modelo real."""

    texto = generar_texto(prompt)

    respuesta = MagicMock()

    respuesta.content_blocks = [
        {"type": "text", "text": texto},
    ]

    respuesta.usage_metadata = {
        "input_tokens": 100,
        "output_tokens": 20,
        "total_tokens": 120,
        "input_token_details": {"cache_read": 0},
        "output_token_details": {"reasoning": 0},
    }

    respuesta.response_metadata = {
        "model_name": MODELO_GENERACION,
    }

    return respuesta


@contextmanager
def dependencias_simuladas():
    """Sustituye los proveedores externos durante la ejecución."""

    recuperador = RecuperadorSimulado(
        cargar_documentos()
    )

    with (
        patch("recuperacion.load_dotenv"),
        patch("registro_rag.load_dotenv"),
        patch(
            "recuperacion.os",
            SimpleNamespace(
                environ={
                    **os.environ,
                    "GEMINI_API_KEY": "clave-ficticia-pruebas",
                },
                getenv=os.getenv,
            ),
        ),
        patch("recuperacion.GoogleGenerativeAIEmbeddings"),
        patch(
            "recuperacion.Chroma",
            return_value=recuperador,
        ),
        patch(
            "registro_rag.contar_tokens_embedding",
            return_value=10,
        ),
        patch(
            "servicio_vyops_rag.verificar_indice",
            return_value={"ids_unicos": True},
        ),
    ):

        yield


def obtener_variable(nombre, defecto=None):
    """Proporciona una clave ficticia solo al recuperador."""

    import os

    if nombre == "GEMINI_API_KEY":
        return "clave-ficticia-pruebas"

    return os.environ.get(nombre, defecto)


def main():
    """Inicia la API real con los proveedores simulados."""

    from servicio.main import app

    print("=== VYOPS END-TO-END ===")
    print("Modo: SIMULADO")
    print("Consumo de Gemini: deshabilitado")

    with dependencias_simuladas():
        uvicorn.run(
            app,
            host="0.0.0.0",
            port=8000,
            access_log=False,
        )


if __name__ == "__main__":
    main()