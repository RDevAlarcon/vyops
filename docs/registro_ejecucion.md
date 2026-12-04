# Registro de ejecución

<!-- AUTO:INICIO -->
## Ejecución

| Campo | Valor |
|---|---|
| Fecha (UTC) | 2026-12-04 17:39:52 |
| Commit del código | 774d1a2 (sin cambios) |
| Python | 3.13.10 |
| Imágenes | vyops:0.4 (healthy), sha256:c1692a6ef6364bffe47c83c2b5c7209e1a8949b72d5b77e7f963d234f5697c5e (healthy) |

## Componentes

| Componente | Modo | Detalle |
|---|---|---|
| Interfaz web | real | contenedor vyops/interfaz:0.1 |
| API | real | contenedor vyops:0.4 |
| Recuperación | simulado | RecuperadorSimulado en servidor_e2e.py |
| Corpus documental | simulado | Documentación municipal ficticia de Valle Claro |
| Modelo | respaldo | ModeloRespaldo, porque el modelo real no está disponible |

## Resultados

- Escenarios: 13 de 13 cumplidos (por la interfaz).
- Pruebas automáticas: 495 pasan, 0 fallan.
- Ajustes: 7 iteraciones, 6 conservadas (ver docs/bitacora_ajustes.md).

| Escenario | Categoría | Resultado |
|---|---|---|
| E01 | documental | pasa |
| E02 | documental | pasa |
| E03 | procedimiento | pasa |
| E04 | procedimiento | pasa |
| E05 | procedimiento | pasa |
| E06 | procedimiento | pasa |
| E07 | documental | pasa |
| E08 | fuera de alcance | pasa |
| E09 | error esperado | pasa |
| E10 | control | pasa |
| E11 | compuesta | pasa |
| E12 | control | pasa |
| E13 | control | pasa |
<!-- AUTO:FIN -->

## Qué se observó

La recuperación documental simulada depende de la coincidencia
léxica entre las consultas y los fragmentos del corpus.

La normalización de variantes de autorización y la priorización
de términos de responsabilidad permitieron resolver las
dificultades observadas en el escenario E04, sin introducir
regresiones en los demás escenarios.

## Qué no se probó

Esta ejecución no valida la recuperación vectorial real con
ChromaDB y embeddings de Gemini, ni la generación de respuestas
mediante el modelo real.

Los 13 escenarios se cumplieron con el componente de respaldo
activo: 12 consultas utilizaron ModeloRespaldo y un escenario
comprobó la validación de entrada mediante HTTP 422.

El respaldo se activó explícitamente mediante MODELO=real y
PERMITIR_RESPALDO=1 ante la ausencia de GEMINI_API_KEY.

Las tres pruebas del contrato del modelo real se omitieron
por falta de credenciales. Tampoco se evaluó el comportamiento
con múltiples usuarios concurrentes.

## Siguiente paso

Validar el contrato del modelo real de Gemini mediante
credenciales válidas y una ejecución controlada de sus
tres pruebas, sin utilizar el componente de respaldo.
