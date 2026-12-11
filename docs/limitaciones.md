# Limitaciones de VyOps

Bloque 45 - Unidad 3.6.

Estado: inventario consolidado y validado localmente.

## Alcance

Este documento registra las limitaciones conocidas del prototipo
academico de VyOps y las relaciona con sus riesgos y evidencias.

Los hallazgos de transferencia corresponden al recuperador simulado.
No constituyen una evaluacion del recuperador real con ChromaDB.

## Registro de limitaciones

| ID | Que no hace | Origen | Riesgo | Efecto | Que se decidio |
|---|---|---|---|---|---|
| LIM-01 | No distingue todas las consultas ambiguas de entrada. | seguridad:RS-01 | R10 | Puede rechazar solicitudes municipales legitimas, como los escenarios FPE-03 y FPE-07. | Mantener el bloqueo preventivo y evaluar clasificacion contextual y revision humana futura (D-09). |
| LIM-02 | No distingue todos los marcadores adversariales de sus usos legitimos. | seguridad:RS-02 | R10 | Puede descartar respuestas potencialmente validas, como FPS-02, FPS-03 y FPS-04. | Conservar la proteccion de salida y evaluar conjuntamente seguridad y fundamentacion documental (D-09). |
| LIM-03 | No garantiza la deteccion de todas las instrucciones adversariales de entrada. | seguridad:RS-03 | R07 | La reduccion de 17 a 15 patrones de entrada introduce un riesgo potencial de falsos negativos aun no cuantificado. | Conservar la separacion de politicas y ampliar las pruebas adversariales y los controles contextuales (D-09). |
| LIM-04 | No detecta todas las variantes semanticas ni todas las tecnicas de ofuscacion. | seguridad:RS-04 | R07 | Determinadas variantes pueden escapar al filtro. A-07 no acredita la deteccion de guiones entre letras. Tambien afecta a R01. | Mantener la defensa en profundidad, conservar la asociacion con R01 y ampliar periodicamente las pruebas de seguridad (D-09). |
| LIM-05 | No verifica completamente la fundamentacion semantica de afirmaciones adicionales. | alucinaciones:H-04 | R03 | Una respuesta puede incorporar afirmaciones que no estan respaldadas por los fragmentos recuperados. | Proponer la revision semanal de hasta 20 respuestas y evaluar una futura verificacion semantica (D-09). |
| LIM-06 | No interpreta todas las cantidades expresadas mediante palabras. | alucinaciones:H-05 | R03 | Puede entregar cantidades, horarios o plazos incorrectos escritos en letras sin detectar la inconsistencia. | Proponer la revision humana de cantidades y evaluar una futura normalizacion de cantidades textuales (D-09). |
| LIM-07 | No comprueba automaticamente la vigencia ni la veracidad del corpus documental. | seguridad:R04 | R04 | Puede generar respuestas fundamentadas en documentos municipales desactualizados o incorrectos. | Aceptar el riesgo dentro del prototipo academico y proponer una revision mensual de la vigencia documental (D-01). |
| LIM-08 | No garantiza la disponibilidad real del proveedor Gemini. | seguridad:R06 | R06 | Pueden producirse interrupciones ante fallas reales del proveedor no cubiertas por las pruebas simuladas. | Conservar el manejo controlado de errores y validar la integracion real sin asumir una certificacion de disponibilidad (D-08). |
| LIM-09 | No garantiza la pertinencia semantica de todos los fragmentos recuperados. | seguridad:R12 | R12 | Puede recuperar fragmentos que no representan correctamente la intencion de la consulta. | Aceptar el riesgo en el prototipo y proponer la revision semanal de hasta 20 consultas y sus fragmentos (D-03). |
| LIM-10 | No garantiza la pertinencia del documento recuperado. | transferencia:T-07, transferencia:T-09 | R12 | Puede responder con una fuente ajena a la intencion de la consulta, aunque incluya una cita y devuelva HTTP 200. | Conservar la limitacion en el prototipo, documentar el caso y exigir revision humana de la pertinencia documental. (D-03, D-07). |
| LIM-11 | No garantiza la suficiencia del fragmento recuperado. | transferencia:T-08, transferencia:T-10 | R12 | Puede entregar una respuesta incompleta aunque recupere el documento correcto y presente una cita valida. | Conservar la limitacion en el prototipo, documentar el caso y exigir revision humana de la suficiencia del contexto. (D-03, D-07). |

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

## Reproduccion en la segunda pasada

Fecha: 2026-12-10.

Entorno: Ubuntu 24.04.5 LTS, Python 3.13.10.

Commit evaluado: a0ad83fcbe28d93298a65e6edf7aedffb6d890ea.

### LIM-10 - Reproduccion de documento no pertinente

- Observacion: T-09.
- Pasada: 2.
- HTTP: 200.
- Fuente esperada: gestion_solicitudes/cancelacion_solicitudes.md.
- Fuente obtenida: reclamos_sugerencias/ingreso_clasificacion.md.
- Fragmento obtenido: 17. Ejemplos ficticios.
- Resultado funcional: fallido.
- Evidencia: pasada2_tarea3.txt.
- SHA-256: 7fd330e400c2b333977bc293e8e624b1b0a0d1ab207e898a31e4e2e4da3c53c3.

### LIM-11 - Reproduccion de contexto insuficiente

- Observacion: T-10.
- Pasada: 2.
- HTTP: 200.
- Fuente obtenida: permisos_municipales/requisitos_generales.md.
- Fragmento esperado: 4. Antecedentes generales.
- Fragmento obtenido: 2. Alcance.
- Resultado funcional: parcial.
- Evidencia: pasada2_tarea5a.txt.
- SHA-256: 6076d979a7713cca737fa3323cfa0ef554c32e91a0745fe8ffaaac300382fc90.

Ambas limitaciones se reprodujeron en las dos pasadas.

Las correcciones documentales no modificaron el recuperador
simulado ni resolvieron estos hallazgos funcionales.

La reproducibilidad no constituye una mitigacion verificada
ni una evaluacion del recuperador real con ChromaDB.

Las evidencias originales se conservan fuera del repositorio,
con sus correspondientes huellas SHA-256.

## Criterio de aceptacion

Las limitaciones se aceptan exclusivamente dentro del alcance
del prototipo academico. No se consideran mitigaciones verificadas
ni autorizan una operacion municipal en produccion.

La supervision humana corresponde a una medida propuesta
para una futura operacion piloto.

El inventario CORE consolida las limitaciones historicas
y los hallazgos de transferencia. Su trazabilidad y las
pruebas de regresion fueron verificadas satisfactoriamente.
