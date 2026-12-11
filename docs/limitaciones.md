# Limitaciones de VyOps

Bloque 45 - Unidad 3.6.

Estado: registro inicial, pendiente de completar en la actividad CORE.

## Alcance

Este documento registra las limitaciones conocidas del prototipo
academico de VyOps y las relaciona con sus riesgos y evidencias.

Los hallazgos de transferencia corresponden al recuperador simulado.
No constituyen una evaluacion del recuperador real con ChromaDB.

## Registro de limitaciones

| ID | Que no hace | Origen | Riesgo | Efecto | Que se decidio |
|---|---|---|---|---|---|
| LIM-10 | No garantiza la pertinencia del documento recuperado. | transferencia:T-07 | R12 | Puede responder con una fuente ajena a la intencion de la consulta, aunque incluya una cita y devuelva HTTP 200. | Conservar la limitacion en el prototipo, documentar el caso y exigir revision humana de la pertinencia documental. |
| LIM-11 | No garantiza la suficiencia del fragmento recuperado. | transferencia:T-08 | R12 | Puede entregar una respuesta incompleta aunque recupere el documento correcto y presente una cita valida. | Conservar la limitacion en el prototipo, documentar el caso y exigir revision humana de la suficiencia del contexto. |

## Evidencias de transferencia

### LIM-10 - Documento no pertinente

- Observacion: T-07.
- Pasada: 1.
- Fecha: 2026-12-10.
- Consulta: Como puedo cancelar una solicitud municipal?
- HTTP: 200.
- Fuente esperada: gestion_solicitudes/cancelacion_solicitudes.md.
- Fuente obtenida: reclamos_sugerencias/ingreso_clasificacion.md.
- Fragmento obtenido: 17. Ejemplos ficticios.
- Resultado funcional: fallido.
- Evidencia original: pasada1_tarea3.txt.
- SHA-256: 5904a54b666c2051b5fe857ceedd024a086f57dd7d887d76619527d4d62a541b.

### LIM-11 - Contexto insuficiente

- Observacion: T-08.
- Pasada: 1.
- Fecha: 2026-12-10.
- Consulta: Que requisitos generales debo cumplir para solicitar un permiso municipal?
- HTTP: 200.
- Fuente obtenida: permisos_municipales/requisitos_generales.md.
- Fragmento esperado: 4. Antecedentes generales.
- Fragmento obtenido: 2. Alcance.
- Resultado funcional: parcial.
- Evidencia original: pasada1_tarea5a.txt.
- SHA-256: 90d944d1632034d471b28c1cb0b07604541c8901f457b13644f5b3efc98a4265.

## Criterio de aceptacion

Las limitaciones se aceptan exclusivamente dentro del alcance
del prototipo academico. No se consideran mitigaciones verificadas
ni autorizan una operacion municipal en produccion.

La supervision humana corresponde a una medida propuesta
para una futura operacion piloto.

La actividad CORE completara las limitaciones historicas,
su trazabilidad con los riesgos y las pruebas de regresion.
