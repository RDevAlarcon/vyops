"""Diagnóstico de integración de VyOps sin servicios externos reales."""

from contextlib import contextmanager
from unittest.mock import MagicMock, patch

from langchain_core.documents import Document

from configuracion_modelos import MODELO_GENERACION


PREGUNTA = "¿A qué hora termina la atención los viernes?"


@contextmanager
def dependencias_simuladas():
    """Simula proveedores externos conservando la cadena RAG real."""

    respuesta = MagicMock()

    respuesta.content_blocks = [
        {
            "type": "text",
            "text": "La atención termina a las 13:00 [1].",
        },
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

    with (
        patch.dict(
            "os.environ",
            {"GEMINI_API_KEY": "clave-ficticia-pruebas"},
        ),
        patch("recuperacion.load_dotenv"),
        patch("registro_rag.load_dotenv"),
        patch("recuperacion.GoogleGenerativeAIEmbeddings"),
        patch("recuperacion.Chroma") as chroma,
        patch("registro_rag.ChatGoogleGenerativeAI") as modelo,
        patch("registro_rag.contar_tokens_embedding", return_value=10),
        patch(
            "servicio_vyops_rag.verificar_indice",
            return_value={"ids_unicos": True},
        ),
    ):
        # Entrega documentos nuevos en cada recuperación.
        chroma.return_value.similarity_search.side_effect = (
            lambda *args, **kwargs: [
                Document(
                    page_content=(
                        "Los viernes la atención presencial "
                        "finaliza a las 13:00."
                    ),
                    metadata={
                        "fuente": "atencion_ciudadana/canales_horarios.md"
                    },
                )
            ]
        )

        modelo.return_value.invoke.return_value = respuesta

        yield modelo.return_value

def forma(valor):
    """Describe la estructura de un resultado sin mostrar su contenido."""

    if isinstance(valor, list):
        tipos = sorted({
            type(elemento).__name__
            for elemento in valor
        })

        claves = sorted({
            clave
            for elemento in valor
            if isinstance(elemento, dict)
            for clave in elemento
        })

        metadatos = sorted({
            clave
            for elemento in valor
            if isinstance(elemento, Document)
            for clave in elemento.metadata
        })

        return (
            f"lista de {len(valor)} elemento(s), "
            f"tipos={tipos}, claves={claves}, "
            f"metadatos={metadatos}"
        )

    return type(valor).__name__


def paso(nombre, funcion, *args):
    """Ejecuta un componente y muestra la forma de su resultado."""

    try:
        resultado = funcion(*args)

    except Exception as error:
        print(f"FALLA {nombre} -> {type(error).__name__}")
        raise SystemExit(1) from None

    print(f"ok {nombre} -> {forma(resultado)}")

    return resultado


def main(pregunta):
    """Ejecuta el diagnóstico de los componentes de VyOps."""

    from recuperacion import (
        recuperar_documentos,
        construir_prompt,
        validar_citas,
    )

    from inyeccion_prompt import filtrar_documentos_langchain

    from registro_rag import (
        invocar_modelo,
        extraer_texto_respuesta,
    )

    from servicio_vyops_rag import empaquetar_respuesta

    with dependencias_simuladas() as modelo:

        documentos = paso(
            "recuperar_documentos",
            recuperar_documentos,
            pregunta,
        )

        documentos = paso(
            "filtrado_seguridad",
            filtrar_documentos_langchain,
            documentos,
        )

        prompt = paso(
            "construir_prompt",
            construir_prompt,
            pregunta,
            documentos,
        )

        respuesta_modelo = paso(
            "invocar_modelo",
            invocar_modelo,
            prompt,
            modelo,
        )

        texto = paso(
            "extraer_texto_respuesta",
            extraer_texto_respuesta,
            respuesta_modelo,
        )

        validacion = paso(
            "validar_citas",
            validar_citas,
            texto,
            documentos,
        )

        resultado = {
            "trace_id": "trace-diagnostico",
            "respuesta": texto,
            "fuentes": [
                documento.metadata["fuente"]
                for documento in documentos
            ],
            "estado": "respuesta_generada",
            "validacion_citas": validacion,
        }

        paso(
            "empaquetar_respuesta",
            empaquetar_respuesta,
            resultado,
        )


if __name__ == "__main__":
    import sys

    main(" ".join(sys.argv[1:]) or PREGUNTA)