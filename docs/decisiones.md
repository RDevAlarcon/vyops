# Decisiones de arquitectura de VyOps

Bloque 45 - Unidad 3.6 - Actividad CORE.

Fecha: 2026-12-11.

## Alcance

Este registro consolida las decisiones arquitectonicas
vigentes del prototipo academico de VyOps.

Cada decision conserva un identificador estable,
su contexto, la solucion seleccionada, las alternativas
descartadas, sus costos y las evidencias disponibles.

Los documentos historicos se conservan como antecedentes.
Las decisiones no constituyen una certificacion de produccion.

## D-01 RAG como estrategia de personalizacion

- **Estado:** vigente
- **Contexto:** VyOps necesita responder consultas municipales
  utilizando informacion documental verificable que puede
  cambiar sin previo aviso.
- **Decisión:** Utilizar RAG como estrategia principal de
  personalizacion, recuperando documentos antes de generar
  una respuesta y vinculando las afirmaciones con sus fuentes.
- **Alternativas descartadas:** PEFT y fine-tuning completo.
  La evaluacion historica asigno cinco puntos a RAG,
  uno a PEFT y cero al fine-tuning completo. El conjunto
  educativo disponible no justifica un entrenamiento
  de produccion.
- **Costo:** Requiere mantener el corpus, actualizar el indice
  y evaluar la pertinencia de los fragmentos. No garantiza
  por si mismo respuestas correctas ni documentos vigentes.
  Se relaciona con LIM-07, LIM-09, LIM-10 y LIM-11.
- **Evidencia:** decision_personalizacion.md, recuperacion.py,
  evaluar_recuperacion.py.

## D-02 Gemini como proveedor del modelo generativo

- **Estado:** vigente
- **Contexto:** Se necesita un modelo que mantenga una
  relacion adecuada entre calidad, latencia y costo
  para las consultas municipales.
- **Decisión:** Utilizar Gemini 3.5 Flash-Lite como modelo
  generativo configurado para el proveedor real.
  Mantener las tarifas de referencia en
  configuracion_modelos.py.
- **Alternativas descartadas:** Gemini 3.6 Flash presento
  un costo superior en la evaluacion historica de cinco
  consultas. Gemini 3.1 Flash-Lite no pudo completar
  la evaluacion debido a errores HTTP 503.
- **Costo:** Dependencia de un proveedor externo, credenciales,
  disponibilidad de red y posibles costos variables.
  Las tarifas configuradas no se actualizan automaticamente.
  La evaluacion inicial no certifica el rendimiento futuro.
  Se relaciona con LIM-08.
- **Evidencia:** docs/decision-arquitectura.md,
  configuracion_modelos.py, servicio/respaldo.py,
  recuperacion.py.

## D-03 Recuperacion vectorial mediante ChromaDB

- **Estado:** vigente
- **Contexto:** El asistente necesita recuperar fragmentos
  relacionados con consultas ciudadanas sin depender
  exclusivamente de coincidencias textuales.
- **Decisión:** Utilizar ChromaDB con la coleccion
  vyops_municipal_v1, embeddings gemini-embedding-001
  y una recuperacion predeterminada de cinco fragmentos.
  Permitir configurar el directorio vectorial mediante
  VYOPS_VECTORSTORE_DIR.
- **Alternativas descartadas:** Como alternativas de diseno,
  utilizar exclusivamente coincidencias por palabras
  o enviar el corpus completo al modelo. La primera
  restringe la recuperacion semantica y la segunda
  aumenta el contexto y su costo.
- **Costo:** Requiere generar embeddings, mantener un indice
  compatible y evaluar la calidad de recuperacion.
  La similitud vectorial no garantiza pertinencia ni
  suficiencia documental. Los hallazgos LIM-10 y LIM-11
  corresponden especificamente al recuperador simulado.
  Se relaciona tambien con LIM-09.
- **Evidencia:** recuperacion.py, configuracion_modelos.py,
  evaluar_recuperacion.py, tests/test_recuperacion.py.

## D-04 Orquestacion modular con LangChain y LangGraph

- **Estado:** vigente
- **Contexto:** Los componentes de recuperacion, generacion
  y supervision requieren responsabilidades diferenciadas
  y mecanismos reutilizables de coordinacion.
- **Decisión:** Utilizar LangChain para las integraciones
  de recuperacion y generacion, y LangGraph para los
  flujos que necesitan estado, interrupcion y reanudacion.
- **Alternativas descartadas:** Como alternativas de diseno,
  concentrar toda la logica en una funcion monolitica
  o implementar manualmente todos los mecanismos de
  coordinacion y persistencia de estado.
- **Costo:** Aumenta las dependencias y exige mantener
  compatibilidad entre versiones. Los mecanismos en
  memoria no garantizan persistencia tras reinicios.
  La evolucion multiempresa queda fuera del MVP academico.
- **Evidencia:** recuperacion.py, grafo_supervision.py,
  tests/test_grafo_supervision.py, README.md.

## D-05 FastAPI y contratos HTTP explicitos

- **Estado:** vigente
- **Contexto:** La interfaz y otros consumidores necesitan
  comunicarse con el asistente mediante contratos
  verificables y errores uniformes.
- **Decisión:** Exponer las operaciones mediante FastAPI,
  validar las entradas y salidas, utilizar JSON y
  mantener OpenAPI como referencia del contrato tecnico.
- **Alternativas descartadas:** Como alternativas de diseno,
  exponer directamente las funciones internas o utilizar
  respuestas sin contratos definidos. Ambas dificultan
  la integracion y la validacion automatizada.
- **Costo:** Requiere mantener esquemas, contratos de error
  y pruebas de compatibilidad. Un estado HTTP exitoso
  no garantiza que una respuesta sea semanticamente correcta.
- **Evidencia:** servicio/main.py, docs/api.md,
  tests/test_api.py, matriz_pruebas.py.

## D-06 Docker y separacion de API e interfaz

- **Estado:** vigente
- **Contexto:** La API y la interfaz necesitan entornos
  reproducibles y responsabilidades independientes.
- **Decisión:** Definir dos servicios en compose.yaml.
  La interfaz consume la API mediante la red interna.
  Los puertos publicados se restringen a localhost
  y la interfaz espera que la API este saludable.
- **Alternativas descartadas:** Como alternativas de diseno,
  empaquetar toda la aplicacion en una sola imagen
  o depender exclusivamente de instalaciones manuales.
  Estas opciones reducen la separacion o reproducibilidad.
- **Costo:** Requiere mantener dos imagenes, sus dependencias
  y la configuracion de red. El Compose revisado no
  declara un volumen persistente para ChromaDB.
  La persistencia vectorial en contenedores permanece
  como parte de la arquitectura objetivo.
- **Evidencia:** compose.yaml, Dockerfile,
  interfaz/Dockerfile, verificar_dockerfile.py.

## D-07 Proveedores simulados para pruebas reproducibles

- **Estado:** vigente
- **Contexto:** Las pruebas funcionales deben poder ejecutarse
  sin credenciales, costos variables ni dependencia
  permanente de servicios externos.
- **Decisión:** Utilizar el modelo simulado por defecto
  en la configuracion de Compose y emplear dependencias
  simuladas en las pruebas que requieren determinismo.
- **Alternativas descartadas:** Ejecutar todas las pruebas
  contra Gemini real o almacenar respuestas estaticas
  sin ejecutar los contratos de la aplicacion.
  Ambas opciones reducen la reproducibilidad.
- **Costo:** Las pruebas simuladas no certifican la calidad,
  disponibilidad ni rendimiento del proveedor real.
  Tampoco certifican la pertinencia del recuperador
  vectorial real. Se relaciona con LIM-08, LIM-10 y LIM-11.
- **Evidencia:** servicio/respaldo.py,
  servicio/modelo_simulado.py, compose.yaml,
  tests/parciales/test_respaldo.py,
  docs/prueba_transferencia.md.

## D-08 Gestion explicita de errores y respaldo

- **Estado:** vigente
- **Contexto:** El proveedor externo puede presentar
  indisponibilidad, errores temporales o problemas
  de configuracion.
- **Decisión:** Gestionar errores del proveedor mediante
  el cliente correspondiente y seleccionar explicitamente
  el modelo real, simulado o de respaldo.
  Si falta la configuracion del modelo real, utilizar
  respaldo solamente cuando este autorizado.
  En caso contrario, comunicar la indisponibilidad.
- **Alternativas descartadas:** Sustituir silenciosamente
  el modelo real por el simulado o permitir reintentos
  indefinidos. Estas opciones ocultan fallos o aumentan
  el tiempo de espera sin control.
- **Costo:** Una solicitud puede terminar con un error
  controlado en lugar de una respuesta. Los reintentos
  pueden incrementar la latencia. La seleccion de respaldo
  no garantiza recuperacion ante cualquier fallo remoto.
  Se relaciona con LIM-08.
- **Evidencia:** src/cliente_api.py, servicio/respaldo.py,
  docs/respaldos.md, tests/parciales/test_respaldo.py.

## D-09 Seguridad mediante defensa en capas

- **Estado:** vigente
- **Contexto:** Las consultas ciudadanas y los documentos
  recuperados pueden contener instrucciones maliciosas
  o informacion que no debe exponerse.
- **Decisión:** Combinar controles de entrada, filtrado
  documental, instrucciones de seguridad, proteccion
  de salida y comprobaciones deterministas de respaldo.
  Aplicar abstencion cuando los controles detecten
  ausencia de fundamentacion.
- **Alternativas descartadas:** Depender exclusivamente
  del prompt o aplicar un unico filtro de entrada.
  Ninguna de estas alternativas cubre por si sola
  los riesgos de documentos y respuestas.
- **Costo:** Los controles pueden bloquear contenido
  legitimo y no detectan todas las variantes de ataques.
  La fundamentacion determinista tampoco interpreta
  completamente el significado de las afirmaciones.
  Se relaciona con LIM-01 a LIM-06.
- **Evidencia:** inyeccion_prompt.py, servicio/seguridad.py,
  servicio/fundamentacion.py, docs/limites_seguridad.md,
  ataques.py, alucinaciones.py.

## D-10 Supervision humana y versionado de prompts

- **Estado:** vigente
- **Contexto:** Los cambios de instrucciones del asistente
  deben conservar trazabilidad y permitir una decision
  humana explicita antes de su aplicacion.
- **Decisión:** Registrar versiones de prompts mediante
  huellas SHA-256 y demostrar un flujo de supervision
  con LangGraph, interrupt(), Command e InMemorySaver.
  La aprobacion o rechazo se representa mediante
  una decision booleana explicita.
- **Alternativas descartadas:** Aplicar automaticamente
  cada version candidata o mantener versiones sin
  identificadores verificables. Estas alternativas
  reducen el control y la trazabilidad.
- **Costo:** Introduce una etapa adicional de revision.
  El flujo actual es demostrativo, utiliza memoria
  temporal y no activa versiones reales ni realiza
  despliegues de produccion.
- **Evidencia:** registro_prompts.py, grafo_supervision.py,
  tests/test_registro_prompts.py,
  tests/test_grafo_supervision.py.

## D-11 Logging estructurado, privacidad y trazabilidad

- **Estado:** vigente
- **Contexto:** El asistente necesita registrar errores,
  consumo y eventos tecnicos sin almacenar innecesariamente
  informacion personal de las consultas ciudadanas.
- **Decisión:** Utilizar registros estructurados,
  identificadores de trazabilidad, campos autorizados
  y mecanismos de sanitizacion en los componentes
  de observabilidad y persistencia evaluados.
- **Alternativas descartadas:** Registrar indiscriminadamente
  preguntas, respuestas y excepciones completas o eliminar
  toda observabilidad. La primera opcion aumenta
  la exposicion de datos y la segunda dificulta auditorias.
- **Costo:** La reduccion de datos registrados puede
  dificultar algunos diagnosticos. Es necesario mantener
  las reglas de sanitizacion y revisar los nuevos campos.
  Las pruebas existentes no certifican privacidad absoluta.
- **Evidencia:** registro_rag.py, persistencia_rag.py,
  demo_trazabilidad.py, src/registro_costos.py,
  tests/test_persistencia_rag.py.

## D-12 Documentacion automatica de la API

- **Estado:** vigente
- **Contexto:** Una referencia tecnica mantenida manualmente
  puede quedar desactualizada respecto de los contratos
  y del comportamiento real de la aplicacion.
- **Decisión:** Generar docs/api.md a partir de OpenAPI
  y ejemplos ejecutados mediante TestClient.
  Comprobar su vigencia con generar_api_md.py --comprobar
  y rechazar operaciones sin ejemplos ejecutables.
- **Alternativas descartadas:** Mantener exclusivamente
  documentacion manual o utilizar solamente la interfaz
  automatica de OpenAPI. Estas alternativas no garantizan
  ejemplos funcionales y reproducibles.
- **Costo:** Cada operacion nueva requiere mantener
  ejemplos y contratos asociados. Los datos dinamicos
  necesitan normalizacion controlada y los escenarios
  simulados no certifican todos los comportamientos reales.
- **Evidencia:** generar_api_md.py, ejemplos_api.py,
  docs/api.md, tests/parciales/test_api_md.py.

## Documentos relacionados

- [Limitaciones conocidas](limitaciones.md).
- [Matriz de riesgos](matriz_riesgos.md).
- [Prueba de transferencia](prueba_transferencia.md).
- [Referencia de la API](api.md).
- [Decision historica del modelo](decision-arquitectura.md).
- [Decision de personalizacion](../decision_personalizacion.md).

## Alcance futuro

La arquitectura modular mantiene abierta la evolucion
hacia una plataforma multiempresa.

El aislamiento entre organizaciones, la operacion municipal
real y la certificacion de produccion no forman parte
del alcance acreditado por este registro.
