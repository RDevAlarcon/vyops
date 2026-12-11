# Prueba de transferencia

Documento generado desde transferencia.py.
No editar manualmente.

Fecha: 2026-12-10
Lector: Autor de VyOps en homelab Ubuntu 24.04.5 LTS
Huella del registro: 01e2c466aa7b

## Meta y metodologia

- Tiempo maximo: 30 minutos.
- Preguntas al autor: 0.
- Modalidad: transferencia tecnica en homelab.
- La ejecucion asistida no acredita autonomia.
- No se realizo una transferencia humana independiente.
- Las mediciones ausentes no equivalen a cero.

## Pasadas

| Pasada | Fecha | Minutos | Preguntas al autor | Asistida | Independiente | Resultado |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-10 | 6.38 | No evaluadas | Si | No | Meta temporal cumplida; autonomia no evaluada |

## Evidencia de ejecucion

### Pasada 1

- Sistema: Ubuntu 24.04.5 LTS.
- Python: 3.13.10.
- Commit: `2362e5a89bc563245da7c38d2b3b133e4c6c4bfe`.
- Inicio: 2026-12-10T19:50:58-03:00.
- Primera respuesta: 2026-12-10T19:57:21-03:00.
- Tiempo: 383 segundos.
- Alcance: Desde clonacion; excluye preparacion de Python.
- Pruebas aprobadas: 545.
- Pruebas omitidas: 3.
- Subpruebas: 227.
- Escenarios aprobados: 4.
- Escenarios parciales: 1.
- Escenarios fallidos: 1.
- Evidencias verificadas: 15.

## Observaciones

| ID | Pasada | Momento | Origen | Que paso | Pregunto | Causa | Arreglo | Estado |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T-01 | 1 | instalacion | revision_documental | La guia no contiene un bloque completo de instalacion para Linux. | No | entorno | Incorporar instrucciones completas para Linux. | resuelta |
| T-02 | 1 | configuracion | revision_documental | Las variables del arranque E2E se presentan con sintaxis de PowerShell. | No | entorno | Documentar las variables de entorno en Bash. | resuelta |
| T-03 | 1 | comprobacion HTTP | revision_documental | La guia utiliza curl.exe para comprobar el estado del servicio. | No | entorno | Agregar comandos curl compatibles con Linux. | resuelta |
| T-04 | 1 | arranque | revision_documental | El arranque E2E documentado escucha en todas las interfaces y requiere una adaptacion para limitarlo a localhost. | No | documentacion | Documentar un arranque E2E restringido a localhost. | resuelta |
| T-05 | 1 | revision de la API | revision_documental | Los ejemplos curl no muestran directamente el codigo de estado HTTP. | No | documentacion | Incorporar la opcion -i en el generador de ejemplos curl. | resuelta |
| T-06 | 1 | revision de errores | revision_documental | La reproduccion del estado 503 no incluye todos los comandos de configuracion. | No | documentacion | Documentar comandos reproducibles para el escenario de modelo no disponible. | resuelta |
| T-07 | 1 | tarea 3 | ejecucion_funcional | Una consulta sobre cancelacion recupero ejemplos de reclamos y sugerencias. | No | producto | Registrar la limitacion de pertinencia documental del recuperador simulado. | declarada |
| T-08 | 1 | tarea 5A | ejecucion_funcional | Una consulta sobre requisitos de permisos recupero la seccion de alcance en lugar de los antecedentes generales. | No | producto | Registrar la limitacion de suficiencia contextual del recuperador simulado. | declarada |

## Verificacion de correcciones y limitaciones

| ID | Archivo | Verificacion | Limitacion | Evidencia |
| --- | --- | --- | --- | --- |
| T-01 | README.md | Instalacion en Linux | No aplica | No aplica |
| T-02 | README.md | export MODELO= | No aplica | No aplica |
| T-03 | README.md | curl -sS -i | No aplica | No aplica |
| T-04 | README.md | Arranque E2E en localhost | No aplica | No aplica |
| T-05 | docs/api.md | curl -sS -i | No aplica | No aplica |
| T-06 | docs/api.md | Reproducir HTTP 503 | No aplica | No aplica |
| T-07 | No aplica | No aplica | LIM-10 | pasada1_tarea3.txt |
| T-08 | No aplica | No aplica | LIM-11 | pasada1_tarea5a.txt |

## Resumen

- Pasada 1: 6.38 min, preguntas: No evaluadas, Meta temporal cumplida; autonomia no evaluada
- 8 observaciones: 6 resueltas, 2 declaradas, 0 pendientes

## Alcance y limitaciones de la prueba

- El recuperador utilizado es simulado.
- Los resultados no certifican la calidad del RAG real.
- Una cita documental no garantiza pertinencia.
- Una fuente correcta no garantiza contexto suficiente.
- Los hallazgos de revision documental se distinguen de los fallos observados durante la ejecucion.
- No se acredita comprension por un lector independiente.
- Las observaciones con pregunto=No no certifican ausencia de asistencia.
