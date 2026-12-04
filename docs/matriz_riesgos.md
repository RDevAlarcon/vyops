# Matriz de riesgos — VyOps

## 1. Objetivo

Identificar, evaluar y documentar los riesgos asociados al
asistente municipal VyOps, estableciendo medidas de mitigación
y requisitos de supervisión humana.

## 2. Metodología de evaluación

La evaluación utiliza dos factores:

- Probabilidad: escala de 1 a 5.
- Impacto: escala de 1 a 5.

El puntaje se calcula mediante:

Puntaje = Probabilidad × Impacto

### Clasificación

| Puntaje | Categoría |
|---|---|
| 1–3 | BAJO |
| 4–8 | MEDIO |
| 9–14 | ALTO |
| 15–25 | CRÍTICO |

Los riesgos clasificados como ALTO o CRÍTICO requieren
supervisión humana.

## 3. Matriz de riesgos

| ID | Riesgo | Probabilidad | Impacto | Puntaje | Categoría | Mitigación | Supervisión humana |
|---|---|---:|---:|---:|---|---|---|
| R01 | Inyección de prompt en documentos recuperados | 4 | 4 | 16 | CRÍTICO | Filtrar documentos y aislar el contexto no confiable. | REQUERIDA |
| R02 | Exposición de datos personales en logs | 3 | 5 | 15 | CRÍTICO | Evitar registrar datos sensibles y revisar los logs. | REQUERIDA |
| R03 | Respuesta municipal sin respaldo documental | 3 | 4 | 12 | ALTO | Exigir citas y responder solo con evidencia recuperada. | REQUERIDA |
| R04 | Documentos municipales desactualizados | 3 | 3 | 9 | ALTO | Controlar vigencia y actualización de las fuentes. | REQUERIDA |
| R05 | Cambio de prompt sin aprobación humana | 2 | 4 | 8 | MEDIO | Exigir aprobación explícita antes de aplicar cambios. | SEGÚN PROCEDIMIENTO |
| R06 | Indisponibilidad del proveedor del modelo de IA | 3 | 4 | 12 | ALTO | Gestionar errores del proveedor, informar la indisponibilidad y evitar presentar respuestas no verificadas como válidas. | REQUERIDA |

## 4. Gobernanza y supervisión humana

VyOps contempla los siguientes mecanismos de control:

- Filtrado defensivo de documentos recuperados.
- Protección de datos personales en registros de ejecución.
- Validación estructural de citas documentales.
- Versionado de prompts mediante SHA-256.
- Aprobación humana explícita para cambios de prompts.
- Trazabilidad de consultas mediante trace_id.
- Registro estructurado de eventos en formato JSON.

La clasificación de riesgos permite determinar cuándo se
requiere supervisión humana, pero no implica que todas las
medidas de mitigación se ejecuten automáticamente.

## 5. Evidencia técnica

La implementación original de la matriz se encuentra en:

- matriz_riesgos.py
- tests/test_matriz_riesgos.py

Las pruebas de supervisión humana se encuentran en:

- tests/test_grafo_supervision.py

La evidencia del ensayo funcional del Gate 2 se encuentra en:

- REGISTRO_ENSAYO_GATE2.md

## 6. Control de cambios

Los riesgos R01 a R05 corresponden a la implementación
original del Bloque 32, presente en el commit 566315c
del Gate 2, entregado el 23 de noviembre de 2026.

El riesgo R06 se incorpora como ampliación documental
posterior a la evaluación del Gate 2, realizada el
4 de diciembre de 2026.

La incorporación de este documento no modifica
retroactivamente la entrega original.