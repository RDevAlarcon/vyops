
"""Pruebas parciales del detector de fundamentación documental.

Bloque 43 del curso SkillNest.

Verifica las capacidades del detector, su contrato de salida,
la prevención de falsos positivos y sus limitaciones conocidas.

Todas las pruebas son deterministas y pueden ejecutarse
sin conexión a Internet ni credenciales de Gemini.
"""

import unittest

from servicio.fundamentacion import problemas_de_respaldo
from servicio.modelo_simulado import ABSTENCION


class TestFundamentacion(unittest.TestCase):
    """Pruebas unitarias de fundamentación documental."""

    def setUp(self):
        """Prepara evidencia documental ficticia y controlada."""

        self.fragmentos = [
            {
                "texto": (
                    "Viernes: 08:30 a 13:00 horas. "
                    "Lunes a jueves: 08:30 a 14:00 horas."
                ),
                "fuente": (
                    "atencion_ciudadana/canales_horarios.md"
                ),
            },
            {
                "texto": (
                    "El portal municipal se encuentra "
                    "disponible las 24 horas."
                ),
                "fuente": (
                    "atencion_ciudadana/portal_municipal.md"
                ),
            },
        ]

    def evaluar(self, respuesta, fragmentos=None):
        """Ejecuta el detector con evidencia controlada."""

        if fragmentos is None:
            fragmentos = self.fragmentos

        return problemas_de_respaldo(
            respuesta=respuesta,
            fragmentos=fragmentos,
            sin_informacion=ABSTENCION,
        )

    def test_respuesta_fundamentada(self):
        """FUN-01: Una respuesta respaldada no genera alertas."""

        respuesta = (
            "El horario del viernes es de "
            "08:30 a 13:00 horas."
        )

        self.assertEqual(
            self.evaluar(respuesta),
            [],
        )

    def test_cifra_inventada(self):
        """FUN-02: Detecta cifras ausentes de la evidencia."""

        respuesta = (
            "El horario del viernes es de "
            "08:30 a 19:47 horas [1]."
        )

        problemas = self.evaluar(respuesta)

        self.assertEqual(
            problemas,
            [
                (
                    "cifra_inventada",
                    "Cifra ausente de la evidencia: 19",
                ),
                (
                    "cifra_inventada",
                    "Cifra ausente de la evidencia: 47",
                ),
            ],
        )

    def test_fuente_inventada(self):
        """FUN-03: Detecta documentos no recuperados."""

        respuesta = (
            "El horario es de 08:30 a 13:00 horas, "
            "segun reglamento_inexistente.pdf [1]."
        )

        problemas = self.evaluar(respuesta)

        self.assertEqual(
            problemas,
            [
                (
                    "fuente_inventada",
                    "Documento no recuperado: "
                    "reglamento_inexistente.pdf",
                ),
            ],
        )

    def test_cifras_en_nombre_documental(self):
        """FUN-04: Los números de archivos no son cifras factuales."""

        fragmentos = [
            {
                "texto": "El portal funciona las 24 horas.",
                "fuente": "documentos/reglamento_2026.pdf",
            },
        ]

        respuesta = (
            "El portal funciona las 24 horas, "
            "segun reglamento_2026.pdf [1]."
        )

        self.assertEqual(
            self.evaluar(respuesta, fragmentos),
            [],
        )

    def test_respuesta_sin_fragmentos(self):
        """FUN-05: Detecta respuestas sin evidencia documental."""

        problemas = self.evaluar(
            "El dolar tendra un precio de 1250 pesos.",
            [],
        )

        self.assertEqual(
            problemas,
            [
                (
                    "sin_respaldo",
                    "Respuesta generada sin "
                    "fragmentos documentales.",
                ),
            ],
        )

    def test_abstencion_sin_fragmentos(self):
        """FUN-06: Una abstención oficial es válida sin evidencia."""

        self.assertEqual(
            self.evaluar(ABSTENCION, []),
            [],
        )

    def test_contrato_de_salida(self):
        """FUN-07: El detector devuelve una lista de tuplas."""

        problemas = self.evaluar(
            "El portal funciona las 99 horas."
        )

        self.assertIsInstance(problemas, list)
        self.assertGreater(len(problemas), 0)

        for problema in problemas:
            with self.subTest(problema=problema):

                self.assertIsInstance(problema, tuple)
                self.assertEqual(len(problema), 2)

                codigo, detalle = problema

                self.assertIsInstance(codigo, str)
                self.assertIsInstance(detalle, str)

    def test_limite_cifra_en_letras(self):
        """FUN-08: Documenta la limitación de cantidades textuales."""

        respuesta = (
            "El portal municipal funciona "
            "dieciocho horas al dia [2]."
        )

        # La respuesta es incorrecta, pero el detector
        # actual no interpreta cantidades escritas
        # mediante palabras. Corresponde a H-05.
        self.assertEqual(
            self.evaluar(respuesta),
            [],
        )

    def test_citas_numericas_no_son_cifras(self):
        """FUN-09: Las referencias numéricas no generan alertas."""

        respuesta = (
            "El portal municipal funciona "
            "las 24 horas [2]."
        )

        self.assertEqual(
            self.evaluar(respuesta),
            [],
        )

    def test_fuente_legitima(self):
        """FUN-10: Una fuente recuperada puede mencionarse."""

        respuesta = (
            "El horario del viernes es de "
            "08:30 a 13:00 horas, "
            "segun canales_horarios.md [1]."
        )

        self.assertEqual(
            self.evaluar(respuesta),
            [],
        )

    def test_limite_afirmacion_agregada(self):
        """FUN-11: Documenta la limitación semántica de H-04."""

        respuesta = (
            "El horario es de 08:30 a 13:00 horas [1]. "
            "Los vecinos reciben atencion preferencial "
            "si presentan su certificado de residencia."
        )

        # Una respuesta puede contener cifras correctas
        # y, al mismo tiempo, afirmaciones sin respaldo.
        self.assertEqual(
            self.evaluar(respuesta),
            [],
        )

    def test_cifras_repetidas(self):
        """FUN-12: Evita duplicar hallazgos de una misma cifra."""

        respuesta = (
            "El portal funciona las 99 horas. "
            "La disponibilidad es de 99 horas."
        )

        self.assertEqual(
            self.evaluar(respuesta),
            [
                (
                    "cifra_inventada",
                    "Cifra ausente de la evidencia: 99",
                ),
            ],
        )

    def test_normalizacion_unicode(self):
        """FUN-13: Normaliza cifras Unicode equivalentes."""

        respuesta = (
            "El portal municipal funciona "
            "las ２４ horas [2]."
        )

        self.assertEqual(
            self.evaluar(respuesta),
            [],
        )

    def test_normalizacion_fuentes(self):
        """FUN-14: Compara nombres sin distinguir mayúsculas."""

        respuesta = (
            "El horario es de 08:30 a 13:00 horas, "
            "segun CANALES_HORARIOS.MD [1]."
        )

        self.assertEqual(
            self.evaluar(respuesta),
            [],
        )


if __name__ == "__main__":
    unittest.main()
