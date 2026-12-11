"""Registro estructurado de la transferencia tecnica de VyOps.

La actividad se realiza en un entorno Ubuntu independiente,
mediante una prueba asistida por el autor del proyecto.

No sustituye una transferencia humana independiente.
Los resultados corresponden a ejecuciones observadas.
"""

LECTOR = "Autor de VyOps en homelab Ubuntu 24.04.5 LTS"

META = {
    "minutos": 30,
    "preguntas": 0,
}

CAUSAS = (
    "documentacion",
    "entorno",
    "expectativa",
    "producto",
)

ESTADOS = (
    "pendiente",
    "resuelta",
    "declarada",
)

PASADAS = [
    {
        "numero": 1,
        "fecha": "2026-12-10",
        "sistema": "Ubuntu 24.04.5 LTS",
        "python": "3.13.10",
        "commit": "2362e5a89bc563245da7c38d2b3b133e4c6c4bfe",
        "minutos": 383 / 60,
        "segundos": 383,
        "preguntas_al_autor": None,
        "llego_a_respuesta": True,
        "asistida": True,
        "independiente": False,
        "inicio": "2026-12-10T19:50:58-03:00",
        "primera_respuesta": "2026-12-10T19:57:21-03:00",
        "alcance_tiempo": "Desde clonacion; excluye preparacion de Python.",
        "pruebas_aprobadas": 545,
        "pruebas_omitidas": 3,
        "subpruebas_aprobadas": 227,
        "escenarios_aprobados": 4,
        "escenarios_parciales": 1,
        "escenarios_fallidos": 1,
        "evidencias_verificadas": 15,
    },
]

OBSERVACIONES = [
    {
        "id": "T-01",
        "pasada": 1,
        "momento": "instalacion",
        "que_paso": "La guia no contiene un bloque completo "
                    "de instalacion para Linux.",
        "pregunto": False,
        "origen": "revision_documental",
        "causa": "entorno",
        "arreglo": "Incorporar instrucciones completas para Linux.",
        "verificacion": ("README.md", "Instalacion en Linux"),
        "estado": "resuelta",
    },
    {
        "id": "T-02",
        "pasada": 1,
        "momento": "configuracion",
        "que_paso": "Las variables del arranque E2E se presentan "
                    "con sintaxis de PowerShell.",
        "pregunto": False,
        "origen": "revision_documental",
        "causa": "entorno",
        "arreglo": "Documentar las variables de entorno en Bash.",
        "verificacion": ("README.md", "export MODELO="),
        "estado": "resuelta",
    },
    {
        "id": "T-03",
        "pasada": 1,
        "momento": "comprobacion HTTP",
        "que_paso": "La guia utiliza curl.exe para comprobar "
                    "el estado del servicio.",
        "pregunto": False,
        "origen": "revision_documental",
        "causa": "entorno",
        "arreglo": "Agregar comandos curl compatibles con Linux.",
        "verificacion": ("README.md", "curl -sS -i"),
        "estado": "resuelta",
    },
    {
        "id": "T-04",
        "pasada": 1,
        "momento": "arranque",
        "que_paso": "El arranque E2E documentado escucha en todas "
                    "las interfaces y requiere una adaptacion "
                    "para limitarlo a localhost.",
        "pregunto": False,
        "origen": "revision_documental",
        "causa": "documentacion",
        "arreglo": "Documentar un arranque E2E restringido "
                   "a localhost.",
        "verificacion": ("README.md", "Arranque E2E en localhost"),
        "estado": "resuelta",
    },
    {
        "id": "T-05",
        "pasada": 1,
        "momento": "revision de la API",
        "que_paso": "Los ejemplos curl no muestran directamente "
                    "el codigo de estado HTTP.",
        "pregunto": False,
        "origen": "revision_documental",
        "causa": "documentacion",
        "arreglo": "Incorporar la opcion -i en el generador "
                   "de ejemplos curl.",
        "verificacion": ("docs/api.md", "curl -sS -i"),
        "estado": "resuelta",
    },
    {
        "id": "T-06",
        "pasada": 1,
        "momento": "revision de errores",
        "que_paso": "La reproduccion del estado 503 no incluye "
                    "todos los comandos de configuracion.",
        "pregunto": False,
        "origen": "revision_documental",
        "causa": "documentacion",
        "arreglo": "Documentar comandos reproducibles para "
                   "el escenario de modelo no disponible.",
        "verificacion": ("docs/api.md", "Reproducir HTTP 503"),
        "estado": "resuelta",
    },
    {
        "id": "T-07",
        "pasada": 1,
        "momento": "tarea 3",
        "que_paso": "Una consulta sobre cancelacion recupero "
                    "ejemplos de reclamos y sugerencias.",
        "pregunto": False,
        "origen": "ejecucion_funcional",
        "causa": "producto",
        "arreglo": "Registrar la limitacion de pertinencia "
                   "documental del recuperador simulado.",
        "evidencia": "pasada1_tarea3.txt",
        "ref": "LIM-10",
        "estado": "declarada",
    },
    {
        "id": "T-08",
        "pasada": 1,
        "momento": "tarea 5A",
        "que_paso": "Una consulta sobre requisitos de permisos "
                    "recupero la seccion de alcance en lugar "
                    "de los antecedentes generales.",
        "pregunto": False,
        "origen": "ejecucion_funcional",
        "causa": "producto",
        "arreglo": "Registrar la limitacion de suficiencia "
                   "contextual del recuperador simulado.",
        "evidencia": "pasada1_tarea5a.txt",
        "ref": "LIM-11",
        "estado": "declarada",
    },
]
