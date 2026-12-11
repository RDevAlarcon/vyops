"""Verifica las decisiones y limitaciones documentadas de VyOps.

Bloque 45 - Unidad 3.6 - Actividad CORE.

Comprueba la trazabilidad entre las decisiones arquitectonicas,
las limitaciones conocidas, los riesgos, las pruebas de
transferencia y la documentacion principal.

No realiza consultas a Gemini ni a ChromaDB.

Uso:
    python verificar_decisiones.py
"""

import re
import sys
import textwrap
from pathlib import Path

import riesgos
import transferencia

from alucinaciones import SONDAS
from ataques import ATAQUES
from ejecutar_matriz import cargar

# ============================================================
# 1. CONFIGURACION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

DECISIONES = BASE_DIR / "docs/decisiones.md"
LIMITACIONES = BASE_DIR / "docs/limitaciones.md"
SEGURIDAD = BASE_DIR / "docs/limites_seguridad.md"
README = BASE_DIR / "README.md"

CAMPOS = (
    "Estado",
    "Contexto",
    "Decisi\u00f3n",
    "Alternativas descartadas",
    "Costo",
    "Evidencia",
)

MINIMO_DECISIONES = 5
MIN_TEXTO = 30

ID_D = re.compile(r"\bD-\d{2}\b")
ID_L = re.compile(r"\bLIM-\d{2}\b")

ESTADOS_DECISION = (
    "vigente",
    "reemplazada",
)

# ============================================================
# 2. LECTURA DE DOCUMENTOS
# ============================================================

def leer_decisiones() -> dict:
    """Lee las decisiones y sus campos desde Markdown."""

    texto = DECISIONES.read_text(encoding="utf-8-sig")

    patron = (
        r"^## (D-\d{2}) ([^\n]+)\n"
        r"(.*?)(?=^## |\Z)"
    )

    resultado = {}

    for identificador, titulo, cuerpo in re.findall(
        patron,
        texto,
        re.MULTILINE | re.DOTALL,
    ):
        if identificador in resultado:
            raise ValueError(
                f"Decision duplicada: {identificador}"
            )

        campos = {}

        for campo, valor in re.findall(
            r"^- \*\*(.+?):\*\*[ \t]*"
            r"(.*?)(?=^- \*\*|\Z)",
            cuerpo,
            re.MULTILINE | re.DOTALL,
        ):
            if campo in campos:
                raise ValueError(
                    f"{identificador}: campo duplicado {campo}"
                )

            campos[campo] = " ".join(valor.split())

        resultado[identificador] = campos

    return resultado

def leer_limitaciones() -> dict:
    """Lee las filas de seis columnas del inventario."""

    texto = LIMITACIONES.read_text(encoding="utf-8-sig")

    filas = {}

    for linea in texto.splitlines():

        if not re.match(
            r"^\s*\|\s*LIM-\d{2}\b",
            linea,
        ):
            continue

        celdas = [
            celda.strip()
            for celda in linea.strip().strip("|").split("|")
        ]

        if len(celdas) != 6:
            raise ValueError(
                f"Fila de limitacion invalida: {linea}"
            )

        identificador = celdas[0]

        if not ID_L.fullmatch(identificador):
            raise ValueError(
                f"Identificador invalido: {identificador}"
            )

        if identificador in filas:
            raise ValueError(
                f"Limitacion duplicada: {identificador}"
            )

        filas[identificador] = {
            "que": celdas[1],
            "origen": celdas[2],
            "riesgo": celdas[3],
            "efecto": celdas[4],
            "decision": celdas[5],
        }

    return filas

def origenes_de(fila: dict) -> set:
    """Obtiene las referencias originales de una limitacion."""

    return {
        origen.strip()
        for origen in fila["origen"].split(",")
    }

# ============================================================
# 3. FUENTES ORIGINALES DE LIMITACIONES
# ============================================================

def declaradas() -> set:
    """Identifica limitaciones desde sus fuentes originales.

    No utiliza el inventario consolidado como fuente,
    evitando una validacion circular.
    """

    origenes = {
        f"ataques:{a['id']}"
        for a in ATAQUES
        if a.get("hallazgo", {}).get("clasificacion")
        == "limitacion"
    }

    origenes |= {
        f"alucinaciones:{s['id']}"
        for s in SONDAS
        if "decision" in s
    }

    # VyOps utiliza su propia matriz funcional.
    for escenario in cargar("matriz_pruebas"):

        if escenario.get(
            "hallazgo", {}
        ).get("clasificacion") == "limitacion":

            origenes.add(
                f"matriz_pruebas:{escenario['id']}"
            )

    # Recuperar las limitaciones historicas de seguridad.
    texto = SEGURIDAD.read_text(encoding="utf-8-sig")

    identificadores = re.findall(
        r"^### (RS-\d{2}|R\d{2})\s+",
        texto,
        re.MULTILINE,
    )

    origenes |= {
        f"seguridad:{identificador}"
        for identificador in identificadores
    }

    # Incorporar los hallazgos funcionales de transferencia.
    origenes |= {
        f"transferencia:{o['id']}"
        for o in transferencia.OBSERVACIONES
        if o["causa"] == "producto"
    }

    return origenes

# ============================================================
# DEC-1: DECISIONES COMPLETAS
# ============================================================

def decisiones_completas(decisiones: dict) -> tuple:
    """Comprueba los campos, estados y evidencias."""

    malos = []

    if len(decisiones) < MINIMO_DECISIONES:
        malos.append(
            f"Hay {len(decisiones)} decisiones; "
            f"se requieren {MINIMO_DECISIONES}"
        )

    for identificador, campos in decisiones.items():

        faltan = [
            campo
            for campo in CAMPOS
            if not campos.get(campo, "").strip()
        ]

        if faltan:
            malos.append(
                f"{identificador}: faltan {faltan}"
            )

        if campos.get("Estado") not in ESTADOS_DECISION:
            malos.append(
                f"{identificador}: estado invalido"
            )

        for evidencia in campos.get(
            "Evidencia", ""
        ).split(","):

            nombre = evidencia.strip().rstrip(".")

            if not nombre:
                continue

            ruta = (BASE_DIR / nombre).resolve()

            if (
                not ruta.is_relative_to(BASE_DIR)
                or not ruta.is_file()
            ):
                malos.append(
                    f"{identificador}: "
                    f"evidencia inexistente {nombre}"
                )

    if malos:
        return False, "; ".join(malos)

    return True, (
        f"{len(decisiones)} decisiones "
        f"con sus {len(CAMPOS)} campos completos"
    )

# ============================================================
# DEC-2: COSTOS Y ALTERNATIVAS
# ============================================================

def costos_reales(decisiones: dict) -> tuple:
    """Comprueba la extension minima de las justificaciones."""

    malos = []

    for identificador, campos in decisiones.items():

        for campo in (
            "Alternativas descartadas",
            "Costo",
        ):
            if len(campos.get(campo, "").strip()) < MIN_TEXTO:
                malos.append(
                    f"{identificador}: {campo} demasiado corto"
                )

    if malos:
        return False, "; ".join(malos)

    return True, (
        "Cada decision explica sus alternativas "
        "descartadas y su costo"
    )

# ============================================================
# DEC-3: REFERENCIAS DEL README
# ============================================================

def readme_cita(decisiones: dict) -> tuple:
    """Comprueba las referencias arquitectonicas del README."""

    texto = README.read_text(encoding="utf-8-sig")

    citadas = set(ID_D.findall(texto))
    malos = []

    for identificador, campos in decisiones.items():

        if (
            campos.get("Estado") == "vigente"
            and identificador not in citadas
        ):
            malos.append(
                f"El README no cita {identificador}"
            )

    for identificador in sorted(
        citadas - set(decisiones)
    ):
        malos.append(
            f"El README cita {identificador} y no existe"
        )

    for ruta in (
        "docs/decisiones.md",
        "docs/limitaciones.md",
    ):
        patron = (
            r"\[[^\]\n]+\]\("
            + re.escape(ruta)
            + r"(?:#[^)\n]+)?\)"
        )

        if not re.search(patron, texto):
            malos.append(
                f"El README no enlaza {ruta}"
            )

    if malos:
        return False, "; ".join(malos)

    return True, (
        f"El README cita {len(citadas)} decisiones "
        "y enlaza ambos documentos"
    )

# ============================================================
# DEC-4: COBERTURA DE LIMITACIONES
# ============================================================

def limitaciones_completas(filas: dict) -> tuple:
    """Compara los origenes declarados y registrados."""

    registradas = set()
    malos = []

    for identificador, fila in filas.items():

        origenes = origenes_de(fila)

        for origen in sorted(origenes & registradas):
            malos.append(
                f"{identificador}: origen duplicado {origen}"
            )

        registradas |= origenes

    en_codigo = declaradas()

    for origen in sorted(en_codigo - registradas):
        malos.append(
            f"{origen} se declara y no esta registrada"
        )

    for origen in sorted(registradas - en_codigo):
        malos.append(
            f"{origen} esta registrada y no se declara"
        )

    if malos:
        return False, "; ".join(malos)

    return True, (
        f"{len(en_codigo)} origenes declarados, "
        f"todos en {len(filas)} limitaciones"
    )

# ============================================================
# DEC-5: EFECTOS, DECISIONES Y RIESGOS
# ============================================================

def limitaciones_utiles(filas: dict) -> tuple:
    """Comprueba la trazabilidad de cada limitacion."""

    ids_riesgo = {
        r["id"]: r
        for r in riesgos.RIESGOS
    }

    malos = []

    for identificador, fila in filas.items():

        for campo in (
            "que",
            "origen",
            "riesgo",
            "efecto",
            "decision",
        ):
            if not fila.get(campo, "").strip():
                malos.append(
                    f"{identificador}: {campo} vacio"
                )

        for campo in ("efecto", "decision"):

            if len(fila.get(campo, "").strip()) < MIN_TEXTO:
                malos.append(
                    f"{identificador}: {campo} demasiado corto"
                )

        riesgo = ids_riesgo.get(fila["riesgo"])

        if riesgo is None:
            malos.append(
                f"{identificador}: "
                f"el riesgo {fila['riesgo']} no existe"
            )
            continue

        if riesgo["estado"] not in (
            "parcial",
            "aceptada",
        ):
            malos.append(
                f"{identificador}: {riesgo['id']} "
                f"esta {riesgo['estado']}"
            )

        for origen in sorted(origenes_de(fila)):

            tipo, separador, corto = origen.partition(":")

            if not separador or not tipo or not corto:
                malos.append(
                    f"{identificador}: origen invalido {origen}"
                )
                continue

            if corto not in riesgo.get("limites", []):
                malos.append(
                    f"{identificador}: "
                    f"{riesgo['id']} no lista {corto}"
                )

    if malos:
        return False, "; ".join(malos)

    return True, (
        "Cada limitacion declara su efecto, "
        "decision y riesgo asociado"
    )

# ============================================================
# DEC-6: LIMITACIONES EN EL README
# ============================================================

def readme_limitaciones(filas: dict) -> tuple:
    """Comprueba que el README cite todas las limitaciones."""

    texto = README.read_text(encoding="utf-8-sig")

    citadas = set(ID_L.findall(texto))

    faltan = sorted(set(filas) - citadas)

    if faltan:
        return False, (
            "El README no menciona " + ", ".join(faltan)
        )

    return True, (
        f"El README menciona las {len(filas)} limitaciones"
    )

# ============================================================
# DEC-7: TRAZABILIDAD DE TRANSFERENCIA
# ============================================================

def transferencia_registrada(filas: dict) -> tuple:
    """Comprueba las observaciones funcionales de transferencia."""

    malos = []
    total = 0

    for observacion in transferencia.OBSERVACIONES:

        if observacion["causa"] != "producto":
            continue

        total += 1

        identificador = observacion.get("ref")
        fila = filas.get(identificador)

        if observacion.get("estado") != "declarada":
            malos.append(
                f"{observacion['id']}: estado incorrecto"
            )

        if fila is None:
            malos.append(
                f"{observacion['id']}: "
                f"{identificador} no existe"
            )
            continue

        origen = f"transferencia:{observacion['id']}"

        if origen not in origenes_de(fila):
            malos.append(
                f"{identificador} no cita "
                f"{observacion['id']}"
            )

    if malos:
        return False, "; ".join(malos)

    return True, (
        f"{total} observaciones de producto "
        "correctamente registradas"
    )

# ============================================================
# 4. EJECUTOR PRINCIPAL
# ============================================================

def main() -> int:
    """Ejecuta las siete reglas de la actividad CORE."""

    try:
        decisiones = leer_decisiones()
        filas = leer_limitaciones()

        comprobaciones = [
            (
                "DEC-1",
                "decisiones",
                decisiones_completas(decisiones),
            ),
            (
                "DEC-2",
                "costos reales",
                costos_reales(decisiones),
            ),
            (
                "DEC-3",
                "README cita",
                readme_cita(decisiones),
            ),
            (
                "DEC-4",
                "limitaciones",
                limitaciones_completas(filas),
            ),
            (
                "DEC-5",
                "limitaciones utiles",
                limitaciones_utiles(filas),
            ),
            (
                "DEC-6",
                "README las lista",
                readme_limitaciones(filas),
            ),
            (
                "DEC-7",
                "transferencia",
                transferencia_registrada(filas),
            ),
        ]

    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"FALLA: {error}")
        return 1

    cumplidas = 0

    for identificador, nombre, resultado in comprobaciones:

        ok, evidencia = resultado

        cumplidas += int(ok)

        marca = "PASA" if ok else "FALLA"

        linea = (
            f"{marca} {identificador} "
            f"{nombre} -> {evidencia}"
        )

        print(
            textwrap.fill(
                linea,
                width=78,
                subsequent_indent="      ",
            )
        )

    total = len(comprobaciones)

    print()
    print(f"{cumplidas} de {total} comprobaciones cumplidas")

    aprobado = cumplidas == total

    print(
        "RESULTADO: PASS"
        if aprobado
        else "RESULTADO: FAIL"
    )

    return 0 if aprobado else 1

if __name__ == "__main__":
    sys.exit(main())
