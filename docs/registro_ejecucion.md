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

La recuperación vectorial mediante ChromaDB y la generación
con Gemini real permitieron ejecutar los 13 escenarios
documentales a través de la interfaz web.

La normalización del evaluador y la corrección de la
correspondencia entre citas y fuentes permitieron alcanzar
13 de 13 escenarios en dos ejecuciones consecutivas,
sin modificar las preguntas originales, el corpus ni el prompt.

## Qué no se probó

No se evaluaron cargas concurrentes, condiciones de producción
ni consultas sobre documentación municipal real.

El corpus corresponde a documentación ficticia de Valle Claro.
La suite automatizada mantiene tres pruebas omitidas.

## Siguiente paso

Completar la verificación integral del Gate 3 con Docker
y ensayar la defensa conforme a las instrucciones de SkillNest.
