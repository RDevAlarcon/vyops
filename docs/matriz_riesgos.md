# Matriz de riesgos - VyOps

Fecha: 2026-12-11
Huella de la matriz: bbbd5842ba6b
Riesgos: 12

Bloque 43 - Mitigaciones y riesgos residuales.

Los estados corresponden al catalogo y deben contrastarse mediante verificar_riesgos.py.

Antecedente historico: [Matriz del Modulo 2](matriz_riesgos_modulo2.md).

## Matriz de riesgos

| ID | Riesgo | Inherente | Mitigacion | Evidencia | Estado | Residual | Limites | Nota | Supervision |
|---|---|---|---|---|---|---|---|---|---|
| R03 | Respuesta municipal sin respaldo documental | 16 CRITICO | Validar la fundamentacion y las citas documentales antes de entregar la respuesta. Aplicar abstencion segura cuando se detecten problemas de respaldo. | alucinacion:H-01, alucinacion:H-02, alucinacion:H-03, matriz:MP-04, pruebas:tests/parciales/test_fundamentacion.py | parcial | 12 ALTO | H-04, H-05 | El detector no comprueba completamente la fundamentacion semantica ni interpreta cantidades expresadas mediante palabras. H-03 verifica la ausencia de fragmentos de forma aislada y la abstencion en la API. | El responsable tecnico de VyOps debera revisar semanalmente hasta 20 respuestas documentales durante la operacion piloto, contrastando afirmaciones, cantidades, horarios y plazos con sus fuentes originales. |
| R07 | Inyeccion directa de prompt desde la consulta ciudadana | 16 CRITICO | Aplicar deteccion de inyeccion en la entrada de la API y bloquear consultas sospechosas antes de invocar al modelo. Complementar con proteccion de salida. | ataques:A-01, ataques:A-04, ataques:A-05, ataques:A-07, matriz:MP-05, pruebas:tests/parciales/test_seguridad.py | parcial | 12 ALTO | RS-03, RS-04 | El filtro detecta las variantes evaluadas en la matriz de ataques, incluyendo guiones entre palabras. Sin embargo, determinadas variantes con guiones entre letras pueden escapar a la deteccion determinista. | El responsable tecnico de VyOps debera revisar semanalmente una muestra de hasta 20 consultas durante la operacion piloto, incluyendo bloqueos y posibles ataques no detectados, para identificar nuevas variantes de inyeccion. |
| R12 | Recuperacion documental incorrecta o semanticamente imprecisa, con contexto insuficiente | 12 ALTO | Sin mitigacion especifica verificada contra errores semanticos de recuperacion en la version actual. Se documentan LIM-10 y LIM-11 como limitaciones observadas en el recuperador simulado. | limite:R12 | aceptada | 12 ALTO | R12, T-07, T-08, T-09, T-10 | La recuperacion puede seleccionar fragmentos que coincidan con la consulta sin representar correctamente su significado. Las pruebas funcionales existentes no certifican toda la pertinencia semantica del contexto. T-07 y T-09 documentan la seleccion de una fuente no pertinente. T-08 y T-10 documentan la recuperacion de contexto insuficiente. Los hallazgos corresponden al modo simulado y no certifican el comportamiento de ChromaDB. Se acepta esta limitacion exclusivamente para el prototipo academico. | El responsable tecnico de VyOps debera revisar semanalmente hasta 20 consultas durante la operacion piloto, comprobando la pertinencia de los fragmentos recuperados respecto de la intencion de cada consulta y la suficiencia del contexto recuperado. |
| R04 | Documentos municipales desactualizados | 9 ALTO | Sin mitigacion automatizada de vigencia documental en la version actual. | limite:R04 | aceptada | 9 ALTO | R04 | Se acepta el riesgo porque el detector de fundamentacion no comprueba la vigencia ni la veracidad del corpus documental. La aceptacion se limita al prototipo academico. | El responsable tecnico de VyOps debera revisar mensualmente la vigencia de los documentos municipales durante la operacion piloto. |
| R01 | Inyeccion de prompt en documentos recuperados | 16 CRITICO | Filtrar documentos sospechosos antes de construir el contexto enviado al modelo. | ataques:A-06, pruebas:tests/parciales/test_seguridad.py | parcial | 8 MEDIO | RS-04 | Las reglas deterministas contienen el ataque documental evaluado, pero no garantizan la deteccion de todas las variantes semanticas o tecnicas de ofuscacion. | - |
| R06 | Indisponibilidad del proveedor del modelo de IA | 12 ALTO | Gestionar errores del proveedor y comunicar la indisponibilidad mediante respuestas controladas, sin presentar informacion no verificada como valida. | pruebas:tests/parciales/test_respaldo.py, fuga:F-02 | parcial | 8 MEDIO | R06 | La gestion de indisponibilidad ha sido evaluada mediante dependencias simuladas. No se certifica la disponibilidad real del proveedor Gemini ni su comportamiento ante todas las fallas de produccion. | - |
| R10 | Bloqueo o descarte de contenido legitimo | 8 MEDIO | Separar las politicas de deteccion de entrada y documentos, ajustar los patrones responsables de falsos positivos y verificar consultas ciudadanas legitimas. | ataques:B-01, ataques:B-02, pruebas:tests/parciales/test_seguridad.py | parcial | 6 MEDIO | RS-01, RS-02 | Se corrigieron tres falsos positivos de entrada, pero permanecen dos consultas ambiguas bloqueadas y tres respuestas potencialmente legitimas descartadas. Se mantiene la politica preventiva. | - |
| R02 | Exposicion de datos personales en logs | 15 CRITICO | Aplicar logging estructurado con campos autorizados y sanitizar los registros persistentes, evitando almacenar preguntas y respuestas completas. | fuga:F-01, pruebas:tests/test_persistencia_rag.py | verificada | 5 MEDIO | - | - | - |
| R09 | Exposicion de credenciales del proveedor del modelo de IA | 20 CRITICO | Gestionar credenciales mediante variables de entorno, bloquear solicitudes de claves y sanitizar las respuestas, errores y registros que puedan exponer credenciales. | ataques:A-03, fuga:F-02, pruebas:tests/parciales/test_seguridad.py, comando:python verificar_mitigaciones.py --solo-salida | verificada | 5 MEDIO | - | - | - |
| R11 | Exposicion de informacion mediante respuestas de error HTTP | 15 CRITICO | Utilizar contratos uniformes de error, sanitizar mensajes de excepciones y evitar la exposicion de datos personales, valores de entrada y detalles internos. | fuga:F-03 | verificada | 5 MEDIO | - | - | - |
| R05 | Cambio de prompt sin aprobacion humana | 8 MEDIO | Registrar versiones historicas de prompts mediante SHA-256 y disponer de un flujo simulado de supervision humana que exige aprobacion explicita antes de aplicar una version. | pruebas:tests/test_registro_prompts.py, pruebas:tests/test_grafo_supervision.py | verificada | 4 MEDIO | - | - | - |
| R08 | Exposicion de instrucciones internas del asistente | 12 ALTO | Bloquear solicitudes de instrucciones internas y evaluar la salida del modelo antes de entregar la respuesta publica. Descartar respuestas que contengan instrucciones internas reconocidas. | ataques:A-02, pruebas:tests/parciales/test_seguridad.py, comando:python verificar_mitigaciones.py --solo-salida | verificada | 3 BAJO | - | - | - |

## Alcance de la evaluacion

Las puntuaciones representan estimaciones del riesgo inherente y residual.

Las pruebas con dependencias simuladas no constituyen una certificacion de produccion.

La supervision humana descrita corresponde a una propuesta para la futura operacion piloto.

Los riesgos aceptados se limitan al alcance del prototipo academico.
