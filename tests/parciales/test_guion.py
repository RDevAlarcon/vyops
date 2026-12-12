"""Pruebas del medidor del guion de defensa de VyOps."""

import re

import medir_guion as m


TEXTO = m.GUION.read_text(encoding="utf-8-sig")
DICE = int(re.search(r"(\d+)\s+pruebas", TEXTO).group(1))


def test_el_guion_del_proyecto_cumple_las_reglas_baratas():
    """El guion vigente cumple las reglas estructurales."""
    for regla in (
        m.secciones_y_tiempo,
        m.palabras_por_seccion,
        m.identificadores,
        m.riesgos_mayores,
        m.diapositivas,
        m.demo_coincide,
        m.pendientes_y_secretos,
    ):
        ok, evidencia = regla(TEXTO)
        assert ok, evidencia


def test_una_seccion_que_no_cabe_en_su_tiempo_falla():
    """Detecta una seccion demasiado extensa."""
    largo = TEXTO.replace(
        "## 2. Arquitectura",
        "Otra frase de relleno. " * 12
        + "\n\n## 2. Arquitectura",
    )

    ok, evidencia = m.palabras_por_seccion(largo)

    assert not ok
    assert "problema" in evidencia


def test_un_tiempo_que_no_suma_ocho_falla():
    """Rechaza una duracion total incorrecta."""
    alterado = TEXTO.replace(
        "## 2. Arquitectura (2 min)",
        "## 2. Arquitectura (3 min)",
    )

    ok, evidencia = m.secciones_y_tiempo(alterado)

    assert not ok
    assert "9" in evidencia


def test_un_identificador_inexistente_falla():
    """Detecta una decision que no existe."""
    alterado = TEXTO.replace("D-01", "D-99", 1)

    ok, evidencia = m.identificadores(alterado)

    assert not ok
    assert "D-99" in evidencia


def test_no_confunde_identificadores_parciales():
    """Respeta los limites de los identificadores."""
    assert m.citados("PED-1001 R030 D-010") == set()
    assert m.citados("R03 D-01 LIM-05") == {
        "R03", "D-01", "LIM-05"
    }


def test_omitir_un_riesgo_mayor_falla():
    """Exige mencionar los riesgos de mayor residual."""
    alterado = TEXTO.replace("R12", "R02")

    ok, evidencia = m.riesgos_mayores(alterado)

    assert not ok
    assert "R12" in evidencia


def test_una_cifra_vieja_falla(monkeypatch):
    """Detecta una cantidad de pruebas desactualizada."""
    monkeypatch.setattr(
        m, "pruebas_que_pasan", lambda: DICE + 1
    )

    ok, evidencia = m.cifras(TEXTO)

    assert not ok
    assert f"dice {DICE} pruebas y hay {DICE + 1}" in evidencia


def test_las_cifras_vigentes_pasan(monkeypatch):
    """Contrasta las cifras sin ejecutar pytest recursivamente."""
    monkeypatch.setattr(
        m, "pruebas_que_pasan", lambda: DICE
    )

    ok, evidencia = m.cifras(TEXTO)

    assert ok, evidencia


def test_un_guion_sin_cifras_no_pasa_en_vacio():
    """Exige al menos una cifra comprobable."""
    ok, _ = m.cifras("Un guion sin numeros.")

    assert not ok


def test_tecnologias_del_proyecto_y_tecnologia_ausente(monkeypatch):
    """Distingue tecnologias presentes y ausentes."""
    ok, evidencia = m.tecnologias(TEXTO)
    assert ok, evidencia

    monkeypatch.setattr(
        m, "archivos_de_codigo", lambda: iter(())
    )

    ok, evidencia = m.tecnologias("Utilizamos Redis.")

    assert not ok
    assert "Redis" in evidencia


def test_demasiadas_diapositivas_fallan():
    """Rechaza una presentacion con mas de ocho diapositivas."""
    alterado = TEXTO.rstrip() + "\n" + "\n".join(
        f"| {n} | Cierre | Contenido adicional |"
        for n in range(7, 10)
    ) + "\n"

    ok, evidencia = m.diapositivas(alterado)

    assert not ok
    assert "9" in evidencia


def test_una_marca_pendiente_falla():
    """Detecta contenido pendiente de completar."""
    alterado = TEXTO + "\n[COMPLETAR]\n"

    ok, evidencia = m.pendientes_y_secretos(alterado)

    assert not ok
    assert "pendiente" in evidencia

def test_un_paso_que_no_coincide_falla():
    """Detecta un titulo diferente al del ensayo."""
    alterado = TEXTO.replace(
        "- PASO-1 Servicio vivo",
        "- PASO-1 Servicio diferente",
        1,
    )

    assert alterado != TEXTO

    ok, evidencia = m.demo_coincide(alterado)

    assert not ok
    assert "PASO-1" in evidencia


def test_un_paso_de_menos_falla():
    """Detecta un escenario eliminado del guion."""
    alterado = TEXTO.replace(
        "- PASO-7 Una falla honesta sin modelo\n",
        "",
        1,
    )

    assert alterado != TEXTO

    ok, evidencia = m.demo_coincide(alterado)

    assert not ok
    assert "6 pasos" in evidencia


def test_un_guion_sin_pasos_falla():
    """Impide aprobar un guion sin escenarios declarados."""
    alterado = re.sub(
        r"^- PASO-\d+ .+\n",
        "",
        TEXTO,
        flags=re.M,
    )

    assert alterado != TEXTO

    ok, evidencia = m.demo_coincide(alterado)

    assert not ok
    assert "no lista pasos" in evidencia
