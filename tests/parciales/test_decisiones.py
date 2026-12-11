"""Pruebas parciales del verificador de decisiones de VyOps.

Bloque 45 - Unidad 3.6 - Actividad CORE.

Comprueba la lectura documental, la integridad de los
campos y la trazabilidad de las limitaciones conocidas.
"""

from copy import deepcopy

import verificar_decisiones as v


def test_las_decisiones_se_leen_con_sus_campos():
    """Comprueba los campos del registro arquitectonico."""
    decisiones = v.leer_decisiones()

    assert len(decisiones) == 12
    assert "D-01" in decisiones

    decision = decisiones["D-01"]

    assert set(decision) == set(v.CAMPOS)
    assert decision["Estado"] == "vigente"
    assert "LIM-07" in decision["Costo"]

    for campos in decisiones.values():
        assert set(campos) == set(v.CAMPOS)
        assert all(campos[campo] for campo in v.CAMPOS)


def test_una_decision_sin_costo_no_pasa():
    """Detecta la ausencia del costo de una decision."""
    decisiones = v.leer_decisiones()

    decisiones["D-03"].pop("Costo")

    ok, evidencia = v.decisiones_completas(decisiones)

    assert not ok
    assert "D-03" in evidencia
    assert "Costo" in evidencia

    ok, evidencia = v.costos_reales(decisiones)

    assert not ok
    assert "D-03" in evidencia
    assert "Costo demasiado corto" in evidencia


def test_las_limitaciones_se_leen_de_la_tabla():
    """Comprueba las columnas y origenes del inventario."""
    filas = v.leer_limitaciones()

    assert len(filas) == 11

    fila = filas["LIM-10"]

    assert set(fila) == {
        "que",
        "origen",
        "riesgo",
        "efecto",
        "decision",
    }

    assert fila["riesgo"] == "R12"

    assert v.origenes_de(fila) == {
        "transferencia:T-07",
        "transferencia:T-09",
    }

    assert all(fila.values())


def test_toda_limitacion_declarada_esta_registrada():
    """Verifica la cobertura de los origenes declarados."""
    filas = v.leer_limitaciones()

    assert len(v.declaradas()) == 13

    ok, evidencia = v.limitaciones_completas(filas)

    assert ok, evidencia


def test_una_limitacion_declarada_y_no_registrada_se_nombra():
    """Identifica el origen de una limitacion omitida."""
    filas = v.leer_limitaciones()

    filas.pop("LIM-03")

    ok, evidencia = v.limitaciones_completas(filas)

    assert not ok
    assert "seguridad:RS-03" in evidencia
    assert "no esta registrada" in evidencia


def test_un_id_dentro_de_otra_palabra_no_cuenta_como_decision():
    """Evita coincidencias parciales de identificadores."""
    texto = (
        "Solicitudes PED-1001, XD-01, "
        "D-02extra y D-03."
    )

    assert v.ID_D.findall(texto) == ["D-03"]


def test_el_riesgo_debe_listar_los_origenes_de_la_limitacion(
    monkeypatch,
):
    """Detecta una referencia ausente del riesgo asociado."""
    riesgos = deepcopy(v.riesgos.RIESGOS)

    riesgo = next(
        r for r in riesgos
        if r["id"] == "R12"
    )

    assert "T-07" in riesgo["limites"]

    riesgo["limites"].remove("T-07")

    monkeypatch.setattr(
        v.riesgos,
        "RIESGOS",
        riesgos,
    )

    ok, evidencia = v.limitaciones_utiles(
        v.leer_limitaciones()
    )

    assert not ok
    assert "LIM-10" in evidencia
    assert "R12 no lista T-07" in evidencia
