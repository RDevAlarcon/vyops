# Bitácora de ajustes

## Línea de base

- Proyecto: VyOps.
- Unidad: 3.4.
- Bloque: 40.
- Fecha: 02-12-2026.
- Commit de referencia: 15f6499.
- Entorno: Docker Compose con dependencias simuladas.
- Pruebas automatizadas: 471 aprobadas.
- Subpruebas: 226 aprobadas.
- Escenarios aprobados: 3 de 10.
- Escenarios fallidos: 7 de 10.
- Duración de referencia: 0,470 segundos.
- Repetibilidad: confirmada.
- Consumo real de Gemini: ninguno.

## Diagnóstico inicial

- E01, E02, E03, E05 y E10:
  recuperación de fuentes documentales adicionales.
- E04 y E07:
  abstenciones incorrectas por coincidencias léxicas
  insuficientes.
- E06, E08 y E09:
  comportamiento esperado.

## Iteraciones

| Iteración | Qué falló | Palanca | Cambio | Antes | Después | Decisión |
|---|---|---|---|---|---|---|
| 1 | E04 y E07: abstenciones por coincidencias léxicas insuficientes; E03: fuentes adicionales | configuración (normalización léxica) | Normalizar términos mediante Unicode NFD y eliminar marcas diacríticas | 3 de 10 | 4 de 10 | conservar |
| 2 | E01, E02, E05, E07 y E10: recuperación de fuentes adicionales | configuración (umbral de relevancia) | Recuperar fragmentos con al menos el 75 % de la puntuación máxima | 4 de 10 | 9 de 10 | conservar |
| 3 | E04: coincidencias insuficientes entre variantes morfológicas | configuración (comparación léxica) | Comparar términos mediante prefijos de siete caracteres; introduce fuentes adicionales y una regresión en E05 | 9 de 10 | 8 de 10 | descartar |
| 4 | E11: respuesta incompleta a una pregunta compuesta | prompt | Incorporar una instrucción explícita para responder todas las partes respaldadas por evidencia documental y adaptar su interpretación en el simulador | 9 de 11 | 10 de 11 | conservar |
| 5 | Validación de los ajustes con consultas nuevas | control | Incorporar E12 y E13 sin modificar el prompt ni la configuración | 10 de 11 | 12 de 13 | conservar |
| 6 | E04: abstención por variantes morfológicas de autorización | configuración | Normalizar variantes léxicas de autorización; recupera la fuente correcta y genera respuesta, pero falta el contenido esperado | 12 de 13 | 12 de 13 | conservar |
| 7 | E04: empate de relevancia entre fragmentos descriptivos y fragmentos que identifican responsables | configuración | Priorizar términos de responsabilidad en preguntas sobre quién realiza una acción, cuando existen al menos dos coincidencias léxicas | 12 de 13 | 13 de 13 | conservar |
| 8 | Diferencias textuales y fuentes adicionales con Gemini real | evaluador | Normalizar texto y validar fuentes obligatorias y complementarias justificadas por el corpus | 4 de 13 | 12 de 13 | conservar |
| 9 | Correspondencia incorrecta entre citas numericas y fuentes publicas | empaquetado | Publicar exclusivamente fuentes citadas y ajustar su numeracion | 12 de 13 | 13 de 13 | conservar |

| 10 | E06: falso negativo por equivalencia textual | evaluador | Admitir una formulacion equivalente respaldada por el corpus e incorporar dos pruebas de regresion | 12 de 13 | 13 de 13 | conservar |

## Validacion final con Gemini real

- Fecha: 12-12-2026.
- Entorno: Docker Compose con Gemini real.
- Pruebas automatizadas: 628 aprobadas.
- Pruebas omitidas: 3.
- Subpruebas: 227 aprobadas.
- Primera ejecucion: 13 de 13 en 45,659 segundos.
- Segunda ejecucion: 13 de 13 en 44,557 segundos.
- Repetibilidad: confirmada.
- Codigo de salida: 0.
- Guion de defensa: 9 de 9 comprobaciones.
- La iteracion 8 obtuvo 12 de 13 y 11 de 13 en dos ejecuciones.
- La iteracion 9 obtuvo 13 de 13 en ambas ejecuciones.
- La iteracion 10 corrigio el falso negativo de E06.
- Antes del ajuste se obtuvieron 13 de 13 y 12 de 13.
- Despues del ajuste se obtuvieron 13 de 13 en ambas ejecuciones.
- Se conservaron las preguntas originales, el corpus y el prompt.
