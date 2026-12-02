"""Guardias de contrato entre los componentes RAG de VyOps."""

from typing import Annotated

from langchain_core.documents import Document
from pydantic import (
    AfterValidator,
    InstanceOf,
    TypeAdapter,
    ValidationError,
)


class ContratoIncumplido(Exception):
    """Un componente entregó un resultado fuera de su contrato."""


def validar_documento(documento: Document) -> Document:
    """Comprueba los campos documentales requeridos por la cadena."""

    if not isinstance(documento.page_content, str):
        raise ValueError("page_content debe ser texto")

    if not documento.page_content.strip():
        raise ValueError("page_content no puede estar vacío")

    fuente = documento.metadata.get("fuente")

    if not isinstance(fuente, str) or not fuente.strip():
        raise ValueError("metadata.fuente debe ser texto no vacío")

    return documento


Fragmento = Annotated[
    InstanceOf[Document],
    AfterValidator(validar_documento),
]


def exigir(tipo, valor, componente):
    """Valida un contrato sin registrar los valores recibidos."""

    try:
        TypeAdapter(tipo).validate_python(
            valor,
            strict=True,
        )

    except ValidationError as error:
        problemas = []

        for detalle in error.errors(
            include_input=False,
            include_context=False,
            include_url=False,
        ):
            ubicacion = ".".join(
                str(parte)
                for parte in detalle["loc"]
                if isinstance(parte, int)
                or parte in {
                    "page_content",
                    "metadata",
                    "fuente",
                }
            ) or "valor"

            problemas.append(
                f"{ubicacion}: {detalle['type']}"
            )

        mensaje = (
            f"{componente} no cumple su contrato: "
            + "; ".join(problemas)
        )

        raise ContratoIncumplido(mensaje) from None