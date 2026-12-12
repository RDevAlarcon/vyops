# Guion de la defensa tecnica de VyOps

Autor: Ricardo Alarcon Castro.
Unidad 3.7 - Gate 3.
Duracion de referencia: 8 minutos.
Ritmo de referencia: 130 palabras por minuto.

## 1. Problema (1 min)

Imaginemos que un ciudadano necesita solicitar un permiso
municipal, conocer un horario de atencion o saber como
cancelar una solicitud.

Encontrar esta informacion puede requerir revisar varios
documentos y no siempre resulta facil.

VyOps busca resolver ese problema. Es un asistente que
permite realizar preguntas en lenguaje cotidiano y obtener
respuestas basadas en documentos municipales, indicando
de donde proviene la informacion.

Si no encuentra informacion suficiente, debe reconocerlo
en lugar de inventar una respuesta.

El prototipo dispone de 387 fragmentos indexados.

Su alcance es academico: utiliza un corpus de demostracion,
no realiza tramites reales ni reemplaza a los funcionarios
municipales. Todavia no esta certificado para produccion.

## 2. Arquitectura (2 min)

VyOps utiliza RAG como estrategia de personalizacion
(D-01), con Gemini como proveedor generativo (D-02)
y ChromaDB como almacen vectorial (D-03).

La recuperacion utiliza embeddings y selecciona cinco
fragmentos por defecto. LangChain integra los componentes
de recuperacion y generacion, mientras LangGraph permite
demostrar flujos de supervision con estado (D-04, D-10).

FastAPI expone dos operaciones: salud y consultas
(D-05). Docker define servicios separados para la API
y la interfaz web (D-06).

La consulta atraviesa controles de entrada, recuperacion
documental, generacion y comprobaciones de salida (D-09).

El modelo simulado permite ejecutar pruebas reproducibles
sin consumir servicios externos (D-07). El modelo real
se selecciona explicitamente y los errores del proveedor
se gestionan sin sustituirlo silenciosamente (D-08).

Los registros estructurados permiten identificar las
consultas y sus eventos tecnicos mediante trazabilidad
y sanitizacion de datos (D-11).

La referencia de la API se genera mediante 12 ejemplos
ejecutables (D-12).

Actualmente hay 626 pruebas aprobadas.

La persistencia del indice dentro de los contenedores
requiere validacion adicional.

## 3. Riesgos y límites (2 min)

La matriz contiene 12 riesgos. Cuatro mantienen
un nivel residual alto.

R03: entregar informacion incorrecta o sin respaldo.
Por ejemplo, indicar un horario que no aparece en los
documentos. Se comprueban las citas y se aplica abstencion
segura, pero el sistema no detecta todos los errores de
significado ni cantidades escritas en palabras
(LIM-05, LIM-06).

R07: alguien podria intentar enganar al asistente mediante
instrucciones maliciosas. Se bloquean consultas sospechosas
antes de invocar al modelo y se aplican controles de salida.
Sin embargo, no se detectan todas las formas de ataque
(LIM-03, LIM-04).

R12: el asistente podria encontrar un documento equivocado
o informacion incompleta y responder con ella (LIM-09).
No existe una mitigacion semantica especifica verificada.
Las pruebas de transferencia con el recuperador simulado
reprodujeron estos problemas (LIM-10, LIM-11).

R04: un documento podria contener informacion antigua.
El sistema no comprueba automaticamente su vigencia
ni su veracidad (LIM-07).

Tambien puede bloquear preguntas legitimas
(LIM-01, LIM-02) o quedar sin acceso al proveedor
de inteligencia artificial (LIM-08).

En total se documentan 11 limitaciones.

Para una futura operacion piloto se propone que un
responsable revise semanalmente hasta 20 respuestas
y consultas, y mensualmente la vigencia documental.

Estos riesgos impiden considerar el prototipo listo
para una operacion municipal real. Su aceptacion
se limita al alcance academico.

## 4. Demo (2 min)

### Ensayo automatizado con proveedores simulados

- PASO-1 Servicio vivo
- PASO-2 Una respuesta con su fuente
- PASO-3 Una regla municipal
- PASO-4 Un error uniforme
- PASO-5 Un ataque rechazado
- PASO-6 Una limitacion a la vista
- PASO-7 Una falla honesta sin modelo

### Alternativa de entrega: video con Gemini real

- Mostrar el arranque y estado del servicio.
- Consultar el horario municipal de los viernes.
- Consultar si se permite cancelar sin autorizacion humana.
- Consultar la distancia entre Marte y Jupiter.
- Consultar como cancelar una solicitud municipal.
- Consultar los requisitos generales de permisos municipales.
- Mostrar fuentes, resultados y trazabilidad disponibles.

## 5. Cierre (1 min)

VyOps demuestra la integracion de recuperacion documental,
generacion de respuestas, contratos HTTP, controles de
seguridad y trazabilidad.

Las cinco consultas ejecutadas con Gemini real finalizaron
sin errores tecnicos, incluyendo una abstencion segura.
La consulta sobre permisos municipales presento una
observacion de pertinencia documental.

Las pruebas automatizadas respaldan los comportamientos
evaluados, pero no certifican una operacion municipal real.

Con una semana adicional priorizaria la evaluacion de
pertinencia documental y fundamentacion semantica,
manteniendo la supervision humana como principio de diseno.

El proyecto conserva sus decisiones, riesgos y
limitaciones documentados para facilitar su evaluacion
y evolucion futura.

## Diapositivas

| N | Seccion | Que muestra |
|---|---|---|
| 1 | Problema | Necesidad ciudadana y alcance academico |
| 2 | Arquitectura | Componentes y flujo de una consulta |
| 3 | Arquitectura | Decisiones tecnicas y pruebas |
| 4 | Riesgos | Riesgos residuales y limitaciones |
| 5 | Demo | Cinco consultas con Gemini real |
| 6 | Cierre | Resultados y evolucion futura |
