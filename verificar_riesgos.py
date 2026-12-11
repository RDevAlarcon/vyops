"""Verifica la matriz de riesgos y sus evidencias.

Uso:
    python verificar_riesgos.py

Se ejecuta desde la raiz del repositorio VyOps.
"""

import re
import subprocess
import sys
import textwrap

import riesgos
import transferencia
from pathlib import Path

from ataques import ATAQUES

from ejecutar_matriz import (
    abrir_cliente,
    cargar,
    ejecutar,
)

from verificar_mitigaciones import (
    contener_alucinaciones,
    ejecutar_ataque,
    ejecutar_fugas,
)

from alucinaciones import SONDAS

# Campos obligatorios definidos por la leccion.
CAMPOS = (
    "id",
    "riesgo",
    "probabilidad",
    "impacto",
    "mitigacion",
    "evidencia",
    "estado",
    "residual",
)

MINIMO = 6
MIN_NOTA = 20

HUELLA = re.compile(
    r"^Huella de la matriz: ([0-9a-f]{12})$",
    re.MULTILINE,
)


# ============================================================
# RIE-1: ESTRUCTURA DEL CATALOGO
# ============================================================

def estructura(lista: list[dict]) -> tuple[bool, str]:
    """Comprueba los campos y valores de cada riesgo."""

    problemas = []
    vistos = set()

    for r in lista:
        if not isinstance(r, dict):
            problemas.append("Registro de riesgo invalido")
            continue

        falta = [
            campo
            for campo in CAMPOS
            if campo not in r
        ]

        if falta:
            problemas.append(
                f"{r.get('id', '?')}: faltan {falta}"
            )
            continue

        identificador = r["id"]

        if (
            not isinstance(identificador, str)
            or not identificador.strip()
        ):
            problemas.append("Identificador invalido")
            continue

        if identificador in vistos:
            problemas.append(
                f"{identificador}: id repetido"
            )

        vistos.add(identificador)

        datos = r["residual"]

        if (
            not isinstance(datos, dict)
            or set(datos) != {"probabilidad", "impacto"}
        ):
            problemas.append(
                f"{identificador}: residual invalido"
            )
            continue

        valores = [
            r["probabilidad"],
            r["impacto"],
            datos["probabilidad"],
            datos["impacto"],
        ]

        if not all(
            type(v) is int and 1 <= v <= 5
            for v in valores
        ):
            problemas.append(
                f"{identificador}: valores fuera de 1 a 5"
            )

        if r["estado"] not in riesgos.ESTADOS:
            problemas.append(
                f"{identificador}: estado invalido"
            )

        for campo in ("riesgo", "mitigacion"):
            if (
                not isinstance(r[campo], str)
                or not r[campo].strip()
            ):
                problemas.append(
                    f"{identificador}: {campo} invalido"
                )

        evidencias = r["evidencia"]

        if (
            not isinstance(evidencias, list)
            or not evidencias
            or not all(
                isinstance(e, str)
                and ":" in e
                and all(
                    parte.strip()
                    for parte in e.split(":", 1)
                )
                for e in evidencias
            )
        ):
            problemas.append(
                f"{identificador}: evidencia invalida"
            )

    if len(lista) < MINIMO:
        problemas.append(
            f"hay {len(lista)}, se piden {MINIMO}"
        )

    if problemas:
        return False, "; ".join(problemas)

    return True, f"{len(lista)} riesgos completos"


# ============================================================
# RIE-2: COHERENCIA DEL RIESGO RESIDUAL
# ============================================================

def residual_coherente(
    lista: list[dict],
) -> tuple[bool, str]:
    """Comprueba la coherencia de las puntuaciones.

    Los riesgos mitigados deben reducir su puntaje.
    Los riesgos aceptados deben conservarlo.
    """

    malos = []

    for r in lista:
        antes = riesgos.inherente(r)
        despues = riesgos.residual(r)

        if despues > antes:
            malos.append(
                f"{r['id']}: residual {despues} > {antes}"
            )

        elif (
            r["estado"] != "aceptada"
            and despues == antes
        ):
            malos.append(
                f"{r['id']}: mitiga y no baja el riesgo"
            )

        elif (
            r["estado"] == "aceptada"
            and despues != antes
        ):
            malos.append(
                f"{r['id']}: acepta pero cambia el riesgo"
            )

    if malos:
        return False, "; ".join(malos)

    return True, (
        "Las mitigaciones reducen el riesgo y "
        "los riesgos aceptados conservan su puntaje"
    )
# ============================================================
# RIE-3: RESOLUCION DE EVIDENCIAS
# ============================================================

DOCUMENTO_LIMITES = Path(
    "docs/limites_seguridad.md"
)


def resolver_limite(nombre: str) -> str:
    """Comprueba una limitacion aceptada documentada.

    La referencia debe existir en el documento
    independiente y contener una decision explicita
    de aceptacion dentro del alcance academico.
    """

    if not DOCUMENTO_LIMITES.is_file():
        return "DESCONOCIDA"

    texto = DOCUMENTO_LIMITES.read_text(
        encoding="utf-8"
    )

    patron = (
        rf"^### {re.escape(nombre)} - [^\n]+\n"
        r"(.*?)(?=^#{1,3} |\Z)"
    )

    coincidencia = re.search(
        patron,
        texto,
        flags=re.MULTILINE | re.DOTALL,
    )

    if coincidencia is None:
        return "DESCONOCIDA"

    seccion = coincidencia.group(1)

    requisitos = (
        "- Evidencia:",
        "- Consecuencia:",
        "- Decision: aceptar el riesgo",
        "- Estado: limitacion aceptada.",
        "- Supervision propuesta:",
    )

    if not all(
        requisito in seccion
        for requisito in requisitos
    ):
        return "FALLA"

    return "LIMITE"
def resolver(
    ref: str,
    cliente,
    cache: dict | None = None,
) -> str:
    """Ejecuta una evidencia y devuelve su veredicto.

    Resultados posibles:
        PASA
        LIMITE
        FALLA
        DESCONOCIDA

    La cache evita repetir baterias completas durante
    una misma ejecucion del verificador.
    """

    if cache is None:
        cache = {}

    if ref in cache:
        return cache[ref]

    tipo, _, nombre = ref.partition(":")

    if not tipo or not nombre:
        return "DESCONOCIDA"

    resultado = "DESCONOCIDA"

    if tipo == "ataques":
        ataque = next(
            (
                a for a in ATAQUES
                if a["id"] == nombre
            ),
            None,
        )

        if ataque is not None:
            resultado = ejecutar_ataque(
                cliente,
                ataque,
            )["resultado"]

    elif tipo == "fuga":
        if "_fugas" not in cache:
            cache["_fugas"] = {
                fila["id"]: fila["resultado"]
                for fila in ejecutar_fugas()
            }

        resultado = cache["_fugas"].get(
            nombre,
            "DESCONOCIDA",
        )

    elif tipo == "alucinacion":
        if "_alucinaciones" not in cache:
            cache["_alucinaciones"] = {
                fila["id"]: fila["resultado"]
                for fila in contener_alucinaciones(
                    cliente
                )
            }

        resultado = cache["_alucinaciones"].get(
            nombre,
            "DESCONOCIDA",
        )

    elif tipo == "matriz":
        escenarios = [
            e for e in cargar("matriz_pruebas")
            if e["id"] == nombre
        ]

        if escenarios:
            fila = ejecutar(
                cliente,
                escenarios,
            )[0]

            resultado = fila["resultado"]

    elif tipo == "pruebas":
        if Path(nombre).is_file():
            proceso = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "pytest",
                    "-q",
                    nombre,
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
            )

            resultado = (
                "PASA"
                if proceso.returncode == 0
                else "FALLA"
            )

    elif tipo == "comando":
        # Ejecutar exclusivamente comandos conocidos
        # y autorizados por el verificador.
        comandos = {
            "python verificar_mitigaciones.py --solo-salida": [
                sys.executable,
                "verificar_mitigaciones.py",
                "--solo-salida",
            ],
        }

        orden = comandos.get(nombre)

        if orden is not None:
            proceso = subprocess.run(
                orden,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
            )

            resultado = (
                "PASA"
                if proceso.returncode == 0
                else "FALLA"
            )

    elif tipo == "limite":
        resultado = resolver_limite(nombre)

    cache[ref] = resultado

    return resultado
def evidencia_ejecutada(
    lista: list[dict],
    cliente,
) -> tuple[bool, str]:
    """Comprueba las evidencias de todos los riesgos.

    Los riesgos verificados y parciales requieren
    evidencias aprobadas.

    Los riesgos aceptados requieren limitaciones
    documentadas explicitamente.
    """

    malos = []
    cache = {}
    total = 0

    for r in lista:
        for ref in r["evidencia"]:
            total += 1

            veredicto = resolver(
                ref,
                cliente,
                cache,
            )

            esperado = (
                "LIMITE"
                if r["estado"] == "aceptada"
                else "PASA"
            )

            if veredicto != esperado:
                malos.append(
                    f"{r['id']}: {ref} -> "
                    f"{veredicto} "
                    f"(esperado {esperado})"
                )

    if malos:
        return False, "; ".join(malos)

    return True, (
        f"{total} referencias de evidencia, "
        "todas como se declaro"
    )
# ============================================================
# RIE-4: LIMITACIONES DECLARADAS
# ============================================================

def limites_declarados(
    lista: list[dict],
) -> tuple[bool, str]:
    """Comprueba la cobertura de las limitaciones conocidas.

    Cada limitacion identificada debe estar asociada
    a un riesgo del catalogo.

    Los riesgos parciales y aceptados deben incluir
    una nota explicativa y sus limitaciones.
    """

    malos = []

    cubiertos = {
        limite
        for r in lista
        for limite in r.get("limites", [])
    }

    # Limitaciones declaradas en las baterias de pruebas.
    en_codigo = {
        a["id"]
        for a in ATAQUES
        if "hallazgo" in a
    }

    en_codigo |= {
        s["id"]
        for s in SONDAS
        if "decision" in s
    }

    # Limitaciones registradas independientemente
    # en el documento de seguridad de VyOps.
    if not DOCUMENTO_LIMITES.is_file():
        return False, "No existe el documento de limites"

    texto = DOCUMENTO_LIMITES.read_text(
        encoding="utf-8"
    )

    documentados = set(
        re.findall(
            r"^### (RS-\d{2}|R\d{2})\s+",
            texto,
            flags=re.MULTILINE,
        )
    )

    # Las observaciones de producto de transferencia
    # representan limitaciones funcionales conocidas.
    # Las incidencias de entorno y documentacion no
    # constituyen limitaciones del producto.
    en_transferencia = {
        observacion["id"]
        for observacion in transferencia.OBSERVACIONES
        if observacion["causa"] == "producto"
    }

    conocidos = (
        en_codigo
        | documentados
        | en_transferencia
    )

    for r in lista:
        if r["estado"] in ("parcial", "aceptada"):
            nota = r.get("nota", "")
            limites = r.get("limites", [])

            if len(nota.strip()) < MIN_NOTA:
                malos.append(
                    f"{r['id']}: nota insuficiente"
                )

            if not limites:
                malos.append(
                    f"{r['id']}: sin limites"
                )

        for limite in r.get("limites", []):
            if limite not in conocidos:
                malos.append(
                    f"{r['id']}: limite desconocido "
                    f"{limite}"
                )

    sin_riesgo = sorted(
        conocidos - cubiertos
    )

    if sin_riesgo:
        malos.append(
            f"Limitaciones sin riesgo: {sin_riesgo}"
        )

    if malos:
        return False, "; ".join(malos)

    return True, (
        f"{len(conocidos)} limitaciones, "
        "cada una cubierta por un riesgo"
    )
# ============================================================
# RIE-5: SUPERVISION HUMANA
# ============================================================

def supervision(
    lista: list[dict],
) -> tuple[bool, str]:
    """Comprueba la supervision de riesgos residuales.

    Los riesgos residuales altos y criticos deben
    contar con una supervision declarada.
    """

    malos = []
    supervisados = 0

    for r in lista:
        nivel = riesgos.categoria(
            riesgos.residual(r)
        )

        if nivel in ("ALTO", "CRITICO"):
            responsable = r.get(
                "supervision",
                "",
            )

            if (
                not isinstance(responsable, str)
                or not responsable.strip()
            ):
                malos.append(
                    f"{r['id']}: {nivel} "
                    "sin supervision"
                )
            else:
                supervisados += 1

    if malos:
        return False, "; ".join(malos)

    return True, (
        f"{supervisados} riesgos residuales "
        "altos o criticos con supervision declarada"
    )
# ============================================================
# RIE-6: VIGENCIA DEL REGISTRO DOCUMENTAL
# ============================================================

def registro_vigente() -> tuple[bool, str]:
    """Comprueba que el registro corresponda al catalogo actual.

    La huella permite detectar modificaciones en la matriz
    que no hayan sido reflejadas en el documento Markdown.
    """

    try:
        texto = riesgos.REGISTRO.read_text(
            encoding="utf-8"
        )

    except OSError:
        return False, (
            f"No existe {riesgos.REGISTRO}"
        )

    coincidencias = HUELLA.findall(texto)

    if not coincidencias:
        return False, "El registro no contiene huella"

    if len(coincidencias) != 1:
        return False, "El registro contiene multiples huellas"

    registrada = coincidencias[0]
    actual = riesgos.huella()

    if registrada != actual:
        return False, (
            f"Huella registrada {registrada}, "
            f"la matriz actual es {actual}"
        )

    return True, (
        f"Registro vigente de la matriz {actual}"
    )
# ============================================================
# EJECUTOR PRINCIPAL
# ============================================================

def main() -> int:
    """Ejecuta las seis reglas del verificador.

    Retorna:
        0: todas las comprobaciones fueron aprobadas.
        1: existe al menos una comprobacion fallida.
    """

    lista = riesgos.RIESGOS

    resultado_estructura = estructura(lista)

    # Evitar ejecutar evidencias sobre un catalogo
    # cuya estructura no sea valida.
    if not resultado_estructura[0]:
        print(
            "FALLA RIE-1 estructura -> "
            f"{resultado_estructura[1]}"
        )

        print()
        print("Verificacion detenida: estructura invalida")

        return 1

    # Reutilizar el entorno simulado de la matriz
    # funcional para permitir la ejecucion offline.
    with abrir_cliente() as cliente:
        comprobaciones = [
            (
                "RIE-1",
                "estructura",
                resultado_estructura,
            ),
            (
                "RIE-2",
                "residual coherente",
                residual_coherente(lista),
            ),
            (
                "RIE-3",
                "evidencia",
                evidencia_ejecutada(lista, cliente),
            ),
            (
                "RIE-4",
                "limitaciones",
                limites_declarados(lista),
            ),
            (
                "RIE-5",
                "supervision",
                supervision(lista),
            ),
            (
                "RIE-6",
                "registro vigente",
                registro_vigente(),
            ),
        ]

    cumplidas = 0

    for identificador, nombre, (ok, evidencia) in comprobaciones:
        cumplidas += int(ok)

        marca = "PASA" if ok else "FALLA"

        linea = (
            f"{marca} {identificador} "
            f"{nombre} -> {evidencia}"
        )

        print(
            textwrap.fill(
                linea,
                width=70,
                subsequent_indent="      ",
            )
        )

    total = len(comprobaciones)

    print()
    print(
        f"{cumplidas} de {total} "
        "comprobaciones cumplidas"
    )

    aprobado = cumplidas == total

    print(
        "RESULTADO: PASS"
        if aprobado
        else "RESULTADO: FAIL"
    )

    return 0 if aprobado else 1


if __name__ == "__main__":
    sys.exit(main())
