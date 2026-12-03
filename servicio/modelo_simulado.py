"""Generación documental determinista para simulación y respaldo.

Reutiliza la evidencia del contexto sin realizar llamadas
a proveedores externos ni requerir credenciales.
"""

import re
import unicodedata


ABSTENCION = "ABSTENCION_SIN_EVIDENCIA"

PALABRAS_COMUNES = {
    "a", "al", "de", "del", "el", "la", "las",
    "los", "un", "una", "unos", "unas", "en",
    "es", "son", "se", "que", "qué", "cual",
    "cuál", "cuales", "cuáles", "para", "por",
    "con", "y", "o", "su", "sus", "mi", "me",
}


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


