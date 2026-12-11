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
        "curl -sS -i http://127.0.0.1:8000/salud"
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

    assert orden.startswith("curl -sS -i ")
    assert "-X POST" in orden
    assert "Content-Type: application/json" in orden
    assert "http://127.0.0.1:8000/consultas" in orden

    # Interpretar el comando POSIX y recuperar su cuerpo JSON.
    argumentos = shlex.split(
        orden.replace(" \\\n", " ")
    )

    assert "-sS" in argumentos
    assert "-i" in argumentos
    assert "-f" not in argumentos
    assert "--fail" not in argumentos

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


def test_documenta_reproduccion_del_estado_503():
    """La referencia documenta el aislamiento del escenario 503."""
    documento = g.documento()

    assert "### Reproducir HTTP 503" in documento

    inicio = documento.index("### Reproducir HTTP 503")
    fin = documento.index("\n## GET /salud", inicio)

    seccion = documento[inicio:fin]

    assert "**Windows PowerShell:**" in seccion
    assert "**Linux Bash:**" in seccion

    configuracion = (
        'os.environ["ENTORNO"] = "desarrollo"',
        'os.environ["MODELO"] = "real"',
        'os.environ["GEMINI_API_KEY"] = ""',
        'os.environ["PERMITIR_RESPALDO"] = "0"',
        'os.environ["PYTHON_DOTENV_DISABLED"] = "1"',
        'os.environ.pop("GOOGLE_API_KEY", None)',
        'host="127.0.0.1"',
        'port=8000',
        '"servicio.main:app"',
    )

    for instruccion in configuracion:
        assert seccion.count(instruccion) == 2

    assert "'@ | python -" in seccion
    assert "python - <<'PY'" in seccion

    assert "curl.exe -sS -i" in seccion
    assert "-X POST http://127.0.0.1:8000/consultas" in seccion
    assert '--data-binary "@-"' in seccion

    assert "MODELO_NO_DISPONIBLE" in seccion
    assert "HTTP 503" in seccion
    assert "Ctrl+C" in seccion
    assert "No modificar ni eliminar el archivo .env" in seccion

# ============================================================
# EJEMPLOS PYTHON Y CAMPOS DE SALUD - BLOQUE 45
# ============================================================


def test_python_de_un_get():
    """El comando GET conserva la ruta y no envia un cuerpo."""
    import generar_api_md as g

    ejemplo = next(
        ej for ej in g.EJEMPLOS if ej["id"] == "E-01"
    )

    comando = g.python_de(ejemplo)

    assert "httpx2.get(" in comando
    assert f"{g.BASE}/salud" in comando
    assert "json=" not in comando
    assert "timeout=10" in comando
    assert "trust_env=False" in comando
    assert "print(r.status_code, r.json())" in comando


def test_python_de_un_post():
    """El comando POST conserva el cuerpo original."""
    import generar_api_md as g

    ejemplo = next(
        ej for ej in g.EJEMPLOS if ej["id"] == "E-02"
    )

    comando = g.python_de(ejemplo)

    assert "httpx2.post(" in comando
    assert f"{g.BASE}/consultas" in comando
    assert f"json={ejemplo['json']!r}" in comando
    assert "timeout=15" in comando
    assert "trust_env=False" in comando
    assert "print(r.status_code, r.json())" in comando


def test_todos_los_ejemplos_python_tienen_sintaxis_valida():
    """Cada ejemplo genera codigo Python compilable."""
    import generar_api_md as g

    assert len(g.EJEMPLOS) == 12

    for ejemplo in g.EJEMPLOS:
        comando = g.python_de(ejemplo)

        assert comando.startswith('python -c "')
        assert comando.endswith('"')

        codigo = comando[len('python -c "'):-1]

        compile(codigo, ejemplo["id"], "exec")


def test_la_tabla_de_salud_contiene_todos_los_campos():
    """La tabla conserva los cinco campos documentados."""
    import generar_api_md as g

    esperados = {
        "estado",
        "modelo_activo",
        "entorno",
        "modelo",
        "motivo",
    }

    assert set(g.SALUD_CAMPOS) == esperados

    tabla = g.datos_extra("/salud")

    for campo in esperados:
        filas = [
            linea
            for linea in tabla
            if linea.startswith(f"| `{campo}` |")
        ]

        assert len(filas) == 1, campo
        assert g.SALUD_CAMPOS[campo] in filas[0]


def test_la_tabla_de_salud_es_exclusiva_de_su_ruta():
    """Las demas operaciones no reciben campos de salud."""
    import generar_api_md as g

    assert g.datos_extra("/salud")
    assert g.datos_extra("/consultas") == []
    assert g.datos_extra("/inexistente") == []


def test_el_documento_incorpora_python_y_campos_de_salud():
    """El documento integra la tabla y los comandos Python."""
    import generar_api_md as g

    documento = g.documento()

    for ejemplo in g.EJEMPLOS:
        assert g.python_de(ejemplo) in documento

    inicio = documento.index("## GET /salud")
    fin = documento.index("## POST /consultas", inicio)

    seccion_salud = documento[inicio:fin]

    assert "**Campos de la respuesta**" in seccion_salud

    for campo in g.SALUD_CAMPOS:
        assert f"| `{campo}` |" in seccion_salud

    assert documento.count(
        "**Campos de la respuesta**"
    ) == 1
