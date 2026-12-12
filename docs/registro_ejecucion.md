# Registro de ejecución

<!-- AUTO:INICIO -->
## Ejecución

| Campo | Valor |
|---|---|
| Fecha (UTC) | 2026-12-12 13:21:46 |
| Commit del código | 5d03b44 (sin cambios) |
| Python | 3.13.10 |
| Imágenes | sha256:ece46173eb6a7a3e8d384d1abb897637375eadc789ce71c6b9059ecb6ba16f88 (healthy), sha256:efb292304f5af5b9c12730a9032794495c3befbc79d813a3ab70ecb78a03641a (healthy) |

## Componentes

| Componente | Modo | Detalle |
|---|---|---|
| Interfaz web | real | contenedor vyops/interfaz:0.1 |
| API | real | contenedor vyops:0.4 |
| Recuperación | real | ChromaDB con embeddings de Gemini |
| Corpus documental | simulado | Documentación municipal ficticia de Valle Claro |
| Modelo | real | Modelo real de Gemini |

## Resultados

- Escenarios: 13 de 13 cumplidos (por la interfaz).
- Pruebas automáticas: 628 pasan, 0 fallan.
- Ajustes: 10 iteraciones, 9 conservadas (ver docs/bitacora_ajustes.md).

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
