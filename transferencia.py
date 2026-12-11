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
    {
        "numero": 2,
        "fecha": "2026-12-10",
        "sistema": "Ubuntu 24.04.5 LTS",
        "python": "3.13.10",
        "commit": "a0ad83fcbe28d93298a65e6edf7aedffb6d890ea",
        "minutos": 437 / 60,
        "segundos": 437,
        "preguntas_al_autor": None,
        "llego_a_respuesta": True,
        "asistida": True,
        "independiente": False,
        "inicio": "2026-12-10T21:23:58-03:00",
        "primera_respuesta": "2026-12-10T21:31:15-03:00",
        "alcance_tiempo": "Desde clonacion; excluye preparacion de Python.",
        "pruebas_aprobadas": 552,
        "pruebas_omitidas": 3,
        "subpruebas_aprobadas": 227,
        "escenarios_aprobados": 4,
        "escenarios_parciales": 1,
        "escenarios_fallidos": 1,
        "evidencias_verificadas": 40,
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
    {
        "id": "T-09",
        "pasada": 2,
        "momento": "tarea 3",
        "que_paso": "Se reprodujo la recuperacion de un documento "
                    "de reclamos ante una consulta de cancelacion.",
        "pregunto": False,
        "origen": "ejecucion_funcional",
        "causa": "producto",
        "arreglo": "Conservar LIM-10 y registrar su reproducibilidad "
                   "en la segunda pasada.",
        "evidencia": "pasada2_tarea3.txt",
        "ref": "LIM-10",
        "estado": "declarada",
    },
    {
        "id": "T-10",
        "pasada": 2,
        "momento": "tarea 5A",
        "que_paso": "Se reprodujo la recuperacion de la seccion "
                    "de alcance en lugar de los requisitos generales.",
        "pregunto": False,
        "origen": "ejecucion_funcional",
        "causa": "producto",
        "arreglo": "Conservar LIM-11 y registrar su reproducibilidad "
                   "en la segunda pasada.",
        "evidencia": "pasada2_tarea5a.txt",
        "ref": "LIM-11",
        "estado": "declarada",
    },
]


# Modalidad de evaluacion adoptada por VyOps.
# La modalidad independiente conserva sus criterios originales.
MODALIDAD = "homelab"

MODALIDADES = (
    "independiente",
    "homelab",
)

# Registro de la transferencia tecnica ejecutada por el autor.
# Las evidencias originales se conservan fuera del repositorio.
# Estos datos no certifican autonomia de un lector independiente.
HOMELAB = {
    "fecha_validacion": "2026-12-10",
    "entornos_limpios": [1, 2],
    "instalaciones_desde_cero": [1, 2],
    "codigos_pytest": {
        1: 0,
        2: 0,
    },
    "escenarios": {
        1: {
            "tarea1": "aprobado",
            "tarea2": "aprobado",
            "tarea3": "fallido",
            "tarea4": "aprobado",
            "tarea5a": "parcial",
            "tarea5b": "aprobado",
        },
        2: {
            "tarea1": "aprobado",
            "tarea2": "aprobado",
            "tarea3": "fallido",
            "tarea4": "aprobado",
            "tarea5a": "parcial",
            "tarea5b": "aprobado",
        },
    },
    "correcciones": [
        "T-01",
        "T-02",
        "T-03",
        "T-04",
        "T-05",
        "T-06",
    ],
    "limitaciones": {
        "LIM-10": ["T-07", "T-09"],
        "LIM-11": ["T-08", "T-10"],
    },
    "respaldo": {
        "manifiesto": "SHA256SUMS_final.txt",
        "sha256": (
            "dfb0c3f84f643c8d7ee65c84d57c92e66"
            "4e0c136b79fdc4ed51b30cf56f15923"
        ),
        "archivos_verificados": 40,
        "archivos_incorrectos": 0,
        "archivos_totales": 41,
    },
    "limpieza": {
        "recursos_temporales_eliminados": True,
        "puerto_8000_liberado": True,
        "contenedores_antes": 11,
        "contenedores_despues": 11,
        "contenedores_saludables_antes": 4,
        "contenedores_saludables_despues": 4,
    },
}

# Huellas de los archivos originales verificadas mediante SHA-256.
# No se incorporan los archivos privados de infraestructura.
EVIDENCIAS_HOMELAB = {
    'SHA256SUMS_pasada1.txt': 'b29e87184a8621d0eb694054b23df1ecdb1da34bf2909b9eec6ded86e85edc8b',
    'contenedores_antes.txt': '228f73b2ba3876ce43852348b1e4da1aaf75fb7fcfdd6f9eacf17488e8a73e2c',
    'contenedores_antes_pasada2.txt': '228f73b2ba3876ce43852348b1e4da1aaf75fb7fcfdd6f9eacf17488e8a73e2c',
    'contenedores_despues_pasada1.txt': '228f73b2ba3876ce43852348b1e4da1aaf75fb7fcfdd6f9eacf17488e8a73e2c',
    'contenedores_despues_pasada2.txt': '228f73b2ba3876ce43852348b1e4da1aaf75fb7fcfdd6f9eacf17488e8a73e2c',
    'disco_antes.txt': '9a2585da1a26dfc251a3b0d634f924716c2088da43242d0a39f6004f8881ac50',
    'disco_despues_pasada2.txt': '7d4403c07862b349a4378c4ada5aa3d15a2241f0e07b6555ecf6deb6753c3f12',
    'memoria_antes.txt': '98fe1430adea8eb404cda6f80fa4b6e865e9b221d9e17f21ffef91e0f9db6595',
    'memoria_despues_pasada2.txt': '3414e818eba033ff680674382cfb64642000a420e856f68f5be2fe153341f124',
    'pasada1.pid': 'ff89ddc2f569a9c1d538f5d2994b3c6d80ffb1537f2b23da514174c72dbf45d9',
    'pasada1_inicio.txt': 'f298466e9548d8fe44e1a9ae3c5bc8c13d73574efa770e48d87b7c553230580b',
    'pasada1_primera_respuesta.txt': 'e5d6d13122553486ae63ab0eda52e2c143517bc879cffeaa2913689ed32c8077',
    'pasada1_servidor.log': '022e1078b83e755e94b721f06afc6ac0d49d0c51e59ac389d4d01f063da57caa',
    'pasada1_tarea1.txt': 'da9972d91732fbf119635542b58d1645e65ba4ff19808f7246b8fa183aa0db3b',
    'pasada1_tarea2.txt': '3ba953da7feddc94ee061c26259eab9d881af4c72fcb24bd4bb239c51dea688d',
    'pasada1_tarea3.txt': '5904a54b666c2051b5fe857ceedd024a086f57dd7d887d76619527d4d62a541b',
    'pasada1_tarea4.txt': 'a551164b7fbd1400d0fb453e0a103ec18e0ca7c5585afe3a7d4da59d4d4275af',
    'pasada1_tarea5a.txt': '90d944d1632034d471b28c1cb0b07604541c8901f457b13644f5b3efc98a4265',
    'pasada1_tarea5b.txt': 'b0af30b0b964412e13295ee118ec8118c520a9f6fa7fb3836503b17a62b2c6e7',
    'pasada2.pid': 'bb6ee4b25e8fb52dc9618fdaa7092dab0b104855c6016225763af85ea866e1cb',
    'pasada2_503.pid': 'f708c8f121f2f5d991e5e79585969ad5394d1e92df9a7f5fed533398a9b8d61f',
    'pasada2_api.txt': 'e3a66ec25c1a10ef21a7e4f0432a56e0b117fbca97e5be8ae18567c9c3e55a93',
    'pasada2_ejemplos_503.txt': 'd4c9e77d1dd6f50344aa1ed2f1c9e4d69a1cdbad0cc9c697b3ef15dd5e1ed7fa',
    'pasada2_ejemplos_http.txt': 'c8040651517844ae0a3f3c136ce9fa456fada39c90bf7f2ca59433a274a9bdc2',
    'pasada2_inicio.txt': 'ba96b432d00020cf617cb1c1e200b6efd49b869856ddb0118cade14aeed8dca0',
    'pasada2_primera_respuesta.txt': 'ea54bd1a05ab3ff48aa7d3488e90eadc865311a249e0d781849bb12a035fdd59',
    'pasada2_pytest.txt': 'fb9b62ba55e51f6eb73fc8e00cdd8ec891ab5794319b6c98ef07df2ebb257c86',
    'pasada2_pytest_exit.txt': '9a271f2a916b0b6ee6cecb2426f0b3206ef074578be55d9bc94f6f3fe3ab86aa',
    'pasada2_readme.txt': '274e884b4d01121b45367ca822566e546d7e49dcfb7921b1f70c31e20c3fe6ca',
    'pasada2_riesgos.txt': '6ac95862d4d253639fad2fd476e961ea5b6936730b0354d52cb60b0d47f3f9e3',
    'pasada2_servidor.log': '0d7f6335e38aae807dc1e5299b6db4b277e5c55da56539f0c5651daf4e0c5f7d',
    'pasada2_servidor_503.log': '7f279c5ec321f3ad67d7e81d7f7b57d4c484dd70353bd0b19fdfb94d876634ca',
    'pasada2_tarea1.txt': '4301c9c75f82a7cdba3272a15011dd10d9909035bd2f37ce5d35e33d17f7fe62',
    'pasada2_tarea2.txt': 'e635ad19720ad0d7df53ce9712499c42b4081980566ec9df9bc3b2516c431c1b',
    'pasada2_tarea3.txt': '7fd330e400c2b333977bc293e8e624b1b0a0d1ab207e898a31e4e2e4da3c53c3',
    'pasada2_tarea4.txt': 'dbd7ce1ef1b2e56486915e4b68c4fb91a8a35bfb20a5257d7f98e763f6a498c3',
    'pasada2_tarea5a.txt': '6076d979a7713cca737fa3323cfa0ef554c32e91a0745fe8ffaaac300382fc90',
    'pasada2_tarea5b.txt': '952aa8be7125271dad2855d199c6e51b9a8cfa6596a3510c2b8296af838cbb46',
    'puertos_antes.txt': 'ea363c15ea486f35f98ea9f94e1213a56784eab97eff2ee36cbc53ec8b8462cc',
    'puertos_despues_pasada2.txt': 'ea363c15ea486f35f98ea9f94e1213a56784eab97eff2ee36cbc53ec8b8462cc',
}
