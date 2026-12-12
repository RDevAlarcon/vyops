"""Pruebas parciales de la rubrica y el verificador del Gate 3."""

from importlib.util import find_spec
from pathlib import Path

import verificar_gate3 as g
from rubrica_gate3 import CRITERIOS, UMBRAL


def perfectos():
    """Genera evidencias simuladas completamente aprobadas."""
    return {
        nombre: (8, 8, "")
        for nombre in g.FUENTES
    }


def test_los_pesos_suman_cien():
    """Comprueba la ponderacion de la rubrica."""
    assert sum(c["peso"] for c in CRITERIOS) == 100
    assert len(CRITERIOS) == 8
    assert UMBRAL == 60


def test_todas_las_fuentes_tienen_comando_y_viceversa():
    """Comprueba la correspondencia entre rubrica y verificador."""
    declaradas = {
        fuente
        for criterio in CRITERIOS
        for fuente in criterio["fuentes"]
    }

    assert declaradas == set(g.FUENTES)


def test_los_archivos_de_las_fuentes_existen():
    """Comprueba que los comandos referencian archivos existentes."""
    for nombre, (comando, _) in g.FUENTES.items():
        archivos = [
            Path(argumento)
            for argumento in comando
            if str(argumento).endswith(".py")
        ]

        if "-m" in comando:
            posicion = comando.index("-m")
            assert posicion + 1 < len(comando), nombre

            modulo = comando[posicion + 1]
            assert find_spec(modulo) is not None, (
                nombre, modulo
            )
        else:
            assert archivos, nombre

        for archivo in archivos:
            assert archivo.is_file(), (nombre, archivo)


def test_todas_las_evidencias_correctas_suman_cien():
    """Comprueba el puntaje maximo de la rubrica."""
    filas = g.puntuar(perfectos())

    assert sum(fila["puntos"] for fila in filas) == 100


def test_una_fuente_a_medias_resta_solo_su_parte():
    """Una evidencia parcial afecta solamente su criterio."""
    resultados = perfectos()
    resultados["readme"] = (4, 8, "Fallo controlado")

    por_id = {
        fila["id"]: fila["puntos"]
        for fila in g.puntuar(resultados)
    }

    assert por_id["C7"] == 5 * (0.5 + 1) / 2
    assert por_id["C1"] == 10


def test_un_criterio_sin_evidencia_vale_cero():
    """Impide asignar puntos a un criterio sin evidencias."""
    resultados = {
        nombre: valor
        for nombre, valor in perfectos().items()
        if nombre not in ("readme", "transferencia")
    }

    por_id = {
        fila["id"]: fila["puntos"]
        for fila in g.puntuar(resultados)
    }

    assert por_id["C7"] == 0


def test_un_secreto_expuesto_no_se_compensa_con_el_resto():
    """Un incumplimiento de seguridad impide aprobar."""
    resultados = perfectos()
    resultados["secretos"] = (4, 5, "Fallo controlado")

    fallan = g.no_compensables_que_fallan(resultados)

    assert [nc["id"] for nc, _ in fallan] == ["NC-4"]
    assert g.decidir(95.0, fallan, [])[0] == "NO APRUEBA"


def test_sin_evidencia_de_un_no_compensable_tambien_falla():
    """La ausencia de evidencia de seguridad impide aprobar."""
    resultados = perfectos()
    del resultados["secretos"]

    fallan = g.no_compensables_que_fallan(resultados)

    assert len(fallan) == 1
    assert fallan[0][0]["id"] == "NC-4"
    assert "sin evidencia" in fallan[0][1]


def test_la_evaluacion_humana_no_se_aprueba_automaticamente():
    """Conserva las comprobaciones reservadas al evaluador."""
    fallan = g.no_compensables_que_fallan(perfectos())

    assert "NC-3" not in [
        nc["id"] for nc, _ in fallan
    ]

    assert [
        id_ for id_, _ in g.confirma_el_evaluador()
    ] == ["NC-3", "NC-4"]


def test_sin_docker_el_resultado_es_provisional():
    """Impide una aprobacion definitiva sin evidencia Docker."""
    resultados = {
        nombre: (8, 8, "")
        for nombre, (_, docker) in g.FUENTES.items()
        if not docker
    }

    omitidas = [
        nombre
        for nombre, (_, docker) in g.FUENTES.items()
        if docker
    ]

    fallan = g.no_compensables_que_fallan(resultados)

    assert not fallan
    assert len(omitidas) == 3
    assert g.decidir(100, fallan, omitidas)[0] == "PROVISIONAL"
