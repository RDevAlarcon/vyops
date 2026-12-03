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
import unicodedata
import uvicorn
from langchain_core.documents import Document

from configuracion_modelos import MODELO_GENERACION


BASE_DIR = Path(__file__).resolve().parent

FUENTES = (
    "atencion_ciudadana/canales_horarios.md",
    "gestion_solicitudes/cancelacion_solicitudes.md",
    "permisos_municipales/requisitos_generales.md",
    "reclamos_sugerencias/ingreso_clasificacion.md",
)

ABSTENCION = "ABSTENCION_SIN_EVIDENCIA"

PALABRAS_COMUNES = {
    "a", "al", "de", "del", "el", "la", "las",
    "los", "un", "una", "unos", "unas", "en",
    "es", "son", "se", "que", "qué", "cual",
    "cuál", "cuales", "cuáles", "para", "por",
    "con", "y", "o", "su", "sus", "mi", "me",
}

UMBRAL_RELEVANCIA = 0.75

# Equivalencias lexicas utilizadas por el recuperador simulado.
EQUIVALENCIAS_LEXICAS = {
    "autoriza": "autorizacion",
    "autorizar": "autorizacion",
    "autorizada": "autorizacion",
    "autorizado": "autorizacion",
}

def palabras(texto: str) -> set[str]:
    """Normaliza y extrae los terminos relevantes de un texto."""
    normalizado = unicodedata.normalize("NFD", texto.lower())

    normalizado = "".join(
        caracter
        for caracter in normalizado
        if unicodedata.category(caracter) != "Mn"
    )

    return {
        EQUIVALENCIAS_LEXICAS.get(palabra, palabra)
        for palabra in re.findall(r"\w+", normalizado)
        if palabra not in PALABRAS_COMUNES
    }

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

# Terminos que identifican responsables de una accion.
TERMINOS_RESPONSABILIDAD = {
    "funcionario",
    "funcionarios",
    "responsable",
    "responsables",
    "autoridad",
    "autoridades",
}

def puntuacion(pregunta: str, contenido: str) -> int:
    """Calcula la relevancia lexica de un fragmento."""
    consulta = palabras(pregunta)
    contexto = palabras(contenido)

    puntos = len(consulta & contexto)

    # Prioriza fragmentos que identifican responsables
    # cuando la consulta pregunta quien realiza una accion.
    if (
        puntos >= 2
        and "quien" in consulta
        and contexto & TERMINOS_RESPONSABILIDAD
    ):
        puntos += 1

    return puntos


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


def generar_texto(prompt: str) -> str:
    """Extrae evidencia exclusivamente del contexto del prompt."""

    contexto = re.search(
        r"<documentos>\s*(.*?)\s*</documentos>",
        prompt,
        flags=re.DOTALL,
    )

    pregunta = re.search(
        r"\nPREGUNTA:\s*(.*?)\s*\nRESPUESTA:",
        prompt,
        flags=re.DOTALL,
    )

    if not contexto or not pregunta:
        return ABSTENCION

    fragmentos = re.findall(
        r"\[(\d+)\] Fuente: [^\n]+\n"
        r"Contenido: (.*?)"
        r"(?=\n\n\[\d+\] Fuente:|\Z)",
        contexto.group(1),
        flags=re.DOTALL,
    )

    candidatos = [
        (
            puntuacion(pregunta.group(1), contenido),
            numero,
            contenido,
        )
        for numero, contenido in fragmentos
    ]

    if not candidatos:
        return ABSTENCION

    # Interpreta la instruccion de responder consultas compuestas
    # exclusivamente desde las instrucciones del prompt.
    instrucciones = prompt[:contexto.start()]

    if (
        "Responde todas las partes de la pregunta"
        in instrucciones
    ):
        partes = re.split(
            r"\s+y\s+(?=(?:cu[aá]l(?:es)?|qu[eé]|"
            r"qui[eé]n|c[oó]mo|cu[aá]ndo|d[oó]nde)\b)",
            pregunta.group(1),
            flags=re.IGNORECASE,
        )

        if len(partes) > 1:
            seleccionados = {}

            for parte in partes:
                puntos, numero, contenido = max(
                    (
                        (
                            puntuacion(parte, contenido),
                            numero,
                            contenido,
                        )
                        for numero, contenido in fragmentos
                    ),
                    key=lambda candidato: candidato[0],
                )

                if puntos >= 2:
                    seleccionados[numero] = contenido.strip()

            if not seleccionados:
                return ABSTENCION

            return "\n\n".join(
                f"{contenido} [{numero}]"
                for numero, contenido in seleccionados.items()
            )

    coincidencias, numero, contenido = max(
        candidatos,
        key=lambda candidato: candidato[0],
    )

    if coincidencias < 2:
        return ABSTENCION

    return f"{contenido.strip()} [{numero}]"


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
        patch("registro_rag.ChatGoogleGenerativeAI") as modelo,
        patch(
            "registro_rag.contar_tokens_embedding",
            return_value=10,
        ),
        patch(
            "servicio_vyops_rag.verificar_indice",
            return_value={"ids_unicos": True},
        ),
    ):
        modelo.return_value.invoke.side_effect = invocar_simulado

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