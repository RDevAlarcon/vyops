"""Verifica la reproducibilidad de VyOps desde un clon limpio.

Uso:
    python probar_en_frio.py

El recorrido utiliza exclusivamente los archivos versionados
y las instrucciones del README que llegan al clon temporal.
"""

import json
import os
import socket
import subprocess
import sys
import tempfile
import textwrap
import time
import urllib.request
from pathlib import Path

from verificar_readme import README, cuerpo_de


BASE_DIR = Path(__file__).resolve().parent
WINDOWS = os.name == "nt"
PUERTO = 8000

PREGUNTA = (
    "Cual es el horario de atencion presencial los viernes?"
)

PREGUNTA_SIN_EVIDENCIA = (
    "Cual sera el precio del dolar en 2035?"
)

FUENTE_ESPERADA = "atencion_ciudadana/canales_horarios.md"


def lineas_de_codigo(texto, clave, contiene=None):
    """Extrae las instrucciones de un bloque de la seccion indicada."""
    cuerpo = cuerpo_de(texto, clave)

    for bloque in cuerpo.split("```")[1::2]:
        lineas = [
            linea.strip()
            for linea in bloque.splitlines()[1:]
        ]

        lineas = [
            linea
            for linea in lineas
            if linea and not linea.startswith("#")
        ]

        if contiene is None or any(
            contiene in linea for linea in lineas
        ):
            return lineas

    return []


def ejecutar(orden, carpeta, entorno, timeout=600):
    """Ejecuta un comando sin interpretar instrucciones de shell."""
    resultado = subprocess.run(
        orden,
        shell=False,
        cwd=carpeta,
        env=entorno,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        check=False,
    )

    salida = [
        linea.strip()
        for linea in (
            resultado.stdout + "\n" + resultado.stderr
        ).splitlines()
        if linea.strip()
    ]

    ultima = salida[-1][:180] if salida else ""

    return resultado.returncode, ultima


def carpeta_scripts(venv):
    """Localiza los ejecutables del entorno virtual."""
    return venv / ("Scripts" if WINDOWS else "bin")


def detener(proceso):
    """Detiene exclusivamente el proceso iniciado por la prueba."""
    if proceso.poll() is not None:
        return

    if WINDOWS:
        subprocess.run(
            ["taskkill", "/F", "/T", "/PID", str(proceso.pid)],
            capture_output=True,
            timeout=15,
            check=False,
        )
    else:
        proceso.terminate()

    try:
        proceso.wait(timeout=10)
    except subprocess.TimeoutExpired:
        proceso.kill()
        proceso.wait(timeout=10)


def puerto_libre():
    """Comprueba si el puerto local admite una nueva escucha."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        if WINDOWS:
            s.setsockopt(
                socket.SOL_SOCKET,
                socket.SO_EXCLUSIVEADDRUSE,
                1,
            )

        try:
            s.bind(("0.0.0.0", PUERTO))
        except OSError:
            return False

        return True


def pedir(ruta, cuerpo=None):
    """Realiza una peticion HTTP local y devuelve su JSON."""
    datos = (
        json.dumps(cuerpo).encode("utf-8")
        if cuerpo is not None
        else None
    )

    peticion = urllib.request.Request(
        f"http://127.0.0.1:{PUERTO}{ruta}",
        data=datos,
        headers={"Content-Type": "application/json"},
    )

    # Evita utilizar proxies externos para las peticiones locales.
    cliente = urllib.request.build_opener(
        urllib.request.ProxyHandler({})
    )

    with cliente.open(peticion, timeout=5) as respuesta:
        return json.load(respuesta)


def esperar_salud(proceso, timeout=30):
    """Espera una respuesta saludable sin ocultar un cierre prematuro."""
    limite = time.monotonic() + timeout

    while time.monotonic() < limite:
        if proceso.poll() is not None:
            return None

        try:
            salud = pedir("/salud")

            if (
                salud.get("estado") == "ok"
                and salud.get("modelo_activo") == "simulado"
            ):
                return salud

        except (OSError, ValueError):
            pass

        time.sleep(0.5)

    return None


def paso(resultados, id_, nombre, ok, evidencia):
    """Registra una comprobacion y presenta su evidencia."""
    resultados.append((id_, nombre, ok, evidencia))

    marca = "PASA " if ok else "FALLA"

    linea = f"{marca} {id_} {nombre} -> {evidencia}"

    print(
        textwrap.fill(
            linea,
            width=76,
            subsequent_indent="      ",
        )
    )

    return ok


def preparar_entorno():
    """Construye un entorno independiente de la sesion de desarrollo."""
    entorno = dict(os.environ)

    variables_excluidas = {
        "PYTHONPATH",
        "PYTHONHOME",
        "VIRTUAL_ENV",
        "VIRTUAL_ENV_PROMPT",
        "GEMINI_API_KEY",
        "GOOGLE_API_KEY",
        "ENTORNO",
        "MODELO",
        "PERMITIR_RESPALDO",
        "API_URL",
    }

    for nombre in list(entorno):
        if (
            nombre.upper() in variables_excluidas
            or nombre.upper().startswith("VYOPS_")
        ):
            entorno.pop(nombre, None)

    entorno["PYTHONUTF8"] = "1"
    entorno["PYTHONNOUSERSITE"] = "1"

    return entorno


def python_del_entorno(clon):
    """Devuelve la ruta absoluta al Python del entorno del clon."""
    scripts = carpeta_scripts(clon / ".venv")
    nombre = "python.exe" if WINDOWS else "python"

    return scripts / nombre


def clonar_repositorio(clon, resultados, entorno):
    """FRIO-1: obtiene exclusivamente el contenido versionado."""
    codigo, ultima = ejecutar(
        [
            "git",
            "clone",
            "--quiet",
            "--no-hardlinks",
            str(BASE_DIR),
            str(clon),
        ],
        BASE_DIR,
        entorno,
        timeout=120,
    )

    if codigo != 0:
        return paso(
            resultados,
            "FRIO-1",
            "clon limpio",
            False,
            f"git clone termino con {codigo}: {ultima}",
        )

    archivos = subprocess.run(
        ["git", "ls-files"],
        cwd=clon,
        env=entorno,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
        check=False,
    )

    cantidad = len(archivos.stdout.splitlines())

    limpio = (
        archivos.returncode == 0
        and cantidad > 0
        and (clon / "README.md").is_file()
        and not (clon / ".venv").exists()
        and not (clon / ".env").exists()
    )

    return paso(
        resultados,
        "FRIO-1",
        "clon limpio",
        limpio,
        f"{cantidad} archivos versionados; "
        f"clon sin entorno virtual ni credenciales: {limpio}",
    )


def instalar_dependencias(clon, texto, resultados, entorno):
    """FRIO-2: ejecuta las instrucciones documentadas de instalacion."""
    instrucciones = lineas_de_codigo(
        texto,
        "instalacion",
        "python -m venv",
    )

    if not instrucciones:
        return paso(
            resultados,
            "FRIO-2",
            "instalacion",
            False,
            "No se encontro el bloque de instalacion",
        )

    python_clon = python_del_entorno(clon)

    # Se utiliza el interprete base para crear un entorno independiente.
    python_base = sys._base_executable

    permitidos = {
        "python -m venv .venv",
        "python -m pip install -r requirements-dev.txt",
        "python -m pip check",
    }

    activaciones = {
        r".\.venv\Scripts\Activate.ps1",
        "source .venv/bin/activate",
    }

    ordenes = []
    ejecutadas = 0
    activaciones_omitidas = 0

    # Validar todo el bloque antes de ejecutar cualquier instruccion.
    for instruccion in instrucciones:
        if instruccion in activaciones:
            activaciones_omitidas += 1
            continue

        if instruccion not in permitidos:
            return paso(
                resultados,
                "FRIO-2",
                "instalacion",
                False,
                "Instruccion de instalacion no admitida",
            )

        ordenes.append(instruccion)

    if (
        not ordenes
        or ordenes[0] != "python -m venv .venv"
        or set(ordenes) != permitidos
        or len(ordenes) != len(permitidos)
    ):
        return paso(
            resultados,
            "FRIO-2",
            "instalacion",
            False,
            "Bloque de instalacion incompleto o duplicado",
        )

    for instruccion in ordenes:
        argumentos = instruccion.split()

        if instruccion == "python -m venv .venv":
            argumentos[0] = python_base
        else:
            if not python_clon.is_file():
                return paso(
                    resultados,
                    "FRIO-2",
                    "instalacion",
                    False,
                    "No existe el Python del entorno del clon",
                )

            argumentos[0] = str(python_clon)

        print(f"      Ejecutando: {instruccion}", flush=True)

        codigo, ultima = ejecutar(
            argumentos,
            clon,
            entorno,
            timeout=600,
        )

        if codigo != 0:
            return paso(
                resultados,
                "FRIO-2",
                "instalacion",
                False,
                f"{instruccion} termino con {codigo}: {ultima}",
            )

        ejecutadas += 1

        if instruccion == "python -m venv .venv":
            scripts = carpeta_scripts(clon / ".venv")

            entorno["PATH"] = (
                str(scripts)
                + os.pathsep
                + entorno.get("PATH", "")
            )

    return paso(
        resultados,
        "FRIO-2",
        "instalacion",
        python_clon.is_file() and ejecutadas == 3,
        f"{ejecutadas} comandos ejecutados; "
        f"{activaciones_omitidas} activacion sustituida "
        "por el interprete absoluto del clon",
    )


def ejecutar_pruebas(clon, texto, resultados, entorno):
    """FRIO-3: ejecuta las pruebas documentadas desde el clon."""
    instrucciones = lineas_de_codigo(
        texto,
        "pruebas",
        "python -m pytest -q",
    )

    if instrucciones != ["python -m pytest -q"]:
        return paso(
            resultados,
            "FRIO-3",
            "pruebas",
            False,
            "Comando de pruebas ausente o no admitido",
        )

    argumentos = instrucciones[0].split()
    argumentos[0] = str(python_del_entorno(clon))

    print(
        "      Ejecutando pytest desde el clon limpio...",
        flush=True,
    )

    codigo, ultima = ejecutar(
        argumentos,
        clon,
        entorno,
        timeout=300,
    )

    return paso(
        resultados,
        "FRIO-3",
        "pruebas",
        codigo == 0,
        f"codigo {codigo}; {ultima}",
    )


def preparar_arranque(texto, entorno):
    """Interpreta exclusivamente la configuracion E2E admitida."""
    instrucciones = lineas_de_codigo(
        texto,
        "arrancar",
        "python servidor_e2e.py",
    )

    configuracion_admitida = {
        '$env:ENTORNO = "desarrollo"': (
            "ENTORNO", "desarrollo"
        ),
        '$env:MODELO = "simulado"': (
            "MODELO", "simulado"
        ),
        '$env:GEMINI_API_KEY = ""': (
            "GEMINI_API_KEY", ""
        ),
        '$env:PERMITIR_RESPALDO = "0"': (
            "PERMITIR_RESPALDO", "0"
        ),
    }

    comando = "python servidor_e2e.py"

    esperadas = set(configuracion_admitida) | {comando}

    if (
        set(instrucciones) != esperadas
        or len(instrucciones) != len(esperadas)
        or instrucciones[-1] != comando
    ):
        raise ValueError(
            "Bloque de arranque incompleto o no admitido"
        )

    entorno_servidor = dict(entorno)

    for instruccion in instrucciones[:-1]:
        nombre, valor = configuracion_admitida[instruccion]
        entorno_servidor[nombre] = valor

    return instrucciones[-1].split(), entorno_servidor


def arrancar_servidor(clon, texto, resultados, entorno):
    """FRIO-4: inicia el servidor E2E y comprueba su salud."""
    try:
        argumentos, entorno_servidor = preparar_arranque(
            texto,
            entorno,
        )
    except ValueError as error:
        paso(
            resultados,
            "FRIO-4",
            "arranque",
            False,
            str(error),
        )
        return None

    if not puerto_libre():
        paso(
            resultados,
            "FRIO-4",
            "arranque",
            False,
            f"Puerto {PUERTO} ocupado",
        )
        return None

    argumentos[0] = str(python_del_entorno(clon))

    print(
        "      Iniciando servidor E2E desde el clon...",
        flush=True,
    )

    proceso = subprocess.Popen(
        argumentos,
        shell=False,
        cwd=clon,
        env=entorno_servidor,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    entregado = False

    try:
        salud = esperar_salud(proceso)

        if salud is None:
            paso(
                resultados,
                "FRIO-4",
                "arranque",
                False,
                "El servidor no alcanzo un estado saludable",
            )
            return None

        paso(
            resultados,
            "FRIO-4",
            "arranque",
            True,
            f"/salud responde {salud}",
        )

        entregado = True

        return proceso

    finally:
        if not entregado:
            detener(proceso)


def comprobar_consultas(resultados):
    """FRIO-5: comprueba fundamentacion y abstencion segura."""
    try:
        respuesta = pedir(
            "/consultas",
            {"pregunta": PREGUNTA},
        )

        contenido = respuesta.get("respuesta", "")
        fuentes = respuesta.get("fuentes", [])
        trace_id = respuesta.get("trace_id")

        comprobaciones = {
            "estado_generado": (
                respuesta.get("estado")
                == "respuesta_generada"
            ),
            "fuente_esperada": (
                FUENTE_ESPERADA in fuentes
            ),
            "horario_correcto": (
                "08:30" in contenido
                and "13:00" in contenido
            ),
            "cita_documental": "[1]" in contenido,
            "trazabilidad": (
                isinstance(trace_id, str)
                and bool(trace_id.strip())
            ),
        }

        abstencion = pedir(
            "/consultas",
            {"pregunta": PREGUNTA_SIN_EVIDENCIA},
        )

        contenido_abstencion = abstencion.get(
            "respuesta", ""
        )

        trace_abstencion = abstencion.get("trace_id")

        comprobaciones.update({
            "estado_abstencion": (
                abstencion.get("estado")
                == "abstencion_segura"
            ),
            "sin_fuentes": (
                abstencion.get("fuentes") == []
            ),
            "mensaje_abstencion": (
                isinstance(contenido_abstencion, str)
                and bool(contenido_abstencion.strip())
                and "informaci\u00f3n suficiente"
                in contenido_abstencion.lower()
            ),
            "trazabilidad_abstencion": (
                isinstance(trace_abstencion, str)
                and bool(trace_abstencion.strip())
            ),
            "trazas_independientes": (
                trace_id != trace_abstencion
            ),
        })

        for nombre, ok in comprobaciones.items():
            marca = "PASS" if ok else "FAIL"
            print(f"      {marca}: {nombre}")

        cumplidas = sum(comprobaciones.values())
        total = len(comprobaciones)

        return paso(
            resultados,
            "FRIO-5",
            "consulta",
            cumplidas == total,
            f"{cumplidas}/{total} comprobaciones; "
            f"fuentes: {fuentes}; "
            f"abstencion: {abstencion.get('estado')}",
        )

    except (OSError, ValueError, TypeError, AttributeError) as error:
        return paso(
            resultados,
            "FRIO-5",
            "consulta",
            False,
            f"Error durante la consulta: "
            f"{type(error).__name__}",
        )


def recorrido(resultados):
    """Ejecuta las cinco etapas sobre un clon temporal."""
    entorno = preparar_entorno()

    with tempfile.TemporaryDirectory(
        prefix="vyops-frio-",
        ignore_cleanup_errors=True,
    ) as temporal:

        clon = Path(temporal) / "vyops"

        if not clonar_repositorio(
            clon, resultados, entorno
        ):
            return

        texto = (clon / README.name).read_text(
            encoding="utf-8-sig"
        )

        if not instalar_dependencias(
            clon, texto, resultados, entorno
        ):
            return

        if not ejecutar_pruebas(
            clon, texto, resultados, entorno
        ):
            return

        servidor = arrancar_servidor(
            clon, texto, resultados, entorno
        )

        if servidor is None:
            return

        try:
            comprobar_consultas(resultados)
        finally:
            detener(servidor)

        if servidor.poll() is None:
            raise RuntimeError(
                "No se pudo detener el servidor"
            )

        print("      PASS: servidor detenido")


def main():
    """Presenta el resultado global y devuelve un codigo de salida."""
    print("=== PRUEBA EN FRIO DE VYOPS ===")

    resultados = []
    error_global = False

    try:
        recorrido(resultados)

    except Exception as error:
        error_global = True

        print(
            "FALLA: error durante el recorrido: "
            f"{type(error).__name__}"
        )

    cumplidas = sum(
        ok for _, _, ok, _ in resultados
    )

    esperadas = [
        "FRIO-1",
        "FRIO-2",
        "FRIO-3",
        "FRIO-4",
        "FRIO-5",
    ]

    identificadores = [
        id_ for id_, _, _, _ in resultados
    ]

    pendientes = [
        id_ for id_ in esperadas
        if id_ not in identificadores
    ]

    for id_ in pendientes:
        print(f"NO EJECUTADA: {id_}")

    aprobado = (
        not error_global
        and identificadores == esperadas
        and cumplidas == 5
    )

    print(f"\n{cumplidas} de 5 pasos cumplidos")
    print(
        "RESULTADO: "
        + ("PASS" if aprobado else "FAIL")
    )

    return 0 if aprobado else 1


if __name__ == "__main__":
    sys.exit(main())
