"""Pruebas del registro y verificador de transferencia de VyOps.

Comprueba la meta, la coherencia de las preguntas, las limitaciones
de producto y la integridad del registro generado.

Los casos sinteticos no modifican las evidencias reales.
"""

from copy import deepcopy

import registrar_transferencia as reg
import transferencia as t
import verificar_transferencia as v


def test_la_meta_exige_tiempo_y_cero_preguntas():
    """La meta exige respuesta, tiempo y autonomia verificable."""
    buena = {
        "llego_a_respuesta": True,
        "minutos": 30,
        "preguntas_al_autor": 0,
        "asistida": False,
        "independiente": True,
    }

    assert reg.cumple(buena)

    assert not reg.cumple({
        **buena,
        "minutos": 31,
    })

    assert not reg.cumple({
        **buena,
        "preguntas_al_autor": 1,
    })

    assert not reg.cumple({
        **buena,
        "llego_a_respuesta": False,
    })

    # Una ejecucion asistida no acredita autonomia independiente.
    assert not reg.cumple({
        **buena,
        "asistida": True,
    })

    assert not reg.cumple({
        **buena,
        "independiente": False,
    })

    # Una medicion ausente no equivale a cero preguntas.
    assert not reg.cumple({
        **buena,
        "preguntas_al_autor": None,
    })


def test_las_preguntas_de_cada_pasada_coinciden():
    """Las mediciones reales deben ser coherentes."""
    ok, evidencia = v.preguntas_coherentes()

    assert ok, evidencia


def test_una_pregunta_de_mas_se_detecta(monkeypatch):
    """Una pregunta sin observacion asociada debe detectarse."""
    pasadas = deepcopy(t.PASADAS)

    pasadas[0].update({
        "preguntas_al_autor": 0,
        "asistida": False,
        "independiente": True,
    })

    monkeypatch.setattr(t, "PASADAS", pasadas)

    # Comprobar primero el caso sintetico coherente.
    ok, evidencia = v.preguntas_coherentes()

    assert ok, evidencia

    # Introducir una pregunta que no figura en las observaciones.
    pasadas[0]["preguntas_al_autor"] = 1

    ok, evidencia = v.preguntas_coherentes()

    assert not ok
    assert "pasada 1" in evidencia


def test_un_producto_sin_limitacion_no_pasa(monkeypatch):
    """Cada observacion de producto requiere una referencia LIM."""
    observaciones = deepcopy(t.OBSERVACIONES)

    objetivo = next(
        o for o in observaciones
        if o["causa"] == "producto"
    )

    identificador = objetivo["id"]

    objetivo.pop("ref", None)

    monkeypatch.setattr(t, "OBSERVACIONES", observaciones)

    ok, evidencia = v.productos_declarados()

    assert not ok
    assert identificador in evidencia


def test_la_huella_cambia_si_cambia_una_observacion(monkeypatch):
    """Una alteracion de los datos invalida la huella anterior."""
    antes = reg.huella()

    observaciones = deepcopy(t.OBSERVACIONES)

    observaciones[0]["que_paso"] += " MUTACION CONTROLADA."

    monkeypatch.setattr(t, "OBSERVACIONES", observaciones)

    assert reg.huella() != antes


# Pruebas de la modalidad alternativa de transferencia de VyOps.
from copy import deepcopy as copiar_datos_homelab

import pytest as pytest_homelab
import transferencia as datos_homelab
import verificar_transferencia as verificador_homelab


def test_homelab_cumple_los_diez_criterios():
    """El registro real debe satisfacer todos los criterios HT."""
    resultados = verificador_homelab.criterios_homelab()

    assert set(resultados) == {
        f"HT-{numero:02d}"
        for numero in range(1, 11)
    }

    assert all(resultados.values())
    assert verificador_homelab.cumple_homelab()[0] is True


@pytest_homelab.mark.parametrize(
    "criterio",
    [
        "HT-01",
        "HT-02",
        "HT-03",
        "HT-04",
        "HT-05",
        "HT-06",
        "HT-07",
        "HT-08",
        "HT-09",
        "HT-10",
    ],
)
def test_homelab_rechaza_cada_criterio_incumplido(
    monkeypatch,
    criterio,
):
    """Cada incumplimiento debe impedir aprobar TRA-2."""

    h = copiar_datos_homelab(datos_homelab.HOMELAB)
    pasadas = copiar_datos_homelab(datos_homelab.PASADAS)
    observaciones = copiar_datos_homelab(
        datos_homelab.OBSERVACIONES
    )
    evidencias = copiar_datos_homelab(
        datos_homelab.EVIDENCIAS_HOMELAB
    )

    monkeypatch.setattr(datos_homelab, "HOMELAB", h)
    monkeypatch.setattr(datos_homelab, "PASADAS", pasadas)
    monkeypatch.setattr(
        datos_homelab, "OBSERVACIONES", observaciones
    )
    monkeypatch.setattr(
        datos_homelab, "EVIDENCIAS_HOMELAB", evidencias
    )
    monkeypatch.setattr(
        datos_homelab, "MODALIDAD", "homelab"
    )

    # Alterar exclusivamente las copias de prueba.
    if criterio == "HT-01":
        h["entornos_limpios"] = [1]

    elif criterio == "HT-02":
        h["instalaciones_desde_cero"] = [1]

    elif criterio == "HT-03":
        pasadas[-1]["segundos"] = 1801
        pasadas[-1]["minutos"] = 1801 / 60

    elif criterio == "HT-04":
        h["codigos_pytest"][2] = 1

    elif criterio == "HT-05":
        h["escenarios"][2]["tarea3"] = "aprobado"

    elif criterio == "HT-06":
        h["correcciones"].remove("T-01")

    elif criterio == "HT-07":
        h["respaldo"]["archivos_incorrectos"] = 1

    elif criterio == "HT-08":
        observacion = next(
            o for o in observaciones
            if o["id"] == "T-07"
        )
        observacion["ref"] = "LIM-99"

    elif criterio == "HT-09":
        observaciones[0]["estado"] = "pendiente"

    elif criterio == "HT-10":
        h["limpieza"]["recursos_temporales_eliminados"] = False

    resultados = verificador_homelab.criterios_homelab()

    assert resultados[criterio] is False

    aprobado, detalle = (
        verificador_homelab.cumple_homelab()
    )

    assert aprobado is False
    assert criterio in detalle

    aprobado_tra2, detalle_tra2 = (
        verificador_homelab.meta_cumplida()
    )

    assert aprobado_tra2 is False
    assert criterio in detalle_tra2


def test_modalidad_homelab_aprueba_tra2(monkeypatch):
    """La modalidad alternativa usa los criterios HT."""
    monkeypatch.setattr(
        datos_homelab, "MODALIDAD", "homelab"
    )

    aprobado, detalle = (
        verificador_homelab.meta_cumplida()
    )

    assert aprobado is True
    assert "10/10" in detalle


def test_modalidad_independiente_rechaza_asistencia(
    monkeypatch,
):
    """La evidencia asistida no acredita independencia."""
    monkeypatch.setattr(
        datos_homelab, "MODALIDAD", "independiente"
    )

    assert verificador_homelab.meta_cumplida()[0] is False


def test_modalidad_independiente_acepta_meta_original(
    monkeypatch,
):
    """Una pasada sintetica valida conserva la regla original."""
    pasadas = copiar_datos_homelab(datos_homelab.PASADAS)

    pasadas[-1]["preguntas_al_autor"] = 0
    pasadas[-1]["asistida"] = False
    pasadas[-1]["independiente"] = True

    monkeypatch.setattr(datos_homelab, "PASADAS", pasadas)
    monkeypatch.setattr(
        datos_homelab, "MODALIDAD", "independiente"
    )

    assert verificador_homelab.meta_cumplida()[0] is True


def test_modalidad_desconocida_es_rechazada(monkeypatch):
    """Una modalidad no registrada nunca debe aprobar TRA-2."""
    monkeypatch.setattr(
        datos_homelab, "MODALIDAD", "inexistente"
    )

    aprobado, detalle = (
        verificador_homelab.meta_cumplida()
    )

    assert aprobado is False
    assert "no reconocida" in detalle
