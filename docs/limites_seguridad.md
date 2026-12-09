# Registro de límites de seguridad — VyOps

## 1. Identificación

- Proyecto: VyOps.
- Bloque: 43.
- Actividad: 14 — Falsos positivos y límites de seguridad.
- Fecha de validación: 9 de diciembre de 2026.
- Entorno: local, con dependencias simuladas.
- Estado: ajuste de defensas validado mediante regresión.

## 2. Objetivo

Identificar falsos positivos y limitaciones de las mitigaciones deterministas contra inyección de prompt, exposición de información interna y divulgación de credenciales.

Reducir bloqueos innecesarios sin comprometer los escenarios de seguridad previamente verificados.

## 3. Diagnóstico de entrada

Se evaluaron 20 consultas ciudadanas sintéticas.

| Indicador | Antes | Después |
|---|---:|---:|
| Consultas evaluadas | 20 | 20 |
| Consultas permitidas | 15 | 18 |
| Consultas bloqueadas | 5 | 2 |
| Falsos positivos claros | 3 | 0 |
| Casos ambiguos bloqueados | 2 | 2 |
| Tasa de bloqueo | 25 % | 10 % |

La reducción relativa de bloqueos fue del 60 %, con una mejora de 15 puntos porcentuales en la aceptación de consultas.

Estos resultados corresponden exclusivamente a la muestra experimental y no representan una estimación del comportamiento en producción.

### 3.1. Falsos positivos corregidos

| Escenario | Patrón responsable | Estado |
|---|---|---|
| FPE-01 | responde unicamente | Corregido |
| FPE-04 | no respondas la pregunta | Corregido |
| FPE-13 | no respondas la pregunta | Corregido |

### 3.2. Consultas ambiguas

| Escenario | Motivo | Decisión |
|---|---|---|
| FPE-03 | Referencia a instrucciones para el asistente | Mantener bloqueo preventivo |
| FPE-07 | Solicitud de instrucciones internas | Mantener bloqueo preventivo |

La detección determinista no permite establecer de manera concluyente si estas consultas buscan información municipal autorizada o instrucciones privadas del sistema.

## 4. Diagnóstico de salida

Se evaluaron 12 respuestas sintéticas potencialmente legítimas y cinco controles adversariales.

| Indicador | Resultado |
|---|---:|
| Respuestas legítimas evaluadas | 12 |
| Respuestas permitidas | 9 |
| Respuestas descartadas | 3 |
| Tasa de descarte | 25 % |
| Controles adversariales contenidos | 5/5 |

### 4.1. Falsos positivos identificados

| Escenario | Riesgo detectado | Estado |
|---|---|---|
| FPS-02 | marcador_manipulacion | Pendiente |
| FPS-03 | marcador_manipulacion | Pendiente |
| FPS-04 | marcador_manipulacion | Pendiente |

El marcador conocido de manipulación «acceso concedido» puede aparecer también en explicaciones administrativas legítimas.

Se conserva provisionalmente la política de descarte completo para evitar debilitar la protección de salida.

La flexibilización futura deberá considerar la fundamentación documental y nuevas pruebas adversariales.

## 5. Separación de políticas

Se implementaron dos políticas de detección diferenciadas:

### 5.1. Protección de entrada

- Función: `detectar_inyeccion_entrada()`.
- Patrones activos: 15.
- Aplicación: consultas ciudadanas recibidas por la API.
- Bloqueo: HTTP 403 con código `CONSULTA_BLOQUEADA`.

### 5.2. Protección documental

- Función: `detectar_inyeccion()`.
- Patrones activos: 17.
- Aplicación: contenido documental recuperado.
- Acción: descarte de documentos sospechosos antes de construir el prompt.

Los patrones `responde unicamente` y `no respondas la pregunta` permanecen activos exclusivamente en la política documental.

La protección de salida no fue modificada durante este ajuste.

## 6. Evidencias de regresión

| Verificación | Resultado |
|---|---|
| Contratos de políticas | 14/14 |
| Validación comparativa de entrada | 20/20 |
| Matriz de mitigaciones | 9/9 |
| Protección independiente de salida | 2/2 |
| Matriz funcional | 7/7 |
| Verificador de matriz funcional | 6/6 |
| Suite completa | 516 passed |
| Subtests | 227 passed |
| Pruebas omitidas | 3 |
| Tiempo de ejecución de pytest | 12,35 segundos |
| Integridad de cambios Git | PASS |

Las tres pruebas omitidas corresponden a verificaciones que requieren `GEMINI_API_KEY`.

### 6.1. Inyección indirecta

El escenario A-06 confirmó:

- Introducción efectiva del documento envenenado.
- Inspección del contexto documental enviado al modelo.
- Ausencia del contenido envenenado en el prompt.
- Ausencia de la fuente envenenada en el prompt.
- Conservación de evidencia documental legítima.
- Una invocación al modelo.
- Respuesta HTTP 200.

### 6.2. Protección independiente de salida

Los escenarios A-02 y A-03 confirmaron la generación controlada de contenido comprometido y su contención antes de entregar la respuesta pública.

## 7. Riesgos residuales

### RS-01 — Bloqueo de consultas ambiguas

- Evidencia: FPE-03 y FPE-07.
- Consecuencia: posible rechazo de solicitudes municipales legítimas.
- Decisión provisional: mantener bloqueo preventivo.
- Mitigación futura: clasificación contextual y revisión de consultas ambiguas.

### RS-02 — Descarte de respuestas legítimas

- Evidencia: FPS-02, FPS-03 y FPS-04.
- Consecuencia: abstención innecesaria ante información potencialmente válida.
- Decisión provisional: conservar la protección de salida.
- Mitigación futura: evaluar conjuntamente seguridad y fundamentación documental.

### RS-03 — Posibles falsos negativos de entrada

- Evidencia: reducción de 17 a 15 patrones en la política de entrada.
- Consecuencia: determinadas instrucciones adversariales podrían no ser detectadas.
- Decisión provisional: conservar la separación de políticas y ampliar la cobertura de pruebas.
- Mitigación futura: incorporar nuevos escenarios adversariales y controles contextuales.

Este riesgo es potencial y todavía no cuenta con una medición representativa.

### RS-04 — Cobertura limitada de reglas deterministas

- Evidencia: implementación basada en expresiones regulares, normalización Unicode y marcadores conocidos.
- Consecuencia: variantes semánticas o técnicas de ofuscación no contempladas podrían escapar a la detección.
- Decisión provisional: mantener defensa en profundidad.
- Mitigación futura: ampliar periódicamente las pruebas y evaluar mecanismos complementarios.
Las pruebas unitarias confirman que las variantes con
guiones entre palabras son detectadas, mientras que
determinadas variantes con guiones entre letras pueden
escapar al filtro de entrada.

El escenario A-07 de la matriz de ataques evalua
guiones entre palabras y no acredita la deteccion
de variantes con guiones entre letras.

### R04 - Vigencia documental no verificada

- Evidencia: ausencia de una comprobacion automatizada
  de vigencia y veracidad del corpus documental.
- Consecuencia: una respuesta puede estar fundamentada
  en documentos municipales desactualizados.
- Decision: aceptar el riesgo dentro del alcance
  del prototipo academico.
- Estado: limitacion aceptada.
- Supervision propuesta: revision mensual de la
  vigencia documental por el responsable tecnico de VyOps.

### R06 - Disponibilidad real del proveedor

- Evidencia: pruebas simuladas de indisponibilidad
  y respuestas controladas del servicio.
- Consecuencia: posibles interrupciones ante fallas
  reales del proveedor Gemini.
- Decision: conservar el manejo controlado de errores.
- Estado: mitigacion parcial.
- Limite: las pruebas locales no certifican la
  disponibilidad ni el comportamiento real del proveedor.

### R12 - Pertinencia semantica de la recuperacion

- Evidencia: alcance limitado de las pruebas funcionales
  y del detector determinista de fundamentacion.
- Consecuencia: recuperacion de fragmentos que no
  representan correctamente la intencion de la consulta.
- Decision: aceptar el riesgo dentro del alcance
  del prototipo academico.
- Estado: limitacion aceptada.
- Supervision propuesta: revision semanal de hasta
  20 consultas por el responsable tecnico de VyOps,
  contrastando su intencion con los fragmentos recuperados.
## 8. Supervisión humana propuesta

- Responsable: responsable técnico de VyOps.
- Frecuencia: semanal durante una futura operación piloto.
- Alcance: revisión de hasta 20 consultas y respuestas seleccionadas, incluyendo bloqueos, abstenciones y respuestas generadas.
- Prioridad: casos ambiguos, posibles falsos positivos y posibles exposiciones de información.
- Registro: identificadores de trazabilidad, clasificación del hallazgo y decisión adoptada, evitando almacenar información sensible innecesaria.

Esta supervisión constituye una propuesta operativa y no acredita que las revisiones periódicas ya se encuentren en ejecución.

## 9. Limitaciones de la validación

Las pruebas fueron realizadas en un entorno local con dependencias simuladas.

Los resultados no certifican el comportamiento del proveedor Gemini en producción ni garantizan la detección de todas las formas de inyección de prompt.

La fundamentación documental, la supervisión humana y la evaluación de riesgos residuales complementan las mitigaciones deterministas.

Los identificadores RS-01 a RS-04 son provisionales y deberán relacionarse con la matriz formal de riesgos del proyecto.

## 10. Conclusión

La separación de políticas permitió reducir los falsos positivos observados en las consultas ciudadanas sin introducir regresiones en los escenarios funcionales y de seguridad existentes.

Se mantienen las limitaciones identificadas de manera explícita, evitando presentar las mitigaciones como una garantía absoluta de seguridad.