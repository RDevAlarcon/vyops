"""Pruebas del generador de referencia tecnica de la API."""

import json
import shlex

import generar_api_md as g


def test_curl_de_un_get():
    """Una peticion GET genera una orden curl sin cuerpo."""
    ej = {
        "metodo": "GET",
        "ruta": "/salud",
    }

    assert g.curl(ej) == (
        "curl -s http://127.0.0.1:8000/salud"
    )


def test_curl_de_un_post_lleva_cabecera_y_cuerpo():
    """Una peticion POST conserva el contenido JSON."""
    cuerpo = {
        "pregunta": "Atenci\u00f3n presencial",
    }

    ej = {
        "metodo": "POST",
        "ruta": "/consultas",
        "json": cuerpo,
    }

    orden = g.curl(ej)

    assert "-X POST" in orden
    assert "Content-Type: application/json" in orden
    assert "http://127.0.0.1:8000/consultas" in orden

    # Interpretar el comando POSIX y recuperar su cuerpo JSON.
    argumentos = shlex.split(
        orden.replace(" \\\n", " ")
    )

    posicion = argumentos.index("-d")

    recuperado = json.loads(
        argumentos[posicion + 1]
    )

    assert recuperado == cuerpo


def test_regla_resume_longitud_y_formato():
    """Las restricciones se resumen desde OpenAPI."""
    assert g.regla({
        "minLength": 3,
        "maxLength": 500,
    }) == "3 a 500 caracteres"

    assert g.regla({
        "pattern": "^[A-Z]+$",
    }) == "formato `^[A-Z]+$`"

    assert g.regla({}) == "sin restriccion"

    spec = g.app.openapi()

    consulta = g.esquema_de(
        spec,
        "#/components/schemas/Consulta",
    )

    assert g.regla(
        consulta["properties"]["pregunta"]
    ) == "3 a 500 caracteres"


def test_las_rutas_se_documentan_bajo_su_operacion():
    """Cada ejemplo corresponde a una operacion real."""
    spec = g.app.openapi()

    assert g.ruta_de("/salud") == "/salud"
    assert g.ruta_de("/consultas") == "/consultas"

    for ejemplo in g.EJEMPLOS:
        ruta = g.ruta_de(ejemplo["ruta"])
        metodo = ejemplo["metodo"].lower()

        assert ruta in spec["paths"]
        assert metodo in spec["paths"][ruta]


def test_comprobar_detecta_un_documento_viejo(
    tmp_path,
    monkeypatch,
):
    """El comprobador rechaza documentos desactualizados."""
    viejo = tmp_path / "api.md"

    viejo.write_text(
        "# Documento desactualizado",
        encoding="utf-8",
    )

    contenido_original = viejo.read_bytes()

    monkeypatch.setattr(g, "SALIDA", viejo)

    assert g.main(["--comprobar"]) == 1

    # El comprobador no debe modificar el archivo.
    assert viejo.read_bytes() == contenido_original


def test_comprobar_acepta_el_documento_nuevo(
    tmp_path,
    monkeypatch,
):
    """El documento generado supera la comprobacion."""
    nuevo = tmp_path / "api.md"

    monkeypatch.setattr(g, "SALIDA", nuevo)

    assert g.main([]) == 0
    assert nuevo.is_file()

    contenido_original = nuevo.read_bytes()

    assert g.main(["--comprobar"]) == 0
    assert nuevo.read_bytes() == contenido_original

    # Una segunda generacion debe producir el mismo contenido.
    assert g.main([]) == 0
    assert nuevo.read_bytes() == contenido_original


def test_todas_las_operaciones_tienen_ejemplos():
    """Ninguna operacion declarada queda sin documentar."""
    assert g.sin_ejemplos(g.app.openapi()) == []


def test_una_operacion_sin_ejemplos_se_nombra(
    monkeypatch,
):
    """La ausencia de ejemplos identifica la operacion."""
    ejemplos_salud = [
        ejemplo
        for ejemplo in g.EJEMPLOS
        if ejemplo["ruta"] == "/salud"
    ]

    assert ejemplos_salud

    monkeypatch.setattr(
        g,
        "EJEMPLOS",
        ejemplos_salud,
    )

    faltan = g.sin_ejemplos(g.app.openapi())

    assert faltan == ["POST /consultas"]
    assert g.main(["--comprobar"]) == 1
