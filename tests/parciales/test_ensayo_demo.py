"""Pruebas parciales del ensayo automatizado de VyOps."""

import ensayo_demo as e


def test_una_respuesta_correcta_pasa():
    """Acepta una respuesta que cumple todo el contrato."""
    paso = e.PASOS[0]

    ok, evidencia = e.evaluar(
        paso,
        200,
        '{"estado":"ok","modelo_activo":"simulado"}',
        0.1,
    )

    assert ok, evidencia


def test_un_estado_distinto_falla():
    """Rechaza un estado HTTP diferente al esperado."""
    paso = e.PASOS[0]

    ok, evidencia = e.evaluar(
        paso,
        503,
        '{"estado":"ok","modelo_activo":"simulado"}',
        0.1,
    )

    assert not ok
    assert "503" in evidencia
    assert "200" in evidencia


def test_un_texto_ausente_falla():
    """Rechaza una respuesta sin el contenido requerido."""
    paso = e.PASOS[0]

    ok, evidencia = e.evaluar(
        paso,
        200,
        '{"estado":"ok"}',
        0.1,
    )

    assert not ok
    assert "modelo_activo" in evidencia


def test_una_respuesta_lenta_falla():
    """Rechaza una respuesta que supera el limite."""
    paso = e.PASOS[0]

    ok, evidencia = e.evaluar(
        paso,
        200,
        '{"estado":"ok","modelo_activo":"simulado"}',
        e.TOPE_DE_RESPUESTA + 0.1,
    )

    assert not ok
    assert "tope" in evidencia


def test_si_el_servicio_no_arranca_ningun_paso_pasa_en_vacio():
    """Un servicio ausente no puede producir aprobaciones."""
    resultados, _, _ = e.ensayar({
        "con_modelo": None,
        "sin_modelo": None,
    })

    assert len(resultados) == len(e.PASOS)
    assert not any(ok for _, _, ok, _ in resultados)


def test_hablar_mas_de_la_cuenta_no_cabe():
    """Comprueba los limites de tiempo de la demostracion."""
    ok, _ = e.tiempo(habla=70, servicio=0.0)
    assert not ok

    ok, _ = e.tiempo(habla=40, servicio=0.0)
    assert ok
