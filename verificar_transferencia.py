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


def meta_independiente_cumplida():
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


def meta_cumplida():
    """Selecciona el criterio segun la modalidad declarada.

    No permite aprobar modalidades desconocidas.
    La transferencia independiente conserva sus reglas
    originales de tiempo, preguntas y autonomia.
    """
    modalidad = getattr(t, "MODALIDAD", None)

    if modalidad == "independiente":
        return meta_independiente_cumplida()

    if modalidad == "homelab":
        return cumple_homelab()

    return False, (
        f"Modalidad de transferencia no reconocida: {modalidad!r}"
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


def criterios_homelab():
    """Evalua los diez criterios de transferencia tecnica de VyOps.

    Comprueba la coherencia de las evidencias registradas.
    No sustituye la verificacion fisica del respaldo externo
    ni acredita autonomia de un lector independiente.
    """
    h = t.HOMELAB
    pasadas = t.PASADAS
    observaciones = t.OBSERVACIONES
    evidencias = t.EVIDENCIAS_HOMELAB

    numeros = [p["numero"] for p in pasadas]

    resultados = {}

    # HT-01: dos entornos limpios y diferenciados.
    resultados["HT-01"] = (
        numeros == [1, 2]
        and h["entornos_limpios"] == numeros
        and len({p["commit"] for p in pasadas}) == 2
        and all(
            re.fullmatch(r"[0-9a-f]{40}", p["commit"])
            for p in pasadas
        )
    )

    # HT-02: instalaciones desde cero registradas.
    resultados["HT-02"] = (
        numeros == [1, 2]
        and h["instalaciones_desde_cero"] == numeros
        and all(
            p["sistema"].startswith("Ubuntu")
            and p["python"] == "3.13.10"
            for p in pasadas
        )
    )

    # HT-03: respuesta obtenida dentro de la meta temporal.
    resultados["HT-03"] = (
        numeros == [1, 2]
        and all(
            reg.cumple_tiempo(p)
            and type(p["segundos"]) is int
            and 0 < p["segundos"] <= t.META["minutos"] * 60
            and abs(p["minutos"] - p["segundos"] / 60) < 0.000001
            for p in pasadas
        )
    )

    # HT-04: ejecuciones satisfactorias de pytest.
    resultados["HT-04"] = (
        numeros == [1, 2]
        and set(h["codigos_pytest"]) == set(numeros)
        and all(
            type(h["codigos_pytest"][n]) is int
            and h["codigos_pytest"][n] == 0
            for n in numeros
        )
        and all(
            p["pruebas_aprobadas"] > 0
            and p["subpruebas_aprobadas"] > 0
            for p in pasadas
        )
        and "pasada2_pytest.txt" in evidencias
        and "pasada2_pytest_exit.txt" in evidencias
    )

    # HT-05: reproducibilidad de los seis escenarios.
    tareas = {
        "tarea1", "tarea2", "tarea3",
        "tarea4", "tarea5a", "tarea5b",
    }

    escenarios = h["escenarios"]

    reproducibles = (
        numeros == [1, 2]
        and set(escenarios) == {1, 2}
        and set(escenarios[1]) == tareas
        and escenarios[1] == escenarios[2]
    )

    if reproducibles:
        for p in pasadas:
            clasificaciones = list(
                escenarios[p["numero"]].values()
            )

            reproducibles = (
                reproducibles
                and clasificaciones.count("aprobado")
                == p["escenarios_aprobados"]
                and clasificaciones.count("parcial")
                == p["escenarios_parciales"]
                and clasificaciones.count("fallido")
                == p["escenarios_fallidos"]
                and all(
                    f"pasada{p['numero']}_{tarea}.txt"
                    in evidencias
                    for tarea in tareas
                )
            )

    resultados["HT-05"] = reproducibles

    # HT-06: correcciones verificadas en los documentos.
    correcciones = {
        o["id"]
        for o in observaciones
        if o["causa"] != "producto"
        and o["estado"] == "resuelta"
    }

    resultados["HT-06"] = (
        len(correcciones) >= 6
        and correcciones == set(h["correcciones"])
        and arreglos_aplicados()[0]
    )

    # HT-07: integridad del respaldo registrado.
    respaldo = h["respaldo"]

    resultados["HT-07"] = (
        respaldo["manifiesto"] == "SHA256SUMS_final.txt"
        and bool(
            re.fullmatch(r"[0-9a-f]{64}", respaldo["sha256"])
        )
        and respaldo["archivos_verificados"] == 40
        and respaldo["archivos_incorrectos"] == 0
        and respaldo["archivos_totales"] == 41
        and len(evidencias) == 40
        and all(
            bool(re.fullmatch(r"[0-9a-f]{64}", huella))
            for huella in evidencias.values()
        )
        and "SHA256SUMS_pasada1.txt" in evidencias
        and len(pasadas) == 2
        and pasadas[-1]["evidencias_verificadas"] == 40
    )

    # HT-08: limitaciones documentadas y trazables.
    limitaciones = {}

    for o in observaciones:
        if o["causa"] == "producto":
            limitaciones.setdefault(
                o.get("ref"), []
            ).append(o["id"])

    ruta_limites = BASE_DIR / "docs" / "limitaciones.md"

    texto_limites = (
        ruta_limites.read_text(encoding="utf-8")
        if ruta_limites.is_file()
        else ""
    )

    resultados["HT-08"] = (
        set(limitaciones) == {"LIM-10", "LIM-11"}
        and limitaciones == h["limitaciones"]
        and productos_declarados()[0]
        and all(
            referencia in texto_limites
            for referencia in limitaciones
        )
        and all(
            o.get("evidencia") in evidencias
            for o in observaciones
            if o["causa"] == "producto"
        )
    )

    # HT-09: ninguna observacion pendiente.
    resultados["HT-09"] = (
        bool(observaciones)
        and all(
            o["estado"] in ("resuelta", "declarada")
            for o in observaciones
        )
    )

    # HT-10: limpieza y conservacion del entorno.
    limpieza = h["limpieza"]

    resultados["HT-10"] = (
        limpieza["recursos_temporales_eliminados"] is True
        and limpieza["puerto_8000_liberado"] is True
        and limpieza["contenedores_antes"] == 11
        and limpieza["contenedores_despues"]
        == limpieza["contenedores_antes"]
        and limpieza["contenedores_saludables_antes"] == 4
        and limpieza["contenedores_saludables_despues"]
        == limpieza["contenedores_saludables_antes"]
        and evidencias.get("contenedores_antes.txt")
        == evidencias.get("contenedores_despues_pasada2.txt")
        and "contenedores_antes.txt" in evidencias
        and "contenedores_despues_pasada2.txt" in evidencias
        and evidencias.get("puertos_antes.txt")
        == evidencias.get("puertos_despues_pasada2.txt")
        and "puertos_antes.txt" in evidencias
        and "puertos_despues_pasada2.txt" in evidencias
    )

    return {
        criterio: bool(resultado)
        for criterio, resultado in resultados.items()
    }


def cumple_homelab():
    """Aprueba la modalidad solo si cumple los diez criterios."""
    resultados = criterios_homelab()

    fallidos = [
        criterio
        for criterio, aprobado in resultados.items()
        if not aprobado
    ]

    if fallidos:
        return False, (
            "homelab: criterios incumplidos: "
            + ", ".join(fallidos)
        )

    return True, (
        "homelab: 10/10 criterios cumplidos; "
        "transferencia tecnica acreditada; "
        "autonomia independiente no evaluada"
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
