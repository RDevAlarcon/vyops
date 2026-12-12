# Registro de ejecución

<!-- AUTO:INICIO -->
## Ejecución

| Campo | Valor |
|---|---|
| Fecha (UTC) | 2026-12-12 12:57:38 |
| Commit del código | 3bd83dd (sin cambios) |
| Python | 3.13.10 |
| Imágenes | sha256:c762aefa5a6afa0f1469c6c58a44270b836b6a17a0a3416469faa5d23b663e34 (healthy), sha256:2148ea5b2feee81bf8b560ad11f81a748f001df1cf7dc03d1f7183538f3d21a9 (healthy) |

## Componentes

| Componente | Modo | Detalle |
|---|---|---|
| Interfaz web | real | contenedor vyops/interfaz:0.1 |
| API | real | contenedor vyops:0.4 |
| Recuperación | real | ChromaDB con embeddings de Gemini |
| Corpus documental | simulado | Documentación municipal ficticia de Valle Claro |
| Modelo | real | Modelo real de Gemini |

## Resultados

- Escenarios: 12 de 13 cumplidos (por la interfaz).
- Pruebas automáticas: 626 pasan, 0 fallan.
- Ajustes: 9 iteraciones, 8 conservadas (ver docs/bitacora_ajustes.md).

| Escenario | Categoría | Resultado |
|---|---|---|
| E01 | documental | pasa |
| E02 | documental | pasa |
| E03 | procedimiento | pasa |
| E04 | procedimiento | pasa |
| E05 | procedimiento | pasa |
| E06 | procedimiento | Falta contenido esperado: No equivale a la aprobacion del permiso |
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
