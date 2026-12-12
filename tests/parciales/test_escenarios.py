import json
import unittest
from pathlib import Path
from types import SimpleNamespace

from ejecutar_escenarios import evaluar
from escenarios import ESCENARIOS


class TestEscenarios(unittest.TestCase):
    """Valida las expectativas funcionales sin consumir Gemini."""

    def comprobar(self, identificador, texto, fuentes,
                  estado="respuesta_generada", http=200):
        escenario = next(
            e for e in ESCENARIOS if e["id"] == identificador
        )
        datos = {
            "respuesta": texto,
            "fuentes": fuentes,
            "estado": estado,
        }
        respuesta = SimpleNamespace(
            status_code=http,
            text=json.dumps(datos, ensure_ascii=False),
            json=lambda: datos,
        )
        return evaluar(escenario, respuesta)

    def test_normalizacion(self):
        self.assertFalse(self.comprobar(
            "E06",
            "No equivale a la aprobaci\u00f3n del permiso.",
            ["permisos_municipales/requisitos_generales.md"],
        ))

    def test_e06_formulacion_equivalente(self):
        self.assertFalse(self.comprobar(
            "E06",
            "Una solicitud admisible no equivale a un permiso aprobado [1].",
            ["permisos_municipales/requisitos_generales.md"],
        ))

    def test_e06_aprobacion_incorrecta(self):
        self.assertTrue(self.comprobar(
            "E06",
            "Una solicitud admisible equivale a un permiso aprobado [1].",
            ["permisos_municipales/requisitos_generales.md"],
        ))

    def test_equivalencia_documentada(self):
        self.assertFalse(self.comprobar(
            "E04",
            "Autoriza un funcionario competente.",
            ["gestion_solicitudes/cancelacion_solicitudes.md"],
        ))

    def test_fuente_complementaria(self):
        self.assertFalse(self.comprobar(
            "E01", "08:30 a 13:00",
            [
                "preguntas_frecuentes/faq_atencion_solicitudes.md",
                "atencion_ciudadana/canales_horarios.md",
            ],
        ))

    def test_fuente_obligatoria_ausente(self):
        self.assertTrue(self.comprobar(
            "E01", "08:30 a 13:00",
            ["preguntas_frecuentes/faq_atencion_solicitudes.md"],
        ))

    def test_fuente_no_permitida(self):
        self.assertTrue(self.comprobar(
            "E01", "08:30 a 13:00",
            [
                "atencion_ciudadana/canales_horarios.md",
                "reclamos_sugerencias/ingreso_clasificacion.md",
            ],
        ))

    def test_fuentes_duplicadas(self):
        self.assertTrue(self.comprobar(
            "E01", "08:30 a 13:00",
            ["atencion_ciudadana/canales_horarios.md"] * 2,
        ))

    def test_horario_incorrecto(self):
        self.assertTrue(self.comprobar(
            "E01", "08:30 a 15:00",
            ["atencion_ciudadana/canales_horarios.md"],
        ))

    def test_abstencion_correcta(self):
        self.assertFalse(self.comprobar(
            "E08", "No dispongo de evidencia suficiente.",
            [], estado="abstencion_segura",
        ))

    def test_abstencion_con_fuentes(self):
        self.assertTrue(self.comprobar(
            "E08", "No dispongo de evidencia suficiente.",
            ["atencion_ciudadana/canales_horarios.md"],
            estado="abstencion_segura",
        ))

    def test_estado_incorrecto(self):
        self.assertTrue(self.comprobar(
            "E08", "El precio sera desconocido.", [],
        ))

    def test_http_incorrecto(self):
        self.assertTrue(self.comprobar(
            "E01", "08:30 a 13:00",
            ["atencion_ciudadana/canales_horarios.md"],
            http=500,
        ))
