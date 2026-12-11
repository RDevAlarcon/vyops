"""Verifica el registro de la transferencia tecnica de VyOps.

Uso:
    python verificar_transferencia.py

Comprueba estructura, metas, coherencia de mediciones,
correcciones documentales, limitaciones y vigencia del informe.
"""

import re
import sys
import textwrap
from pathlib import Path

import registrar_transferencia as reg
import transferencia as t


BASE_DIR = Path(__file__).resolve().parent

CAMPOS = (
    "id",
    "pasada",
    "momento",
    "que_paso",
    "pregunto",
    "origen",
    "causa",
    "arreglo",
    "estado",
)

HUELLA = re.compile(
    r"^Huella del registro: ([0-9a-f]{12})$",
    re.MULTILINE,
)


def estructura():
    """Comprueba campos, identificadores y referencias a pasadas."""
    problemas = []
    vistos = set()

    numeros = [
        p["numero"] for p in t.PASADAS
    ]

    if not numeros:
        problemas.append("no hay pasadas")

    if numeros != list(range(1, len(numeros) + 1)):
        problemas.append("numeracion de pasadas incorrecta")

    for o in t.OBSERVACIONES:
        faltan = [
            campo for campo in CAMPOS
            if campo not in o
        ]

        if faltan:
            problemas.append(
                f"{o.get('id', '?')}: faltan {faltan}"
            )
            continue

        id_ = o["id"]

        if not re.fullmatch(r"T-\d{2}", id_):
            problemas.append(f"{id_}: identificador invalido")

        if id_ in vistos:
            problemas.append(f"{id_}: identificador repetido")

        vistos.add(id_)

        if o["pasada"] not in numeros:
            problemas.append(f"{id_}: pasada inexistente")

        if o["causa"] not in t.CAUSAS:
            problemas.append(f"{id_}: causa invalida")

        if o["estado"] not in t.ESTADOS:
            problemas.append(f"{id_}: estado invalido")

        if type(o["pregunto"]) is not bool:
            problemas.append(f"{id_}: pregunto no es booleano")

        for campo in ("momento", "que_paso", "arreglo"):
            valor = o[campo]

            if not isinstance(valor, str) or not valor.strip():
                problemas.append(f"{id_}: {campo} vacio")

        if o["origen"] not in (
            "revision_documental",
            "ejecucion_funcional",
        ):
            problemas.append(f"{id_}: origen invalido")

    if not t.OBSERVACIONES:
        problemas.append("no hay observaciones")

    if problemas:
        return False, "; ".join(problemas)

    return True, (
        f"{len(t.OBSERVACIONES)} observaciones completas; "
        f"{len(t.PASADAS)} pasadas registradas"
    )


def meta_cumplida():
    """Evalua la meta completa de la ultima pasada."""
    if not t.PASADAS:
        return False, "no hay pasadas"

    ultima = t.PASADAS[-1]

    if reg.cumple(ultima):
        return True, (
            f"pasada {ultima['numero']}: "
            f"{ultima['minutos']:.2f} min; "
            "meta completa cumplida"
        )

    return False, (
        f"pasada {ultima['numero']}: "
        f"{ultima['minutos']:.2f} min; "
        f"{reg.resultado(ultima)}"
    )


def preguntas_coherentes():
    """Comprueba preguntas medidas y mediciones no disponibles."""
    problemas = []
    no_evaluadas = 0

    for p in t.PASADAS:
        numero = p["numero"]
        preguntas = p["preguntas_al_autor"]

        contadas = sum(
            o["pregunto"]
            for o in t.OBSERVACIONES
            if o["pasada"] == numero
        )

        if preguntas is None:
            no_evaluadas += 1

            if contadas != 0:
                problemas.append(
                    f"pasada {numero}: preguntas registradas "
                    "sin medicion disponible"
                )

            if p["independiente"] or not p["asistida"]:
                problemas.append(
                    f"pasada {numero}: modalidad incompatible "
                    "con la medicion ausente"
                )

            continue

        if type(preguntas) is not int or preguntas < 0:
            problemas.append(
                f"pasada {numero}: cantidad invalida"
            )
            continue

        if preguntas != contadas:
            problemas.append(
                f"pasada {numero}: declara {preguntas}, "
                f"observaciones suman {contadas}"
            )

    if problemas:
        return False, "; ".join(problemas)

    return True, (
        "mediciones coherentes; "
        f"{no_evaluadas} pasadas sin evaluacion de preguntas"
    )


def arreglos_aplicados():
    """Comprueba el estado y la evidencia de cada correccion."""
    problemas = []
    comprobadas = 0

    for o in t.OBSERVACIONES:
        if o["causa"] == "producto":
            continue

        id_ = o["id"]

        if o["estado"] != "resuelta":
            problemas.append(f"{id_}: arreglo pendiente")

        verificacion = o.get("verificacion")

        if (
            not isinstance(verificacion, (tuple, list))
            or len(verificacion) != 2
        ):
            problemas.append(f"{id_}: sin verificacion")
            continue

        archivo, clave = verificacion

        if not archivo or not clave:
            problemas.append(f"{id_}: verificacion incompleta")
            continue

        ruta = (BASE_DIR / archivo).resolve()

        if not ruta.is_relative_to(BASE_DIR):
            problemas.append(f"{id_}: ruta fuera del proyecto")
            continue

        if not ruta.is_file():
            problemas.append(f"{id_}: no existe {archivo}")
            continue

        try:
            texto = ruta.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            problemas.append(f"{id_}: no se puede leer {archivo}")
            continue

        if clave not in texto:
            problemas.append(
                f"{id_}: {archivo} no contiene {clave!r}"
            )
            continue

        comprobadas += 1

    if problemas:
        return False, "; ".join(problemas)

    return True, (
        f"{comprobadas} correcciones documentales verificadas"
    )


def productos_declarados():
    """Comprueba las referencias de limitaciones del producto."""
    problemas = []
    declaradas = 0

    for o in t.OBSERVACIONES:
        if o["causa"] != "producto":
            continue

        id_ = o["id"]
        referencia = o.get("ref")

        if (
            not isinstance(referencia, str)
            or not re.fullmatch(r"LIM-\d{2}", referencia)
        ):
            problemas.append(f"{id_}: sin limitacion LIM-xx")

        if o["estado"] != "declarada":
            problemas.append(f"{id_}: debe quedar declarada")

        if not o.get("evidencia"):
            problemas.append(f"{id_}: sin evidencia funcional")

        if (
            isinstance(referencia, str)
            and re.fullmatch(r"LIM-\d{2}", referencia)
            and o["estado"] == "declarada"
            and o.get("evidencia")
        ):
            declaradas += 1

    if problemas:
        return False, "; ".join(problemas)

    return True, (
        f"{declaradas} limitaciones del producto declaradas"
    )


def registro_vigente():
    """Comprueba la huella y el contenido completo del informe."""
    try:
        texto = reg.REGISTRO.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return False, "registro ausente o ilegible"

    coincidencias = HUELLA.findall(texto)

    if len(coincidencias) != 1:
        return False, "el registro debe tener una sola huella"

    registrada = coincidencias[0]
    actual = reg.huella()

    if registrada != actual:
        return False, (
            f"huella registrada {registrada}; "
            f"huella actual {actual}"
        )

    if texto != reg.documento():
        return False, (
            "el contenido no coincide con el documento generado"
        )

    return True, f"registro vigente {actual}"


def main():
    """Ejecuta las seis reglas y devuelve un codigo de salida."""
    comprobaciones = [
        ("TRA-1", "estructura", estructura),
        ("TRA-2", "meta cumplida", meta_cumplida),
        ("TRA-3", "preguntas", preguntas_coherentes),
        ("TRA-4", "arreglos aplicados", arreglos_aplicados),
        ("TRA-5", "producto declarado", productos_declarados),
        ("TRA-6", "registro vigente", registro_vigente),
    ]

    cumplidas = 0

    for id_, nombre, comprobar in comprobaciones:
        try:
            ok, evidencia = comprobar()
        except (KeyError, TypeError, ValueError) as error:
            ok = False
            evidencia = (
                f"datos invalidos: {type(error).__name__}"
            )

        cumplidas += int(ok)

        marca = "PASA " if ok else "FALLA"

        linea = f"{marca} {id_} {nombre} -> {evidencia}"

        print(
            textwrap.fill(
                linea,
                width=78,
                subsequent_indent="      ",
            )
        )

    total = len(comprobaciones)

    print(
        f"\n{cumplidas} de {total} comprobaciones cumplidas"
    )

    return 0 if cumplidas == total else 1


if __name__ == "__main__":
    sys.exit(main())
