"""Genera docs/api.md ejecutando ejemplos contra VyOps.

Uso:
    python generar_api_md.py
    python generar_api_md.py --comprobar

La documentacion se obtiene del contrato OpenAPI y de
respuestas HTTP reales en un entorno controlado.

Ejecutar desde la raiz del repositorio.
"""

import json
import shlex
import sys
import tempfile

from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from ejemplos_api import EJEMPLOS, SALUD_CAMPOS
from servicio.main import app
from servidor_e2e import dependencias_simuladas


BASE_DIR = Path(__file__).resolve().parent
SALIDA = BASE_DIR / "docs" / "api.md"
BASE = "http://127.0.0.1:8000"
CORRECTA = "Respuesta correcta."


def regla(esquema):
    """Resume las restricciones de un campo OpenAPI."""
    partes = []

    if "minLength" in esquema and "maxLength" in esquema:
        minimo = esquema["minLength"]
        maximo = esquema["maxLength"]

        partes.append(
            f"{minimo} a {maximo} caracteres"
        )

    elif "minLength" in esquema:
        partes.append(
            f"minimo {esquema['minLength']} caracteres"
        )

    elif "maxLength" in esquema:
        partes.append(
            f"maximo {esquema['maxLength']} caracteres"
        )

    if "pattern" in esquema:
        partes.append(
            f"formato `{esquema['pattern']}`"
        )

    return ", ".join(partes) or "sin restriccion"


def esquema_de(spec, ref):
    """Resuelve una referencia a un modelo OpenAPI."""
    return spec["components"]["schemas"][
        ref.rsplit("/", 1)[1]
    ]


def curl(ej):
    """Construye una peticion curl para una terminal POSIX."""
    metodo = ej["metodo"].upper()
    url = shlex.quote(f"{BASE}{ej['ruta']}")

    orden = f"curl -sS -i {url}"

    if metodo != "GET" or "json" in ej:
        orden = f"curl -sS -i -X {metodo} {url}"

    if "json" in ej:
        cuerpo = json.dumps(
            ej["json"],
            ensure_ascii=True,
        )

        orden += (
            " \\\n"
            '  -H "Content-Type: application/json" \\\n'
            f"  -d {shlex.quote(cuerpo)}"
        )

    return orden


def python_de(ej):
    """Genera una peticion Python equivalente al ejemplo curl."""
    metodo = ej["metodo"].upper()
    url = f"{BASE}{ej['ruta']}"

    argumentos = [repr(url)]

    if "json" in ej:
        argumentos.append(f"json={ej['json']!r}")

    argumentos.append(
        "timeout=10" if metodo == "GET" else "timeout=15"
    )

    argumentos.append("trust_env=False")

    llamada = (
        f"httpx2.{metodo.lower()}"
        f"({', '.join(argumentos)})"
    )

    return (
        'python -c "import httpx2; '
        f'r = {llamada}; '
        'print(r.status_code, r.json())"'
    )


def ejecutar(cliente, ej):
    """Ejecuta una peticion y devuelve su respuesta HTTP real."""
    argumentos = {}

    if "json" in ej:
        argumentos["json"] = ej["json"]

    respuesta = cliente.request(
        ej["metodo"],
        ej["ruta"],
        **argumentos,
    )

    return respuesta.status_code, respuesta.json()


def ruta_de(ejemplo_ruta):
    """Asocia una ruta de ejemplo con su operacion OpenAPI."""

    # VyOps actualmente no tiene parametros de ruta.
    # Se conserva esta funcion para futuras extensiones.
    return ejemplo_ruta


def abrir_cliente(ej, pila, temporal):
    """Configura un cliente aislado para el escenario solicitado."""
    escenario = ej.get("escenario", "normal")

    permitidos = {
        "normal",
        "modelo_no_disponible",
        "error_interno",
    }

    if escenario not in permitidos:
        raise ValueError(
            f"Escenario desconocido: {escenario}"
        )

    entorno = {
        "ENTORNO": "desarrollo",
        "MODELO": (
            "real"
            if escenario == "modelo_no_disponible"
            else "simulado"
        ),
        "GEMINI_API_KEY": "",
        "PERMITIR_RESPALDO": "0",
        "VYOPS_REGISTROS_DIR": str(temporal),
    }

    pila.enter_context(
        patch.dict("os.environ", entorno)
    )

    pila.enter_context(
        dependencias_simuladas()
    )

    if escenario == "error_interno":
        objetivo = (
            "servicio.logica.obtener_salud"
            if ej["ruta"] == "/salud"
            else "servicio.logica.responder"
        )

        pila.enter_context(
            patch(
                objetivo,
                side_effect=RuntimeError(
                    "Fallo controlado de prueba"
                ),
            )
        )

    return pila.enter_context(
        TestClient(
            app,
            raise_server_exceptions=False,
        )
    )


def normalizar_respuesta(cuerpo):
    """Estabiliza exclusivamente el identificador de trazabilidad."""

    if not isinstance(cuerpo, dict):
        return cuerpo

    normalizado = cuerpo.copy()

    if "trace_id" in normalizado:
        trace_id = normalizado["trace_id"]

        if not isinstance(trace_id, str) or not trace_id.strip():
            raise ValueError(
                "Identificador de trazabilidad invalido"
            )

        # El identificador cambia en cada ejecucion.
        # No se modifican respuestas, fuentes ni estados.
        normalizado["trace_id"] = "<trace_id generado>"

    return normalizado


def seccion_ejemplo(cliente, ej):
    """Documenta la peticion y la respuesta obtenida del servicio."""
    estado, cuerpo = ejecutar(cliente, ej)

    texto = json.dumps(
        normalizar_respuesta(cuerpo),
        ensure_ascii=False,
        indent=2,
    )

    lineas = [
        f"#### {ej['id']}. {ej['titulo']}",
        "",
    ]

    escenario = ej.get("escenario", "normal")

    if escenario == "modelo_no_disponible":
        lineas += [
            "**Condicion controlada:** modelo real sin clave "
            "y respaldo deshabilitado.",
            "",
        ]

    elif escenario == "error_interno":
        lineas += [
            "**Condicion controlada:** excepcion provocada "
            "en la capa de servicio mediante TestClient y mock.",
            "",
            "Este fallo no se reproduce solamente con curl "
            "ni con el cliente Python sin provocar la excepcion.",
            "",
        ]

    lineas += [
        "```bash",
        curl(ej),
        "```",
        "",
        "En Windows PowerShell, o si prefieres Python:",
        "",
        "```powershell",
        python_de(ej),
        "```",
        "",
        f"Respuesta: estado **{estado}**.",
        "",
        "```json",
        texto,
        "```",
        "",
    ]

    return lineas


def datos_extra(ruta):
    """Documenta campos adicionales del contrato de salud."""

    if ruta != "/salud":
        return []

    lineas = [
        "**Campos de la respuesta**",
        "",
        "| Campo | Significado |",
        "|---|---|",
    ]

    for nombre, significado in SALUD_CAMPOS.items():
        lineas.append(
            f"| `{nombre}` | {significado} |"
        )

    return lineas + [""]


def seccion_operacion(cliente, spec, metodo, ruta, op):
    """Documenta una operacion a partir del contrato OpenAPI."""

    titulo = f"## {metodo.upper()} {ruta}"

    lineas = [
        titulo,
        "",
        op.get("summary", titulo).rstrip(".") + ".",
        "",
    ]

    if op.get("description"):
        lineas += [
            op["description"],
            "",
        ]

    # Documentar parametros declarados por la operacion.
    for parametro in op.get("parameters", []):
        esquema = parametro.get("schema", {})

        obligatorio = (
            "Si" if parametro.get("required") else "No"
        )

        lineas += [
            f"**Parametro de {parametro['in']}**",
            "",
            "| Nombre | Tipo | Obligatorio | Regla | Descripcion |",
            "|---|---|---|---|---|",
            f"| `{parametro['name']}` "
            f"| {esquema.get('type', 'no especificado')} "
            f"| {obligatorio} "
            f"| {regla(esquema)} "
            f"| {parametro.get('description', '')} |",
            "",
        ]

    # Resolver el modelo de entrada directamente desde OpenAPI.
    if "requestBody" in op:
        entrada = op["requestBody"]["content"]
        esquema = entrada["application/json"]["schema"]

        if "$ref" in esquema:
            esquema = esquema_de(
                spec,
                esquema["$ref"],
            )

        campos = esquema.get("properties", {})
        requeridos = esquema.get("required", [])

        lineas += [
            "**Cuerpo (JSON)**",
            "",
            "| Campo | Tipo | Obligatorio | Regla | Descripcion |",
            "|---|---|---|---|---|",
        ]

        for nombre, campo in campos.items():
            obligatorio = (
                "Si" if nombre in requeridos else "No"
            )

            lineas.append(
                f"| `{nombre}` "
                f"| {campo.get('type', 'no especificado')} "
                f"| {obligatorio} "
                f"| {regla(campo)} "
                f"| {campo.get('description', '')} |"
            )

        lineas.append("")

    # Documentar los estados HTTP y sus modelos de respuesta.
    lineas += [
        "**Respuestas**",
        "",
        "| Estado | Significado | Modelo |",
        "|---|---|---|",
    ]

    for codigo, respuesta in op["responses"].items():
        significado = (
            CORRECTA
            if codigo == "200"
            else respuesta.get("description", "")
        )

        esquema = (
            respuesta
            .get("content", {})
            .get("application/json", {})
            .get("schema", {})
        )

        referencia = esquema.get("$ref")

        modelo = (
            referencia.rsplit("/", 1)[1]
            if referencia
            else "Sin esquema declarado"
        )

        lineas.append(
            f"| {codigo} | {significado} | {modelo} |"
        )

    lineas.append("")
    lineas += datos_extra(ruta)
    lineas += [
        "**Ejemplos**",
        "",
    ]

    # Asociar cada peticion con su operacion.
    for ejemplo in EJEMPLOS:
        coincide = (
            ejemplo["metodo"] == metodo.upper()
            and ruta_de(ejemplo["ruta"]) == ruta
        )

        if not coincide:
            continue

        # Cada ejemplo utiliza su propio entorno controlado.
        with tempfile.TemporaryDirectory(
            prefix="vyops-api-md-"
        ) as temporal:
            with ExitStack() as pila:
                cliente_ejemplo = abrir_cliente(
                    ejemplo,
                    pila,
                    temporal,
                )

                lineas += seccion_ejemplo(
                    cliente_ejemplo,
                    ejemplo,
                )

    return lineas


def seccion_errores(spec):
    """Documenta el contrato comun y sus excepciones conocidas."""

    esquema = esquema_de(
        spec,
        "#/components/schemas/ErrorRespuesta",
    )

    requeridos = esquema.get("required", [])

    lineas = [
        "## Formato de los errores",
        "",
        "VyOps utiliza un contrato comun para los errores HTTP.",
        "",
        "| Campo | Tipo | Obligatorio | Descripcion |",
        "|---|---|---|---|",
    ]

    for nombre, campo in esquema["properties"].items():
        obligatorio = (
            "Si" if nombre in requeridos else "No"
        )

        lineas.append(
            f"| `{nombre}` "
            f"| {campo.get('type', 'no especificado')} "
            f"| {obligatorio} "
            f"| {campo.get('description', '')} |"
        )

    detalle = esquema_de(
        spec,
        "#/components/schemas/DetalleError",
    )

    lineas += [
        "",
        "### Detalles de validacion",
        "",
        "| Campo | Tipo | Descripcion |",
        "|---|---|---|",
    ]

    for nombre, campo in detalle["properties"].items():
        lineas.append(
            f"| `{nombre}` "
            f"| {campo.get('type', 'no especificado')} "
            f"| {campo.get('description', '')} |"
        )

    lineas += [
        "",
        "### Excepcion del contrato comun",
        "",
        "GET /salud con estado 503 devuelve una estructura "
        "diferente del modelo ErrorRespuesta.",
        "",
        "Esta respuesta contiene los campos estado, "
        "modelo_activo y motivo.",
        "",
        "OpenAPI declara el estado 503 de esta operacion "
        "sin un esquema de respuesta asociado.",
        "",
        "El ejemplo E-09 muestra la respuesta obtenida "
        "directamente del servicio.",
        "",
        "### Abstencion segura",
        "",
        "Una consulta valida sin evidencia documental "
        "suficiente devuelve HTTP 200.",
        "",
        "El estado abstencion_segura y la lista vacia de "
        "fuentes permiten distinguir este resultado de "
        "una respuesta documental fundamentada.",
        "",
    ]

    return lineas


def sin_ejemplos(spec):
    """Identifica operaciones OpenAPI sin ejemplos ejecutables."""

    cubiertas = {
        (
            ej["metodo"].upper(),
            ruta_de(ej["ruta"]),
        )
        for ej in EJEMPLOS
    }

    return [
        f"{metodo.upper()} {ruta}"
        for ruta, metodos in spec["paths"].items()
        for metodo in metodos
        if metodo.lower() in {
            "get", "post", "put", "patch",
            "delete", "head", "options", "trace",
        }
        and (metodo.upper(), ruta) not in cubiertas
    ]


def documento():
    """Construye la referencia completa de la API de VyOps."""

    spec = app.openapi()

    faltan = sin_ejemplos(spec)

    if faltan:
        raise ValueError(
            "sin ejemplos: " + ", ".join(faltan)
        )

    lineas = [
        "# Referencia de la API",
        "",
        "Generado por `generar_api_md.py` a partir del "
        "contrato OpenAPI y de peticiones ejecutadas "
        "contra la aplicacion FastAPI de VyOps.",
        "",
        "**No editar manualmente.**",
        "",
        f"Version de la API: {spec['info']['version']}",
        "",
        f"Version de OpenAPI: {spec['openapi']}",
        "",
        f"Direccion base: {BASE}",
        "",
        f"Ejemplos ejecutables: {len(EJEMPLOS)}",
        "",
        "## Condiciones de ejecucion",
        "",
        "Los ejemplos utilizan TestClient y proveedores "
        "simulados, sin consumir servicios externos.",
        "",
        "Los registros generados durante la ejecucion "
        "se mantienen en directorios temporales.",
        "",
        "El campo trace_id se sustituye por un marcador "
        "estable para permitir comparaciones reproducibles.",
        "",
        "El contenido de las respuestas, las fuentes "
        "y los estados HTTP se conservan.",
        "",
        "Los errores 500 se provocan mediante excepciones "
        "controladas. Los errores 503 se obtienen solicitando "
        "el modelo real sin credenciales ni respaldo.",
        "",
        "## Como reproducir las peticiones",
        "",
        "Para los ejemplos normales, iniciar el servidor "
        "en modalidad E2E simulada siguiendo el README.",
        "",
        "Los comandos curl utilizan sintaxis POSIX "
        "(Linux, Ubuntu o Git Bash).",
        "",
        "La opcion -i muestra las cabeceras y el estado HTTP.",
        "La opcion -sS oculta la barra de progreso sin "
        "ocultar errores de transporte.",
        "",
        "En Windows PowerShell se puede utilizar "
        "Invoke-RestMethod para las peticiones normales.",
        "",
        "```powershell",
        'Invoke-RestMethod -Uri "http://127.0.0.1:8000/salud"',
        "```",
        "",
        "```powershell",
        '$cuerpo = @{ pregunta = "Cual es el horario de '
        'atencion presencial los viernes?" } | ConvertTo-Json',
        'Invoke-RestMethod -Method Post '
        '-Uri "http://127.0.0.1:8000/consultas" '
        '-ContentType "application/json" -Body $cuerpo',
        "```",
        "",
        "Los escenarios controlados requieren las "
        "condiciones indicadas en cada ejemplo.",
        "",
        "### Reproducir HTTP 503",
        "",
        "Detener primero cualquier instancia de VyOps que "
        "utilice el puerto 8000.",
        "",
        "Utilizar una terminal nueva, con el entorno virtual "
        "activo y desde la raiz del repositorio.",
        "",
        "Seleccionar el modelo real sin credenciales "
        "y deshabilitar el respaldo.",
        "",
        'La configuracion se aplica exclusivamente al proceso Python.',
        '',
        'Se deshabilita la carga de dotenv para evitar recuperar',
        'credenciales almacenadas en el archivo .env.',
        '',
        'No modificar ni eliminar el archivo .env existente.',
        '',
        '**Windows PowerShell:**',
        '',
        '```powershell',
        "@'",
        'import os',
        '',
        'os.environ["ENTORNO"] = "desarrollo"',
        'os.environ["MODELO"] = "real"',
        'os.environ["GEMINI_API_KEY"] = ""',
        'os.environ["PERMITIR_RESPALDO"] = "0"',
        'os.environ["PYTHON_DOTENV_DISABLED"] = "1"',
        '',
        'os.environ.pop("GOOGLE_API_KEY", None)',
        '',
        'assert not os.environ.get("GEMINI_API_KEY")',
        'assert not os.environ.get("GOOGLE_API_KEY")',
        'assert os.environ["PERMITIR_RESPALDO"] == "0"',
        '',
        'print("Credenciales deshabilitadas: PASS")',
        'print("Respaldo deshabilitado: PASS")',
        'print("Carga dotenv deshabilitada: PASS")',
        '',
        'import uvicorn',
        '',
        'uvicorn.run(',
        '    "servicio.main:app",',
        '    host="127.0.0.1",',
        '    port=8000,',
        '    access_log=False,',
        ')',
        "'@ | python -",
        '```',
        '',
        '**Linux Bash:**',
        '',
        '```bash',
        "python - <<'PY'",
        'import os',
        '',
        'os.environ["ENTORNO"] = "desarrollo"',
        'os.environ["MODELO"] = "real"',
        'os.environ["GEMINI_API_KEY"] = ""',
        'os.environ["PERMITIR_RESPALDO"] = "0"',
        'os.environ["PYTHON_DOTENV_DISABLED"] = "1"',
        '',
        'os.environ.pop("GOOGLE_API_KEY", None)',
        '',
        'assert not os.environ.get("GEMINI_API_KEY")',
        'assert not os.environ.get("GOOGLE_API_KEY")',
        'assert os.environ["PERMITIR_RESPALDO"] == "0"',
        '',
        'print("Credenciales deshabilitadas: PASS")',
        'print("Respaldo deshabilitado: PASS")',
        'print("Carga dotenv deshabilitada: PASS")',
        '',
        'import uvicorn',
        '',
        'uvicorn.run(',
        '    "servicio.main:app",',
        '    host="127.0.0.1",',
        '    port=8000,',
        '    access_log=False,',
        ')',
        'PY',
        '```',
        '',
        'El procedimiento se ha validado funcionalmente en Windows y Ubuntu 24.04.5 LTS.',
        'La segunda pasada de transferencia confirmo los ejemplos E-09 y E-10',
        'mediante Bash y Python, con cuatro ejecuciones HTTP 503 correctas.',
        '',
        'La validacion se realizo el 10 de diciembre de 2026 con Python 3.13.10,',
        'sin credenciales reales, sin respaldo y con el servicio restringido a localhost.',
        '',
        "Desde una segunda terminal, ejecutar las peticiones "
        "de los ejemplos E-09 y E-10.",
        "",
        "En PowerShell, utilizar curl.exe para observar "
        "el estado HTTP de la respuesta de salud:",
        "",
        "```powershell",
        "curl.exe -sS -i http://127.0.0.1:8000/salud",
        "```",
        "",
        'Para comprobar POST /consultas desde PowerShell:',
        '',
        '```powershell',
        '$cuerpo = @{',
        '    pregunta = "Cual es el horario de atencion presencial los viernes?"',
        '} | ConvertTo-Json -Compress',
        '',
        '$cuerpo | curl.exe -sS -i --max-time 15 `',
        '    -X POST http://127.0.0.1:8000/consultas `',
        '    -H "Content-Type: application/json" `',
        '    --data-binary "@-"',
        '```',
        '',
        "El resultado esperado es HTTP 503.",
        "",
        "GET /salud devuelve su contrato especial de error.",
        "POST /consultas devuelve el contrato ErrorRespuesta "
        "con codigo MODELO_NO_DISPONIBLE.",
        "",
        "No se necesitan credenciales reales para este escenario.",
        "",
        "Detener el servidor con Ctrl+C y cerrar la terminal "
        "utilizada para esta configuracion temporal.",
        "",
        "Para volver al funcionamiento normal, iniciar "
        "una nueva terminal y seguir el arranque E2E "
        "simulado descrito en el README.",
        "",
    ]

    metodos_http = {
        "get", "post", "put", "patch",
        "delete", "head", "options", "trace",
    }

    for ruta, metodos in spec["paths"].items():
        for metodo, op in metodos.items():

            if metodo.lower() not in metodos_http:
                continue

            lineas += seccion_operacion(
                None,
                spec,
                metodo,
                ruta,
                op,
            )

    lineas += seccion_errores(spec)

    return "\n".join(lineas).rstrip() + "\n"


def main(argumentos):
    """Genera la referencia o comprueba su vigencia."""

    if argumentos not in ([], ["--comprobar"]):
        print(
            "Uso: python generar_api_md.py [--comprobar]"
        )
        return 2

    faltan = sin_ejemplos(app.openapi())

    if faltan:
        print("sin ejemplos: " + ", ".join(faltan))
        return 1

    texto = documento()

    if "--comprobar" in argumentos:

        if not SALIDA.is_file():
            print(f"{SALIDA} no existe")
            print("ejecuta python generar_api_md.py")
            return 1

        actual = SALIDA.read_text(encoding="utf-8")

        if actual != texto:
            print(
                f"{SALIDA} esta desactualizado: "
                "ejecuta python generar_api_md.py"
            )
            return 1

        print(f"{SALIDA} esta al dia con el servicio")
        return 0

    SALIDA.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    SALIDA.write_text(
        texto,
        encoding="utf-8",
    )

    print(
        f"escrito {SALIDA}: "
        f"{len(EJEMPLOS)} ejemplos ejecutados"
    )

    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
