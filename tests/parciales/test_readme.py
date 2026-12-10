"""Pruebas unitarias del verificador tecnico del README.

Comprueba casos positivos y negativos sin modificar
el README real ni ejecutar procesos externos.
"""

import verificar_readme as v


BASE = """# Proyecto

## Requisitos
x
## Instalaci\u00f3n
x
## Configuraci\u00f3n
x
## C\u00f3mo arrancar
x
## C\u00f3mo comprobar
x
## Pruebas
x
## Decisiones
x
## Limitaciones
x
## Estructura
x
## Problemas frecuentes
x
"""


def test_secciones_completas_pasan():
    """Acepta un documento con las diez secciones obligatorias."""
    ok, _ = v.secciones_presentes(BASE)

    assert ok


def test_secciones_dice_cuales_faltan():
    """Identifica una seccion obligatoria ausente."""
    texto = BASE.replace("## Decisiones\nx\n", "")

    ok, evidencia = v.secciones_presentes(texto)

    assert not ok
    assert "decisiones" in v.normal(evidencia)


def test_normal_ignora_tildes_y_mayusculas():
    """Normaliza encabezados con independencia de su escritura."""
    assert v.normal("C\u00f3mo ARRANCAR") == "como arrancar"


def test_ruta_inexistente_se_nombra():
    """Rechaza una referencia documental inexistente."""
    ruta = "docs/no_existe_readme_vyops.md"

    ok, evidencia = v.rutas_validas(
        f"Mira `{ruta}`."
    )

    assert not ok
    assert ruta in evidencia


def test_sin_rutas_no_pasa_en_vacio():
    """Evita aprobar documentos sin referencias verificables."""
    ok, _ = v.rutas_validas(
        "Sin nada que citar."
    )

    assert not ok


def test_comando_a_archivo_inexistente_falla():
    """Rechaza comandos que apuntan a scripts inexistentes."""
    archivo = "no_existe_readme_vyops.py"

    texto = f"```\npython {archivo}\n```"

    ok, evidencia = v.comandos_validos(texto)

    assert not ok
    assert archivo in evidencia


def test_secreto_en_el_readme_se_detecta():
    """Detecta un valor ficticio sin utilizar credenciales reales."""
    texto = "GEMINI_API_KEY" + "=abcdefgh1234"

    ok, _ = v.sin_secretos(texto)

    assert not ok
