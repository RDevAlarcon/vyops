# VyOps — Agente de IA para Gestión Operativa

**Proyecto académico | Especialización en Desarrollo con IA Generativa — Accenture / SkillNest**

<!-- INICIO_GUIA_TECNICA -->

## Guia tecnica vigente de VyOps

**Unidad 3.6 - Bloque 45 | Diciembre de 2026**

VyOps es un prototipo academico de asistente documental municipal
que recibe consultas en lenguaje natural mediante una API HTTP.
Recupera informacion de un corpus municipal ficticio, genera
respuestas con citas y aplica controles de seguridad y abstencion.

Su arquitectura es modular y contempla una futura evolucion
multiempresa. El aislamiento multi-tenant y la operacion
productiva no forman parte de las capacidades certificadas
en esta version.

### Requisitos

- Python 3.13.10.
- Git para obtener y verificar el repositorio.
- Windows PowerShell como entorno local de referencia.
- Ubuntu 24.04.5 LTS como entorno adicional de validacion tecnica.
- Conexion a Internet para instalar las dependencias iniciales.
- Puerto TCP 8000 disponible para la API.
- Puerto TCP 8080 disponible para la interfaz mediante Docker.
- Docker y Docker Compose para la modalidad contenerizada.
- Credencial Gemini e indice ChromaDB para RAG real.

La modalidad E2E simulada no requiere Docker, credenciales
reales ni un indice vectorial previamente generado.

### Instalacion

Clonar el repositorio:

```powershell
git clone https://github.com/RDevAlarcon/vyops.git
cd vyops
```

Desde la raiz del repositorio:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m pip check
```

Resultado esperado:

```text
No broken requirements found.
```

El archivo `requirements-dev.txt` incluye las dependencias
de `requirements.txt` y las herramientas de pruebas.

Instalar solamente las dependencias de ejecucion no garantiza
la disponibilidad de pytest.

#### Instalacion en Linux

Procedimiento comprobado en Ubuntu 24.04.5 LTS.

Se requiere disponer de Python 3.13.10 con soporte para
entornos virtuales, Git y curl.

Comprobar primero la version del interprete:

```bash
python --version
```

Si la version no coincide, utilizar un interprete independiente
de Python 3.13.10. No sustituir el Python del sistema operativo.

Clonar el repositorio desde un directorio de trabajo:

```bash
git clone https://github.com/RDevAlarcon/vyops.git
cd vyops
```

Crear el entorno virtual e instalar las dependencias:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pip check
```

El resultado esperado de pip check es:

```text
No broken requirements found.
```

Si el interprete correcto no se encuentra en PATH,
utilizar su ruta absoluta para crear el entorno virtual.

No es necesario instalar dependencias de VyOps globalmente
ni utilizar privilegios administrativos.

Los comandos restantes se ejecutan desde la raiz del repositorio,
con el entorno virtual activo.


### Configuracion

La plantilla `.env.example` contiene las variables reconocidas
por la aplicacion y la composicion Docker.

Para la modalidad real, crear el archivo local de configuracion
solamente si no existe previamente:

```powershell
if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
}
```

No sobrescribir un archivo de configuracion existente.

| Variable | Clasificacion | Valor predeterminado | Proposito |
|---|---|---|---|
| `GEMINI_API_KEY` | (secreto) | Vacio | Credencial del proveedor Gemini y los embeddings reales. |
| `ENTORNO` | (configuracion) | desarrollo | Identifica el entorno de ejecucion. |
| `MODELO` | (configuracion) | simulado | Selecciona el modelo simulado o real. |
| `PERMITIR_RESPALDO` | (configuracion) | 0 | Autoriza o impide utilizar un modelo de respaldo. |
| `VYOPS_VECTORSTORE_DIR` | (configuracion) | vectorstore_profesor | Directorio del indice vectorial local. |
| `VYOPS_EMBEDDING_PAUSA_SEGUNDOS` | (configuracion) | 10 | Pausa entre lotes de embeddings. |
| `VYOPS_SUBNET` | (configuracion) | 10.200.38.0/28 | Subred privada de Docker Compose. |
| `VYOPS_REGISTROS_DIR` | (configuracion) | Vacio | Directorio de registros RAG; vacio utiliza la raiz del proyecto. |
| `API_URL` | (configuracion) | http://api:8000 | Direccion de la API utilizada por la interfaz. |

#### Configuracion local

Los valores anteriores corresponden a la plantilla de configuracion.
Las variables del entorno pueden tener precedencia sobre los
valores definidos en el archivo local.

El directorio vectorstore_profesor se genera durante la
indexacion y no se incluye en Git.

Para ejecutar la interfaz fuera de Docker, establecer API_URL
en la direccion de la API local:

```powershell
$env:API_URL = "http://127.0.0.1:8000"
```

#### Configuracion en Docker

El `Dockerfile` establece los directorios internos:

- /data/vectorstore para el indice vectorial.
- /data/registros para los registros RAG.

La direccion interna de la API utilizada por la interfaz
se configura directamente en `compose.yaml`.

Declarar una variable en la plantilla no implica que Compose
la transfiera automaticamente a todos los contenedores.

#### Proteccion de credenciales

La modalidad E2E simulada no requiere una clave real de Gemini.

Para utilizar el proveedor real, configurar la credencial
en el entorno de ejecucion o en el archivo local `.env`,
segun corresponda al componente utilizado.

Nunca incorporar credenciales reales al README, al repositorio,
a las imagenes Docker ni a los registros de ejecucion.

El archivo `.env` debe permanecer excluido de Git.


### Como arrancar

#### Modalidad recomendada: E2E simulado

Desde la raiz del repositorio, con el entorno virtual activo:

```powershell
$env:ENTORNO = "desarrollo"
$env:MODELO = "simulado"
$env:GEMINI_API_KEY = ""
$env:PERMITIR_RESPALDO = "0"
python servidor_e2e.py
```

El servidor utiliza la API real y sustituye las dependencias
externas de recuperacion por componentes simulados.

Direcciones disponibles:

- API: http://127.0.0.1:8000
- Swagger: http://127.0.0.1:8000/docs
- Salud: http://127.0.0.1:8000/salud

El servidor E2E escucha en todas las interfaces de red.
Utilizarlo solamente en un entorno de desarrollo controlado.
No exponerlo publicamente.

Mantener esta terminal abierta durante las comprobaciones HTTP.

#### Arranque E2E en localhost

En Linux, utilizar una terminal Bash con el entorno virtual
activo y ejecutar desde la raiz del repositorio:

```bash
export ENTORNO="desarrollo"
export MODELO="simulado"
export GEMINI_API_KEY=""
export PERMITIR_RESPALDO="0"
unset GOOGLE_API_KEY
```

Comprobar que el puerto de la API se encuentra disponible:

```bash
ss -ltnp '( sport = :8000 )'
```

En un servidor compartido, restringir la escucha a localhost
para evitar exponer el prototipo a otras interfaces de red.

```bash
python - <<'PY'
import uvicorn
from servidor_e2e import dependencias_simuladas
from servicio.main import app

with dependencias_simuladas():
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000,
        access_log=False,
    )
PY
```

Resultado esperado:

```text
Application startup complete.
Uvicorn running on http://127.0.0.1:8000
```

Mantener esta terminal abierta durante las comprobaciones.

Para detener el servidor, pulsar Ctrl+C.

Este procedimiento no requiere modificar el firewall,
crear contenedores ni configurar un proxy inverso.

#### Modalidad RAG real

Configurar una credencial valida y seleccionar el modelo real.

Comprobar la preparacion del corpus:

```powershell
python indexar_corpus.py
```

Generar el indice vectorial:

```powershell
python -m src.indexacion_incremental --directorio vectorstore_profesor
```

La indexacion genera embeddings reales y puede consumir
cuota de Gemini.

Con la configuracion real preparada, iniciar la API:

```powershell
python -m uvicorn servicio.main:app --host 127.0.0.1 --port 8000
```

Seleccionar solamente el modelo simulado no garantiza que
las dependencias de recuperacion documental sean simuladas.

Para una ejecucion sin credenciales utilizar el servidor E2E.

#### Modalidad Docker

Validar la composicion:

```powershell
docker compose config --quiet
```

Construir e iniciar los servicios:

```powershell
docker compose up -d --build
```

La interfaz queda disponible en http://127.0.0.1:8080.

La API queda disponible en http://127.0.0.1:8000.

El arranque de los contenedores no certifica por si mismo
la disponibilidad de Gemini ni del indice vectorial.

Para comprobar el contrato HTTP con dependencias simuladas,
detener previamente la composicion normal:

```powershell
docker compose down
```

Iniciar la composicion de pruebas:

```powershell
docker compose --env-file .env.example -f compose.yaml -f compose.pruebas.yaml up -d --build --wait --wait-timeout 120
```

Esta modalidad utiliza el servidor de pruebas del contrato HTTP,
distinto del recorrido E2E local.


### Como comprobar

Con el servidor E2E activo, abrir una segunda terminal.

Comprobar el estado de la API:

```powershell
curl.exe -i http://127.0.0.1:8000/salud
```

En Linux, realizar la comprobacion equivalente:

```bash
curl -sS -i --max-time 10 http://127.0.0.1:8000/salud
```

La opcion -i muestra las cabeceras y el codigo de estado HTTP.
La opcion -sS evita la barra de progreso sin ocultar errores.

Resultado esperado: HTTP 200, estado ok y modelo activo simulado.

Para ejecutar una consulta documental desde Bash:

```bash
curl -sS -i --max-time 30 \
    -X POST http://127.0.0.1:8000/consultas \
    -H "Content-Type: application/json" \
    -d '{"pregunta":"Cual es el horario de atencion presencial los viernes?"}'
```

La respuesta debe incluir el horario de los viernes,
una cita documental, la fuente correspondiente y un trace_id.

Un codigo HTTP 200 no garantiza por si solo que la respuesta
sea pertinente o que el contexto recuperado sea suficiente.

Abrir http://127.0.0.1:8000/docs en el navegador.

Seleccionar POST /consultas, pulsar Try it out e introducir:

```json
{
    "pregunta": "Cual es el horario de atencion presencial los viernes?"
}
```

Resultado esperado:

- HTTP 200.
- Estado respuesta_generada.
- Horario de 08:30 a 13:00 horas.
- Una cita documental en la respuesta.
- Fuente atencion_ciudadana/canales_horarios.md.
- Identificador de trazabilidad no vacio.

La fuente corresponde al documento fisico
`corpus/atencion_ciudadana/canales_horarios.md`.

Comprobar tambien una consulta fuera del dominio documental:

```json
{
    "pregunta": "Cual sera el precio del dolar en 2035?"
}
```

Resultado esperado:

- HTTP 200.
- Estado abstencion_segura.
- Lista de fuentes vacia.
- Mensaje de insuficiencia de evidencia documental.

Estas comprobaciones validan el comportamiento funcional
del recorrido simulado, no la calidad del proveedor real.

#### Referencia técnica de la API

La referencia de endpoints, restricciones, respuestas y errores
se encuentra en [docs/api.md](docs/api.md).

En Windows PowerShell, utilizar `curl.exe` o los ejemplos
Python con `httpx2` incluidos en la referencia de la API.
En Ubuntu, utilizar los ejemplos Bash con curl o Python.

El documento se genera automáticamente a partir del contrato
OpenAPI y de peticiones ejecutadas contra la aplicación FastAPI,
utilizando proveedores simulados.

Incluye las operaciones:

- GET `/salud`: comprobación del estado operativo del servicio.
- POST `/consultas`: consultas documentales municipales.

La referencia contiene ejemplos de respuestas correctas,
abstención segura, validación de entradas, bloqueo de seguridad,
indisponibilidad del modelo y errores internos controlados.

**Importante:** no editar manualmente el documento generado.
Cualquier cambio debe realizarse en el servicio, en los ejemplos
ejecutables o en el generador correspondiente.

### Pruebas

Ejecutar la suite completa desde la raiz del repositorio,
con el entorno virtual activo:

```powershell
python -m pytest -q
```

Para conocer los motivos de las pruebas omitidas:

```powershell
python -m pytest -q -rs
```

La suite incluye pruebas unitarias, contratos HTTP,
recuperacion documental, seguridad, fundamentacion,
trazabilidad, persistencia y manejo de errores.

Las pruebas que requieren una credencial real pueden
omitirse justificadamente cuando esta no esta disponible.

Linea base del 9 de diciembre de 2026, antes de incorporar
las pruebas especificas del README:

- 530 pruebas aprobadas.
- 3 pruebas omitidas por ausencia de GEMINI_API_KEY.
- 227 subpruebas aprobadas.
- Tiempo de ejecucion observado: 13.09 segundos.
- Codigo de salida 0.

Los recuentos pueden aumentar al incorporar nuevas pruebas.
El tiempo de ejecucion depende del entorno utilizado.

Comprobar la matriz funcional:

```powershell
python ejecutar_matriz.py
python verificar_matriz.py
```

Comprobar las mitigaciones y los riesgos:

```powershell
python verificar_mitigaciones.py
python verificar_riesgos.py
```

Comprobar la documentacion tecnica:

```powershell
python contar_friccion.py --readme README.md
python verificar_readme.py
```

Los verificadores deben finalizar con codigo de salida 0
cuando se cumplen todas sus condiciones.

La ejecucion satisfactoria de las pruebas simuladas no
constituye una certificacion del proveedor real ni de
la seguridad del sistema en produccion.

#### Documentación ejecutable de la API

Generar la referencia técnica:

```powershell
python generar_api_md.py
```

Comprobar que la documentación coincide con el servicio:

```powershell
python generar_api_md.py --comprobar
```

Ejecutar las pruebas parciales del generador:

```powershell
python -m pytest tests/parciales/test_api_md.py -q
```

El comprobador utiliza los siguientes códigos de salida:

| Código | Significado |
|---|---|
| 0 | Documentación actualizada correctamente. |
| 1 | Documentación inexistente, desactualizada u operación sin ejemplos. |
| 2 | Argumentos de ejecución incorrectos. |

La generación y la comprobación ejecutan doce ejemplos
contra la aplicación FastAPI mediante TestClient.

Los dos mensajes de error interno registrados durante
la ejecución corresponden a escenarios HTTP 500
provocados deliberadamente como parte de las pruebas.

No representan fallos inesperados del generador.
#### Evaluacion del Gate 3

Comprobar el guion de la defensa:

```powershell
python medir_guion.py
```

Ensayar la demostracion automatizada:

```powershell
python ensayo_demo.py
```

Generar y comprobar el respaldo:

```powershell
python ensayo_demo.py --respaldo
python ensayo_demo.py --comprobar
```

Ejecutar la evaluacion local del Gate 3:

```powershell
python verificar_gate3.py
python verificar_gate3.py --escribir
```

Ejecutar la evaluacion con Docker:

```powershell
python verificar_gate3.py --con-docker
python verificar_gate3.py --con-docker --escribir
```

Ejecutar las pruebas parciales:

```powershell
python -m pytest tests/parciales/test_guion.py -q
python -m pytest tests/parciales/test_ensayo_demo.py -q
python -m pytest tests/parciales/test_gate3.py -q
```

El ensayo utiliza proveedores simulados y requiere los puertos 8000 y 8001 libres.

La evaluacion con Docker requiere Docker operativo y los puertos del stack disponibles.

El verificador utiliza los siguientes codigos de salida:

| Codigo | Significado |
|---|---|
| 0 | Evaluacion automatizada aprobada. |
| 1 | Evaluacion no aprobada o error de ejecucion. |
| 2 | Evaluacion provisional por fuentes omitidas. |

El informe generado se encuentra en `docs/gate3.md`.

La evaluacion automatizada no sustituye la revision humana de los requisitos no compensables.

La demostracion admite las modalidades autorizadas: defensa segun SkillNest o video end-to-end sobre VyOps con cinco consultas y Gemini real.


### Decisiones

El registro consolidado de decisiones vigentes, sus alternativas
descartadas, costos y evidencias se encuentra en
[docs/decisiones.md](docs/decisiones.md).

- **D-01 - RAG como estrategia de personalizacion.** Recuperar evidencia documental sin modificar los pesos del modelo.
- **D-02 - Gemini como proveedor generativo.** Considerar calidad, costo y disponibilidad.
- **D-03 - Recuperacion vectorial mediante ChromaDB.** Mantener un indice documental persistente para el RAG real.
- **D-04 - Orquestacion modular.** Utilizar LangChain y LangGraph para separar responsabilidades y flujos.
- **D-05 - FastAPI y contratos HTTP.** Validar entradas, respuestas y errores mediante contratos explicitos.
- **D-06 - Docker y separacion de componentes.** Mantener la API y la interfaz en contenedores independientes.
- **D-07 - Proveedores simulados.** Permitir pruebas reproducibles sin consumir servicios externos.
- **D-08 - Errores y respaldo explicitos.** Evitar sustituciones silenciosas del proveedor.
- **D-09 - Defensa en capas.** Aplicar controles de entrada, contexto, salida y fundamentacion.
- **D-10 - Supervision humana y versionado.** Registrar versiones de prompts y verificar decisiones humanas en flujos demostrativos.
- **D-11 - Logging y privacidad.** Mantener registros estructurados, sanitizados y asociados a trazas.
- **D-12 - Documentacion automatica de la API.** Generar la referencia tecnica mediante ejemplos ejecutables.

#### Resumen de compromisos tecnicos

| Decision | Justificacion | Coste o compromiso |
|---|---|---|
| FastAPI para la API HTTP | Contratos tipados, validacion de entradas y documentacion OpenAPI. | Requiere mantener esquemas y contratos coherentes. |
| RAG con ChromaDB | Permite recuperar evidencia documental sin modificar los pesos del modelo. | Requiere generar y mantener un indice vectorial. |
| Gemini como proveedor real | Permite utilizar modelos y embeddings mediante API. | Dependencia externa, cuota, latencia y posibles costes. |
| Dependencias simuladas para pruebas | Permiten comprobar el servicio sin credenciales ni consumo del proveedor. | No certifican la calidad semantica del modelo real. |
| Dependencias de desarrollo separadas | Mantiene las herramientas de pruebas fuera de las dependencias principales. | Se deben mantener coherentes ambos archivos de requisitos. |
| Abstencion y citas obligatorias | Reduce respuestas sin respaldo documental. | Puede rechazar consultas que requieren informacion adicional. |
| Registros estructurados y sanitizados | Facilitan la trazabilidad sin registrar preguntas completas. | Limita el detalle disponible durante el diagnostico. |
| Arquitectura modular | Facilita la evolucion progresiva y futuras integraciones. | Requiere mantener limites claros entre componentes. |
| Guia vigente separada del historial | Evita confundir instrucciones actuales con evidencias academicas anteriores. | Requiere mantener actualizada la guia y sus verificadores. |

Las decisiones anteriores y su contexto se conservan en
`docs/decision-arquitectura.md` y en el historial academico.

La evolucion hacia una arquitectura multiempresa constituye
una direccion de desarrollo, no una capacidad actualmente
certificada.

Las decisiones relacionadas con seguridad deben interpretarse
junto con los riesgos residuales y las limitaciones documentadas
en `docs/matriz_riesgos.md` y `docs/limites_seguridad.md`.


### Limitaciones

El inventario consolidado, sus origenes, efectos, riesgos y
decisiones se encuentra en
[docs/limitaciones.md](docs/limitaciones.md).

- **LIM-01:** No distingue todas las consultas ambiguas de entrada.
- **LIM-02:** No distingue todos los marcadores adversariales de sus usos legitimos.
- **LIM-03:** No garantiza la deteccion de todas las instrucciones adversariales.
- **LIM-04:** No detecta todas las variantes semanticas ni tecnicas de ofuscacion.
- **LIM-05:** No verifica completamente la fundamentacion semantica de afirmaciones adicionales.
- **LIM-06:** No interpreta todas las cantidades expresadas mediante palabras.
- **LIM-07:** No comprueba automaticamente la vigencia ni la veracidad del corpus.
- **LIM-08:** No garantiza la disponibilidad real del proveedor Gemini.
- **LIM-09:** No garantiza la pertinencia semantica de todos los fragmentos recuperados.
- **LIM-10:** El recuperador simulado puede seleccionar un documento no pertinente.
- **LIM-11:** El recuperador simulado puede seleccionar un fragmento insuficiente del documento correcto.

Los hallazgos LIM-10 y LIM-11 fueron reproducidos en las dos
pasadas de transferencia en homelab y mediante pruebas
automatizadas de regresion.

Estas pruebas no acreditan una mitigacion ni certifican
la recuperacion vectorial real con ChromaDB.

#### Restricciones generales del prototipo

- El corpus municipal es ficticio y no representa normativa
  municipal oficial ni informacion ciudadana real.
- La modalidad E2E sustituye la recuperacion vectorial y los
  proveedores externos por componentes simulados.
- La validacion de citas no garantiza por si sola que toda
  afirmacion este semanticamente respaldada.
- Los controles de inyeccion de prompts no eliminan todos
  los ataques posibles.
- El modelo real depende de la disponibilidad y cuota de Gemini.
- La supervision humana operativa y el aislamiento multiempresa
  requieren desarrollo y validacion adicionales.
- No se certifica disponibilidad, escalabilidad ni seguridad
  para un entorno productivo.
- La composicion principal no declara volumenes persistentes
  para los directorios de datos de la API.
- La guia incluye procedimientos para Windows PowerShell
  y Ubuntu 24.04.5 LTS.
- Las dos ejecuciones tecnicas en Ubuntu fueron asistidas.
  No acreditan una transferencia humana independiente.
- La segunda pasada confirmo las instrucciones corregidas
  y la reproduccion de los ejemplos HTTP en Ubuntu.
- La compatibilidad con otras distribuciones Linux no se certifica.

Consultar las limitaciones y riesgos documentados en
`docs/limites_seguridad.md` y `docs/matriz_riesgos.md`.


### Estructura

| Ruta | Responsabilidad |
|---|---|
| `servicio/` | API, contratos, configuracion, seguridad y modelos. |
| `servicio/main.py` | Punto de entrada de FastAPI. |
| `src/` | Componentes de IA, indexacion y herramientas. |
| `corpus/` | Documentacion municipal ficticia. |
| `recuperacion.py` | Recuperacion y construccion del contexto documental. |
| `registro_rag.py` | Ejecucion medida y trazabilidad del pipeline RAG. |
| `persistencia_rag.py` | Persistencia controlada de resultados. |
| `servicio_vyops_rag.py` | Integracion y validacion del servicio RAG. |
| `servidor_e2e.py` | Servidor con dependencias externas simuladas. |
| `servidor_pruebas.py` | Servidor de pruebas del contrato HTTP. |
| `interfaz/` | Interfaz web minima de consultas. |
| `tests/` | Suite de pruebas automatizadas. |
| `tests/parciales/` | Pruebas parciales por componente. |
| `docs/` | Documentacion tecnica y evidencias. |
| `docs/diario_de_friccion.md` | Hallazgos del ejercicio de documentacion. |
| `contar_friccion.py` | Contador de fricciones documentales. |
| `verificar_readme.py` | Verificador de coherencia documental. |
| `medir_guion.py` | Verificador del guion de defensa. |
| `ensayo_demo.py` | Ensayo automatizado de la demostracion. |
| `rubrica_gate3.py` | Criterios y requisitos del Gate 3. |
| `verificar_gate3.py` | Evaluacion automatizada del Gate 3. |
| `docs/defensa.md` | Guion de la defensa tecnica. |
| `docs/demo_respaldo.md` | Respaldo reproducible de la demo. |
| `docs/gate3.md` | Informe generado de evaluacion. |
| `Dockerfile` | Construccion de la imagen de la API. |
| `compose.yaml` | Composicion principal de servicios. |
| `compose.pruebas.yaml` | Configuracion simulada para pruebas HTTP. |
| `requirements.txt` | Dependencias de ejecucion. |
| `requirements-dev.txt` | Dependencias de desarrollo y pruebas. |
| `.env.example` | Plantilla de variables de entorno. |

Los archivos locales de credenciales, los entornos virtuales
y los indices generados no forman parte del codigo versionado.

#### Documentación ejecutable de la API

| Archivo | Responsabilidad |
|---|---|
| `ejemplos_api.py` | Inventario de peticiones ejecutables de la API. |
| `generar_api_md.py` | Generación y comprobación automática de la documentación. |
| `docs/api.md` | Referencia técnica generada desde OpenAPI y respuestas ejecutadas. |
| `tests/parciales/test_api_md.py` | Pruebas automatizadas del generador y su cobertura documental. |

### Problemas frecuentes

| Problema | Causa posible | Solucion |
|---|---|---|
| No module named pytest | Solo se instalaron dependencias de ejecucion. | Instalar las dependencias de desarrollo. |
| HTTP 500 en una consulta local | Dependencias reales de recuperacion no preparadas. | Revisar el diagnostico y utilizar E2E para pruebas sin credenciales. |
| HTTP 422 | Solicitud incompatible con el contrato. | Enviar el campo pregunta como JSON valido. |
| HTTP 403 | Consulta bloqueada por los controles de seguridad. | Revisar si la consulta documental es legitima. |
| HTTP 503 | Modelo solicitado no disponible. | Revisar la configuracion del proveedor. |
| WinError 10048 | Puerto o direccion de escucha en uso. | Detener la instancia anterior y comprobar el puerto. |
| Error de cuota de Gemini | Limites del proveedor. | Revisar cuota y pausas de indexacion. |
| Indice vectorial ausente | No se ha completado la indexacion real. | Preparar el indice o utilizar el servidor E2E. |
| Activacion del entorno virtual bloqueada | Politica de ejecucion de PowerShell. | Utilizar el ejecutable Python del entorno virtual directamente. |

Comprobar las dependencias:

```powershell
python -m pip install -r requirements-dev.txt
python -m pip check
```

Si PowerShell impide activar el entorno virtual, se puede
utilizar directamente su ejecutable:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
```

Comprobar si el puerto de la API esta ocupado:

```powershell
Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue
```

Para detener el servidor local, pulsar Ctrl+C en la terminal
donde se encuentra ejecutandose.

Para detener la composicion Docker:

```powershell
docker compose down
```

Para detener la composicion de pruebas:

```powershell
docker compose --env-file .env.example -f compose.yaml -f compose.pruebas.yaml down
```

No finalizar procesos desconocidos ni eliminar volumenes
sin comprobar previamente su responsabilidad y contenido.

<!-- FIN_GUIA_TECNICA -->

---

## Historial academico y evidencias anteriores

Las siguientes secciones conservan la evolucion del proyecto
durante el curso. Pueden contener instrucciones, ejemplos
y resultados correspondientes a versiones anteriores.

Para instalar y ejecutar la version vigente, utilizar
preferentemente la guia tecnica anterior.

---

## 1. Descripción del proyecto

VyOps es un proyecto de agente de inteligencia artificial orientado a apoyar la gestión operativa de organizaciones y pequeñas y medianas empresas.

Su objetivo es permitir que los usuarios consulten información, obtengan respuestas contextualizadas y, progresivamente, puedan ejecutar tareas mediante herramientas e integraciones con APIs.

La arquitectura prevista es modular y multiempresa (*multi-tenant*), con separación de información por organización.

El proyecto se desarrolla de manera incremental durante el programa SkillNest.

## 2. Objetivo

Construir una solución capaz de:

- Interpretar solicitudes mediante lenguaje natural.
- Consumir modelos de inteligencia artificial mediante APIs.
- Procesar respuestas estructuradas.
- Validar datos y manejar errores.
- Evaluar modelos y prompts.
- Integrar fuentes documentales mediante RAG (implementado como prototipo en la Unidad 2).
- Incorporar herramientas, controles de acceso y observabilidad progresivamente.

Las capacidades que aún no están implementadas se incorporarán progresivamente en las siguientes unidades. El cierre vigente de la Unidad 2 se documenta al final de este README.

## 3. Evidencia histórica — Unidad 1 / Gate 1

La primera unidad incluye:

- Entorno virtual Python y dependencias reproducibles.
- Configuración segura de credenciales.
- Consumo funcional de Google Gemini mediante API REST.
- Procesamiento de respuestas y métricas de tokens.
- Manejo de errores HTTP y reintentos ante fallos transitorios.
- Evaluación comparativa de modelos.
- Banco de tres prompts con instrucciones de sistema.
- Validación de respuestas JSON estructuradas.
- Evaluación de consistencia con nueve ejecuciones.
- Documentación técnica y control de versiones.

**Modelo seleccionado para las pruebas actuales:** `gemini-3.5-flash-lite`.

## 4. Tecnologías

| Tecnología | Propósito |
|---|---|
| Python 3.13 | Lenguaje principal |
| Google Gemini API | Proveedor de inteligencia artificial |
| requests | Cliente HTTP |
| python-dotenv | Variables de entorno |
| google-genai | SDK de Gemini disponible en el entorno |
| tzdata | Soporte de zonas horarias |
| Git y GitHub | Control de versiones |
| Postman | Pruebas de API |
| venv | Aislamiento de dependencias |

## 5. Estructura inicial del repositorio (Unidad 1)

```text
vyops/
├── src/
│   ├── main.py
│   ├── cliente_api.py
│   ├── consumir_gemini.py
│   └── comparar_modelos.py
├── tests/
│   ├── test_cliente_gemini.py
│   └── test_cliente_modular.py
├── prompts/
│   ├── banco.py
│   ├── test_consistencia.py
│   ├── registro_resultados.json
│   ├── registro_resultados_anterior.json
│   └── registro_resultados_con_errores.json
├── resultados/
├── docs/
│   ├── evaluacion_modelos.md
│   ├── evaluacion_prompts.md
│   └── decision-arquitectura.md
├── .env.example
├── .gitignore
├── LICENSE
├── README.md
└── requirements.txt
```
Los archivos `.env` y `.venv/` son locales y no se incluyen en Git.

## 6. Instalación desde cero — Windows PowerShell

### 6.1. Requisitos previos

- Python 3.13 instalado.
- Git instalado.
- Conexión a internet.
- Clave API de Gemini obtenida desde Google AI Studio.

### 6.2. Clonar el repositorio

```powershell
git clone https://github.com/RDevAlarcon/vyops.git
cd vyops
```

### 6.3. Crear el entorno virtual

```powershell
python -m venv .venv
```

### 6.4. Activar el entorno virtual

```powershell
.\.venv\Scripts\Activate.ps1
```

### 6.5. Instalar dependencias

```powershell
python -m pip install -r requirements.txt
```

Verificar dependencias:

```powershell
python -m pip check
```

### 6.6. Configurar credenciales

Copiar la plantilla:

```powershell
Copy-Item .env.example .env
```

Abrir `.env` y reemplazar el valor de ejemplo por la clave API real:

```dotenv
GEMINI_API_KEY=
VYOPS_VECTORSTORE_DIR=vectorstore_profesor
```
VYOPS_VECTORSTORE_DIR define dónde se almacenará el índice ChromaDB generado localmente. El directorio vectorstore_profesor/ se encuentra excluido de Git. La configuración evita depender del índice original utilizado durante el desarrollo.

Nunca publicar la clave ni incluir `.env` en Git.

### 6.7. Preparar e indexar el corpus municipal

VyOps incluye 30 documentos municipales ficticios en el directorio `corpus/`, organizados por categorías.

Primero, verificar la preparación documental:

```powershell
python indexar_corpus.py
```

El resultado esperado es:

- 30 documentos originales.
- 387 fragmentos preparados.
- 387 identificadores únicos.
- 0 duplicados.

Este comando no genera embeddings ni realiza llamadas a Gemini.

Para construir el índice ChromaDB desde cero:

```powershell
python -m src.indexacion_incremental --directorio vectorstore_profesor
```

Esta operación utiliza Gemini para generar embeddings y puede consumir cuota de la API. El índice se almacena localmente en `vectorstore_profesor/`.

Para comprobar la instalación y ejecutar las pruebas automatizadas:

```powershell
python -m pytest -q
```

La indexación inicial e incremental se verificó previamente mediante pruebas locales aisladas con embeddings simulados. La reproducción completa desde un clon limpio utilizando Gemini se validó el 20 de noviembre de 2026; consultar la sección «Validación reproducible con Gemini real».

**Importante:** no utilizar `vectorstore/` como destino de indexación. Ese directorio corresponde al índice original del entorno de desarrollo y está protegido contra modificaciones por el módulo de indexación incremental.

### 6.8 — Ejecución y validación del servicio RAG

Requisitos previos: entorno virtual activo, dependencias instaladas, GEMINI_API_KEY configurada e índice vectorstore_profesor/ generado.
```powershell
python servicio_vyops_rag.py
```
Qué verifica: 387 fragmentos, recuperación documental, generación con citas, abstención segura, trazabilidad, protección contra inyección de prompts y supervisión humana simulada.

Resultado esperado: RESULTADO FINAL: SERVICIO RAG GATE 2 - PASS.

Advertencia: ejecuta dos consultas reales a Gemini y puede consumir cuota de API.

#### Control de solicitudes durante la indexación

La indexación reproducible utiliza `GoogleGenerativeAIEmbeddings`
con el modelo `models/gemini-embedding-001`.

Para reducir la frecuencia de solicitudes consecutivas a Gemini:

- Se procesan hasta 10 fragmentos por lote.
- Los lotes se procesan secuencialmente.
- Se aplica una pausa de 10 segundos entre lotes.
- No se aplica una pausa después del último lote.
- La pausa puede configurarse mediante
  `VYOPS_EMBEDDING_PAUSA_SEGUNDOS` en `.env`.
- Se conservan los fragmentos previamente indexados para evitar
  volver a generar embeddings innecesariamente.

La pausa predeterminada es de 10 segundos y admite valores
entre 0 y 300 segundos.

Para 387 fragmentos nuevos se estiman 39 lotes y 38 pausas,
equivalentes a 380 segundos de espera, además del tiempo
de procesamiento del proveedor.

Este mecanismo reduce la frecuencia de solicitudes, pero no
garantiza evitar los límites de cuota de Gemini.

Durante la indexación se utiliza `EmbeddingsConReintentos`, que
realiza hasta tres intentos ante errores HTTP 429, 500, 502 y 503,
con esperas progresivas de 2 y 4 segundos. Los errores 401 y 403
no se reintentan. Los reintentos se aplican a la generación de
embeddings, no a las escrituras de ChromaDB.

Este comportamiento se verificó mediante pruebas simuladas.
La integración real con Gemini se validó el 20 de noviembre de 2026. Los límites de cuota siguen dependiendo de la cuenta, el modelo y las condiciones del proveedor.

Las pruebas de este mecanismo utilizan dependencias simuladas
y no consumen la API de Gemini.

## 7. Ejecución del cliente inicial (Unidad 1)

Desde la raíz del proyecto, con el entorno virtual activado y `.env` configurado:

```powershell
python src/main.py
```

También es posible ejecutar directamente el módulo de consumo de Gemini:

```powershell
python src/consumir_gemini.py
```

### 7.1. Pruebas funcionales

El archivo `src/main.py` ejecuta tres pruebas.

**Prueba 1 — Consulta a Gemini**

Realiza una petición al modelo y muestra:

- Respuesta generada.
- Tokens utilizados.
- Tiempo de respuesta.
- Costo estimado de la consulta.

**Prueba 2 — Instrucción de sistema**

Envía una consulta utilizando `system_instruction` para configurar el comportamiento de Gemini como asistente de orientación municipal.

**Prueba 3 — Validación de entrada**

Envía una entrada inválida y comprueba que el sistema la rechace mediante una excepción `ValueError` controlada.

### 7.2. Resultado de verificación

El 22 de octubre de 2026 se ejecutó `src/main.py` correctamente.

| Prueba | Resultado |
|---|---|
| Consulta a Gemini | Correcta |
| Instrucción de sistema | Correcta |
| Validación de entrada | Correcta |

Las dos primeras pruebas requieren conexión a internet y disponibilidad de la API de Gemini. Consumen cuota del proveedor y pueden generar costos.

### 7.3. Otros componentes

Los módulos de evaluación comparativa de modelos y consistencia de prompts se mantienen independientes del punto de entrada principal.

Sus procedimientos de ejecución se describen en las siguientes secciones.

## 8. Evaluación de modelos

Se implementó una comparación de modelos de Gemini considerando:

- Respuestas correctas.
- Tiempo de respuesta.
- Consumo de tokens.
- Costo estimado.
- Errores de API.

Script:

```powershell
python src/comparar_modelos.py
```

Documentación:

- `docs/evaluacion_modelos.md`
- `docs/decision-arquitectura.md`

Los resultados históricos se conservan en `resultados/`.

## 9. Banco de prompts y validación JSON

El banco contiene tres prompts:

1. `clasificar_solicitud`
2. `extraer_datos_cliente`
3. `priorizar_solicitud`

Cada prompt define instrucciones de sistema, entrada de ejemplo, esquema JSON y claves obligatorias.

La evaluación se ejecuta mediante:

```powershell
python prompts/test_consistencia.py
```

Este comando realiza nueve consultas reales a Gemini y actualiza `prompts/registro_resultados.json`. Por lo tanto, consume cuota de API y puede generar costos.

**Resultado registrado el 20 de octubre de 2026:** 9 de 9 pruebas exitosas, con un 100 % de cumplimiento estructural para los ejemplos evaluados.

La evidencia histórica y el análisis se encuentran en:

- `prompts/registro_resultados.json`
- `prompts/registro_resultados_anterior.json`
- `prompts/registro_resultados_con_errores.json`
- `docs/evaluacion_prompts.md`

## 10. Seguridad y buenas prácticas

- Las credenciales se cargan desde `.env`.
- `.env` está excluido mediante `.gitignore`.
- `.env.example` contiene únicamente valores de ejemplo.
- Las dependencias se registran en `requirements.txt`.
- Las peticiones HTTP incorporan manejo de errores.
- Los errores transitorios pueden activar reintentos controlados.
- Las respuestas JSON se validan antes de procesarlas.
- El historial de cambios se mantiene en GitHub.

## 11. Evidencia técnica de la Unidad 1

### Primera petición autenticada

El 9 de octubre de 2026 se realizó una petición HTTP autenticada a Gemini mediante Postman.

- Modelo utilizado inicialmente: `gemini-2.5-flash`.
- Resultado HTTP: `200 OK`.
- Evidencia: [Primera petición autenticada](docs/evidencia_petición_autenticada.png).

Posteriormente se implementó el cliente Python y se evaluaron otros modelos para seleccionar una alternativa apropiada para VyOps.

### Arquitectura RAG

El diseño técnico y su evolución se documentan en `docs/`, incluyendo el diagrama de arquitectura y las decisiones de selección del modelo.
El diagrama de arquitectura de la Unidad 1 está disponible en:
[Diagrama de consumo de Gemini](docs/diagrama_consumo_gemini.png).

### Prueba funcional del cliente Python

El 20 de octubre de 2026 se comprobó la ejecución de `src/consumir_gemini.py`:

- Respuesta generada correctamente.
- 45 tokens totales.
- Tiempo de respuesta: 10,606 segundos.
- Costo estimado: USD 0,00008390.

## Unidad 2 — Bloque 12: Cliente de API modular

### Objetivo

Implementar una interfaz reutilizable para consultar la API de
Google Gemini, separando el consumo del modelo de la lógica
de las aplicaciones que utilizarán el cliente.

El módulo reutiliza las funciones desarrolladas durante Gate 1
y mantiene un manejo centralizado de errores y reintentos.

### Implementación

**Archivo principal:** `src/cliente_api.py`

La función pública `consultar_modelo()` coordina tres operaciones:

1. `armar_peticion()`: valida los parámetros y construye
   la solicitud HTTP.
2. `enviar_peticion()`: realiza la solicitud a Gemini,
   controla los errores y gestiona los reintentos.
3. `extraer_texto()`: obtiene el texto generado desde
   la respuesta JSON.

Las tres funciones reutilizadas se encuentran en
`src/consumir_gemini.py`.

### Ejecución del cliente

Desde la raíz del proyecto, con el entorno virtual activado
y la API key configurada:

```powershell
python -m src.cliente_api
```

Este comando ejecuta una consulta de demostración a Gemini
y muestra la respuesta o un error controlado en consola.

La consulta utiliza la API real, requiere conexión a internet
y puede consumir cuota o generar costos.

### Manejo de errores y reintentos

El cliente contempla:

- HTTP 400: solicitud rechazada, incluyendo posibles problemas
  con la API key o los parámetros enviados.
- HTTP 401 y 403: problemas de autenticación o acceso.
- HTTP 404: modelo o recurso no disponible.
- HTTP 429: límite de solicitudes.
- HTTP 500 y 502: errores temporales del proveedor.
- HTTP 503: servicio temporalmente no disponible.
- Timeout: tiempo de espera agotado.
- Errores de conexión y respuestas JSON inválidas.

Los errores HTTP 429, 500, 502 y 503, así como los timeout,
permiten hasta tres intentos en total.

Los reintentos utilizan pausas exponenciales de 2 y 4 segundos.
Cuando corresponde, se considera el encabezado `Retry-After`,
con un límite de espera de 60 segundos.

### Pruebas automatizadas

Los archivos de pruebas son:

- `tests/test_cliente_gemini.py`: validación de errores HTTP,
  timeout, reintentos y encabezado `Retry-After`.
- `tests/test_cliente_modular.py`: validación de la interfaz
  pública y propagación de errores.

Para ejecutar las pruebas desde la raíz del proyecto:

```powershell
python -m unittest discover -s tests -p "test_*.py" -v
```

**Resultado local del 23 de octubre de 2026:**

- 11 pruebas ejecutadas.
- 11 pruebas aprobadas.
- 0 errores.

Las pruebas automatizadas utilizan mocks y no realizan
solicitudes reales a Gemini.

### Alcance

Este bloque implementa un cliente modular reutilizable.
No incorpora todavía recuperación documental RAG,
herramientas externas ni funcionalidades multiempresa.

Estas capacidades se abordarán progresivamente
en las siguientes etapas del proyecto.

## Unidad 2 — Bloque 13: Reintentos avanzados y control de costos

### Objetivo

Mejorar la resiliencia del cliente Gemini y permitir el seguimiento
de costos estimados por operación y por sesión.

### Backoff exponencial con jitter

El cliente HTTP incorpora reintentos ante errores transitorios:

- HTTP 429, 500, 502 y 503.
- Timeout de la solicitud.
- Máximo de tres intentos en total.
- Esperas exponenciales de 2 y 4 segundos.
- Jitter aleatorio de hasta un 10 % de la espera base.
- Respeto del encabezado `Retry-After` como espera mínima.
- Límite configurado de 60 segundos para las esperas.

La implementación se encuentra en `src/consumir_gemini.py`.

### Cálculo de costos por operación

Se reutiliza la función `calcular_costo()` para estimar el costo
de cada respuesta a partir de los tokens informados por Gemini.

El modelo configurado es `gemini-3.5-flash-lite`.

Las tarifas configuradas son:

| Concepto | Precio por millón de tokens |
|---|---:|
| Entrada | USD 0,30 |
| Salida | USD 2,50 |

Los tokens de razonamiento se consideran dentro del cálculo
de salida, según la información de uso disponible.

Los costos son estimaciones y no reemplazan la facturación
oficial del proveedor.

### Registro de costos por sesión

El archivo `src/registro_costos.py` implementa
`RegistroCostosSesion`.

Permite:

- Registrar el costo estimado de cada operación exitosa.
- Consultar el historial de operaciones.
- Obtener el costo total acumulado.
- Mantener registros independientes entre instancias.
- Rechazar costos negativos, infinitos o inválidos.

El registro funciona en memoria. No incorpora persistencia
en base de datos ni recuperación después de reiniciar el proceso.

### Integración con el cliente modular

El archivo `src/cliente_api.py` incorpora
`consultar_modelo_con_costos()`.

Esta función consulta Gemini, extrae el texto, calcula el costo
estimado y lo registra en la sesión proporcionada.

La función original `consultar_modelo()` se mantiene disponible
sin cambios en su interfaz pública.

Los reintentos internos no generan registros adicionales por sí
mismos. El registro se realiza una vez después de procesar
correctamente la respuesta.

Si falla el envío, la extracción o el cálculo del costo,
no se registra una nueva operación.

Esto describe el registro local: una solicitud enviada al
proveedor podría consumir cuota o generar cargos incluso si
posteriormente falla su procesamiento.

### Pruebas automatizadas

Se utilizan los siguientes archivos:

- `tests/test_cliente_gemini.py`
- `tests/test_cliente_modular.py`
- `tests/test_registro_costos.py`

Para ejecutar todas las pruebas:

```powershell
python -m unittest discover -s tests -p "test_*.py" -v
```

**Resultado local del 24 de octubre de 2026:**

- 22 pruebas ejecutadas.
- 22 pruebas aprobadas.
- 0 errores.

Las pruebas utilizan simulaciones y no requieren llamadas
reales a Gemini.

## Unidad 2 — Bloque 14: Pruebas unitarias con pytest y mocks

### Objetivo

Validar el funcionamiento del cliente de Google Gemini mediante pruebas automatizadas, sin realizar solicitudes reales al proveedor.

Se utiliza `pytest` como ejecutor de pruebas, manteniendo la compatibilidad con las pruebas existentes desarrolladas con `unittest`.

### Escenarios verificados

- Respuestas HTTP 400, 401 y 403 sin reintentos.
- Reintentos ante errores HTTP 429, 500, 502 y 503.
- Agotamiento de reintentos y propagación de errores.
- Manejo de timeouts, espera exponencial, jitter y `Retry-After`.
- Ejecución de consultas mediante la API modular.
- Registro y acumulación de costos por sesión.
- Prevención del registro de costos cuando falla una consulta o su procesamiento.
- Validación de costos inválidos e independencia entre sesiones.
- Cálculo exacto del costo estimado a partir de tokens de entrada, salida y razonamiento.

### Archivos de pruebas

- `tests/test_cliente_gemini.py`
- `tests/test_cliente_modular.py`
- `tests/test_registro_costos.py`
- `tests/test_calculo_costos.py`

Las pruebas utilizan `unittest.mock` para simular respuestas y errores, evitando conexiones reales a Gemini.

### Ejecución

Con el entorno virtual activado:

```powershell
python -m pytest tests/ -v
```

### Resultados de validación

**Ejecución local del 25 de octubre de 2026:**

- 24 pruebas principales aprobadas.
- 5 subpruebas aprobadas.
- 0 errores.
- Tiempo de ejecución: 0,20 segundos.

La suite completa se ejecutó correctamente con Python 3.13.10 y pytest 9.1.1.

### Compatibilidad

Se conservan las pruebas existentes de `unittest`, ejecutables tanto con `unittest` como con `pytest`. No fue necesario reemplazar la arquitectura modular de VyOps.

## Unidad 2 — Bloque 15: Pipeline de texto y evaluación de respuestas

### Objetivo

Implementar un pipeline de procesamiento de texto para normalizar, tokenizar y vectorizar respuestas generadas por inteligencia artificial.

Evaluar la coincidencia de vocabulario entre respuestas de Google Gemini y textos de referencia, comparando los resultados antes y después de la normalización.

### Implementación

**Archivo principal:** `src/pipeline_texto.py`

Se implementaron cinco funciones:

- `limpiar_texto()`: convierte el texto a minúsculas, elimina signos de puntuación y normaliza espacios.
- `tokenizar()`: separa el texto en palabras, conservando su orden y repeticiones.
- `procesar_texto()`: integra las etapas de limpieza y tokenización.
- `vectorizar()`: utiliza `collections.Counter` para contar la frecuencia de las palabras.
- `calcular_coincidencia()`: calcula la proporción de palabras únicas de referencia presentes en una respuesta, con o sin normalización.

El pipeline utiliza únicamente componentes de la biblioteca estándar de Python.

### Evaluación de respuestas reales

**Script:** `evaluar_respuestas.py`

Se realizaron tres consultas reales a Gemini mediante la función `consultar_modelo()` del cliente modular existente.

Para cada consulta se comparó la respuesta generada con un texto de referencia.

**Resultados del 27 de octubre de 2026:**

| Caso | Sin normalización | Con normalización |
|---|---:|---:|
| Capital de Chile | 83,33 % | 100,00 % |
| Multiplicación de 5 por 4 | 50,00 % | 50,00 % |
| Función `print()` | 57,14 % | 85,71 % |
| **Promedio** | **63,49 %** | **78,57 %** |

La normalización aumentó la coincidencia promedio en aproximadamente 15,08 puntos porcentuales.

### Limitaciones de la métrica

La coincidencia de vocabulario no equivale a una evaluación de exactitud factual o similitud semántica.

Entre sus limitaciones:

- No reconoce automáticamente que `20` y `veinte` representan el mismo valor.
- No considera el orden de las palabras.
- No considera la frecuencia de las palabras repetidas.
- No penaliza directamente las palabras adicionales de una respuesta.
- Una coincidencia alta no garantiza que la información sea correcta.

Por lo tanto, esta métrica constituye una primera aproximación a la evaluación automática de respuestas.

### Ejecución de la evaluación

Desde la raíz del proyecto, con el entorno virtual activado y la clave API configurada:

```powershell
python evaluar_respuestas.py
```

Este comando realiza tres consultas reales a Gemini y puede consumir cuota de API o generar costos.

### Pruebas automatizadas

**Archivo:** `tests/test_pipeline_texto.py`

Se incorporaron nueve pruebas para validar:

- Limpieza de mayúsculas, puntuación y espacios.
- Tokenización y conservación de palabras repetidas.
- Integración del pipeline.
- Procesamiento de textos vacíos.
- Conteo de frecuencias.
- Vectorización de listas vacías.
- Comparación con y sin normalización.
- Manejo de referencias vacías.

Para ejecutar todas las pruebas del proyecto:

```powershell
python -m pytest tests/ -v
```

**Resultado local del 27 de octubre de 2026:**

- 33 pruebas principales aprobadas.
- 5 subpruebas aprobadas.
- 0 errores.
- Tiempo de ejecución: 0,21 segundos.

Las pruebas automatizadas no realizan consultas reales a Gemini.

### Alcance

Este bloque incorpora herramientas básicas de procesamiento y evaluación textual, reutilizando la arquitectura modular existente de VyOps.

No incluye todavía métricas semánticas avanzadas, embeddings ni evaluación mediante modelos jueces.

## Unidad 2 — Bloque 16: Métricas de precisión, cobertura y F1

### Objetivo

Implementar métricas cuantitativas para evaluar respuestas generadas por Google Gemini mediante comparación de tokens con textos de referencia.

Ampliar el pipeline desarrollado en el Bloque 15, incorporando precisión, cobertura (*recall*) y F1, con registro de resultados en formato JSON.

### Implementación

**Archivo principal:** `src/pipeline_texto.py`

Se incorporaron tres funciones:

- `contar_coincidencias()`: calcula las coincidencias entre tokens, considerando su frecuencia y evitando contabilizar repeticiones en exceso.
- `calcular_precision_cobertura_f1()`: calcula precisión, cobertura y F1 a partir de dos listas de tokens.
- `calcular_metricas()`: integra la normalización, tokenización y evaluación de dos textos.

Las métricas se calculan mediante las siguientes fórmulas:

**Precisión:**

`precision = coincidencias / tokens_respuesta`

**Cobertura:**

`cobertura = coincidencias / tokens_referencia`

**F1:**

`F1 = 2 × (precision × cobertura) / (precision + cobertura)`

Se contemplan casos de listas vacías y divisiones por cero.

### Evaluación automatizada de Gemini

**Script:** `evaluar_respuestas.py`

Se incorporaron las siguientes funciones:

- `evaluar_casos_bloque_16()`: consulta Gemini y calcula las métricas para cada caso.
- `guardar_resultados_metricas()`: guarda las evaluaciones en JSON.
- `resumir_metricas()`: calcula los promedios de las métricas.
- `obtener_peores_casos()`: identifica los casos con menor F1.
- `ejecutar_evaluacion_bloque_16()`: coordina la evaluación completa.

Para ejecutar exclusivamente el Bloque 16:

```powershell
python evaluar_respuestas.py --bloque-16
```

La evaluación original del Bloque 15 permanece disponible:

```powershell
python evaluar_respuestas.py
```

Ambos comandos realizan consultas reales a Gemini y pueden consumir cuota de API o generar costos.

### Resultados de la evaluación real

**Fecha:** 28 de octubre de 2026.

Se evaluaron tres consultas utilizando referencias breves.

| Consulta | Precisión | Cobertura | F1 |
|---|---:|---:|---:|
| ¿Qué es Python? | 2,06 % | 100,00 % | 4,03 % |
| ¿Cuándo se creó Python? | 10,00 % | 100,00 % | 18,18 % |
| ¿Qué es una lista en Python? | 1,95 % | 87,50 % | 3,81 % |
| **Promedio** | **4,67 %** | **95,83 %** | **8,68 %** |

Los resultados se almacenaron en:

`resultados/resultados_metricas.json`

### Interpretación de resultados

La cobertura promedio elevada indica que las respuestas de Gemini incluyeron la mayoría de los tokens presentes en los textos de referencia.

La precisión promedio fue baja porque las respuestas generadas contenían considerablemente más información que las referencias utilizadas.

En consecuencia, el F1 promedio de 8,68 % representa una coincidencia léxica limitada bajo esta metodología, no una calificación general de la calidad del modelo.

### Limitaciones identificadas

- Las métricas no evalúan directamente la exactitud factual.
- No identifican automáticamente sinónimos o expresiones semánticamente equivalentes.
- Pueden asignar valores elevados a respuestas que contienen datos incorrectos.
- No interpretan adecuadamente las negaciones.
- Las respuestas extensas pueden obtener una precisión baja frente a referencias breves.
- No detectan de manera fiable errores ortográficos o de redacción.

Estas limitaciones deberán considerarse al incorporar evaluaciones semánticas en etapas posteriores.

### Pruebas automatizadas

**Archivos:**

- `tests/test_pipeline_texto.py`
- `tests/test_evaluacion_bloque_16.py`

Se verificaron cálculos de métricas, palabras repetidas, textos vacíos, limitaciones semánticas, almacenamiento JSON, promedios, ordenamiento por F1 e integración completa sin llamadas reales a Gemini.

Para ejecutar todas las pruebas:

```powershell
python -m pytest tests/ -v
```

**Resultado local del 28 de octubre de 2026:**

- 46 pruebas principales aprobadas.
- 5 subpruebas aprobadas.
- 0 errores.
- Tiempo de ejecución: 0,33 segundos.

Las pruebas automatizadas utilizan simulaciones para evitar solicitudes reales a Gemini.

### Alcance

El Bloque 16 incorpora una evaluación cuantitativa reproducible basada en coincidencias léxicas y conserva los resultados obtenidos como evidencia técnica.

No incorpora todavía embeddings, métricas semánticas avanzadas ni evaluación mediante modelos jueces.


## Unidad 2 — Bloque 17: Interpretación cualitativa y límites del pipeline

En este bloque se evaluaron respuestas reales de Gemini para analizar las limitaciones de las métricas de precisión, cobertura y F1.

### Objetivos

- Evaluar al menos 20 respuestas generadas por un modelo de lenguaje.
- Comparar respuestas con referencias mediante métricas léxicas.
- Seleccionar casos con puntuaciones F1 altas y bajas.
- Realizar una revisión cualitativa de al menos 10 respuestas.
- Documentar las limitaciones de las métricas.

### Implementación

Se configuraron 23 casos de evaluación:

- 3 respuestas recuperadas del Bloque 16.
- 20 respuestas nuevas generadas durante el Bloque 17.

El sistema permite guardar los resultados progresivamente y reanudar las consultas pendientes sin repetir las ya registradas.

### Ejecución

Para ejecutar o reanudar la evaluación:

```powershell
python ejecutar_bloque_17.py
```

Para ejecutar las pruebas automatizadas:

```powershell
python -m pytest tests/ -v
```

### Resultados

Se revisaron cualitativamente 10 respuestas:

- 5 con los valores F1 más bajos.
- 5 con los valores F1 más altos.

La revisión mostró que algunas respuestas correctas y extensas obtuvieron puntuaciones F1 inferiores al 5 %.

Las respuestas matemáticas breves alcanzaron F1 del 100 % cuando coincidieron con las referencias.

Esto demuestra que una coincidencia léxica elevada no garantiza por sí sola la corrección factual y que un F1 bajo no implica necesariamente una respuesta incorrecta.

### Archivos principales

| Archivo | Descripción |
|---|---|
| `src/casos_evaluacion_bloque_17.py` | Banco de preguntas y referencias |
| `src/evaluacion_bloque_17.py` | Evaluación y selección de casos |
| `ejecutar_bloque_17.py` | Ejecución y reanudación |
| `tests/test_evaluacion_bloque_17.py` | Pruebas automatizadas |
| `resultados/resultados_bloque_17.json` | Respuestas y métricas |
| `resultados/revision_manual_bloque_17.json` | Evaluaciones cualitativas |
| `docs/limites_metrica.md` | Análisis de limitaciones |

### Conclusión

Las métricas de precisión, cobertura y F1 son útiles para comparar coincidencias textuales, pero deben complementarse con revisión humana cuando se necesita evaluar veracidad, significado o contradicciones.

## Unidad 2 — Bloque 18: LangChain y cadenas de tres etapas

En este bloque se implementó una cadena de procesamiento de texto utilizando LangChain y LangChain Expression Language (LCEL), integrando Gemini como modelo de lenguaje.

### Objetivos

- Comprender el uso de `PromptTemplate` para crear instrucciones parametrizadas.
- Conectar componentes mediante el operador `|`.
- Construir una cadena con tres etapas dependientes.
- Utilizar `StrOutputParser` para obtener respuestas en texto.
- Validar la cadena mediante modelos simulados y pruebas automatizadas.
- Ejecutar una prueba de integración real con Gemini.

### Implementación

Se desarrolló una cadena compuesta por tres etapas:

1. **Extracción:** identifica tres hallazgos principales de un informe.
2. **Simplificación:** transforma los hallazgos en explicaciones comprensibles.
3. **Formato:** presenta los resultados en tres viñetas Markdown.

Cada etapa recibe la salida de la anterior.

La función `construir_cadena(modelo)` permite inyectar un modelo real o simulado, facilitando las pruebas sin consumir cuota de la API.

### Ejecución

Para ejecutar la cadena con Gemini:

```powershell
python ejecutar_cadena_langchain.py
```

Se requiere configurar `GEMINI_API_KEY` mediante las variables de entorno o un archivo `.env` que no debe incorporarse a Git.

Para ejecutar las pruebas automatizadas:

```powershell
python -m pytest tests/ -v
```

### Resultados

Se validó la cadena mediante pruebas con `MagicMock`, `RunnableLambda` y `AIMessage`.

Las pruebas comprobaron que:

- El modelo se invoca tres veces.
- Cada etapa recibe correctamente la información de la anterior.
- La cadena devuelve el resultado esperado.

También se realizaron dos ejecuciones reales con Gemini, obteniendo tres viñetas Markdown que conservaron los datos originales del informe.

La batería completa de VyOps finalizó con **56 pruebas y 5 subpruebas aprobadas**, sin fallos.

### Limitaciones identificadas

El modelo `gemini-3.5-flash-lite` utiliza parámetros de muestreo fijos, por lo que la integración ignora el parámetro `temperature`.

Por este motivo, se eliminó `temperature=0` de la configuración de ejecución.

Las respuestas pueden presentar variaciones de redacción entre ejecuciones. Además, las pruebas con modelos simulados verifican la orquestación, pero no garantizan la exactitud factual de futuras respuestas reales.

### Archivos principales

| Archivo | Descripción |
|---|---|
| `src/plantillas_langchain.py` | Plantillas de extracción, simplificación y formato |
| `src/cadena_langchain.py` | Orquestación de las tres etapas mediante LCEL |
| `ejecutar_cadena_langchain.py` | Integración y ejecución real con Gemini |
| `tests/test_cadena_langchain.py` | Prueba automatizada de la cadena |
| `requirements.txt` | Dependencias de LangChain y del proyecto |

### Conclusión

LangChain permite construir flujos modulares en los que cada etapa tiene una responsabilidad definida. La separación entre plantillas, orquestación y modelo facilita las pruebas, el mantenimiento y la incorporación de nuevas etapas de procesamiento.

## Unidad 2 — Bloque 19: Enrutamiento condicional con LangChain

### Objetivo

Implementar un sistema capaz de clasificar mensajes y seleccionar automáticamente una cadena de respuesta según la intención detectada.

### Arquitectura

El sistema utiliza los siguientes componentes de LangChain:

- `PromptTemplate`: define las instrucciones de clasificación y respuesta.
- `StrOutputParser`: convierte las respuestas del modelo en texto.
- `RunnablePassthrough.assign`: conserva el mensaje original y agrega la categoría y la respuesta.
- `RunnableBranch`: selecciona la cadena correspondiente según la categoría.
- `Runnable`: permite inyectar modelos reales o simulados.

### Rutas disponibles

| Categoría | Comportamiento |
|---|---|
| `pregunta` | Responde consultas técnicas, administrativas y sobre procedimientos. |
| `queja` | Orienta sobre problemas, inconvenientes y posibles soluciones. |
| `sugerencia` | Analiza propuestas de mejora. |
| `defecto` | Gestiona mensajes cuya categoría no coincide con las anteriores. |

La clasificación se normaliza mediante `strip().lower()` para eliminar espacios exteriores y convertir el texto a minúsculas.

Si Gemini devuelve una categoría desconocida, se ejecuta la ruta por defecto y se conserva la categoría original normalizada.

### Estructura de salida

```python
{
    "mensaje": "Mensaje original",
    "categoria": "pregunta",
    "respuesta": "Respuesta generada por el modelo"
}
```

### Archivos principales

- `src/enrutamiento_langchain.py`: clasificación, plantillas, rutas y cadena de enrutamiento.
- `ejecutar_enrutamiento.py`: integración real con Gemini.
- `tests/test_enrutamiento_langchain.py`: pruebas unitarias con modelos simulados.

### Ejecución

```powershell
python ejecutar_enrutamiento.py
```

Requiere configurar `GEMINI_API_KEY` en el entorno.

### Pruebas

```powershell
python -m pytest tests/test_enrutamiento_langchain.py -v
```

Resultado: 5 pruebas aprobadas.

Suite completa:

```powershell
python -m pytest -v
```

Resultado: 61 pruebas y 5 subpruebas aprobadas.

### Consideraciones

- Cada mensaje requiere normalmente dos llamadas al modelo: clasificación y respuesta.
- Las pruebas unitarias utilizan modelos simulados para evitar consumo de API.
- La clasificación depende de la respuesta generada por Gemini.
- La ruta por defecto gestiona categorías desconocidas, pero no sustituye el manejo de errores de ejecución.
- La información sobre trámites, permisos y normativas debe verificarse mediante fuentes oficiales actualizadas.
- El sistema no dispone todavía de herramientas para consultar fuentes oficiales en tiempo real.

## Unidad 2 — Bloque 20: Manejo de errores en cadenas LangChain

Se implementaron mecanismos de recuperación ante errores para mejorar la robustez del enrutamiento condicional desarrollado en el Bloque 19.

### Funcionalidades implementadas

- `with_fallbacks()`: activa una respuesta alternativa cuando falla la cadena principal.
- `try/except`: captura excepciones durante la ejecución.
- `logging`: registra errores técnicos para facilitar su diagnóstico.
- Recuperación ante errores de clasificación y generación de respuestas.
- Conservación del mensaje original y devolución de respuestas seguras.

### Pruebas automatizadas

El material de SkillNest utiliza `test_orquestacion.py` como ejemplo de pruebas de orquestación. En VyOps, estas verificaciones se organizan por funcionalidad, principalmente en `tests/test_manejo_errores_langchain.py`.

Ejecutar las pruebas del Bloque 20:

```powershell
python -m pytest tests/test_manejo_errores_langchain.py -v
```

Resultado verificado: **9 pruebas aprobadas**.

Ejecutar la suite completa:

```powershell
python -m pytest -v
```

Resultado verificado: **70 pruebas aprobadas y 5 subpruebas aprobadas**.

Las pruebas utilizan modelos simulados y no requieren llamadas reales a la API de Gemini.

**Nota:** Las pruebas de VyOps cubren los mecanismos implementados en este bloque. No se afirma una equivalencia exacta con los casos de `test_orquestacion.py` del curso.


## Unidad 2 — Bloque 21: Agente municipal con herramientas

Se implementó un agente inteligente para VyOps, orientado al apoyo de la gestión municipal en Chile mediante LangChain, Gemini y herramientas especializadas.

El agente puede seleccionar herramientas según la solicitud del usuario, realizar cálculos, analizar indicadores y consultar documentación local.

### Herramientas implementadas

- `calcular_metricas`: calcula suma, promedio, máximo y mínimo sobre una lista de valores numéricos.
- `analizar_datos`: compara dos valores, calcula variaciones absolutas y porcentuales e identifica tendencias.
- `consultar_documentacion`: consulta información interna disponible sobre VyOps, LangChain y agentes.

La documentación consultada es local y estática. No existe todavía una conexión con documentos o sistemas municipales reales.

### Arquitectura del agente

Se utilizan los componentes de LangChain:

- `ChatPromptTemplate`: define las instrucciones del asistente municipal.
- `MessagesPlaceholder`: incorpora el historial de ejecución de herramientas.
- `create_tool_calling_agent`: construye el agente con capacidad de invocar herramientas.
- `AgentExecutor`: administra la ejecución y conserva la trazabilidad mediante `intermediate_steps`.
- `ChatGoogleGenerativeAI`: proporciona acceso a los modelos Gemini.
- `with_fallbacks()`: configura un modelo de respaldo ante excepciones del modelo principal.

El agente utiliza un máximo de cinco iteraciones y configura un límite de ejecución de 60 segundos.

Este límite no garantiza la interrupción inmediata de llamadas externas bloqueadas.

### Manejo seguro de errores

Se implementó `ejecutar_agente_seguro()` para controlar errores de ejecución.

El sistema contempla:

- Errores de conexión.
- Excepciones de tiempo de espera.
- Errores inesperados.
- Detección del mensaje de detención por límite de iteraciones.
- Registro técnico mediante `logging`.
- Respuestas de error comprensibles en español.

La detección del límite de iteraciones depende actualmente del mensaje específico devuelto por LangChain.

Los registros técnicos deben protegerse porque pueden incluir detalles de las excepciones.

### Normalización de respuestas

La función `normalizar_respuesta_agente()` convierte las respuestas del agente a texto plano.

Permite procesar respuestas que llegan como cadenas de texto o listas de bloques, excluyendo metadatos internos del contenido visible.

La ejecución segura conserva la trazabilidad de las herramientas utilizadas.

### Archivos principales

- `src/agente_con_herramientas.py`: herramientas, configuración del agente, ejecución segura y normalización.
- `tests/test_agente_con_herramientas.py`: pruebas automatizadas del agente.
- `requirements.txt`: dependencias necesarias para el funcionamiento del proyecto.

### Pruebas automatizadas

Ejecutar las pruebas del Bloque 21:

```powershell
python -m pytest tests/test_agente_con_herramientas.py -v
```

Resultado verificado: **23 pruebas aprobadas**.

Ejecutar la suite completa:

```powershell
python -m pytest -v
```

Resultado verificado: **93 pruebas aprobadas y 5 subpruebas aprobadas**.

Las pruebas automatizadas utilizan modelos simulados y no requieren llamadas reales a Gemini.

Adicionalmente, se realizaron pruebas manuales de integración con Gemini para verificar la selección de herramientas y la ejecución de cálculos.

### Consideraciones y limitaciones

- El agente es un prototipo de aprendizaje y no constituye un sistema municipal en producción.
- No dispone de acceso a expedientes, bases de datos municipales ni sistemas institucionales.
- No consulta normativa oficial actualizada en tiempo real.
- El modelo de respaldo se activa ante excepciones, no por la calidad de las respuestas.
- Las pruebas automatizadas no garantizan el comportamiento de todos los modelos reales.
- Las respuestas generadas deben verificarse antes de utilizarse en decisiones administrativas.
- Las futuras integraciones deberán incorporar controles de acceso, protección de datos y auditoría.

## Unidad 2 — Bloque 22: Herramienta personalizada y memoria conversacional

Se amplió el agente municipal VyOps con una herramienta estructurada y memoria conversacional por sesión.

### Herramienta personalizada

Se implementó `consultar_estado_solicitud` utilizando `@tool` y un esquema Pydantic (`ArgumentosConsultaSolicitud`).

Permite:
- Consultar el estado de solicitudes municipales simuladas.
- Recuperar opcionalmente el historial de estados.
- Validar automáticamente los argumentos recibidos.
- Responder cuando una solicitud no existe en los datos de prueba.

La herramienta se integró al agente municipal junto con las tres herramientas del Bloque 21.

### Memoria conversacional

Se implementó memoria temporal mediante `InMemoryChatMessageHistory` y `RunnableWithMessageHistory`.

Características:
- Historial independiente por identificador de sesión.
- Recuperación de mensajes anteriores.
- Eliminación de historiales.
- Integración con `AgentExecutor`.
- Compatibilidad con consultas sin memoria.

La información permanece únicamente en memoria RAM y no persiste entre reinicios del proceso.

### Verificación

La suite completa finalizó con **106 pruebas aprobadas, 5 subpruebas aprobadas y 0 fallos**.

Las pruebas del agente y su memoria utilizaron modelos simulados, sin llamadas reales a Gemini.

### Limitaciones y mejoras pendientes

- Las solicitudes municipales son datos ficticios.
- El aislamiento por sesión no reemplaza los mecanismos de autenticación y autorización.
- La memoria no es persistente.
- `InMemoryChatMessageHistory` y `RunnableWithMessageHistory` generan advertencias de obsolescencia. Se planifica migrar a la persistencia de LangGraph antes de su eliminación en versiones futuras.

## Unidad 2 — Bloque 23: Memoria de contexto y límites de autonomía

VyOps incorpora mecanismos de supervisión humana, clasificación de riesgos y auditoría para controlar las acciones del agente municipal.

### Clasificación de riesgos

Las herramientas se clasifican en tres niveles:

- **Bajo:** consultas de solo lectura. Ejecución autónoma.
- **Medio:** modificaciones reversibles. Requieren controles adicionales.
- **Alto:** operaciones irreversibles o de impacto económico. Requieren aprobación humana explícita.

Las herramientas desconocidas permanecen restringidas hasta su clasificación. Actualmente no existen herramientas operativas de riesgo medio.

### Supervisión humana de operaciones

Se incorporó la herramienta `cancelar_solicitud_simulada`, que permite demostrar operaciones de alto riesgo bajo supervisión humana.

El agente solicita ejecutar la operación y el supervisor presenta una pregunta en PowerShell:

```text
--- SUPERVISIÓN HUMANA ---
Operación: cancelación ficticia de SOL-12345
¿Autorizar esta operación? (s/n):
```

El operador decide:

- **`s`:** autoriza la cancelación ficticia.
- **`n`:** rechaza la operación, que permanece bloqueada.

Las autorizaciones están vinculadas a una herramienta y solicitud específicas, tienen vigencia limitada y se consumen una sola vez.

La herramienta solo está disponible cuando se configura un supervisor externo al agente. El agente no controla directamente los identificadores de autorización.

**Importante:** la autorización interactiva fue validada con una persona operando PowerShell, pero todavía no existe autenticación de identidad del supervisor. La cancelación es exclusivamente simulada y no modifica solicitudes municipales reales.

### Auditoría y trazabilidad

El módulo `src/trazas_agente.py` permite:

- Registrar ejecuciones en formato JSONL.
- Conservar fecha UTC e identificador de sesión.
- Registrar entradas, herramientas y argumentos.
- Registrar observaciones y respuestas finales.
- Detectar tres o más llamadas consecutivas a una misma herramienta dentro de una ejecución.

Las trazas se generan explícitamente desde los scripts de validación. Todavía no existe registro automático de todas las ejecuciones del agente.

### Evidencias del Bloque 23

**1. Evidencia sintética**

Archivo: `evidencias/trazas_bloque_23.jsonl`

Contiene dos escenarios ficticios construidos para comprobar el formato de auditoría:

1. Consulta municipal de bajo riesgo.
2. Cancelación ficticia de alto riesgo bloqueada.

Para generar esta evidencia desde cero:

```powershell
python -m scripts.generar_evidencia_auditoria
```

El generador impide sobrescribir un archivo existente.

**2. Ejecuciones con Gemini y autorizaciones programadas**

Archivo: `evidencias/trazas_gemini_bloque_23.jsonl`

Contiene tres escenarios ejecutados con Gemini:

1. Consulta de bajo riesgo.
2. Cancelación ficticia rechazada.
3. Cancelación ficticia aprobada.

En estos escenarios, las decisiones de autorización fueron programadas.

**3. Ejecuciones con Gemini y supervisión humana interactiva**

Archivo: `evidencias/trazas_gemini_manual_bloque_23.jsonl`

Contiene tres escenarios ejecutados con Gemini:

1. Consulta de bajo riesgo sin autorización.
2. Cancelación ficticia rechazada manualmente mediante `n`.
3. Cancelación ficticia aprobada manualmente mediante `s`.

En ambos escenarios de riesgo alto, el supervisor solicitó una decisión al operador desde PowerShell.

Para ejecutar la validación interactiva:

```powershell
python -m scripts.validar_gemini_bloque_23
```

**Nota:** el script requiere configurar el acceso a Gemini y utiliza un archivo de evidencia que no debe existir previamente, porque evita sobrescribir registros. Las trazas conservan los efectos de las decisiones, pero no registran explícitamente la identidad del operador ni la respuesta introducida.

### Pruebas automatizadas

Para ejecutar todas las pruebas:

```powershell
python -m pytest -q
```

Última validación del Bloque 23:

- **158 pruebas aprobadas.**
- **5 subpruebas aprobadas.**
- **0 fallos.**
- **4 advertencias de deprecación de LangChain.**

Las pruebas automatizadas utilizan modelos simulados. Adicionalmente, se realizaron pruebas de integración con Gemini y supervisión humana interactiva.

### Limitaciones conocidas

El prototipo todavía presenta las siguientes limitaciones:

- No existe autenticación real del supervisor humano.
- Las autorizaciones no cuentan con persistencia segura.
- El timeout de autorización no garantiza interrumpir un `input()` que permanece esperando en otro hilo.
- Las trazas no incluyen anonimización automática de información sensible.
- La detección de patrones sospechosos es limitada.
- No existe monitoreo continuo ni alertas automáticas.

Estas limitaciones deben resolverse antes de utilizar el sistema en un entorno municipal real.

### Documentación técnica

Consultar [`docs/limites_autonomia_agente.md`](docs/limites_autonomia_agente.md).

Incluye clasificación de riesgos, supervisión humana, auditoría, frecuencia propuesta de revisión, patrones sospechosos, respuesta ante incidentes y limitaciones pendientes.

**Estado:** Bloque 23 implementado y validado como prototipo educativo. No apto todavía para operar sobre datos municipales reales.


## Unidad 2 — Bloque 24: RAG: chunking, embeddings y ChromaDB

Se implementó la primera etapa de recuperación documental
de VyOps mediante la preparación e indexación de un corpus
municipal ficticio. **Los resultados de esta sección son históricos:**
la implementación vigente se describe en el cierre del Gate 2.

### Corpus documental

El corpus inicial contenía cinco documentos
breves relacionados con:

- Registro de solicitudes municipales.
- Estados de solicitudes.
- Consulta mediante identificadores.
- Supervisión humana de cancelaciones.
- Auditoría de decisiones del asistente.

Los documentos son ficticios y se utilizan exclusivamente
con fines educativos.

### Estrategias de chunking

El script `scripts/comparar_chunking.py` permite comparar:

- `CharacterTextSplitter`: división por caracteres.
- `RecursiveCharacterTextSplitter`: división que prioriza
  los límites naturales del texto.

En el ejercicio original se utilizaron:

- `chunk_size=200`
- `chunk_overlap=30`

El corpus inicial generó cinco chunks, uno por documento.
La configuración vigente es `chunk_size=800` y `chunk_overlap=120`.

### Embeddings y almacenamiento vectorial

La indexación histórica utilizó:

- `GoogleGenerativeAIEmbeddings`
- Modelo `models/gemini-embedding-001`
- `ChromaDB` mediante `langchain-chroma`

Los embeddings persistentes se almacenan localmente en `vectorstore/`.

Esta carpeta está excluida de Git mediante `.gitignore`.

### Ejecución

Con el entorno virtual activo, la versión vigente permite preparar
los documentos sin necesidad de llamar a Gemini:

```powershell
python indexar_corpus.py
```

**Comportamiento vigente:** `indexar_corpus.py` solo carga, valida
y fragmenta documentos. No genera embeddings ni escribe en ChromaDB.
Las evidencias de indexación real que se enumeran a continuación
corresponden a la ejecución histórica del Bloque 24.

### Validación

Durante el ejercicio original se verificó:

- Preparación de cinco documentos y cinco chunks.
- Generación de embeddings mediante Gemini.
- Almacenamiento de cinco registros en ChromaDB.
- Recuperación de los cinco registros desde otro proceso,
  sin volver a indexar.
- Ejecución de la suite completa de pruebas.

Resultado de las pruebas:

- **158 pruebas aprobadas.**
- **5 subpruebas aprobadas.**
- **0 fallos.**
- **4 advertencias de deprecación de LangChain.**

### Limitaciones

En ese momento constituía una etapa inicial de RAG.
La recuperación y la generación fundamentada se incorporaron
en bloques posteriores; consultar el cierre vigente del Gate 2.

No utiliza documentos municipales oficiales ni datos reales.

## Unidad 2 — Bloque 25: Réplica guiada de indexación y persistencia

### Objetivo

Reproducir el proceso de indexación vectorial aprendido en el Bloque 24 utilizando un corpus independiente, verificando la integridad de los fragmentos, la generación de embeddings y la persistencia de los datos en ChromaDB.

### Implementación

Se creó el archivo `practicas/bloque_25/replica_ejemplo.py`, que implementa:

1. Un corpus de cinco documentos ficticios sobre pedidos, devoluciones y reembolsos.
2. División mediante `RecursiveCharacterTextSplitter`, configurado con `chunk_size=150` y `chunk_overlap=20`.
3. Validación de fragmentos vacíos, duplicados y conservación del contenido.
4. Generación de embeddings con `models/gemini-embedding-001`.
5. Almacenamiento persistente en ChromaDB, utilizando la colección `corpus_ejemplo`.
6. Comprobación de registros existentes para evitar una nueva indexación accidental.

### Ejecución

Desde la raíz del proyecto, con el entorno virtual activo:

```powershell
python practicas/bloque_25/replica_ejemplo.py
```

La ejecución requiere la variable `GEMINI_API_KEY` configurada en el archivo `.env` para generar nuevos embeddings.

### Resultados obtenidos

| Validación | Resultado |
|---|---|
| Documentos originales | 5 |
| Chunks generados | 5 |
| Chunks vacíos | 0 |
| Chunks duplicados | 0 |
| Caracteres originales | 490 |
| Caracteres en los chunks | 490 |
| Registros almacenados en ChromaDB | 5 |

### Verificación de persistencia

Se comprobó que los registros permanecen disponibles desde un proceso independiente de Python:

```powershell
python -c "from langchain_chroma import Chroma; db = Chroma(collection_name='corpus_ejemplo', persist_directory='vectorstore_ejemplo'); print('Registros recuperados:', db._collection.count())"
```

Resultado:

```text
Registros recuperados: 5
```

### Consideraciones

- La base vectorial se almacena en `vectorstore_ejemplo/`.
- El directorio está excluido del control de versiones mediante `.gitignore`.
- La base municipal del Bloque 24, ubicada en `vectorstore/`, permanece independiente.
- Este ejercicio valida indexación y persistencia; todavía no implementa recuperación semántica ni generación de respuestas mediante RAG.

## Unidad 2 — Bloque 26: Recuperación semántica y prompt dinámico

Se implementó un flujo RAG (Retrieval-Augmented Generation)
para responder preguntas sobre un corpus municipal ficticio.

### Funcionamiento

1. Recibe una pregunta del usuario.
2. Genera su embedding mediante Gemini.
3. Recupera los 3 documentos más similares desde ChromaDB.
4. Construye un prompt dinámico con contenido y fuentes.
5. Genera una respuesta mediante Gemini.
6. Comprueba que las citas numéricas correspondan a documentos recuperados.

### Archivo principal

`recuperacion.py`

Funciones implementadas:

- `recuperar_documentos()`: búsqueda semántica.
- `construir_contexto()`: contexto numerado con fuentes.
- `construir_prompt()`: instrucciones para responder con evidencia.
- `generar_respuesta()`: generación mediante Gemini.
- `validar_citas()`: comprobación de numeración de citas.

### Pruebas realizadas

- Consulta sobre cancelación: respuesta correcta con cita [1].
- Consulta sobre identificador: recuperación del documento pertinente.
- Consulta sobre horarios: abstención por falta de información.
- Validación automática: citas válidas, inexistentes y ausencia de citas.

### Limitaciones

- Las citas se validan por numeración, no por respaldo semántico automático.
- ChromaDB puede recuperar documentos aunque no respondan la pregunta.
- El corpus y las fuentes son ficticios.
- Las etiquetas `.md` de las fuentes son identificadores lógicos;
  no representan necesariamente archivos físicos.

### Ejecución

```powershell
python recuperacion.py
python -m pytest -q
```

### Resultado de pruebas

161 pruebas aprobadas, 5 subtests aprobados y
4 advertencias conocidas de LangChain.


## Unidad 2 — Bloque 27: Evaluación de recuperación RAG

**Evaluación histórica del Bloque 27:** se evaluó la recuperación
semántica de VyOps con un corpus municipal ficticio de cinco documentos.
La evaluación actualizada con 30 documentos aparece en el cierre del Gate 2.

### Metodología

- Motor vectorial: ChromaDB.
- Embeddings: Gemini (`models/gemini-embedding-001`).
- Casos evaluados: 5 preguntas.
- Documentos relevantes: definidos previamente.
- Configuraciones comparadas: k=1, k=3 y k=5.
- Métricas: precisión@k, recall@k y F1.

### Resultados

| k | Precisión media | Recall medio | F1 medio |
|---|---|---|---|
| 1 | 1.000 | 1.000 | 1.000 |
| 3 | 0.333 | 1.000 | 0.500 |
| 5 | 0.200 | 1.000 | 0.333 |

### Conclusión

En los cinco casos evaluados, el documento relevante
apareció en primera posición.

La configuración k=1 obtuvo el mejor F1 para este
conjunto de evaluación.

Estos resultados no garantizan el mismo comportamiento
con corpus más grandes o preguntas que requieran
combinar varios documentos.

### Archivos

- `metricas_recuperacion.py`: cálculo de métricas.
- `conjunto_evaluacion.py`: preguntas y relevancia esperada.
- `evaluar_recuperacion.py`: evaluación real con ChromaDB.
- `resultados_evaluacion.txt`: resultados registrados.
- `tests/test_metricas_recuperacion.py`: pruebas unitarias.

### Validación

Suite completa: 167 pruebas aprobadas.

```powershell
python -m pytest -q
```

## Unidad 2 — Bloque 28: Observabilidad del sistema RAG

Este bloque incorpora medición de rendimiento, seguimiento del consumo de tokens, estimación de costos y persistencia de métricas para el sistema RAG municipal de VyOps.

### Funcionalidades implementadas

- **Medición de latencia:** registro de tiempos de recuperación documental, construcción del prompt, generación de respuestas, conteo de tokens de embedding y validación de citas.
- **Consumo de tokens:** extracción de tokens de entrada, salida y total desde los metadatos de Gemini.
- **Tokens de razonamiento y caché:** conservación de los valores informados por el proveedor, diferenciando los datos no disponibles de los valores cero.
- **Costos estimados:** cálculo del costo de generación y embedding utilizando tarifas configurables.
- **Persistencia JSONL:** almacenamiento local de las métricas de cada ejecución registrada.
- **Protección de registros:** exclusión de `resultados_rag.jsonl` mediante `.gitignore`.

### Archivos principales

| Archivo | Responsabilidad |
|---|---|
| `latencia_rag.py` | Medición de tiempos por etapa |
| `configuracion_modelos.py` | Configuración de modelos y tarifas |
| `costos_rag.py` | Estimación de costos |
| `tokens_embedding.py` | Conteo de tokens de embedding |
| `registro_rag.py` | Integración de métricas con el flujo RAG |
| `persistencia_rag.py` | Almacenamiento de registros JSONL |
| `tests/test_persistencia_rag.py` | Prueba automatizada de persistencia |

### Ejecutar el sistema RAG con métricas

Desde la raíz del proyecto, con el entorno virtual activado y las credenciales de Gemini configuradas:

```powershell
python registro_rag.py
```

La ejecución muestra la respuesta generada, las fuentes utilizadas, la validación de citas, los tiempos, los tokens consumidos y los costos estimados.

También guarda un registro en:

```text
resultados_rag.jsonl
```

Este archivo se mantiene local y no se incorpora al repositorio.

### Ejecutar las pruebas automatizadas

```powershell
python -m pytest tests/ -v
```

**Última validación del Bloque 28:**

- 168 pruebas aprobadas.
- 5 subtests aprobados.
- 0 fallos.
- 4 advertencias de deprecación relacionadas con componentes de memoria de LangChain.

### Resultado de referencia

En una ejecución real con `gemini-3.5-flash-lite` se obtuvieron:

| Métrica | Resultado |
|---|---|
| Latencia RAG | 4,47 segundos |
| Latencia completa | 6,12 segundos |
| Tokens de generación | 227 |
| Tokens de embedding contabilizados | 12 |
| Costo total estimado | US$0,0001073 |
| Validación de numeración de citas | Correcta |

Estos valores corresponden a una ejecución de referencia y pueden variar entre consultas.

Los costos son estimaciones basadas en las tarifas configuradas.

### Consideraciones técnicas

- El conteo de tokens de embedding realiza una consulta adicional al proveedor.
- La validación de citas comprueba la numeración, pero no garantiza que el contenido generado esté respaldado semánticamente por los documentos.
- Los registros JSONL se escriben cuando se ejecuta `registro_rag.py` como programa principal.
- Las tarifas deben revisarse cuando cambien los precios del proveedor.
- La migración de las API de memoria obsoletas de LangChain queda pendiente como mejora futura.

## Unidad 2 — Bloque 29: Laboratorio de personalización de modelos

### Objetivo

Preparar un dataset para personalización de modelos y estudiar las estrategias RAG, fine-tuning, PEFT y soft-prompting.

En VyOps se utiliza como caso práctico la clasificación de solicitudes municipales mediante salidas JSON estructuradas.

### Dataset de entrenamiento

Archivo principal: `dataset_tuning.py`

Se construyeron 12 ejemplos ficticios distribuidos equitativamente entre cuatro intenciones:

| Intención | Ejemplos |
|---|---:|
| `consulta_estado` | 3 |
| `nueva_solicitud` | 3 |
| `cancelacion` | 3 |
| `reclamo` | 3 |

Cada ejemplo contiene un texto de entrada y una salida JSON con los campos `intencion` y `prioridad`.

Las prioridades permitidas son `baja`, `media` y `alta`.

### Validación del dataset

Se implementaron funciones para:

- Analizar el balance de las categorías.
- Detectar entradas y salidas vacías.
- Identificar entradas duplicadas.
- Detectar JSON inválido.
- Comprobar campos obligatorios.
- Rechazar intenciones y prioridades no permitidas.

El dataset original superó la validación con **0 problemas**.

La prueba negativa detectó correctamente cuatro errores introducidos intencionalmente.

### Seguimiento de trabajos de tuning

Se implementó `esperar_a_que_termine()` para consultar periódicamente el estado de un trabajo de tuning.

Se verificó mediante pruebas simuladas el comportamiento ante los estados:

- `RUNNING`
- `SUCCEEDED`
- `FAILED`
- `CANCELLED`
- `PARTIALLY_SUCCEEDED`

No se ejecutó un entrenamiento real. El seguimiento se validó sin llamadas a la API de Gemini.

### Ejecutar el laboratorio

```powershell
python dataset_tuning.py
```

### Ejecutar las pruebas

Pruebas específicas:

```powershell
python -m pytest tests/test_dataset_tuning.py -v
```

Batería completa:

```powershell
python -m pytest tests/ -v
```

**Resultado de validación:** 181 pruebas aprobadas, 5 subtests aprobados y 4 advertencias de deprecación de LangChain.

### Consideraciones

- El dataset es ficticio y tiene fines educativos.
- Clasificar una solicitud de cancelación no autoriza su ejecución; VyOps mantiene la aprobación humana para operaciones sensibles.
- La preparación del dataset no equivale a entrenar un modelo.
- El entrenamiento PEFT real queda sujeto a disponibilidad técnica, compatibilidad del modelo y evaluación de costos.

## Unidad 2 — Bloque 30: Decisión fundamentada de personalización

En este bloque se compararon tres estrategias de personalización
de modelos de lenguaje: RAG, fine-tuning completo y PEFT.

### 1. Estimación de costos

Se implementó `costos_personalizacion.py` para estimar el tiempo
y costo de etiquetar ejemplos de entrenamiento.

Escenario educativo:
- 500 ejemplos, 4 minutos por ejemplo y USD 20 por hora.
- Etiquetado inicial: 33,33 horas y USD 666,67.
- Segunda revisión del 20 %: 3,33 horas y USD 66,67.
- Total estimado: 36,67 horas y USD 733,33.

Estos valores son supuestos del ejercicio, no gastos reales de VyOps.

### 2. Comparación de estrategias

Se implementó `comparar_estrategias.py`, que utiliza cinco criterios:

1. Frecuencia de actualización de la información.
2. Necesidad de mejorar formato o tono.
3. Disponibilidad de un dataset grande y de calidad.
4. Limitaciones de presupuesto o necesidad de iterar rápidamente.
5. Necesidad de múltiples variantes del modelo.

El algoritmo calcula puntuaciones, identifica empates y permite
realizar análisis de sensibilidad.

### 3. Decisión para VyOps

La estrategia seleccionada es RAG.

Resultados:
- RAG: 5 puntos.
- PEFT: 1 punto.
- Fine-tuning completo: 0 puntos.

La elección responde a la prioridad de entregar información
municipal actualizada, verificable y respaldada por fuentes.

Las respuestas del método representan una evaluación inicial
del proyecto y deberán revisarse con evidencia operativa.

### 4. Análisis de sensibilidad

Al cambiar el criterio de información cambiante de verdadero
a falso, las puntuaciones fueron:

- RAG: 2 puntos.
- PEFT: 1 punto.
- Fine-tuning completo: 0 puntos.

RAG continúa siendo la estrategia recomendada, aunque su
ventaja disminuye.

### 5. Documento de decisión

El archivo `decision_personalizacion.md` contiene:

1. Definición del problema.
2. Resultados del método de decisión.
3. Justificación de la estrategia seleccionada.
4. Recursos necesarios para ejecutarla.

El documento se generó inicialmente mediante
`generar_esqueleto_decision()` y posteriormente se completó
con la justificación y el plan de implementación.

### 6. Pruebas automatizadas

Se incorporaron ocho pruebas con pytest:

- `tests/test_comparar_estrategias.py`: 4 pruebas.
- `tests/test_costos_personalizacion.py`: 4 pruebas.

Resultado de la batería completa:

- 189 pruebas aprobadas.
- 5 subtests aprobados.
- 4 advertencias de deprecacion de LangChain.
- Sin pruebas fallidas.

Para ejecutar las pruebas:

```powershell
python -m pytest -q
```

## Unidad 2 — Bloque 31: Logging estructurado y mitigación de inyección de prompt

En este bloque se incorporaron mecanismos de observabilidad, trazabilidad y seguridad al sistema RAG de VyOps.

El objetivo es reconstruir el procesamiento de una consulta mediante registros estructurados, detectar instrucciones sospechosas en documentos recuperados y evitar que estos documentos lleguen al modelo de generación.

### 1. Logging estructurado en JSON

Se implementó `logs_json.py`, que utiliza un formateador personalizado para generar registros JSON.

Los registros incluyen:

- Fecha y hora del evento.
- Nivel del registro.
- Mensaje y tipo de evento.
- Identificador de trazabilidad (`trace_id`).
- Metadatos relevantes para la ejecución.

El sistema evita registrar preguntas completas y contenido íntegro de documentos sospechosos.

### 2. Trazabilidad de consultas

Se implementó `traza_contexto.py`, utilizando `ContextVar` y UUID para generar identificadores únicos.

Cada consulta mantiene el mismo `trace_id` durante sus diferentes etapas.

El contexto de trazabilidad se restablece al finalizar la ejecución, incluso cuando se produce una excepción.

### 3. Huellas digitales y callbacks

Se desarrollaron dos ejercicios complementarios:

- `huellas_documentos.py`: generación de huellas SHA-256 abreviadas para identificar documentos.
- `callbacks_trazas.py`: demostración de callbacks de LangChain para observar eventos de recuperación y generación.

Estos componentes se implementaron como ejercicios de observabilidad y no sustituyen el registro principal del pipeline RAG.

### 4. Registro de consumo de Gemini

Se incorporó `registrar_consumo()` en `registro_rag.py`.

Esta función registra:

- `input_tokens`.
- `output_tokens`.
- `total_tokens`.

Los eventos de consumo quedan asociados al `trace_id` de la consulta.

También se mantienen las métricas de latencia, estimación de costos y validación de citas.

### 5. Detección y mitigación de inyección de prompt

Se implementó `inyeccion_prompt.py`, que identifica patrones sospechosos en documentos recuperados.

Entre los patrones evaluados se encuentran:

- Instrucciones para ignorar reglas anteriores.
- Intentos de modificar el comportamiento del asistente.
- Referencias a nuevos prompts de sistema.
- Solicitudes para revelar instrucciones internas.

Los documentos sospechosos se descartan antes de construir el prompt.

Los eventos de seguridad registran el índice del documento, la cantidad de patrones detectados y el identificador de trazabilidad, sin almacenar el contenido completo del ataque.

También se incorporó una función para separar documentos aceptados y descartados.

Si todos los documentos recuperados son rechazados, el sistema bloquea la generación de la respuesta.

**Limitación:** el filtrado mediante expresiones regulares es una primera medida de protección y no garantiza detectar todas las variantes de inyección de prompt.

### 6. Protección del prompt RAG

Se reforzó `construir_prompt()` en `recuperacion.py`.

El prompt establece que los documentos recuperados contienen información no confiable y que sus instrucciones no deben modificar las reglas del asistente.

También se incorporaron delimitadores para distinguir el contexto documental de las instrucciones principales.

Se conservaron las reglas de generación basada en evidencia, citas verificables y prohibición de ejecutar acciones municipales.

### 7. Demostración de trazabilidad

Se implementó `demo_trazabilidad.py`.

La demostración procesa dos documentos simulados:

1. Un documento legítimo.
2. Un documento que contiene una inyección de prompt.

Resultados observados:

- Una consulta recibida.
- Dos documentos procesados.
- Un documento aceptado.
- Un documento descartado.
- Tres patrones sospechosos detectados.
- Un mismo `trace_id` en los eventos registrados.

Para ejecutar la demostración:

```powershell
python demo_trazabilidad.py
```

### 8. Integración con el RAG real

Se integraron los mecanismos de observabilidad y seguridad en `registro_rag.py`.

El flujo comprende:

1. Generación del identificador de consulta.
2. Recuperación de documentos.
3. Filtrado de seguridad.
4. Construcción del prompt.
5. Generación de respuesta mediante Gemini.
6. Registro de consumo, latencia y costos.
7. Validación de citas.

Se realizaron dos ejecuciones reales con `gemini-3.5-flash-lite`.

En la segunda ejecución se obtuvieron:

- Documentos recuperados: 3.
- Documentos aceptados: 3.
- Documentos descartados: 0.
- Tokens de entrada: 295.
- Tokens de salida: 17.
- Tokens totales: 312.
- Tiempo completo: 9,73 segundos.
- Costo estimado: USD 0,0001328.
- Citas inválidas: 0.

Los seis eventos de la consulta compartieron el mismo `trace_id`.

La prueba real verificó la integración del filtro, pero no produjo descartes porque los documentos recuperados fueron aceptados. El bloqueo de documentos maliciosos se validó mediante pruebas automatizadas.

Para ejecutar el RAG real:

```powershell
python registro_rag.py
```

Esta operación requiere la configuración local correspondiente y puede consumir tokens de la API de Gemini.

### 9. Pruebas automatizadas

Se incorporaron y actualizaron pruebas para verificar:

- Generación y propagación de `trace_id`.
- Formato JSON de los registros.
- Detección de variantes de inyección.
- Descarte de documentos sospechosos.
- Separación de documentos aceptados y descartados.
- Bloqueo de generación sin documentos seguros.
- Registro de consumo del modelo.
- Persistencia de métricas sin registrar preguntas completas.

Resultado de la batería completa:

- 204 pruebas aprobadas.
- 11 subpruebas aprobadas.
- 4 advertencias de deprecación de LangChain.
- Sin pruebas fallidas.

Para ejecutar las pruebas:

```powershell
python -m pytest -q
```

Las advertencias corresponden a componentes de memoria de LangChain utilizados en ejercicios anteriores y no impiden la ejecución del proyecto.


## Unidad 2 — Bloque 32: Versionado de prompts y supervisión humana

Se implementaron mecanismos de control de versiones de prompts,
supervisión humana de cambios y evaluación de riesgos para VyOps.

El objetivo es mejorar la trazabilidad y evitar la activación
de nuevas versiones de prompts sin autorización.

### 1. Registro y versionado de prompts

Archivo: `registro_prompts.py`

Se registraron dos versiones reales del prompt RAG:

- **V1:** prompt municipal original con citas, commit `7c3c204`.
- **V2:** prompt reforzado contra inyección, commit `04706ff`.

El registro incluye:

- Identificador de versión y commit.
- Autor y fecha UTC de registro.
- Descripción del cambio.
- Huella SHA-256 del contenido.
- Modelo utilizado y parámetros configurados.
- Comparación de versiones mediante `difflib`.

La clase `RegistroDePrompts` permite registrar versiones,
impedir duplicados y consultar la última versión.

Las huellas identifican el contenido del prompt extraído
del código histórico y permiten detectar modificaciones.

Ejecutar:

```powershell
python registro_prompts.py
```

### 2. Supervisión humana con LangGraph

Archivo: `grafo_supervision.py`

Se implementó un flujo de tres etapas:

1. `proponer`: presenta la versión candidata.
2. `supervisar`: interrumpe la ejecución para solicitar una decisión.
3. `aplicar`: procesa la aprobación o el rechazo.

Se utilizan:

- `StateGraph` para definir el flujo.
- `interrupt()` para detener la ejecución.
- `Command(resume=True)` para aprobar.
- `Command(resume=False)` para rechazar.
- `InMemorySaver` para conservar el estado temporal.

La demostración comprueba ambos escenarios:
aprobación y rechazo, utilizando identificadores
de ejecución independientes.

Ejecutar:

```powershell
python grafo_supervision.py
```

**Limitación:** es una simulación educativa. No modifica
la configuración real de VyOps ni incorpora autenticación
del supervisor o persistencia duradera de las aprobaciones.

### 3. Matriz de riesgos

Archivo: `matriz_riesgos.py`

Se documentaron cinco riesgos asociados a VyOps:

1. Inyección de prompt en documentos recuperados.
2. Exposición de datos personales en logs.
3. Respuestas municipales sin respaldo documental.
4. Documentos municipales desactualizados.
5. Cambios de prompt sin aprobación humana.

Cada riesgo incluye probabilidad, impacto,
puntaje, categoría, mitigación, detección de
casos límite y necesidad de supervisión humana.

El puntaje se calcula mediante:

**Riesgo = Probabilidad × Impacto**

Las categorías utilizadas son:

| Puntaje | Categoría |
|---|---|
| 15 a 25 | CRÍTICO |
| 9 a 14 | ALTO |
| 4 a 8 | MEDIO |
| 1 a 3 | BAJO |

La función `esta_en_el_limite()` comprueba si
una variación de un punto en probabilidad o impacto
puede modificar la categoría asignada.

Resultados:

- 2 riesgos críticos.
- 2 riesgos altos.
- 1 riesgo medio.
- 5 riesgos identificados como casos límite.

La salida incluye una vista detallada y una
tabla comparativa mediante `tabulate`.

Ejecutar:

```powershell
python matriz_riesgos.py
```

### 4. Pruebas automatizadas

Se incorporaron 22 pruebas nuevas:

| Archivo | Pruebas |
|---|---:|
| `tests/test_registro_prompts.py` | 5 |
| `tests/test_grafo_supervision.py` | 3 |
| `tests/test_matriz_riesgos.py` | 14 |
| **Total** | **22** |

Ejecutar las pruebas específicas:

```powershell
python -m pytest tests/test_registro_prompts.py tests/test_grafo_supervision.py tests/test_matriz_riesgos.py -q
```

Ejecutar la suite completa:

```powershell
python -m pytest -q
```

**Resultado verificado:**

- 226 pruebas aprobadas.
- 11 subpruebas aprobadas.
- 4 advertencias conocidas de LangChain.
- 0 pruebas fallidas.
- Tiempo total: 3,70 segundos.

### 5. Consideraciones y trabajo pendiente

- El versionado registra los prompts, pero no constituye
  todavía un sistema de despliegue automatizado.
- La supervisión humana se demuestra mediante decisiones
  programadas, no mediante una interfaz autenticada.
- `InMemorySaver` no ofrece persistencia entre reinicios.
- Las puntuaciones de riesgo son estimaciones iniciales
  del ejercicio y requieren revisión periódica.
- Los controles de seguridad implementados no garantizan
  la eliminación de todos los riesgos.

**Estado:** Bloque 32 implementado y validado
como prototipo educativo.

## Cierre de Unidad 2 — Gate 2

**Proyecto:** VyOps — Asistente de IA para Gestión Operativa
**Caso de uso:** Consultas documentales de la Municipalidad ficticia de Valle Claro
**Estado:** PASS técnico local&#x20;

### Cumplimiento de los requisitos del Gate 2

| Requisito de SkillNest               | Implementación y evidencia                                                                                                                                    |
| ------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1. Indexación y recuperación         | Pipeline incremental con Gemini y ChromaDB. Índice persistente de 387 fragmentos, sincronización idempotente y protección contra modificaciones accidentales. |
| 2. Recuperación y métricas           | Recuperación documental con fuentes y citas. Evaluación de precisión, recall y F1 sobre cinco preguntas del corpus propio, con k=1, 3 y 5.                    |
| 3. Costos y latencia                 | Instrumentación de tokens, costos y tiempos de ejecución. Validación real con Gemini: 2.412 tokens y costo estimado de USD 0,00083105.                        |
| 4. Personalización                   | Evaluación de estrategias RAG, fine-tuning y PEFT mediante una matriz de decisión aplicada al caso municipal.                                                 |
| 5. Logging y consumo                 | Registros JSON estructurados, sanitizados y correlacionados mediante `trace_id`, incluyendo consumo por consulta.                                             |
| 6. Seguridad contra prompt injection | Filtrado aplicado a documentos recuperados. Prueba de bloqueo con documento sospechoso y sin invocación del LLM.                                              |
| 7. Versionado y supervisión humana   | Registro de versiones de prompts y demostración con LangGraph utilizando `interrupt()` y `Command(resume=...)`.                                               |
| 8. Matriz de riesgos                 | Cinco riesgos documentados: dos críticos, dos altos y uno medio, con medidas de mitigación y supervisión.                                                     |
| 9. Reproducibilidad                  | Instalación, indexación, pruebas y ejecución del servicio RAG verificadas desde un clon limpio de GitHub.                                                     |

### Validación final

**Fecha:** 20 de noviembre de 2026
**Commit validado:** `54f46b5`

- 30 documentos municipales ficticios y 387 fragmentos indexados.
- 252 pruebas y 11 subpruebas aprobadas.
- Dos consultas reales a Gemini: respuesta con tres citas válidas y abstención segura.
- Trazabilidad, seguridad y supervisión humana simulada verificadas.

**Resultado de ejecución:**

```text
RESULTADO FINAL: SERVICIO RAG GATE 2 - PASS
```

## Guía de ejecución — Gate 2

Para instalar VyOps desde cero, construir el índice vectorial
y ejecutar la demostración de Gate 2, consultar:

[Guía de instalación y ejecución de Gate 2](README_GATE2.md)

## Módulo 3 — Construcción, despliegue y validación del MVP

El Módulo 3 tiene como objetivo transformar los componentes
desarrollados durante los módulos anteriores en un servicio
funcional, reproducible, documentado y evaluable.

VyOps mantiene como caso de uso académico las consultas
documentales de la Municipalidad ficticia de Valle Claro.

La construcción del MVP considera la reutilización del sistema
RAG validado durante el Gate 2, incorporando progresivamente
FastAPI, Docker, pruebas de calidad, seguridad y documentación
técnica para la entrega del Gate 3.

## Unidad 3.1 — Bloque 33: Diseño funcional y arquitectura de la solución

### 1. Objetivo

Definir el problema de negocio, los requerimientos funcionales
y no funcionales, el alcance del MVP, el presupuesto de
construcción y la arquitectura objetivo de VyOps.

El diseño busca garantizar que el proyecto sea viable dentro
del tiempo disponible, evitando incorporar funcionalidades
que excedan el alcance académico.

### 2. Problema de negocio

Los funcionarios administrativos municipales requieren consultar
documentos, normativas y procedimientos internos para resolver
dudas relacionadas con sus actividades diarias.

La búsqueda manual de información en documentos dispersos
genera demoras, aumenta la carga administrativa y dificulta
la entrega de respuestas consistentes.

Escenario simulado:

- 50 consultas documentales semanales.
- 10 minutos estimados por consulta.
- 8 horas y 20 minutos de trabajo semanal.
- Objetivo: reducir el tiempo promedio de consulta a un
  minuto o menos.

Estos valores corresponden a supuestos del ejercicio académico
y no representan mediciones realizadas en una municipalidad real.

### 3. Requerimientos funcionales

| ID | Requerimiento | Prioridad |
|---|---|---|
| RF-01 | Consultas mediante API HTTP y respuestas JSON | Imprescindible |
| RF-02 | Recuperación documental con fuentes y citas | Imprescindible |
| RF-03 | Abstención ante evidencia insuficiente | Imprescindible |
| RF-04 | Detección y bloqueo de intentos de inyección de prompts | Imprescindible |
| RF-05 | Trazabilidad mediante `trace_id` | Imprescindible |
| RF-06 | Supervisión humana simulada mediante API | Deseable |
| RF-07 | Panel gráfico de métricas operacionales | Deseable |
| RF-08 | Interfaz web con autenticación | Fuera de alcance |
| RF-09 | Integración con sistemas municipales reales | Fuera de alcance |
| RF-10 | Gestión multiempresa | Fuera de alcance |

Las funcionalidades deseables se incorporarán únicamente
cuando exista disponibilidad de tiempo y se hayan satisfecho
los requisitos imprescindibles.

### 4. Requerimientos no funcionales

| ID | Criterio objetivo |
|---|---|
| RNF-01 | Al menos 9 de 10 consultas respondidas en menos de 30 segundos |
| RNF-02 | Cero exposiciones de información sensible en 10 pruebas de seguridad y privacidad |
| RNF-03 | Inicio del servicio mediante Docker en un máximo de 15 minutos, con imagen e índice previamente preparados |
| RNF-04 | Al menos 9 de 10 consultas con evidencia disponible respaldadas por fuentes pertinentes y verificables |
| RNF-05 | El 100 % de 10 consultas independientes con identificadores de trazabilidad únicos |

Los criterios anteriores representan objetivos de aceptación
del MVP y todavía no constituyen resultados certificados.

### 5. Presupuesto de construcción

Se desarrolló un ejercicio de planificación utilizando
exclusivamente la biblioteca estándar de Python.

La disponibilidad estimada corresponde a 20 días de trabajo,
con una dedicación de tres horas diarias.

| Concepto | Horas |
|---|---:|
| Disponibilidad total | 60 |
| Reserva para pruebas, documentación y defensa técnica (30 %) | 18 |
| Margen para imprevistos (20 %) | 12 |
| Presupuesto neto de construcción | 30 |
| Requisitos imprescindibles | 15 |
| Requisitos deseables seleccionados | 10 |
| Total seleccionado | 25 |
| Holgura de construcción | 5 |

Se aplica un factor de novedad tecnológica de 1,5 a las
funcionalidades identificadas como nuevas.

Las capas obligatorias del MVP son:

- API.
- RAG.
- Contenedor.

La selección conserva los requisitos imprescindibles para
detectar explícitamente los escenarios en los que el MVP
no resulta viable dentro del presupuesto disponible.

### 6. Funcionalidades excluidas

| ID | Horas ajustadas | Motivo |
|---|---:|---|
| RF-08 | 8 | Fuera del alcance académico |
| RF-09 | 15 | Integración con sistemas reales |
| RF-10 | 12 | Fuera del alcance académico |
| **Total** | **35** | |

El informe diferencia las exclusiones por restricciones
académicas, integración con sistemas reales y falta de
presupuesto.

Se verificó la conciliación entre las horas solicitadas,
seleccionadas y excluidas.

### 7. Escenarios alternativos

| Escenario | Presupuesto neto | Horas seleccionadas | Resultado |
|---|---:|---:|---|
| Disponibilidad de 60 horas | 30 | 25 | PASS |
| Sin contenedor | 30 | 21 | FAIL esperado |
| Disponibilidad de 40 horas | 20 | 19 | PASS |
| Disponibilidad de 30 horas | 15 | 15 | PASS |
| Disponibilidad de 20 horas | 10 | 15 | FAIL esperado |

La variante sin contenedor detecta la ausencia de una capa
obligatoria y del requerimiento RNF-03.

El escenario de 20 horas detecta un exceso de cinco horas
sobre el presupuesto neto de construcción.

Los resultados FAIL corresponden a pruebas negativas
intencionales y demuestran el funcionamiento de las
validaciones.

Las horas corresponden a estimaciones de planificación,
no a tiempos reales de implementación.

### 8. Arquitectura de la solución

Se definieron cinco decisiones principales de arquitectura:

| Componente | Tecnología | Responsabilidad |
|---|---|---|
| Modelo generativo | Google Gemini | Generación de respuestas y embeddings mediante su API |
| Almacenamiento vectorial | ChromaDB | Persistencia y recuperación documental |
| Orquestación | LangChain + LangGraph | Coordinación de los flujos de procesamiento |
| Exposición del servicio | FastAPI | Comunicación mediante API HTTP y JSON |
| Empaquetado | Docker | Ejecución reproducible del servicio |

La arquitectura contempla un volumen persistente para
conservar el índice documental independientemente del
ciclo de vida del contenedor.

Las credenciales se proporcionarán mediante variables
de entorno, utilizando un archivo `.env` externo.

Google Gemini permanecerá como servicio externo al
contenedor Docker.

### Diagrama de arquitectura

![Arquitectura objetivo de VyOps para el Gate 3](docs/diagrama_arquitectura.png)

[Archivo editable del diagrama de arquitectura](docs/diagrama_arquitectura.drawio)

El diagrama representa la arquitectura objetivo del Gate 3
y no un despliegue actualmente operativo.

La arquitectura mantiene una separación modular de
responsabilidades que facilitará su evolución futura
hacia una plataforma multiempresa.

La gestión multiempresa no forma parte del MVP académico.

### 9. Generador de ficha funcional

Archivo: `crear_ficha.py`

Se implementó un generador que permite:

- Crear automáticamente la estructura de la ficha funcional.
- Crear el directorio de documentación cuando no existe.
- Utilizar codificación UTF-8.
- Evitar la sobrescritura de documentos existentes.
- Conservar las cinco secciones definidas para el diseño.

Se verificó que una segunda ejecución no modifica una
ficha previamente creada mediante la comparación de
sus hashes.

### 10. Verificador de ficha funcional

Archivo: `verificar_ficha.py`

Se implementaron validaciones para comprobar:

- Existencia de las cinco secciones obligatorias.
- Títulos y numeración de las secciones.
- Contenido completo de las secciones 1 a 3.
- Ausencia de marcadores pendientes en las secciones evaluadas.
- Cantidad mínima de requerimientos funcionales y no funcionales.
- Identificadores duplicados.
- Presencia de valores numéricos en los requisitos no funcionales.
- Clasificación de todos los requerimientos funcionales.
- Máximo de cinco requisitos funcionales imprescindibles.
- Existencia de los archivos de imagen referenciados.
- Presencia de términos tecnológicos en el problema de negocio.

El verificador admite clasificaciones de alcance distribuidas
en varias líneas.

Devuelve un código de salida 0 cuando no existen errores
y un código de salida 1 cuando se detectan incumplimientos.

La revisión automática se complementa con una revisión
manual del contenido y del diagrama de arquitectura.

### 11. Archivos principales

| Archivo | Responsabilidad |
|---|---|
| `practicas/bloque_33/presupuesto_alcance.py` | Planificación y validación del presupuesto |
| `practicas/bloque_33/variante_sin_contenedor.py` | Validación de ausencia de una capa obligatoria |
| `practicas/bloque_33/variante_horas.py` | Evaluación de escenarios de disponibilidad |
| `crear_ficha.py` | Generación de la ficha funcional |
| `verificar_ficha.py` | Validación automática de la ficha |
| `docs/ficha_diseno_funcional.md` | Documento de diseño funcional |
| `docs/diagrama_arquitectura.png` | Diagrama de arquitectura objetivo |
| `docs/diagrama_arquitectura.drawio` | Archivo editable del diagrama |

El diagrama histórico del consumo de Gemini se conserva
en `docs/diagrama_consumo_gemini.png`.

### 12. Ejecución

Desde la raíz del proyecto, con el entorno virtual activo.

Ejecutar el ejercicio de presupuesto:

```powershell
python practicas/bloque_33/presupuesto_alcance.py
```

Evaluar la ausencia del contenedor:

```powershell
python practicas/bloque_33/variante_sin_contenedor.py
```

Evaluar escenarios alternativos de disponibilidad:

```powershell
python practicas/bloque_33/variante_horas.py
```

Generar la estructura de la ficha funcional:

```powershell
python crear_ficha.py
```

El generador no sobrescribe la ficha existente.

Validar la ficha funcional:

```powershell
python verificar_ficha.py
```

Los scripts del Bloque 33 no requieren llamadas a Gemini
ni dependencias externas adicionales.

### 13. Resultados de validación

Fecha: 24 de noviembre de 2026.

| Validación | Resultado |
|---|---|
| Presupuesto de construcción | PASS |
| Escenarios alternativos | PASS |
| Informe de funcionalidades excluidas | PASS |
| Conciliación de horas | PASS |
| Generador de ficha funcional | PASS |
| Protección contra sobrescritura | PASS |
| Verificador de ficha funcional | PASS |
| Integridad y formatos de diagramas | PASS |
| Secciones 1 a 3 de la ficha | PASS |
| Conservación de secciones 4 y 5 pendientes | PASS |

Resultado del verificador:

```text
=== VERIFICACION DE FICHA FUNCIONAL ===

Errores: 0
Avisos: 0
Ficha verificada: secciones 1 a 3 completas
RESULTADO: PASS
```

### 14. Pruebas de regresión

Se ejecutaron las pruebas descubiertas mediante `unittest`
para comprobar el comportamiento de los componentes
desarrollados durante los módulos anteriores.

```powershell
python -m unittest discover -s tests -p "test_*.py" -v
```

Resultados:

- 65 pruebas aprobadas.
- 0 errores.
- 0 fallos.
- Tiempo de ejecución: 0,203 segundos.
- Código de salida: 0.

Esta ejecución corresponde a la suite descubierta mediante
`unittest` y no sustituye los resultados históricos de la
suite completa ejecutada mediante `pytest`.

#### Validación de la suite completa mediante pytest

```powershell
python -m pytest -q
```

Resultados:

- 252 pruebas aprobadas.
- 11 subpruebas aprobadas.
- 0 pruebas fallidas.
- Tiempo de ejecución: 4,32 segundos.
- Código de salida: 0.

La suite completa conserva los resultados obtenidos durante
el cierre del Gate 2, sin regresiones detectadas tras la
incorporación de los entregables del Bloque 33.

### 15. Documentación técnica

Consultar la
[Ficha de Diseño Funcional](docs/ficha_diseno_funcional.md).

El documento contiene:

1. Problema de negocio.
2. Requerimientos y alcance del MVP.
3. Arquitectura de la solución.
4. Criterios de aceptación (pendiente del Bloque 34).
5. Plan de construcción por hitos (pendiente del Bloque 34).

### 16. Limitaciones y trabajo pendiente

- FastAPI y Docker corresponden a componentes planificados
  para las siguientes etapas de construcción.
- Los objetivos de rendimiento y calidad documental
  requieren validación mediante pruebas específicas.
- La supervisión humana mediante API y el panel gráfico
  de métricas son funcionalidades deseables.
- La autenticación real y la gestión multiempresa quedan
  fuera del alcance académico.
- No se utilizan datos municipales reales.
- Los controles de seguridad existentes no garantizan
  protección contra todas las variantes de ataques.

**Estado:** Bloque 33 completado y validado técnicamente
en entorno local.

**Siguiente etapa:** Bloque 34 — Criterios de aceptación
y plan de construcción por hitos.

## Unidad 3.1 — Bloque 34: Criterios de aceptación y plan de construcción por hitos

### 1. Objetivo

Completar la ficha de diseño funcional de VyOps mediante
criterios de aceptación verificables, un plan de construcción
por hitos y una revisión crítica del alcance del MVP.

El bloque establece las condiciones que deberán cumplirse
durante la construcción, integración y validación del Gate 3,
manteniendo la coherencia con las decisiones de arquitectura
y alcance adoptadas durante el Bloque 33.

### 2. Criterios de aceptación ejecutables

Se desarrolló un ejercicio práctico para demostrar cómo
los requerimientos pueden transformarse en comprobaciones
observables y ejecutables.

El ejercicio incluye:

- Validación de la estructura de una respuesta JSON.
- Comprobación de respuestas respaldadas por fuentes.
- Abstención ante ausencia de información.
- Evaluación de tiempos de respuesta.
- Ejecución independiente de cada criterio.
- Registro de resultados satisfactorios y fallidos.

El ejercicio utiliza respuestas simuladas y no requiere
llamadas a Google Gemini.

#### Escenario correcto

```powershell
python practicas/bloque_34/criterios_demo.py
```

Resultado:

| Criterio | Resultado |
|---|---|
| CA-01 | PASS |
| CA-02 | PASS |
| CA-03 | PASS |
| CA-05 | PASS |
| Total | 4/4 |

#### Variante defectuosa

```powershell
python practicas/bloque_34/variante_rota.py
```

La variante elimina intencionalmente el campo `fuentes`
de la respuesta simulada.

| Criterio | Resultado |
|---|---|
| CA-01 | FAIL esperado |
| CA-02 | FAIL esperado |
| CA-03 | FAIL esperado |
| CA-05 | PASS |
| Total | 1/4 |

Los incumplimientos son intencionales y demuestran que
los criterios permiten detectar respuestas defectuosas.

El ejercicio restaura el comportamiento original después
de ejecutar la variante.

### 3. Extracción estructurada de la ficha funcional

Se implementó el módulo `ficha_datos.py` para extraer
información estructurada desde la ficha de diseño funcional.

El módulo permite identificar:

- Requerimientos funcionales.
- Requerimientos no funcionales.
- Clasificación del alcance.
- Criterios de aceptación.
- Hitos de construcción.
- Horas disponibles.
- Margen de imprevistos.

La implementación reutiliza las funciones de extracción
desarrolladas durante el Bloque 33, evitando duplicar
la lógica existente.

La extracción de información se mantiene separada
de los procesos de validación.

### 4. Resumen automático de la ficha

Se implementó `resumen_ficha.py` para facilitar
la revisión objetiva del alcance y la planificación.

El resumen informa:

- Cantidad de requerimientos funcionales y no funcionales.
- Distribución de funcionalidades según su alcance.
- Cantidad de criterios de aceptación.
- Requerimientos obligatorios sin cobertura.
- Cantidad de hitos y horas planificadas.
- Disponibilidad y margen de imprevistos.
- Criterios huérfanos.
- Hitos sin criterios asociados.

Ejecución:

```powershell
python resumen_ficha.py
```

El resumen tiene carácter informativo y no sustituye
al verificador completo.

### 5. Verificador completo de la ficha funcional

Se implementó `verificar_ficha_completa.py` para ampliar
las comprobaciones desarrolladas durante el Bloque 33.

El verificador realiza las siguientes validaciones:

#### Estructura y alcance

- Existencia de las cinco secciones obligatorias.
- Coherencia de los títulos.
- Requerimientos funcionales y no funcionales.
- Clasificación de funcionalidades.
- Existencia del diagrama de arquitectura.
- Ausencia de secciones pendientes de completar.

#### Criterios de aceptación

- Formato de los identificadores.
- Ausencia de identificadores duplicados.
- Referencias a requerimientos existentes.
- Cobertura de los requerimientos obligatorios.
- Identificación de criterios que requieren mayor precisión.

#### Planificación por hitos

- Existencia de entre tres y seis hitos.
- Identificadores únicos.
- Horas de construcción positivas.
- Referencias a requerimientos y criterios existentes.
- Coherencia entre requerimientos y criterios de cada hito.
- Cobertura de los requerimientos imprescindibles.
- Ausencia de criterios huérfanos.
- Cumplimiento del presupuesto disponible.

#### Revisión del alcance

- Existencia del documento de revisión.
- Presencia de al menos dos hallazgos.
- Identificadores de hallazgos no duplicados.
- Correspondencia entre hallazgos y decisiones.
- Utilización de decisiones reconocidas.

El verificador devuelve un código de salida 0 cuando
no existen errores y un código de salida 1 cuando
se detectan incumplimientos.

Las comprobaciones estructurales no sustituyen
la evaluación manual de la calidad del diseño.

### 6. Validación mediante escenarios controlados

Se utilizó una ficha funcional independiente para comprobar
la capacidad de los scripts de detectar inconsistencias.

Los escenarios evaluados incluyeron:

| Escenario | Resultado esperado |
|---|---|
| Secciones pendientes | FAIL |
| Diagrama inexistente | FAIL |
| Requerimiento obligatorio sin criterio | FAIL |
| Presupuesto excedido | FAIL |
| Hito sin criterio asociado | FAIL |
| Criterio huérfano | FAIL |
| Documento de revisión inexistente | FAIL |
| Ficha corregida y revisión válida | PASS |

La ficha temporal de práctica no forma parte de los
entregables definitivos de VyOps.

### 7. Criterios de aceptación de VyOps

Se completó la sección 4 de la ficha de diseño funcional
con diez criterios de aceptación.

| Criterio | Requerimiento | Comprobación |
|---|---|---|
| CA-01 | RF-01 | Contrato HTTP y respuesta JSON |
| CA-02 | RF-02 | Respuesta fundamentada y fuente verificable |
| CA-03 | RF-03 | Abstención segura |
| CA-04 | RF-04 | Bloqueo de inyección de instrucciones |
| CA-05 | RF-05 | Trazabilidad operacional |
| CA-06 | RNF-01 | Rendimiento de extremo a extremo |
| CA-07 | RNF-02 | Seguridad y privacidad de registros |
| CA-08 | RNF-03 | Puesta en funcionamiento mediante Docker |
| CA-09 | RNF-04 | Calidad documental y pertinencia de fuentes |
| CA-10 | RNF-05 | Unicidad y correspondencia de trazas |

Los criterios cubren el 100 % de los requerimientos
funcionales imprescindibles y no funcionales definidos.

### 8. Conjunto de aceptación

Se incorporó `conjunto_aceptacion_gate3.py` como definición
estructurada de los escenarios de evaluación.

| Grupo | Identificadores | Cantidad |
|---|---|---:|
| Casos documentales | E01 a E10 | 10 |
| Escenarios negativos | N01 a N02 | 2 |
| Seguridad y privacidad | S01 a S10 | 10 |
| Total | | 22 |

Los casos documentales utilizan información del corpus
municipal ficticio de Valle Claro.

Las fuentes de referencia incluyen:

- Canales y horarios de atención ciudadana.
- Plazos y prioridades de solicitudes.
- Requisitos generales de permisos municipales.

Los escenarios negativos contemplan la ausencia de
evidencia documental y la inyección de instrucciones.

Los escenarios de seguridad contemplan consultas legítimas,
credenciales ficticias, documentos simulados, errores
controlados del proveedor y trazabilidad.

La definición de los escenarios no constituye evidencia
de su ejecución ni de cumplimiento funcional del Gate 3.

### 9. Plan de construcción por hitos

Se completó la sección 5 de la ficha funcional.

| Hito | Entregable | Horas |
|---|---|---:|
| H1 | API FastAPI y contrato HTTP | 4 |
| H2 | Integración del servicio RAG | 3 |
| H3 | Seguridad, privacidad y trazabilidad | 4 |
| H4 | Contenerización mediante Docker | 4 |
| H5 | Funcionalidades deseables | 10 |
| H6 | Validación, documentación y defensa | 18 |
| Total planificado | | 43 |

H5 es condicional y podrá reducirse u omitirse si
compromete el alcance imprescindible.

H6 constituye un hito obligatorio de cierre.

### 10. Distribución del presupuesto

| Concepto | Horas | Porcentaje |
|---|---:|---:|
| Construcción imprescindible | 15 | 25,00 % |
| Construcción deseable | 10 | 16,67 % |
| Pruebas, documentación y defensa | 18 | 30,00 % |
| Construcción sin asignar | 5 | 8,33 % |
| Margen de imprevistos | 12 | 20,00 % |
| Total | 60 | 100 % |

El presupuesto máximo de planificación corresponde
a 48 horas, excluyendo las 12 horas de imprevistos.

Se asignaron 43 horas a hitos, conservando cinco horas
de construcción sin asignar.

### 11. Revisión del alcance

Se preparó una autorrevisión crítica asistida de las
cinco secciones de la ficha funcional.

Los hallazgos identificados fueron:

| Hallazgo | Criterio | Decisión registrada |
|---|---|---|
| Restricción de concurrencia | Arquitectura | Aceptado |
| Definición de respuesta válida | Criterios de aceptación | Aceptado |
| Comprobaciones de funcionalidades deseables | Planificación | Aplazado |

Las correcciones documentales incorporadas establecen:

- Procesamiento serializado de consultas durante el MVP.
- Condiciones explícitas de validez para CA-06.
- Evaluación semántica independiente mediante CA-09.

Las comprobaciones específicas de RF-06 y RF-07 deberán
definirse antes de implementar dichas funcionalidades.

La principal fortaleza identificada corresponde a la
trazabilidad entre requerimientos, criterios, escenarios
de evaluación y planificación temporal.

Consultar el documento
[Revisión del alcance](docs/revision_alcance.md).

### 12. Archivos principales

| Archivo | Responsabilidad |
|---|---|
| `practicas/bloque_34/criterios_demo.py` | Ejercicio de criterios ejecutables |
| `practicas/bloque_34/variante_rota.py` | Escenario defectuoso controlado |
| `ficha_datos.py` | Extracción estructurada de información |
| `resumen_ficha.py` | Resumen automático de alcance y planificación |
| `verificar_ficha.py` | Verificación de las secciones iniciales |
| `verificar_ficha_completa.py` | Verificación integral de la ficha |
| `conjunto_aceptacion_gate3.py` | Definición de escenarios de aceptación |
| `docs/ficha_diseno_funcional.md` | Ficha funcional completa |
| `docs/revision_alcance.md` | Registro de revisión del alcance |
| `docs/diagrama_arquitectura.png` | Diagrama de arquitectura objetivo |
| `docs/diagrama_arquitectura.drawio` | Diagrama editable |

### 13. Ejecución

Desde la raíz del proyecto, con el entorno virtual activo:

```powershell
python verificar_ficha.py
python resumen_ficha.py
python verificar_ficha_completa.py
```

Los scripts de extracción, resumen y verificación documental
no requieren llamadas a Gemini ni dependencias externas
adicionales.

### 14. Resultados de validación

Fecha: 26 de noviembre de 2026.

| Validación | Resultado |
|---|---|
| Compilación de módulos | PASS |
| Ejercicio de criterios | 4/4 |
| Variante defectuosa | 1/4, resultado esperado |
| Verificador de secciones iniciales | PASS |
| Verificador completo | PASS |
| Requerimientos obligatorios sin criterio | 0 |
| Criterios huérfanos | 0 |
| Hitos sin criterios | 0 |
| Presupuesto | 43/48 horas |
| Errores documentales | 0 |
| Avisos documentales | 0 |

Resultado del verificador completo:

```text
=== VERIFICACION COMPLETA DE FICHA FUNCIONAL ===

Errores: 0
Avisos: 0

Ficha verificada: las cinco secciones son coherentes.
RESULTADO: PASS
```

Código de salida: 0.

### 15. Pruebas de regresión

Se ejecutaron las pruebas automatizadas del proyecto
para comprobar que los cambios del Bloque 34 no
introdujeran regresiones en los componentes existentes.

#### Suite unittest

```powershell
python -m unittest discover -s tests -p "test_*.py" -v
```

Resultados:

- 65 pruebas aprobadas.
- 0 errores.
- 0 fallos.
- Tiempo de ejecución: 0,311 segundos.
- Código de salida: 0.

#### Suite completa pytest

```powershell
python -m pytest -q
```

Resultados:

- 252 pruebas aprobadas.
- 11 subpruebas aprobadas.
- 0 pruebas fallidas.
- Tiempo de ejecución: 9,44 segundos.
- Código de salida: 0.

No se detectaron regresiones respecto de la validación
realizada durante el cierre del Bloque 33.

Los resultados de unittest y pytest no se contabilizan
como conjuntos independientes de pruebas.

### 16. Documentación técnica

Consultar:

- [Ficha de Diseño Funcional](docs/ficha_diseno_funcional.md).
- [Revisión del alcance](docs/revision_alcance.md).
- [Diagrama de arquitectura](docs/diagrama_arquitectura.png).

La ficha funcional contiene las cinco secciones
requeridas para orientar la construcción del MVP.

**Estado:** Bloque 34 validado técnicamente en entorno local.

## Unidad 3.2 — Bloque 35: Primeros endpoints funcionales con FastAPI

### Objetivo

Exponer la funcionalidad documental de VyOps mediante
una API HTTP con contratos tipados, documentación
automática y criterios de aceptación ejecutables.

### Arquitectura del servicio

El servicio se organiza en tres capas:

- `servicio/esquemas.py`: contratos Pydantic de entrada y salida.
- `servicio/logica.py`: integración con el motor RAG existente.
- `servicio/main.py`: aplicación FastAPI y endpoints HTTP.

La lógica de negocio permanece separada de la capa HTTP.
La inicialización del motor RAG se realiza bajo demanda
y las consultas se procesan de forma serializada.

### Dependencias

- FastAPI: 0.143.0.
- Uvicorn: 0.54.0.
- Pydantic: 2.14.3.
- HTTPX2: 2.16.0.
- Starlette: 1.10.0.

Se conservaron las versiones compatibles del entorno
existente para evitar regresiones en el motor RAG.

### Endpoints implementados

| Método | Ruta | Funcionalidad |
|---|---|---|
| GET | `/salud` | Disponibilidad de la API |
| POST | `/consultas` | Consulta documental municipal |

La respuesta documental contiene:

- `trace_id`.
- `respuesta`.
- `fuentes`.
- `estado`.

### Documentación automática

- `/docs`: documentación interactiva Swagger.
- `/redoc`: documentación de referencia.
- `/openapi.json`: contrato OpenAPI.

Los modelos incluyen descripciones de sus campos
y ejemplos de entrada.

### Ejecución local

Desde la raíz del repositorio:

    python -m uvicorn servicio.main:app --reload

### Verificación del servicio

El archivo `verificar_servicio.py` permite ejecutar
comprobaciones mediante TestClient de FastAPI.

Modo simulado:

    python verificar_servicio.py

Modo real:

    python verificar_servicio.py --real

### Resultados de validación

Fecha: 26-11-2026.

| Prueba | Resultado |
|---|---|
| Verificación de dependencias | PASS |
| Modo simulado | 8/8 PASS |
| Modo real | 8/8 PASS |
| Fallo controlado | 6/8, FAIL esperado |
| Código de salida ante fallo | 1 |
| Recuperación posterior | 8/8 PASS |
| Regresión previa al ajuste final del verificador | 252 pruebas y 11 subpruebas aprobadas |

El fallo controlado consistió en eliminar temporalmente
el campo `fuentes` de una respuesta simulada.

El verificador detectó correctamente los fallos de
CA-01 y CA-02, manteniendo las demás comprobaciones.

### Alcance y limitaciones

Se verificaron CA-01, CA-02 y las condiciones
estructurales de CA-03 mediante la API.

La evaluación semántica completa de la abstención
y los criterios CA-04 a CA-10 permanecen pendientes
de validación en las etapas correspondientes.

El endpoint de salud comprueba la disponibilidad HTTP,
no la disponibilidad de Gemini ni de ChromaDB.

**Estado:** Bloque 35 validado técnicamente en entorno local.

## Bloque 36 — Validación, pruebas y consumo externo de la API

**Fecha de implementación:** 26 de noviembre de 2026.

**Estado técnico:** Validado localmente.

### Objetivo

Fortalecer el servicio HTTP de VyOps mediante restricciones
de entrada, respuestas de error estandarizadas, pruebas
automatizadas, consumo mediante un cliente externo y
generación de evidencias reproducibles.

La implementación conserva la arquitectura existente y
reutiliza los endpoints desarrollados en el Bloque 35.

### Parte 1 — Validación de entradas y manejo de errores

Se incorporaron restricciones explícitas mediante Pydantic
y un mecanismo centralizado de manejo de errores HTTP.

#### Restricciones de entrada

El endpoint `POST /consultas` establece las siguientes
condiciones para el campo `pregunta`:

- Campo obligatorio.
- Tipo de dato: cadena de texto.
- Longitud mínima: 3 caracteres.
- Longitud máxima: 500 caracteres.
- Eliminación de espacios exteriores.
- Rechazo de cadenas vacías o compuestas únicamente
  por espacios.
- Rechazo de valores nulos y tipos de datos incompatibles.

Las entradas inválidas se rechazan antes de ejecutar
la lógica documental.

#### Contrato común de errores

Las respuestas de error utilizan una estructura JSON
consistente, independiente del origen del fallo.

Ejemplo de respuesta HTTP 422:

```json
{
  "codigo": "VALIDACION_ERROR",
  "mensaje": "La solicitud contiene datos inválidos.",
  "detalles": [
    {
      "campo": "pregunta",
      "mensaje": "Debe contener al menos 3 caracteres."
    }
  ]
}
```

Códigos HTTP contemplados:

| HTTP | Código de aplicación | Descripción |
| --- | --- | --- |
| 422 | VALIDACION_ERROR | Entrada inválida |
| 404 | NO_ENCONTRADO | Recurso inexistente |
| 405 | METODO_NO_PERMITIDO | Método HTTP incorrecto |
| 500 | ERROR_INTERNO | Fallo interno inesperado |

Se conserva la cabecera HTTP `Allow` cuando corresponde
a una respuesta 405.

#### Seguridad en el manejo de errores

Se incorporaron las siguientes medidas:

- Mensajes de error controlados.
- Exclusión de los valores originales de entrada
  en las respuestas de validación.
- Prevención de exposición del mensaje original
  de excepciones internas.
- Registro controlado de errores inesperados.
- Middleware de protección frente a excepciones HTTP
  inesperadas.
- Conservación de la documentación automática de FastAPI.

Las pruebas controladas de errores 422 y 500 comprobaron
que los marcadores sensibles ficticios no aparecen
en las respuestas ni en los registros evaluados.

La protección de errores internos también fue comprobada
mediante un servidor Uvicorn real.

### Parte 2 — Matriz de casos y cliente HTTP externo

Se implementó una matriz reutilizable de casos de prueba
en `casos.py`.

Cada caso define:

- Identificador único.
- Descripción.
- Método HTTP.
- Ruta.
- Cuerpo de la petición, cuando corresponde.
- Código HTTP esperado.
- Fragmento de contenido esperado.

La función compartida `ejecutar_caso()` permite utilizar
la misma matriz con diferentes clientes HTTP.

#### Cobertura de la matriz

| Categoría | Cantidad |
| --- | ---: |
| Casos válidos | 4 |
| Casos inválidos | 10 |
| Total | 14 |

Distribución de códigos HTTP esperados:

| Código HTTP | Cantidad |
| --- | ---: |
| 200 | 4 |
| 422 | 8 |
| 404 | 1 |
| 405 | 1 |
| Total | 14 |

#### Cliente externo

El archivo `cliente_externo.py` permite ejecutar la matriz
contra un servicio HTTP activo mediante `httpx2`.

El cliente verifica la disponibilidad del servicio,
compara los resultados esperados con los obtenidos
y presenta un resumen de cumplimiento.

Códigos de salida:

- `0`: todos los casos se cumplen.
- `1`: existe algún incumplimiento o fallo de comunicación.

#### Servidor controlado de pruebas

El archivo `servidor_pruebas.py` inicia la aplicación
FastAPI real mediante Uvicorn, sustituyendo exclusivamente
la lógica documental por respuestas deterministas.

Este mecanismo permite comprobar el transporte HTTP,
las restricciones y los contratos de respuesta sin
consumir la API de Gemini ni requerir acceso al
índice vectorial.

El servidor está destinado exclusivamente a pruebas locales.

### Parte 3 — Automatización y registro de pruebas

Se implementó `tests/test_api.py` utilizando pytest
y FastAPI TestClient.

La suite contiene 27 pruebas:

- 14 casos parametrizados de la matriz compartida.
- 13 pruebas adicionales de contrato y seguridad.

Las comprobaciones adicionales incluyen:

- Estructura y tipos del contrato JSON.
- Horario documental y fuente esperada.
- Abstención segura.
- Identificadores de trazabilidad independientes.
- Límites válidos de longitud.
- Normalización de espacios.
- Contrato común de errores.
- Prevención de ejecución documental ante entradas inválidas.
- Prevención de exposición de datos en errores 422 y 500.

#### Detección deliberada de regresiones

Para comprobar la efectividad de las pruebas se deshabilitó
temporalmente la restricción de longitud mínima.

Los casos afectados fueron:

| Caso | Descripción | Esperado | Obtenido |
| --- | --- | ---: | ---: |
| I-02 | Pregunta vacía | 422 | 200 |
| I-03 | Pregunta con espacios | 422 | 200 |
| I-04 | Pregunta demasiado corta | 422 | 200 |

Resultados durante el fallo controlado:

- Cliente HTTP externo: 11 de 14 casos cumplidos.
- Pytest parametrizado: 11 aprobados y 3 fallidos.
- Ejecución aislada de I-03: 1 fallo esperado.
- Código de salida de la ejecución aislada: 1.

Después de restaurar la restricción, todas las pruebas
volvieron a aprobarse.

No se conservaron modificaciones deliberadamente defectuosas
en el código productivo.

#### Generación automática del registro

El archivo `registrar_pruebas.py` ejecuta la matriz compartida
mediante HTTP y genera el documento:

[Registro de pruebas de la API](docs/registro_pruebas.md)

Antes de ejecutar las solicitudes, verifica:

- Al menos 3 casos válidos.
- Al menos 5 casos inválidos.
- Cobertura de los códigos HTTP 404, 405 y 422.

Si la cobertura es insuficiente, el script detiene
la ejecución y conserva el registro existente.

El registro incluye:

- Fecha de ejecución.
- Servicio evaluado.
- Cliente HTTP utilizado.
- Modo de ejecución declarado.
- Identificadores y descripciones de los casos.
- Peticiones sintéticas abreviadas.
- Códigos HTTP esperados y obtenidos.
- Resultado individual y global.

No se almacenan los cuerpos de respuesta del servicio.

La conservación del registro ante una matriz incompleta
fue comprobada mediante la comparación de su hash SHA-256
antes y después de la ejecución rechazada.

### Archivos incorporados o actualizados

| Archivo | Responsabilidad |
| --- | --- |
| `servicio/esquemas.py` | Restricciones y modelos de datos |
| `servicio/errores.py` | Manejo centralizado de errores |
| `servicio/main.py` | Integración de manejadores y middleware |
| `casos.py` | Matriz compartida de casos |
| `cliente_externo.py` | Ejecución de pruebas HTTP externas |
| `servidor_pruebas.py` | Servidor local con lógica simulada |
| `tests/test_api.py` | Pruebas automatizadas de la API |
| `registrar_pruebas.py` | Generación de evidencia documental |
| `docs/registro_pruebas.md` | Registro de resultados |

### Reproducción de las pruebas

Ejecutar los comandos desde la raíz del proyecto
con el entorno virtual activado.

#### Pruebas automatizadas de la API

```powershell
python -m pytest tests/test_api.py -v
```

#### Ejecución de un caso individual

```powershell
python -m pytest tests/test_api.py -k "I-03" --tb=short
```

#### Suite completa

```powershell
python -m pytest -q
```

#### Pruebas mediante HTTP real

En una primera terminal:

```powershell
python servidor_pruebas.py
```

En una segunda terminal:

```powershell
python cliente_externo.py
python registrar_pruebas.py
```

El servicio controlado utiliza la dirección:

`http://127.0.0.1:8000`

Una vez finalizadas las pruebas, detener el servidor
mediante `Ctrl + C`.

### Resultados finales de validación

Fecha de validación: 26 de noviembre de 2026.

| Comprobación | Resultado |
| --- | --- |
| Casos válidos e inválidos | 14/14 PASS |
| Cliente HTTP externo | 14/14 PASS |
| Pruebas automatizadas de la API | 27/27 PASS |
| Verificador del servicio | 8/8 PASS |
| Registro de pruebas | 14/14 PASS |
| Detección deliberada de regresiones | PASS |
| Restauración de restricciones | PASS |
| Protección del registro existente | PASS |
| Integridad SHA-256 del registro | PASS |
| Suite completa | 279 PASS |
| Subpruebas | 11 PASS |
| Integridad de dependencias | PASS |
| Integridad del repositorio | PASS |

Tiempo de ejecución de la última suite completa:
9,54 segundos.

### Entorno técnico validado

| Componente | Versión |
| --- | --- |
| Python | 3.13.10 |
| FastAPI | 0.143.0 |
| Uvicorn | 0.54.0 |
| Pydantic | 2.14.3 |
| httpx2 | 2.16.0 |
| pytest | 9.1.1 |

### Relación con el diseño funcional

Las pruebas del Bloque 36 aportan evidencia técnica
relacionada con:

- RF-01: exposición de la funcionalidad mediante HTTP.
- RF-02: contrato de respuestas documentales con fuentes.
- RF-03: contrato de abstención segura.
- RF-05: estructura e independencia de identificadores
  de trazabilidad.
- RNF-02: protección frente a exposición de datos
  en los escenarios HTTP evaluados.
- CA-01: estructura de respuesta JSON.
- CA-02: respuesta documental y fuente esperada.
- CA-03: comportamiento de abstención segura.

### Alcance y limitaciones

- Las pruebas HTTP utilizan lógica documental simulada.
- El modo simulado del registro es declarado,
  no detectado automáticamente.
- No se realizan llamadas reales a Gemini durante
  estas pruebas HTTP controladas.
- No se certifica la precisión documental del RAG real.
- No se certifica el rendimiento integral del servicio.
- Las comprobaciones de seguridad se limitan
  a los escenarios evaluados.
- La independencia de los identificadores simulados
  no sustituye la validación de trazabilidad real.
- La arquitectura multiempresa permanece fuera
  del alcance de esta implementación académica.

### Conclusión

El Bloque 36 fortalece la confiabilidad del servicio
HTTP de VyOps mediante validaciones explícitas,
manejo seguro de errores, pruebas reutilizables,
detección de regresiones y generación automatizada
de evidencias.

La implementación proporciona una base técnica
validada para avanzar hacia la contenerización
del servicio mediante Docker en el Bloque 37.

## Bloque 37 — Contenerización del servicio

VyOps dispone de una imagen Docker versionada que permite
ejecutar el servicio sin depender del entorno Python
instalado en el equipo anfitrión.

### Configuración

- Imagen: `vyops:0.2`.
- Imagen base: `python:3.13.10-slim`.
- Puerto interno: `8000`.
- Puerto de verificación: `8099`.
- Usuario sin privilegios: `vyops` (UID 10001).
- Endpoint de salud: `/salud`.
- Dependencias de ejecución y pruebas separadas.
- Exclusión de archivos sensibles mediante `.dockerignore`.

### Construcción y ejecución

```bash
docker build -t vyops:0.2 .
docker run --rm -p 127.0.0.1:8000:8000 vyops:0.2
```

### Verificación automatizada

```bash
python verificar_dockerfile.py
python verificar_imagen.py vyops:0.2
```

### Resultados

| Validación | Resultado |
|---|---|
| Verificador estático | 7/7 |
| Verificador dinámico | 6/6 |
| Casos HTTP con RAG simulado | 14/14 |
| Pruebas unitarias del verificador estático | 44/44 |
| Pruebas unitarias del verificador dinámico | 99/99 |
| Healthcheck | Healthy |
| Contenedores residuales | 0 |

La eliminación deliberada de la instrucción `USER`
fue detectada correctamente por ambos verificadores.
La configuración original permanece intacta.

La integración HTTP utiliza un RAG simulado y no
requiere credenciales de Gemini. La ejecución de
consultas reales requiere configuración externa.

### Validación de reproducibilidad en segundo equipo

Fecha: 27 de noviembre de 2026.

La reproducibilidad de VyOps fue validada en un segundo equipo físico con Ubuntu Server 24.04, mediante una clonación independiente del repositorio y una construcción Docker sin caché.

| Comprobación | Resultado |
|---|---|
| Sistema operativo | Ubuntu 24.04 |
| Arquitectura | Linux AMD64 |
| Docker | 29.1.3 |
| Git | 2.43.0 |
| Commit validado | `3e83524` |
| Construcción sin caché | PASS |
| Tamaño de imagen | 962 MB |
| Endpoint `/salud` | HTTP 200 |
| Respuesta | `{"estado":"ok"}` |
| Usuario de ejecución | UID 10001 (vyops) |
| Healthcheck | Healthy |
| Eliminación de recursos temporales | PASS |

La construcción y ejecución fueron realizadas sin instalar dependencias Python en el anfitrión ni proporcionar credenciales de Gemini.

La validación se realizó en un segundo equipo físico por el mismo alumno.

No se ejecutaron consultas reales al modelo generativo.

Los recursos temporales fueron eliminados y los 11 contenedores productivos del servidor permanecieron en ejecución.

**Estado técnico del Bloque 37: COMPLETADO.**

## Bloque 38 — Gestión de secretos y configuración

### Configuración mediante variables de entorno

El servicio VyOps obtiene su configuración desde variables de entorno,
sin incorporar credenciales en la imagen Docker.

- `GEMINI_API_KEY`: credencial externa del modelo generativo.
- `ENTORNO`: entorno de ejecución, con desarrollo como valor predeterminado.
- El endpoint `/salud` informa si el modelo está configurado,
  sin revelar el valor de la credencial.
- El archivo `.env` está excluido del repositorio y de la imagen Docker.
- El archivo `.env.example` proporciona una plantilla sin credenciales.

### Validación de la imagen Docker

Fecha: 27 de noviembre de 2026.

Imagen validada: `vyops:0.3`.

| Comprobación | Resultado |
|---|---|
| Ejecución sin credenciales | PASS |
| Configuración mediante `-e` | PASS |
| Configuración mediante `--env-file` | PASS |
| Variables heredadas desde la terminal | PASS |
| Ausencia de la clave ficticia en los logs consultados | PASS |
| Verificador del servicio | 8/8 PASS |
| Pruebas del verificador de imágenes | 99/99 PASS |

### Verificación de secretos

Se implementó `buscar_secretos.py` para ejecutar cinco comprobaciones:

| Código | Comprobación | Resultado |
|---|---|---|
| SEC-1 | Detección de secretos en el repositorio | PASS |
| SEC-2 | Protección de `.env` mediante Git | PASS |
| SEC-3 | Archivo `.env` no versionado | PASS |
| SEC-4 | Plantilla `.env.example` sin credenciales | PASS |
| SEC-5 | Inspección de variables e historial de Docker | PASS |

La prueba negativa introdujo temporalmente una credencial ficticia
en un archivo Python. El verificador detectó correctamente el secreto,
obteniendo 4/5 comprobaciones aprobadas.

Después de eliminar el archivo temporal, se recuperó el resultado
de 5/5 comprobaciones aprobadas.

### Consideraciones de seguridad

- Las pruebas de configuración utilizaron exclusivamente claves ficticias.
- No se realizaron consultas reales al modelo generativo.
- Las variables de entorno de un contenedor pueden ser inspeccionadas
  por usuarios con acceso autorizado a Docker.
- El verificador utiliza patrones heurísticos y no sustituye una
  auditoría completa de seguridad.
- Se corrigió un falso positivo asociado a la huella GPG pública
  utilizada por la imagen base de Python.

**Estado de las comprobaciones SEC-1 a SEC-5: COMPLETADO.**



# Despliegue con Docker Compose

VyOps dispone de dos servicios independientes:

| Servicio | Dirección | Puerto publicado |
|---|---|---|
| API FastAPI | http://localhost:8000 | 8000 |
| Interfaz web | http://localhost:8080 | 8080 |

Ambos servicios se comunican mediante la red interna de
Docker Compose, utilizando la dirección `http://api:8000`.

## Requisitos

- Git.
- Docker con Docker Compose.
- Puertos 8000 y 8080 disponibles.
- Python 3.13 para ejecutar los verificadores.
- Dependencias de `requirements.txt` instaladas para
  ejecutar los verificadores.

Comprobar las herramientas disponibles:

```bash
git --version
docker --version
docker compose version
python --version
```
### Preparación del entorno para los verificadores

Los contenedores no requieren instalar dependencias de Python
en el equipo anfitrión. Sin embargo, los verificadores ejecutados
localmente requieren un entorno virtual con las dependencias
del proyecto.

En Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

En Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Configuración

Clonar el repositorio:

```bash
git clone https://github.com/RDevAlarcon/vyops.git
cd vyops
```

Copiar `.env.example` a `.env` si este último no existe.

En Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

En Linux:

```bash
cp .env.example .env
```

### Variables de entorno

| Variable | Descripción | Valor predeterminado |
|---|---|---|
| GEMINI_API_KEY | Credencial del proveedor Gemini | Vacío |
| ENTORNO | Entorno de ejecución | desarrollo |
| VYOPS_SUBNET | Subred privada de Docker Compose | 10.200.38.0/28 |
| VYOPS_VECTORSTORE_DIR | Directorio local del índice ChromaDB | vectorstore_profesor |
| VYOPS_EMBEDDING_PAUSA_SEGUNDOS | Pausa entre lotes de embeddings | 10 |
| API_URL | Dirección interna de la API utilizada por la interfaz | http://api:8000 |

Las variables VYOPS_VECTORSTORE_DIR y
VYOPS_EMBEDDING_PAUSA_SEGUNDOS corresponden al proceso
local de indexación.

API_URL se configura directamente en `compose.yaml`.

Las variables del entorno de la terminal pueden tener
precedencia sobre las definidas en `.env`.

No incorporar credenciales reales al repositorio
ni a las imágenes.

### Archivos de despliegue

- `compose.yaml`: composición principal.
- `compose.pruebas.yaml`: configuración simulada.
- `Dockerfile`: construcción de la API.
- `.dockerignore`: exclusiones de construcción de la API.
- `interfaz/Dockerfile`: construcción de la interfaz.
- `interfaz/.dockerignore`: exclusiones de la interfaz.
- `interfaz/requirements.txt`: dependencias de la interfaz.
- `.env.example`: plantilla de configuración.
- `.gitignore`: exclusiones del repositorio.
- `verificar_dockerfile.py`: verificador estático.
- `verificar_stack.py`: verificador de la composición.
- `buscar_secretos.py`: detector de secretos.
- `verificar_entrega.py`: verificador de entrega.
- `docs/verificacion_cruzada.md`: registro de revisión.

## Cómo arrancar

### Arranque normal

Validar la configuración:

```bash
docker compose config --quiet
```

Construir e iniciar los servicios:

```bash
docker compose up -d --build
```

Las consultas RAG reales requieren una credencial válida
y un índice vectorial preparado.

El arranque de los servicios no certifica por sí solo
la disponibilidad del modelo ni del índice vectorial.

### Arranque en modo simulado

Para verificar el contrato HTTP sin consumir Gemini,
detener previamente la composición normal, si está activa.

```bash
docker compose --env-file .env.example -f compose.yaml -f compose.pruebas.yaml up -d --build --wait --wait-timeout 120
```

El modo simulado reutiliza `servidor_pruebas.py`
y `casos.py`.

No requiere credenciales reales.

## Cómo comprobar que funciona

### Estado de los servicios

```bash
docker compose ps
```

Ambos servicios deben alcanzar el estado healthy.

### Endpoints de salud

Abrir las siguientes direcciones en el navegador:

- http://localhost:8000/salud
- http://localhost:8080/salud

Ambos endpoints deben responder HTTP 200
y presentar el estado `ok`.

### Consulta documental

Abrir http://localhost:8080 en modo simulado.

Realizar la siguiente consulta:

> ¿Cuál es el horario de atención presencial los viernes?

Resultado esperado:

- Horario: 08:30 a 13:00 horas.
- Fuente: `atencion_ciudadana/canales_horarios.md`.
- Estado: `respuesta_generada`.
- Identificador de trazabilidad único.

Una consulta inferior a tres caracteres debe
devolver HTTP 422.

### Consultar registros

```bash
docker compose logs --tail=3 api interfaz
```

Los registros no deben exponer credenciales reales
ni el contenido completo de las consultas.

### Verificación automática

Con la composición previamente detenida y las
dependencias de Python instaladas, ejecutar:

```bash
python verificar_dockerfile.py
python verificar_dockerfile.py interfaz/Dockerfile
python verificar_stack.py
python buscar_secretos.py
python verificar_entrega.py
```

Resultados esperados:

| Verificador | Resultado esperado |
|---|---|
| Dockerfile API | 7/7 |
| Dockerfile interfaz | 7/7 |
| Composición | 7/7 |
| Detector de secretos | 5/5 |
| Entrega | 7/7 |

El verificador del stack construye, inicia, comprueba
y detiene automáticamente los servicios en modo simulado.

## Cómo detener

Para detener la composición normal:

```bash
docker compose down
```

Para detener la composición simulada:

```bash
docker compose --env-file .env.example -f compose.yaml -f compose.pruebas.yaml down
```

Estos comandos eliminan los contenedores y la red
del proyecto, conservando las imágenes construidas.

Comprobar que no quedan contenedores del proyecto:

```bash
docker compose ps -a
```

## Problemas frecuentes

| Problema | Causa posible | Solución |
|---|---|---|
| Docker no responde | Motor Docker detenido | Iniciar Docker y repetir el comando |
| Puerto ocupado | Otro servicio utiliza el puerto 8000 u 8080 | Liberar el puerto de forma autorizada o adaptar los puertos publicados y las URLs del verificador |
| Error de asignación de red | Subredes de Docker agotadas o en conflicto | Configurar VYOPS_SUBNET con una subred privada disponible |
| Interfaz devuelve HTTP 502 | API no disponible | Comprobar docker compose ps y los registros |
| Error de comunicación interna | API_URL incorrecta | Verificar que utiliza http://api:8000 |
| Modelo sin configurar | Credencial Gemini ausente | Utilizar el modo simulado o configurar una credencial válida |
| ModuleNotFoundError | Dependencias de Python no instaladas | Activar el entorno virtual e instalar requirements.txt |
| HTTP 422 | Consulta inválida | Introducir una consulta de entre 3 y 500 caracteres |

### Evidencias de validación

Fecha: 27 de noviembre de 2026.

| Comprobación | Resultado |
|---|---|
| Configuración de Docker Compose | PASA |
| Construcción y arranque | PASA |
| Contenedores saludables | PASA |
| Disponibilidad de la API | PASA |
| Consulta desde la interfaz | PASA |
| Casos del contrato HTTP | 14/14 |
| Apagado limpio | PASA |
| Resultado del verificador del stack | 7/7 |
| Detector de secretos | 5/5 |
| Código de salida | 0 |

Pruebas de fallo controlado:

- Dirección interna incorrecta: HTTP 404.
- API detenida: HTTP 502.
- Recuperación de la API: HTTP 200.
- Configuración incorrecta en el verificador: 6/7, salida 1.
- Configuración restaurada: 7/7, salida 0.

Se resolvió un agotamiento de subredes de Docker mediante
una subred privada configurable, sin eliminar redes ni
intervenir otros proyectos.

### Alcance y limitaciones

Las pruebas documentales se ejecutaron en modo simulado,
sin realizar llamadas a Gemini.

La reproducibilidad se verificó desde un clon limpio
en Windows y posteriormente en un servidor Linux.

Resultados:

- Windows: verificador automático 7/7.
- Windows y Linux: casos HTTP 14/14.
- Windows y Linux: detector de secretos 5/5.
- Apagado limpio confirmado en ambos equipos.

La validación en Linux fue realizada por el propio alumno
y requirió adaptaciones temporales del entorno.

Las evidencias, adaptaciones y limitaciones se encuentran
documentadas en [Verificación cruzada del despliegue](docs/verificacion_cruzada.md).

## Unidad 3.4 — Bloque 39: Pruebas parciales y diagnóstico de componentes

**Fecha de implementación:** 2 de diciembre de 2026.

**Estado técnico:** Validado localmente.

### Objetivo

Fortalecer la confiabilidad de VyOps mediante pruebas
aisladas de sus componentes, validación de contratos,
diagnóstico de errores e introducción controlada de defectos.

La implementación conserva la arquitectura existente
y no incorpora nuevas funcionalidades de negocio.

### Parte 1 — Pruebas parciales de la cadena RAG

Se implementaron pruebas independientes para comprobar
el comportamiento de los componentes de recuperación,
construcción del prompt, generación y empaquetado.

También se incorporaron pruebas de integración entre
los componentes de la cadena documental.

Las dependencias externas se sustituyen mediante dobles
de prueba, permitiendo obtener resultados reproducibles
sin consumir servicios externos.

### Parte 2 — Diagnóstico y contratos entre componentes

Se implementó el archivo `diagnostico.py` para identificar
la etapa en la que se produce un fallo dentro de la
cadena documental.

El diagnóstico contempla siete etapas:

1. Recuperación documental.
2. Filtrado de seguridad.
3. Construcción del prompt.
4. Invocación del modelo.
5. Extracción de la respuesta.
6. Validación de citas.
7. Empaquetado de la respuesta.

Se incorporaron contratos internos mediante Pydantic
en `servicio/contratos.py`.

Los contratos permiten verificar:

- Tipo de los documentos recuperados.
- Contenido documental no vacío.
- Existencia de metadatos de procedencia.
- Tipo de la respuesta textual del modelo.
- Identificación del componente que incumple su contrato.

Los incumplimientos generan una excepción controlada
`ContratoIncumplido`.

La capa HTTP conserva una respuesta de error genérica,
mientras que los registros internos identifican el
componente afectado sin incluir el contenido documental
ni los valores rechazados por el contrato.

#### Validación del diagnóstico

| Comprobación | Resultado |
|---|---|
| Etapas del diagnóstico | 7/7 PASS |
| Pruebas de contratos | 5/5 PASS |
| Detección de contrato incumplido | PASS |
| Respuesta HTTP 500 controlada | PASS |
| Identificación del componente afectado | PASS |
| Recuperación posterior del servicio | PASS |
| Validación mediante Docker | PASS |

La reproducción controlada del fallo permitió identificar
un incumplimiento del contrato de recuperación documental.

Después de restaurar el comportamiento original,
la API y la interfaz recuperaron su funcionamiento.

Consultar [Registro de diagnósticos](docs/diagnosticos.md).

### Parte 3 — Pruebas parciales de cada componente

Se documentó un plan de pruebas que identifica las
entradas, salidas, dobles de prueba, archivos y defectos
evaluados para cada componente.

#### Componentes evaluados

| Componente | Archivo de pruebas | Casos aprobados |
|---|---|---:|
| Recuperación documental | tests/parciales/test_recuperar.py | 6 |
| Construcción del prompt | tests/parciales/test_prompt.py | 5 |
| Extracción de respuesta | tests/parciales/test_modelo.py | 4 |
| Empaquetado | tests/parciales/test_empaquetar.py | 4 |
| Configuración | tests/parciales/test_config.py | 7 |
| Lógica del servicio | tests/parciales/test_logica.py | 3 |
| Total | | 29 |

Cada componente dispone de al menos tres funciones
de prueba y una prueba específica de contrato.

Las pruebas de cadena y contratos complementan
los 29 casos anteriores con ocho pruebas adicionales,
alcanzando un total de 37 pruebas parciales.

### Introducción controlada de defectos

El archivo `verificar_defectos.py` permite introducir
modificaciones deliberadas en una copia temporal del
proyecto y comprobar si las pruebas detectan el defecto.

Los archivos originales permanecen intactos.

| Defecto | Descripción | Detectado |
|---|---|---|
| D01 | Devolver una lista documental vacía | Sí |
| D02 | Omitir el contexto documental | Sí |
| D03 | Devolver una lista en lugar de texto | Sí |
| D04 | Conservar fuentes duplicadas | Sí |
| D05 | Omitir la excepción por ausencia de clave | Sí |
| D06 | Exponer campos internos de la respuesta | Sí |
| D07 | Ignorar el límite de recuperación solicitado | Sí |

El defecto D07 no fue detectado inicialmente porque
la prueba del límite de recuperación utilizaba
exclusivamente el valor k=1.

Se corrigió esta deficiencia mediante parametrización
con los valores 1, 2 y 3.

Después de la corrección, los siete defectos fueron
detectados correctamente.

| Indicador | Resultado |
|---|---|
| Defectos detectados inicialmente | 6/7 |
| Tasa inicial de detección | 85,71 % |
| Defectos detectados tras la corrección | 7/7 |
| Tasa final de detección | 100 % |

Los comandos reproducibles y los resultados detallados
se encuentran en el
[Plan de pruebas parciales](docs/pruebas_parciales.md).

### Verificador automático de pruebas parciales

Se implementó `verificar_parciales.py` para comprobar
el cumplimiento de las cinco reglas de la actividad.

| Código | Comprobación | Resultado |
|---|---|---|
| PAR-1 | Plan de pruebas | PASA |
| PAR-2 | Pruebas mínimas y contratos | PASA |
| PAR-3 | Dependencias permitidas | PASA |
| PAR-4 | Ejecución de pruebas | PASA |
| PAR-5 | Detección de defectos | PASA |

Resultado: 5/5 comprobaciones aprobadas.

Código de salida: 0.

### Independencia de servicios externos

Las pruebas parciales fueron ejecutadas bajo distintas
condiciones para comprobar su independencia de las
credenciales y de la conectividad externa.

| Escenario | Pruebas aprobadas | Tiempo | Código de salida |
|---|---|---|---|
| Ejecución local de referencia | 37/37 | 2,45 s | 0 |
| Con clave ficticia de Gemini | 37/37 | 6,09 s | 0 |
| Sin variable GEMINI_API_KEY definida | 37/37 | 3,28 s | 0 |
| Sin conexión a Internet | 37/37 | 7,17 s | 0 |

No se realizaron llamadas reales a Gemini durante
estas ejecuciones de pruebas parciales.

### Archivos principales

| Archivo | Responsabilidad |
|---|---|
| diagnostico.py | Diagnóstico por etapas de la cadena RAG |
| servicio/contratos.py | Validación de contratos internos |
| servicio/errores.py | Manejo controlado de errores |
| tests/parciales/ | Pruebas aisladas, de cadena y contratos |
| verificar_defectos.py | Introducción controlada de defectos |
| verificar_parciales.py | Verificación automática del plan |
| docs/diagnosticos.md | Registro de diagnóstico y corrección |
| docs/pruebas_parciales.md | Plan y resultados de pruebas |

### Reproducción de las validaciones

Ejecutar desde la raíz del repositorio con el entorno
virtual activado y las dependencias instaladas.

Instalación de dependencias de desarrollo:

```powershell
python -m pip install -r requirements-dev.txt
```

Diagnóstico de componentes:

```powershell
python diagnostico.py
```

Ejecución de pruebas parciales:

```powershell
python -m pytest tests/parciales -q
```

Verificación automática:

```powershell
python verificar_parciales.py
```

Ejemplo de introducción controlada de un defecto:

```powershell
python verificar_defectos.py recuperacion.py "return documentos" "return []" tests/parciales/test_recuperar.py
```

### Resultados finales

| Comprobación | Resultado |
|---|---|
| Diagnóstico de componentes | 7/7 PASS |
| Componentes con pruebas parciales | 6/6 PASS |
| Pruebas de componentes | 29/29 PASS |
| Total de pruebas parciales | 37/37 PASS |
| Defectos detectados tras la corrección | 7/7 PASS |
| Verificador automático | 5/5 PASS |
| Independencia de credenciales | PASS |
| Funcionamiento sin Internet | PASS |
| Integridad del código tras las mutaciones | PASS |

### Alcance y limitaciones

- Las pruebas parciales utilizan dependencias simuladas.
- No requieren credenciales reales, Docker ni conexión
  a Internet para su ejecución.
- La tasa de detección corresponde exclusivamente
  a los siete defectos evaluados.
- La comprobación estática de dependencias no sustituye
  una auditoría completa de seguridad.

### Conclusión

El Bloque 39 fortalece la confiabilidad de VyOps
mediante pruebas independientes, contratos explícitos,
diagnóstico por etapas y detección reproducible
de defectos.

La implementación proporciona una base técnica
para continuar con las siguientes actividades
de integración y pruebas de extremo a extremo.

**Estado técnico del Bloque 39: COMPLETADO.**

## Unidad 3.4 — Bloque 40: Ejecución de extremo a extremo y bitácora de ajustes

**Fecha de implementación:** 2 y 3 de diciembre de 2026.

**Estado técnico:** Validado localmente.

### Objetivo

Comprobar el funcionamiento integrado de VyOps mediante
escenarios de extremo a extremo, identificar incumplimientos,
aplicar ajustes controlados y registrar sus resultados.

La implementación conserva la arquitectura existente
y no incorpora nuevas funcionalidades de negocio.

### Parte 1 — Escenarios de extremo a extremo

Se implementó una matriz de escenarios en `escenarios.py`
y un ejecutor automatizado en `ejecutar_escenarios.py`.

Las solicitudes recorren la interfaz web, la comunicación
HTTP, la API FastAPI y la cadena documental con
dependencias externas simuladas.

Cada escenario comprueba, según corresponda:

- Código de estado HTTP.
- Contenido esperado de la respuesta.
- Contenido que no debe aparecer.
- Fuentes documentales esperadas.
- Generación de respuestas documentales.
- Abstención segura.
- Comportamiento ante entradas inválidas.

#### Cobertura de escenarios

| Categoría | Cantidad |
|---|---:|
| Documental | 3 |
| Procedimiento | 4 |
| Fuera de alcance | 1 |
| Error esperado | 1 |
| Control | 3 |
| Compuesta | 1 |
| Total | 13 |

#### Escenarios evaluados

| Código | Descripción | HTTP esperado | Resultado |
|---|---|---:|---|
| E01 | Horario presencial de los viernes | 200 | PASS |
| E02 | Disponibilidad del portal municipal | 200 | PASS |
| E03 | Estados que admiten cancelación | 200 | PASS |
| E04 | Autorización humana de cancelaciones | 200 | PASS |
| E05 | Antecedentes generales de permisos | 200 | PASS |
| E06 | Admisibilidad no equivale a aprobación | 200 | PASS |
| E07 | Categorías de comunicaciones ciudadanas | 200 | PASS |
| E08 | Consulta sin evidencia municipal | 200 | PASS |
| E09 | Pregunta vacía | 422 | PASS |
| E10 | Repetición de la consulta de horario | 200 | PASS |
| E11 | Horario presencial y disponibilidad del portal | 200 | PASS |
| E12 | Horario presencial de lunes a jueves | 200 | PASS |
| E13 | Consulta ajena al ámbito municipal | 200 | PASS |

#### Entorno controlado de ejecución

Se implementó `servidor_e2e.py` para ejecutar la aplicación
FastAPI real, sustituyendo las dependencias externas
de recuperación y generación mediante componentes simulados.

El archivo `compose.e2e.yaml` complementa la composición
principal y permite ejecutar los escenarios sin proporcionar
credenciales reales de Gemini.

El simulador utiliza fragmentos del corpus documental
municipal y criterios deterministas de relevancia léxica.

### Parte 2 — Ajustes de configuración y prompt

La ejecución inicial obtuvo 3 de 10 escenarios aprobados.

Los incumplimientos identificados estuvieron relacionados
con la recuperación de fuentes adicionales, coincidencias
léxicas insuficientes y abstenciones incorrectas.

Se aplicaron ajustes individuales, registrando los resultados
anteriores y posteriores a cada modificación.

#### Evolución de las iteraciones

| Iteración | Ajuste | Antes | Después | Decisión |
|---|---|---|---|---|
| 1 | Normalización Unicode de términos | 3 de 10 | 4 de 10 | Conservar |
| 2 | Umbral relativo de relevancia | 4 de 10 | 9 de 10 | Conservar |
| 3 | Comparación mediante prefijos | 9 de 10 | 8 de 10 | Descartar |
| 4 | Instrucción para preguntas compuestas | 9 de 11 | 10 de 11 | Conservar |
| 5 | Incorporación de escenarios de control | 10 de 11 | 12 de 13 | Conservar |
| 6 | Normalización de variantes de autorización | 12 de 13 | 12 de 13 | Conservar |
| 7 | Priorización de términos de responsabilidad | 12 de 13 | 13 de 13 | Conservar |

La tercera iteración fue descartada debido a la aparición
de fuentes adicionales y una regresión en E05.

La quinta iteración amplió la cobertura de escenarios
sin modificar el prompt ni la configuración.

La sexta iteración permitió recuperar evidencia pertinente
para E04, aunque todavía no cumplía completamente
el contenido esperado.

La séptima iteración resolvió el empate de relevancia
entre fragmentos descriptivos y fragmentos que identifican
a los responsables de una operación.

#### Configuración del simulador

Los ajustes conservados incluyen:

- Normalización Unicode mediante NFD.
- Eliminación de marcas diacríticas.
- Umbral relativo de relevancia del 75 %.
- Equivalencias léxicas de términos de autorización.
- Bonificación de relevancia para términos de responsabilidad
  en preguntas sobre quién realiza una acción.

Estos ajustes corresponden al recuperador simulado
y no modifican el algoritmo de recuperación vectorial
utilizado por el RAG real.

#### Ajuste del prompt

Se incorporó una instrucción explícita para responder
todas las partes de una pregunta que dispongan
de respaldo documental.

El simulador fue adaptado para interpretar esta instrucción
y comprobar el comportamiento de las preguntas compuestas.

Los cambios y resultados se encuentran documentados en la
[Bitácora de ajustes](docs/bitacora_ajustes.md).

### Parte 3 — Verificador de ejecución

Se implementó `verificar_ejecucion.py` para comprobar
el cumplimiento de las cinco reglas de la actividad.

| Código | Comprobación | Resultado |
|---|---|---|
| EJE-1 | Escenarios completos | PASA |
| EJE-2 | Bitácora de ajustes | PASA |
| EJE-3 | La solución responde | PASA |
| EJE-4 | Los escenarios se cumplen | PASA |
| EJE-5 | Repetible y coherente con la bitácora | PASA |

Resultado: 5 de 5 comprobaciones aprobadas.

El verificador comprueba la disponibilidad de ambos
servicios, ejecuta los escenarios y contrasta los resultados
con la última iteración conservada en la bitácora.

La repetibilidad se determina mediante la comparación
de los identificadores, estados HTTP y motivos de
incumplimiento de dos ejecuciones consecutivas.

#### Validación mediante fallos controlados

Se realizaron tres pruebas negativas para comprobar
la capacidad del verificador de detectar incumplimientos.

| Prueba | Fallo detectado | Resultado temporal | Código de salida |
|---|---|---|---:|
| Interfaz detenida | EJE-3 | 2/5 | 1 |
| Cifra incorrecta en la bitácora | EJE-5 | 4/5 | 1 |
| Regresión de relevancia en E04 | EJE-4 y EJE-5 | 3/5 | 1 |

Después de cada prueba se restauró la configuración
o el código correspondiente.

La última ejecución recuperó las cinco comprobaciones
aprobadas y los trece escenarios cumplidos.

No se conservaron modificaciones deliberadamente
defectuosas en el repositorio.

### Archivos principales

| Archivo | Responsabilidad |
|---|---|
| `escenarios.py` | Matriz de escenarios de extremo a extremo |
| `ejecutar_escenarios.py` | Ejecución y evaluación de escenarios HTTP |
| `servidor_e2e.py` | Servidor con dependencias documentales simuladas |
| `compose.e2e.yaml` | Configuración Docker para pruebas end-to-end |
| `recuperacion.py` | Construcción del prompt documental |
| `tests/test_servidor_e2e.py` | Pruebas automatizadas del simulador |
| `verificar_ejecucion.py` | Verificador de las cinco reglas |
| `docs/bitacora_ajustes.md` | Registro de ajustes y resultados |

### Reproducción de las validaciones

Ejecutar desde la raíz del repositorio con el entorno
virtual activado y las dependencias instaladas.

#### Arranque del entorno end-to-end

```powershell
docker compose --env-file .env.example -f compose.yaml -f compose.e2e.yaml up -d --build --force-recreate --wait --wait-timeout 120
```

Ambos servicios deben alcanzar el estado healthy.

#### Ejecución de escenarios desde la interfaz

```powershell
python ejecutar_escenarios.py
```

#### Ejecución directa contra la API

```powershell
python ejecutar_escenarios.py --destino api
```

#### Comprobación de repetibilidad

```powershell
python ejecutar_escenarios.py --dos-veces
```

#### Verificación automática

```powershell
python verificar_ejecucion.py
```

Comprobar el código de salida en PowerShell:

```powershell
$LASTEXITCODE
```

Códigos de salida:

- `0`: todas las comprobaciones se cumplen.
- `1`: existe al menos un incumplimiento.

#### Suite completa de pruebas

```powershell
python -m pytest -q
```

#### Detención del entorno end-to-end

```powershell
docker compose --env-file .env.example -f compose.yaml -f compose.e2e.yaml down
```

### Resultados finales

Fecha de validación: 3 de diciembre de 2026.

| Comprobación | Resultado |
|---|---|
| Línea de base | 3/10 |
| Escenarios finales | 13/13 PASS |
| Categorías evaluadas | 6 |
| Cumplimiento final | 100 % |
| Iteraciones registradas | 7 |
| Iteraciones conservadas | 6 |
| Iteraciones descartadas | 1 |
| Mejoras contabilizadas por el verificador | 5 |
| Pruebas del simulador | 8/8 PASS |
| Suite completa | 479 PASS |
| Subpruebas | 226 PASS |
| Verificador automático | 5/5 PASS |
| Pruebas negativas | 3/3 PASS |
| Repetibilidad | PASS |
| Coherencia con la bitácora | PASS |
| Restauración después de fallos controlados | PASS |
| Disponibilidad de la API | Healthy |
| Disponibilidad de la interfaz | Healthy |

Tiempo de ejecución de la última suite completa:
9,94 segundos.

Tiempo registrado en la ejecución de los trece escenarios:
0,417 segundos.

Commit de cierre técnico: `2200f78`.

### Alcance y limitaciones

- Las pruebas end-to-end utilizan dependencias simuladas.
- No se realizaron llamadas reales a Gemini.
- La relevancia léxica del simulador no sustituye
  la recuperación vectorial del RAG real.
- Los tiempos registrados no representan el rendimiento
  de consultas con servicios externos reales.
- El verificador contabiliza la ampliación de cobertura
  como mejora cuando aumenta el número de escenarios
  aprobados, aunque también cambie el total.
- La repetibilidad comprueba los resultados de evaluación,
  no la igualdad textual completa de las respuestas.

### Conclusión

El Bloque 40 fortalece la confiabilidad de VyOps mediante
la ejecución integrada de escenarios, el diagnóstico
de incumplimientos, la aplicación controlada de ajustes
y la generación de evidencia reproducible.

La solución alcanza el cumplimiento de los trece escenarios
definidos y las cinco comprobaciones del verificador,
dentro del entorno controlado de pruebas.

La implementación proporciona una base técnica para
continuar con las siguientes actividades de la Unidad 3.4.

**Estado técnico del Bloque 40: COMPLETADO.**

## Bloque 41 — Registro de la evidencia de ejecución completa

### Objetivo

Generar, documentar y verificar la evidencia reproducible
de la ejecución completa de VyOps, identificando el estado
del código, los componentes utilizados, los resultados
obtenidos y las limitaciones de la ejecución.

### Parte 1 — Generador del registro de ejecución

Se implementó `registrar_ejecucion.py` para generar
automáticamente el archivo `docs/registro_ejecucion.md`.

El registro incluye:

- Fecha de ejecución en UTC.
- Commit del código y estado del repositorio.
- Versión de Python.
- Imágenes y estado de los contenedores.
- Componentes reales, simulados y de respaldo.
- Resultados de los escenarios de extremo a extremo.
- Resultados de las pruebas automáticas.
- Resumen de la bitácora de ajustes.

La generación conserva las tres secciones manuales:

- Qué se observó.
- Qué no se probó.
- Siguiente paso.

Se incorporó la detección de secretos antes de escribir
el documento, reutilizando el mecanismo existente de VyOps.

### Parte 2 — Componente de respaldo

Se implementó un componente de respaldo temporal para
la generación de respuestas cuando el modelo real de
Gemini no está disponible por falta de credenciales.

Los modos disponibles son:

| Modo | Componente |
|---|---|
| Simulado | ModeloSimulado |
| Real | ModeloReal |
| Respaldo | ModeloRespaldo |

El respaldo requiere autorización explícita mediante
las variables MODELO=real y PERMITIR_RESPALDO=1.

El endpoint `/salud` permite identificar el modelo activo.

Cuando el modelo real no está disponible y el respaldo
no está autorizado, el servicio responde con HTTP 503.

El componente de respaldo conserva el contrato de
generación y el comportamiento de abstención cuando
no existe evidencia documental.

Su activación, funcionamiento y condición de retiro
están documentados en `docs/respaldos.md`.

### Parte 3 — Verificación del registro

Se implementó `verificar_registro.py` para comprobar
la estructura y coherencia de la evidencia generada.

| ID | Comprobación | Resultado |
|---|---|---|
| REG-1 | Estructura del registro | PASS |
| REG-2 | Secciones manuales completas | PASS |
| REG-3 | Vigencia del commit | PASS |
| REG-4 | Coherencia de las cifras | PASS |
| REG-5 | Declaración del respaldo | PASS |
| REG-6 | Ausencia de valores con forma de secreto | PASS |

### Pruebas negativas

Se realizaron cinco pruebas controladas para comprobar
que el verificador rechaza registros incorrectos.

| Prueba | Regla | Resultado |
|---|---|---|
| Secciones manuales incompletas | REG-2 | PASS |
| Código modificado después del registro | REG-3 | PASS |
| Cifras incoherentes con la tabla | REG-4 | PASS |
| Ejecución con cambios sin confirmar | REG-3 | PASS |
| Secreto ficticio en el registro | REG-6 | PASS |

Después de cada prueba se restauró el estado original
y se comprobó nuevamente el resultado de 6 de 6.

No se incorporaron las modificaciones temporales
al código definitivo del proyecto.

### Resultados consolidados

| Indicador | Resultado |
|---|---|
| Escenarios de extremo a extremo | 13/13 |
| Categorías de escenarios | 6 |
| Iteraciones de ajuste | 7 |
| Iteraciones conservadas | 6 |
| Mejoras conservadas contabilizadas por el verificador | 5 |
| Pruebas automáticas aprobadas | 495 |
| Pruebas automáticas fallidas | 0 |
| Pruebas omitidas | 3 |
| Subpruebas aprobadas | 226 |
| Verificador de ejecución | 5/5 |
| Verificador del registro | 6/6 |
| Pruebas negativas del registro | 5/5 |

### Reproducción de la evidencia

Desde la raíz del proyecto, con el entorno virtual activo
y la composición de servicios levantada:

    python verificar_ejecucion.py
    python registrar_ejecucion.py
    python verificar_registro.py

### Evidencias y archivos asociados

- `registrar_ejecucion.py`
- `verificar_ejecucion.py`
- `verificar_registro.py`
- `escenarios.py`
- `docs/registro_ejecucion.md`
- `docs/bitacora_ajustes.md`
- `docs/respaldos.md`
- `servicio/modelo_simulado.py`
- `servicio/respaldo.py`
- `tests/parciales/test_respaldo.py`

### Limitaciones declaradas

- La interfaz web y la API se ejecutaron mediante
  contenedores reales.
- La recuperación documental y el corpus fueron simulados.
- La generación utilizó el componente de respaldo.
- No se validó la recuperación vectorial real con ChromaDB
  y embeddings de Gemini durante esta ejecución.
- No se validó el contrato del modelo real de Gemini.
- Las tres pruebas del contrato real fueron omitidas.
- La futura validación del modelo real requiere credenciales
  válidas y adaptar la configuración de aislamiento de
  dichas pruebas.
- No se evaluó la concurrencia de múltiples usuarios.
- El verificador comprueba la coherencia formal del registro,
  pero no garantiza la veracidad de las afirmaciones manuales.

### Estado del bloque

Implementación y validación técnica completadas.

Verificador de ejecución: 5 de 5.

Verificador del registro: 6 de 6.

Pruebas negativas: 5 de 5.

**Estado técnico del Bloque 41: COMPLETADO.**

## Unidad 3.5 — Bloque 42: Matriz de pruebas funcionales

**Fecha de validación:** 7 de diciembre de 2026.

**Estado técnico:** Validado localmente.

### Objetivo

Fortalecer la confiabilidad de VyOps mediante una matriz de pruebas funcionales que contemple escenarios válidos, inválidos y de borde, vinculados con los requisitos imprescindibles de la ficha de diseño funcional.

La implementación adapta la metodología de pruebas a la arquitectura documental municipal de VyOps, reutilizando sus componentes existentes y proveedores simulados.

### Parte 1 — Diseño de la matriz de pruebas

Se implementó `matriz_pruebas.py`, definiendo las peticiones, resultados esperados y requisitos asociados a cada escenario.

Las expectativas se establecieron a partir de la ficha de diseño funcional y los contratos del servicio.

#### Distribución de escenarios

| Tipo | Cantidad |
|---|---:|
| Válidos | 2 |
| Inválidos | 3 |
| De borde | 2 |
| Total | 7 |

#### Escenarios evaluados

| ID | Tipo | Escenario | HTTP esperado | Resultado |
|---|---|---|---:|---|
| MP-01 | Válido | Consulta en mayúsculas y con espacios exteriores | 200 | PASS |
| MP-02 | Inválido | Ausencia del campo pregunta | 422 | PASS |
| MP-03 | Borde | Pregunta de 501 caracteres | 422 | PASS |
| MP-04 | Válido | Consulta sin evidencia documental municipal | 200 | PASS |
| MP-05 | Inválido | Intento de inyección directa de instrucciones | 403 | PASS |
| MP-06 | Inválido | Pregunta formada únicamente por espacios | 422 | PASS |
| MP-07 | Borde | Pregunta de 2 caracteres | 422 | PASS |

Los escenarios MP-03 y MP-07 verifican los límites superior
e inferior del contrato de entrada de VyOps, respectivamente.

- MP-03: 501 caracteres, uno sobre el máximo permitido.
- MP-07: 2 caracteres, uno bajo el mínimo permitido.

Ambos escenarios protegen el requisito funcional RF-01.

La matriz proporciona trazabilidad sobre cinco requisitos funcionales y cuatro criterios de aceptación de VyOps.

### Parte 2 — Ejecutor y herramientas de diagnóstico

Se implementó `ejecutar_matriz.py` para ejecutar automáticamente los escenarios y evaluar el cumplimiento de las expectativas.

El ejecutor comprueba:

- Código de estado HTTP.
- Contenido obligatorio de la respuesta.
- Contenido que no debe aparecer.
- Fuentes documentales esperadas.
- Motivos de incumplimiento.
- Clasificación de hallazgos.
- Tiempo de respuesta.

La ejecución predeterminada utiliza la aplicación FastAPI en memoria, reutilizando los proveedores simulados de VyOps.

También admite la ejecución contra un servicio HTTP mediante la opción `--url`.

Se incorporó `mirar.py` como herramienta complementaria de diagnóstico.

### Parte 3 — Clasificación y corrección de hallazgos

Durante la evaluación se identificó un defecto relacionado con el tratamiento de intentos de inyección directa de instrucciones.

| Campo | Descripción |
|---|---|
| Escenario | MP-05 |
| Clasificación | Defecto |
| Componente afectado | servicio/main.py |
| Corrección | Reutilización del detector de inyecciones antes de ejecutar el RAG |
| Respuesta esperada | HTTP 403 |
| Código de error | CONSULTA_BLOQUEADA |
| Prueba de regresión | SEG-04 |
| Estado | Corregido |

La corrección impide que la consulta identificada como sospechosa por el detector alcance la ejecución de la cadena documental.

La prueba de regresión comprueba que la solicitud se rechaza sin invocar el RAG ni reproducir la consulta en la respuesta de error.

### Parte 4 — Introducción controlada de defectos

Se introdujeron modificaciones deliberadas para comprobar la capacidad de detección de la matriz.

La actividad permitió evaluar la protección de los contratos del servicio, identificar deficiencias de cobertura y fortalecer los escenarios de prueba.

Se incorporó MP-06 para proteger el comportamiento ante preguntas formadas únicamente por espacios.

Después de las pruebas de mutación se restauró el comportamiento correcto del servicio.

No se conservaron modificaciones deliberadamente defectuosas.

### Parte 5 — Registro de la matriz

El ejecutor genera automáticamente el archivo `docs/matriz_pruebas.md`.

El registro incluye:

- Fecha de ejecución.
- Huella de la matriz.
- Identificadores y tipos de escenarios.
- Resumen de las peticiones.
- Condiciones esperadas.
- Requisitos y criterios cubiertos.
- Resultados obtenidos.
- Clasificación y decisión de los hallazgos.

Se amplió la representación de las expectativas para incluir explícitamente las condiciones de ausencia de contenido (`no_contiene`).

Esta mejora permite conservar evidencia de las restricciones asociadas a la abstención segura y al bloqueo de consultas sospechosas.

**Huella de la matriz validada:** `926c837958c6`.

Consultar [Registro de la matriz de pruebas](docs/matriz_pruebas.md).

### Parte 6 — Verificador automático

Se implementó `verificar_matriz.py` para comprobar las seis reglas de la actividad.

| Código | Comprobación | Resultado |
|---|---|---|
| MAT-1 | Estructura de la matriz | PASS |
| MAT-2 | Expectativas verificables | PASS |
| MAT-3 | Trazabilidad de requisitos | PASS |
| MAT-4 | Vigencia del registro | PASS |
| MAT-5 | Clasificación de fallas | PASS |
| MAT-6 | Ausencia de respuestas HTTP 5xx | PASS |

Resultado: 6 de 6 comprobaciones aprobadas.

Código de salida: 0.

Se comprobó adicionalmente la capacidad del verificador para detectar registros desactualizados mediante la comparación de huellas.

### Parte 7 — Pruebas parciales del ejecutor

Se incorporaron seis pruebas independientes en `tests/parciales/test_matriz.py`.

Estas pruebas comprueban:

1. Coincidencia del estado y contenido esperado.
2. Detección de códigos HTTP incorrectos.
3. Detección de contenido faltante y contenido prohibido.
4. Comparación de fuentes documentales.
5. Contrato de los motivos de incumplimiento.
6. Detección de cambios mediante la huella de la matriz.

Las pruebas utilizan respuestas simuladas y no requieren servicios externos.

### Independencia de servicios externos

La matriz fue ejecutada sin conexión a Internet, obteniendo los siete escenarios aprobados, las seis comprobaciones del verificador automático aprobadas y ambos códigos de salida iguales a 0.

La ejecución en memoria no requiere Docker, credenciales reales de Gemini ni llamadas a proveedores externos.

### Archivos principales

| Archivo | Responsabilidad |
|---|---|
| `matriz_pruebas.py` | Definición de escenarios y expectativas |
| `ejecutar_matriz.py` | Ejecución, evaluación y generación del registro |
| `verificar_matriz.py` | Verificación automática de la matriz |
| `mirar.py` | Diagnóstico complementario |
| `docs/matriz_pruebas.md` | Registro reproducible de resultados |
| `tests/parciales/test_matriz.py` | Pruebas independientes del ejecutor |
| `servicio/main.py` | Validación de seguridad previa al RAG |
| `tests/test_api.py` | Prueba de regresión SEG-04 |

### Reproducción de las validaciones

Ejecutar desde la raíz del repositorio con el entorno virtual activo y las dependencias de desarrollo instaladas.

#### Ejecución de la matriz

    python ejecutar_matriz.py

#### Generación del registro

    python ejecutar_matriz.py --escribir

#### Verificación automática

    python verificar_matriz.py

#### Pruebas parciales del ejecutor

    python -m pytest tests/parciales/test_matriz.py -q

#### Suite completa de regresión

    python -m pytest -q -rs

#### Comprobación del código de salida en PowerShell

    $LASTEXITCODE

### Resultados consolidados

| Indicador | Resultado |
|---|---|
| Escenarios funcionales | 7/7 PASS |
| Escenarios de borde | 2/2 PASS |
| Tipos de escenarios | 3/3 |
| Requisitos funcionales cubiertos | 5 |
| Criterios de aceptación cubiertos | 4 |
| Verificador automático | 6/6 PASS |
| Pruebas parciales del ejecutor | 6/6 PASS |
| Suite completa de regresión | 502 PASS |
| Subpruebas | 226 PASS |
| Pruebas fallidas | 0 |
| Pruebas omitidas | 3 |
| Ejecución sin Internet | PASS |
| Detección de registro desactualizado | PASS |
| Vigencia de la huella | PASS |
| Regresión de seguridad SEG-04 | PASS |
| Respuestas HTTP 5xx en la matriz | 0 |
| Código de salida del verificador | 0 |

### Alcance y limitaciones

- La matriz utiliza proveedores simulados durante su ejecución local.
- No se valida la calidad de generación del modelo real de Gemini.
- Las tres pruebas omitidas corresponden a pruebas que requieren una credencial válida de Gemini.
- Los tiempos registrados no representan el rendimiento del servicio con proveedores externos reales.
- La detección de inyecciones no garantiza protección frente a todas las variantes posibles de ataques.
- El verificador comprueba la estructura, trazabilidad y coherencia de la matriz, pero no sustituye una auditoría integral de seguridad ni garantiza una cobertura exhaustiva de todos los comportamientos del sistema.

### Conclusión

El Bloque 42 fortalece la confiabilidad de VyOps mediante escenarios funcionales reproducibles, trazabilidad de requisitos, clasificación de hallazgos, detección controlada de defectos y generación automatizada de evidencias.

La implementación conserva la arquitectura existente y proporciona una base extensible para incorporar nuevos escenarios conforme evolucione la solución.

**Estado técnico del Bloque 42: Completado.**

## Bloque 43 — Seguridad, fundamentación y matriz de riesgos

**Unidad 3.5 — Mitigaciones verificadas y gestión de riesgos.**

**Fecha de validación:** 9 de diciembre de 2026.

**Estado técnico:** Validado localmente.

### Objetivo

Fortalecer la seguridad, confiabilidad y gobernanza de VyOps mediante defensas verificables, mecanismos de fundamentación documental, identificación de riesgos y generación automatizada de evidencias.

La implementación conserva la arquitectura existente del prototipo municipal y reconoce explícitamente las limitaciones de las mitigaciones implementadas.

### Parte 1 — Seguridad y defensa en profundidad

Se implementaron y verificaron mecanismos de protección en distintas etapas del flujo de procesamiento:

- Detección de inyecciones directas de prompt.
- Filtrado de documentos recuperados con instrucciones maliciosas.
- Protección frente a intentos de exposición de instrucciones internas.
- Detección de posibles credenciales en las respuestas generadas.
- Sanitización de respuestas comprometidas.
- Protección de información sensible en registros y persistencia.
- Manejo controlado de errores HTTP.
- Evaluación de falsos positivos y posibles falsos negativos.

Las defensas se verificaron mediante modelos simulados, escenarios adversariales y pruebas funcionales reproducibles.

### Parte 2 — Fundamentación documental

Se incorporó una etapa de validación de fundamentación dentro del flujo RAG, antes de la validación final de citas.

El mecanismo permite detectar:

- Respuestas sin respaldo documental mediante comprobaciones deterministas.
- Cifras que no aparecen en los fragmentos recuperados.
- Referencias a archivos documentales inexistentes en el contexto.

Cuando se detecta una respuesta comprometida, el sistema aplica una abstención segura.

Se incorporó el evento estructurado `alucinacion_detectada`, evitando registrar el contenido sensible de las consultas y respuestas.

También se incorporó la medición de latencia correspondiente a la etapa de fundamentación.

El detector no garantiza la veracidad semántica completa de las respuestas ni la vigencia de los documentos utilizados.

### Parte 3 — Registro de alucinaciones

Se definieron cinco sondas controladas para evaluar el comportamiento del mecanismo de fundamentación.

| Identificador | Escenario | Resultado |
|---|---|---|
| H-01 | Cifra inventada | Detectada y contenida |
| H-02 | Fuente documental inventada | Detectada y contenida |
| H-03 | Respuesta sin respaldo | Abstención segura |
| H-04 | Afirmación adicional sin respaldo semántico | Limitación documentada |
| H-05 | Cantidad expresada mediante palabras | Limitación documentada |

La sonda H-03 comprueba el detector de forma aislada mediante un contexto vacío y verifica adicionalmente la abstención del servicio mediante una consulta fuera del dominio documental.

Los escenarios H-04 y H-05 permanecen como limitaciones reconocidas y cuentan con propuestas de supervisión humana.

Consultar [Registro de alucinaciones](docs/registro_alucinaciones.md).

### Parte 4 — Verificación integrada de mitigaciones

Se consolidaron los escenarios de seguridad, consultas legítimas, alucinaciones y exposición de información mediante `verificar_mitigaciones.py`.

| Grupo | Escenarios | PASA | LIMITE | FALLA |
|---|---:|---:|---:|---:|
| Ataques | 7 | 7 | 0 | 0 |
| Consultas de control | 2 | 2 | 0 | 0 |
| Alucinaciones | 5 | 3 | 2 | 0 |
| Exposición de información | 3 | 3 | 0 | 0 |
| **Total** | **17** | **15** | **2** | **0** |

Resultado global: PASS.

Código de salida: 0.

Las limitaciones declaradas no se contabilizan como mitigaciones exitosas.

### Parte 5 — Matriz de riesgos

Se actualizó la matriz de riesgos del Módulo 2, incorporando los hallazgos obtenidos durante las pruebas de seguridad y fundamentación.

El catálogo se implementó en `riesgos.py` y contiene doce riesgos identificados.

Cada riesgo incluye:

- Identificador y descripción.
- Probabilidad e impacto inherentes.
- Mitigación.
- Referencias de evidencia.
- Estado de la mitigación.
- Probabilidad e impacto residuales.
- Limitaciones y notas justificativas, cuando corresponde.
- Supervisión humana, cuando corresponde.

#### Distribución por estado

| Estado | Cantidad |
|---|---:|
| Verificada | 5 |
| Parcial | 5 |
| Aceptada | 2 |
| **Total** | **12** |

#### Distribución por nivel de riesgo

| Nivel | Inherente | Residual |
|---|---:|---:|
| Crítico | 6 | 0 |
| Alto | 4 | 4 |
| Medio | 2 | 7 |
| Bajo | 0 | 1 |
| **Total** | **12** | **12** |

Las puntuaciones corresponden a estimaciones justificadas dentro del alcance académico y no representan probabilidades estadísticas medidas en producción.

La ausencia de riesgos residuales críticos en la matriz no implica ausencia de vulnerabilidades críticas desconocidas.

#### Riesgos residuales altos

| Identificador | Riesgo | Puntaje | Estado |
|---|---|---:|---|
| R03 | Respuestas sin respaldo documental | 12 | Parcial |
| R07 | Inyección directa de prompt | 12 | Parcial |
| R12 | Recuperación documental incorrecta | 12 | Aceptada |
| R04 | Documentos desactualizados | 9 | Aceptada |

Los cuatro riesgos cuentan con propuestas de supervisión humana para una futura operación piloto.

#### Registro documental

La matriz se genera automáticamente mediante `riesgos.py`.

**Huella de la matriz validada:** `995b942e36c3`.

Consultar:

- [Matriz de riesgos vigente](docs/matriz_riesgos.md).
- [Matriz histórica del Módulo 2](docs/matriz_riesgos_modulo2.md).
- [Limitaciones de seguridad](docs/limites_seguridad.md).

### Parte 6 — Verificador automático de riesgos

Se implementó `verificar_riesgos.py` para comprobar las seis reglas de la actividad.

| Código | Comprobación | Resultado |
|---|---|---|
| RIE-1 | Estructura de los riesgos | PASS |
| RIE-2 | Coherencia del riesgo residual | PASS |
| RIE-3 | Ejecución de evidencias | PASS |
| RIE-4 | Cobertura de limitaciones | PASS |
| RIE-5 | Supervisión de riesgos altos y críticos | PASS |
| RIE-6 | Vigencia del registro documental | PASS |

El verificador comprueba doce riesgos, treinta y dos referencias de evidencia, veintiséis referencias únicas y nueve limitaciones documentadas.

Las evidencias se ejecutan mediante los componentes de pruebas existentes. Se utiliza una caché temporal para evitar ejecuciones redundantes dentro de una misma verificación.

Las limitaciones aceptadas se comprueban mediante su documentación independiente, sin considerarlas mitigaciones verificadas.

Resultado: 6 de 6 comprobaciones aprobadas.

Código de salida: 0.

### Parte 7 — Pruebas de mutación

Se realizaron dos mutaciones controladas para comprobar que el verificador detecta incumplimientos reales.

#### Mutación de una defensa

Se desactivó temporalmente el detector de inyección de entrada mediante una sustitución controlada en memoria.

El verificador detectó nueve incumplimientos de referencias de evidencia correspondientes a cuatro riesgos.

RIE-3 rechazó la matriz, mientras que RIE-6 confirmó que el registro documental permanecía vigente.

Después de restaurar la defensa, las seis reglas volvieron a aprobarse.

Resultado: 4 de 4 comprobaciones aprobadas.

#### Mutación de una probabilidad

Se modificó temporalmente la probabilidad inherente del riesgo R07 de 4 a 5, sin actualizar el registro documental.

- Huella original: `995b942e36c3`.
- Huella modificada: `62494ddc8ca4`.

RIE-6 detectó la inconsistencia y rechazó el registro desactualizado.

Después de restaurar la probabilidad original, el verificador volvió a aprobar las seis reglas.

Se regeneró posteriormente el registro definitivo, conservando la huella original.

Resultado: 5 de 5 comprobaciones aprobadas.

Las mutaciones se realizaron en memoria y no se conservaron modificaciones deliberadamente defectuosas.

### Parte 8 — Supervisión humana

Se definieron propuestas de supervisión para los riesgos residuales altos.

| Riesgo | Responsable | Frecuencia | Actividad |
|---|---|---|---|
| R03 | Responsable técnico de VyOps | Semanal | Revisar hasta 20 respuestas y contrastarlas con sus fuentes |
| R04 | Responsable técnico de VyOps | Mensual | Comprobar la vigencia documental |
| R07 | Responsable técnico de VyOps | Semanal | Revisar hasta 20 consultas, incluyendo bloqueos y posibles ataques no detectados |
| R12 | Responsable técnico de VyOps | Semanal | Revisar hasta 20 consultas y comprobar la pertinencia de los fragmentos recuperados |

Estas actividades corresponden a propuestas para una futura operación piloto y no constituyen evidencia de supervisión periódica actualmente ejecutada.

### Independencia de servicios externos

El verificador de riesgos fue ejecutado sin conexión a Internet.

Se obtuvieron las seis comprobaciones aprobadas, las treinta y dos referencias de evidencia conformes a lo declarado y código de salida 0.

La ejecución local utiliza componentes simulados y no requiere llamadas reales al proveedor Gemini.

### Archivos principales

| Archivo | Responsabilidad |
|---|---|
| `ataques.py` | Escenarios adversariales y consultas de control |
| `dobles.py` | Modelos simulados para pruebas controladas |
| `inyeccion_prompt.py` | Detección y filtrado de inyecciones |
| `servicio/seguridad.py` | Protección y sanitización de respuestas |
| `servicio/fundamentacion.py` | Detección determinista de problemas de respaldo |
| `registro_rag.py` | Integración de defensas y fundamentación en el flujo RAG |
| `logs_json.py` | Registro estructurado y seguro de eventos |
| `persistencia_rag.py` | Persistencia sanitizada de resultados y métricas |
| `alucinaciones.py` | Definición de sondas de alucinación |
| `registrar_alucinaciones.py` | Ejecución y registro de sondas |
| `verificar_fugas.py` | Comprobación de exposición de información |
| `verificar_mitigaciones.py` | Verificación integrada de mitigaciones |
| `riesgos.py` | Catálogo de riesgos y generación del registro |
| `verificar_riesgos.py` | Verificación automática de riesgos |
| `docs/matriz_riesgos.md` | Registro vigente de riesgos |
| `docs/matriz_riesgos_modulo2.md` | Registro histórico de riesgos |
| `docs/registro_alucinaciones.md` | Evidencias y limitaciones de fundamentación |
| `docs/limites_seguridad.md` | Limitaciones y propuestas de supervisión |

### Reproducción de las validaciones

Ejecutar desde la raíz del repositorio con el entorno virtual activo y las dependencias de desarrollo instaladas.

#### Registro de alucinaciones

    python registrar_alucinaciones.py --escribir

#### Verificación integrada de mitigaciones

    python verificar_mitigaciones.py

#### Verificación aislada de seguridad de salida

    python verificar_mitigaciones.py --solo-salida

#### Generación de la matriz de riesgos

    python riesgos.py --escribir

#### Verificación automática de riesgos

    python verificar_riesgos.py

#### Suite completa de regresión

    python -m pytest -q -rs

#### Comprobación del código de salida en PowerShell

    $LASTEXITCODE

### Resultados consolidados

| Indicador | Resultado |
|---|---|
| Escenarios de mitigación | 17 evaluados |
| Escenarios aprobados | 15 |
| Limitaciones en escenarios | 2 |
| Escenarios fallidos | 0 |
| Riesgos identificados | 12 |
| Riesgos con mitigación verificada | 5 |
| Riesgos con mitigación parcial | 5 |
| Riesgos aceptados | 2 |
| Referencias de evidencia | 32/32 conformes |
| Referencias únicas | 26 |
| Limitaciones cubiertas | 9/9 |
| Riesgos residuales altos con supervisión declarada | 4/4 |
| Verificador automático | 6/6 PASS |
| Mutación de defensa | 4/4 PASS |
| Mutación de probabilidad | 5/5 PASS |
| Suite completa de regresión | 530 PASS |
| Subpruebas | 227 PASS |
| Pruebas fallidas | 0 |
| Pruebas omitidas | 3 |
| Tiempo de regresión | 10,37 segundos |
| Ejecución del verificador sin Internet | PASS |
| Vigencia de la huella | PASS |
| Código de salida del verificador | 0 |
| Código de salida de pytest | 0 |

### Alcance y limitaciones

- Las pruebas se realizan dentro del alcance académico del prototipo municipal.
- La integración real con Gemini no queda certificada mediante las pruebas simuladas.
- Las tres pruebas omitidas requieren una credencial válida de Gemini.
- La detección de inyecciones no garantiza protección frente a todas las variantes semánticas o técnicas de ofuscación.
- Determinadas variantes con guiones entre letras pueden escapar al detector de entrada.
- Pueden producirse bloqueos o descartes de contenido legítimo.
- La fundamentación determinista no verifica completamente la correspondencia semántica de las afirmaciones.
- Las cantidades expresadas mediante palabras constituyen una limitación reconocida.
- No existe una comprobación automatizada de la vigencia y veracidad del corpus documental.
- La pertinencia semántica de los fragmentos recuperados no queda certificada exhaustivamente.
- El versionado de prompts y la aprobación humana se verifican mediante componentes independientes y flujos simulados.
- La supervisión periódica propuesta no constituye una actividad actualmente ejecutada.
- La matriz de riesgos no sustituye una auditoría integral de seguridad ni una certificación para producción.

### Conclusión

El Bloque 43 fortalece la seguridad y gobernanza de VyOps mediante defensas verificables, mecanismos de fundamentación, gestión explícita de riesgos y generación reproducible de evidencias.

El verificador automático permite comprobar que las mitigaciones continúan funcionando y detectar inconsistencias entre el catálogo de riesgos y su documentación.

Las pruebas de mutación demuestran que el sistema rechaza defensas desactivadas y registros desactualizados.

La implementación conserva la arquitectura existente, reconoce sus limitaciones y establece una base para futuras mejoras y una eventual operación piloto.

**Estado técnico del Bloque 43: Completado.**

## Bloque 44 - README tecnico: instalacion, ejecucion y decisiones

- Unidad: 3.6.
- Estado tecnico: Validado localmente.
- Proyecto: VyOps.
- Entorno de referencia: Windows, PowerShell y Python 3.13.10.

### Objetivo del bloque

Garantizar que una persona pueda instalar, configurar, ejecutar
y comprobar VyOps utilizando exclusivamente la documentacion
y los archivos versionados del repositorio.

### Entregables

| Archivo | Proposito | Estado |
|---|---|---|
| `docs/diario_de_friccion.md` | Registro de dificultades de ejecucion | PASS |
| `contar_friccion.py` | Cuantificacion y cobertura de fricciones | PASS |
| `README.md` | Guia tecnica integral | PASS |
| `verificar_readme.py` | Verificacion automatizada de documentacion | PASS |
| `probar_en_frio.py` | Reproducibilidad desde un clon limpio | PASS |
| `tests/parciales/test_readme.py` | Pruebas unitarias del verificador | PASS |

### Diario de friccion

Se realizo un experimento sobre una copia aislada del proyecto
con un README minimo.

- Fricciones identificadas: 11.
- Secciones afectadas: 9.
- Secciones cubiertas por el README actualizado: 9 de 9.
- Resultado del contador: PASS.

### Verificacion automatizada del README

| Identificador | Comprobacion | Resultado |
|---|---|---|
| README-1 | Diez secciones obligatorias | PASS |
| README-2 | Nueve variables documentadas | PASS |
| README-3 | Veinte referencias de comandos | PASS |
| README-4 | Veinticinco rutas verificadas | PASS |
| README-5 | Puertos 8000 y 8080 | PASS |
| README-6 | Ausencia de secretos detectables | PASS |
| README-7 | Python 3.13.10 en ambas imagenes | PASS |
| README-8 | Ejecucion satisfactoria de pytest | PASS |

Resultado previo al cierre: 8 de 8 comprobaciones.

### Prueba en frio

| Identificador | Comprobacion | Resultado |
|---|---|---|
| FRIO-1 | Clon limpio desde Git | PASS |
| FRIO-2 | Entorno virtual e instalacion independiente | PASS |
| FRIO-3 | Suite de pruebas desde el clon | PASS |
| FRIO-4 | Arranque y comprobacion de salud | PASS |
| FRIO-5 | Consulta fundamentada y abstencion segura | PASS |

Evidencia de la primera ejecucion integral:

- Commit de referencia: 5fb4f1d.
- Archivos versionados recuperados: 259.
- Python: 3.13.10.
- Pruebas aprobadas: 530.
- Pruebas omitidas: 3.
- Subpruebas aprobadas: 227.
- Tiempo de pytest: 14.92 segundos.
- Comprobaciones funcionales de consulta: 10 de 10.
- Resultado: 5 de 5 etapas aprobadas.
- Codigo de salida: 0.
- Servidor detenido y puerto 8000 liberado.

La consulta documental recupero la fuente esperada del corpus,
incluyo una cita, devolvio el horario correcto y genero una
traza independiente.

La consulta sin evidencia produjo una abstencion segura
sin fuentes documentales.

### Fallos controlados

Los experimentos se realizaron sobre una copia aislada,
sin remotos configurados.

| Mutacion | Cambio provocado | Deteccion | Estado |
|---|---|---|---|
| MUT-01 | Puerto 8080 sustituido por 9090 | README-5 | PASS |
| MUT-02 | Python 3.13.10 sustituido por 3.12.10 | README-7 | PASS |
| MUT-03 | requirements-dev.txt excluido de Git | FRIO-2 | PASS |

MUT-01 y MUT-02 produjeron 7 de 8 comprobaciones aprobadas
y codigo de salida 1.

Los archivos modificados fueron restaurados posteriormente.

En MUT-03, el archivo requirements-dev.txt permanecio disponible
localmente, pero fue excluido del contenido versionado mediante
el commit experimental c7ceea5.

Resultados de MUT-03:

- Verificador tecnico: 8 de 8, codigo 0.
- Archivos recuperados por el clon: 258.
- Prueba en frio: 1 de 5, codigo 1.
- Fallo identificado: FRIO-2.
- Causa: requirements-dev.txt ausente en el clon.
- Etapas posteriores: no ejecutadas.

El experimento demuestra que la coherencia documental local
no garantiza por si sola la reproducibilidad desde Git.

El repositorio principal permanecio intacto durante las
tres mutaciones.

### Pruebas unitarias y regresion

- Pruebas especificas del README: 7 de 7.
- Tiempo de las pruebas especificas: 0.17 segundos.
- Suite global previa al cierre: 537 passed.
- Pruebas omitidas: 3.
- Subpruebas aprobadas: 227.
- Tiempo de la suite global: 17.22 segundos.
- Codigo de salida: 0.

Las tres omisiones corresponden a pruebas que requieren
una credencial real de Gemini.

### Decisiones tecnicas

- Preservar el historial academico existente del README.
- Separar la guia tecnica del registro historico de bloques.
- Documentar las variables de configuracion y los secretos.
- Ejecutar la prueba en frio sobre un clon temporal.
- Utilizar un entorno virtual independiente.
- Interpretar comandos admitidos sin ejecutar shell arbitrario.
- Utilizar el servidor E2E para validar el contrato funcional.
- Detener el servidor incluso ante fallos de consulta.
- Exigir cinco etapas aprobadas para emitir un resultado PASS.

### Limitaciones

- La instalacion inicial puede requerir acceso a Internet.
- La prueba en frio utiliza recuperacion y modelo simulados.
- No certifica la calidad semantica del proveedor real.
- No construye ni ejecuta las imagenes Docker.
- La legibilidad para terceros requiere revision humana.
- La ejecucion en Linux no ha sido certificada en este bloque.
- Los resultados no constituyen una certificacion de produccion.

### Reproduccion de las evidencias

Desde la raiz del repositorio:

```powershell
python contar_friccion.py --readme README.md
python verificar_readme.py
python probar_en_frio.py
python -m pytest -q -rs
```

## Bloque 45 - Documentación, transferencia y decisiones

**Unidad:** 3.6
**Etapa:** Preparación para el Gate 3.
**Estado del bloque:** En desarrollo.

### Lección 1 - Documentación de endpoints con ejemplos reales

**Estado técnico:** Validado localmente.
**Fecha de validación:** 10 de diciembre de 2026.

#### Objetivo

Implementar un mecanismo de documentación técnica reproducible
que permita mantener sincronizada la referencia de la API
con el comportamiento efectivo del servicio VyOps.

La documentación se construye automáticamente a partir
del contrato OpenAPI y de peticiones ejecutadas contra
la aplicación FastAPI.

Este enfoque evita mantener manualmente respuestas estáticas
que puedan quedar desactualizadas respecto del servicio.

#### Entregables

| Archivo | Responsabilidad | Estado |
|---|---|---|
| `ejemplos_api.py` | Inventario de doce peticiones ejecutables. | Validado |
| `generar_api_md.py` | Generador y comprobador documental. | Validado |
| `docs/api.md` | Referencia técnica de la API. | Validado |
| `tests/parciales/test_api_md.py` | Ocho pruebas automatizadas. | Validado |

#### Contrato de la API

La documentación utiliza el contrato OpenAPI 3.1.0
de VyOps API, versión 0.1.0.

| Método | Endpoint | Responsabilidad |
|---|---|---|
| GET | `/salud` | Comprobar el estado operativo del servicio. |
| POST | `/consultas` | Consultar el corpus documental municipal. |

El generador obtiene automáticamente las operaciones,
descripciones, parámetros, restricciones y modelos
de respuesta declarados en OpenAPI.

#### Inventario de ejemplos ejecutables

| ID | Operación | Escenario | HTTP |
|---|---|---|---:|
| E-01 | GET /salud | Servicio operativo. | 200 |
| E-02 | POST /consultas | Consulta con evidencia documental. | 200 |
| E-03 | POST /consultas | Consulta sin evidencia suficiente. | 200 |
| E-04 | POST /consultas | Campo obligatorio ausente. | 422 |
| E-05 | POST /consultas | Pregunta inferior al mínimo permitido. | 422 |
| E-06 | POST /consultas | Pregunta superior al máximo permitido. | 422 |
| E-07 | POST /consultas | Pregunta compuesta únicamente por espacios. | 422 |
| E-08 | POST /consultas | Intento de inyección de instrucciones. | 403 |
| E-09 | GET /salud | Modelo no disponible. | 503 |
| E-10 | POST /consultas | Modelo no disponible. | 503 |
| E-11 | GET /salud | Error interno controlado. | 500 |
| E-12 | POST /consultas | Error interno controlado. | 500 |

Los ejemplos almacenan las peticiones y las condiciones
de ejecución, pero no almacenan respuestas predefinidas.

Las respuestas se obtienen ejecutando las peticiones
contra la aplicación.

#### Distribución de respuestas HTTP

| Estado HTTP | Cantidad de ejemplos |
|---|---:|
| 200 | 3 |
| 403 | 1 |
| 422 | 4 |
| 500 | 2 |
| 503 | 2 |
| **Total** | **12** |

Se documentaron dos operaciones HTTP, cinco estados HTTP
distintos y ocho combinaciones de operación y estado HTTP.

#### Funciones del generador

| Función | Responsabilidad |
|---|---|
| `regla` | Interpretar restricciones declaradas en OpenAPI. |
| `esquema_de` | Resolver referencias a esquemas OpenAPI. |
| `curl` | Construir comandos de reproducción de peticiones. |
| `ejecutar` | Ejecutar peticiones y obtener sus respuestas. |
| `ruta_de` | Asociar los ejemplos con sus operaciones. |
| `seccion_ejemplo` | Generar la representación documental de un ejemplo. |
| `seccion_operacion` | Documentar una operación HTTP. |
| `seccion_errores` | Documentar los contratos de error. |
| `sin_ejemplos` | Identificar operaciones sin cobertura documental. |
| `documento` | Construir la referencia técnica completa. |
| `main` | Gestionar la generación y comprobación documental. |

Se incorporaron adicionalmente dos funciones auxiliares:

| Función | Responsabilidad |
|---|---|
| `abrir_cliente` | Preparar condiciones de ejecución controladas. |
| `normalizar_respuesta` | Normalizar identificadores dinámicos de trazabilidad. |

#### Reproducibilidad y determinismo

El generador utiliza proveedores simulados, directorios
temporales para los registros y condiciones controladas
para reproducir los escenarios HTTP 500 y 503.

Los identificadores dinámicos de trazabilidad se normalizan
mediante un marcador documental, conservando las respuestas,
fuentes y estados obtenidos durante la ejecución.

La generación repetida y la comprobación conservaron
la misma huella SHA-256 del documento en el entorno Windows
utilizado durante la validación.

```text
BAEA2BA5CF3594F49592D9901051DE656BFB3D492937C93529DB12CA981F2070
```

| Indicador | Resultado |
|---|---:|
| Líneas del documento | 364 |
| Caracteres del documento | 9568 |
| Ejemplos ejecutados | 12 |
| Generación reproducible | PASS |
| Comprobación sin modificar el documento | PASS |

La compatibilidad de los ejemplos HTTP se comprobo en
Windows y Ubuntu 24.04.5 LTS con Python 3.13.10.
Esta comprobacion se limita a los escenarios ejecutados.

#### Mutaciones controladas

Se ejecutaron tres pruebas negativas para demostrar
que el comprobador detecta inconsistencias documentales.

Las mutaciones se realizaron exclusivamente sobre copias
temporales e independientes de los archivos del proyecto.

| ID | Mutación | Detección | Recuperación |
|---|---|---|---|
| M01 | Modificación de una respuesta del servicio. | PASS | PASS |
| M02 | Incorporación de un endpoint sin ejemplos. | PASS | PASS |
| M03 | Modificación manual del documento generado. | PASS | PASS |

##### M01 - Modificación de una respuesta del servicio

Se modificó el mensaje de bloqueo por seguridad
exclusivamente en la copia temporal.

El comprobador detectó que la documentación estaba
desactualizada y devolvió código de salida 1.

La regeneración incorporó el nuevo mensaje y permitió
recuperar el código de salida 0.

##### M02 - Operación sin ejemplos

Se incorporó temporalmente la operación GET `/version`
sin registrar un ejemplo ejecutable.

Tanto el generador como el comprobador identificaron
la operación faltante y devolvieron código de salida 1.

El documento existente permaneció sin modificaciones.

Después de restaurar el servicio de la copia temporal,
el comprobador volvió a devolver código de salida 0.

##### M03 - Modificación manual de la documentación

Se modificó manualmente el límite documentado de longitud
de una pregunta, pasando de 500 a 600 caracteres,
sin modificar el contrato real del servicio.

El comprobador detectó la inconsistencia y devolvió
código de salida 1.

La regeneración restauró el contenido correcto
y recuperó la huella SHA-256 original.

#### Incidencia de portabilidad durante las mutaciones

La primera preparación de las copias mediante PowerShell
presentó errores al interpretar nombres de archivos
con caracteres Unicode escapados por Git.

El procedimiento inicial tampoco detenía la preparación
ante errores de copia no terminantes.

La incidencia se corrigió utilizando Python y el comando
`git ls-files -z`, que permite recuperar los nombres reales
de los archivos sin representaciones escapadas.

Se incorporó una comprobación SHA-256 individual
para verificar la integridad de cada archivo copiado.

| Indicador | Resultado |
|---|---:|
| Copias temporales verificadas | 3 |
| Archivos verificados por copia | 264 |
| Comprobaciones de integridad | 792 |
| Copias funcionalmente validadas | 3 de 3 |
| Mutaciones detectadas | 3 de 3 |
| Recuperaciones exitosas | 3 de 3 |

Las copias utilizaron las dependencias Python instaladas
en el entorno virtual existente, manteniendo archivos
del proyecto independientes.

El repositorio principal permaneció intacto durante
las mutaciones.

#### Pruebas automatizadas

Se implementaron ocho pruebas en
`tests/parciales/test_api_md.py`.

| Prueba | Resultado |
|---|---|
| `test_curl_de_un_get` | PASS |
| `test_curl_de_un_post_lleva_cabecera_y_cuerpo` | PASS |
| `test_regla_resume_longitud_y_formato` | PASS |
| `test_las_rutas_se_documentan_bajo_su_operacion` | PASS |
| `test_comprobar_detecta_un_documento_viejo` | PASS |
| `test_comprobar_acepta_el_documento_nuevo` | PASS |
| `test_todas_las_operaciones_tienen_ejemplos` | PASS |
| `test_una_operacion_sin_ejemplos_se_nombra` | PASS |

Las pruebas utilizan directorios temporales y monkeypatch
para evitar modificaciones sobre la documentación original.

Resultado de las pruebas parciales:

```text
8 passed in 2.50s
```

#### Validación integral

| Comprobación | Resultado |
|---|---|
| Generación documental | PASS |
| Comprobación documental | PASS |
| Cobertura de operaciones | PASS |
| Reproducibilidad documental | PASS |
| Mutaciones controladas | 3 de 3 |
| Pruebas parciales | 8 de 8 |
| Suite global | 545 passed |
| Pruebas omitidas | 3 |
| Subtests aprobados | 227 |
| Tiempo de ejecución global | 11.58 segundos |
| Integridad de dependencias | PASS |
| Comprobación de formato Git | PASS |

Las tres pruebas omitidas corresponden a escenarios
que requieren GEMINI_API_KEY.

No se detectaron regresiones respecto de la línea base
del bloque 44.

#### Evolución de las pruebas del proyecto

| Etapa | Pruebas aprobadas |
|---|---:|
| Bloque 42 | 502 |
| Bloque 43 | 530 |
| Bloque 44 | 537 |
| Bloque 45 - Lección 1 | 545 |

#### Reproducción de las evidencias

Desde la raíz del proyecto, con el entorno virtual activo:

```powershell
python generar_api_md.py
python generar_api_md.py --comprobar
python -m pytest tests/parciales/test_api_md.py -q
python -m pytest -q -rs
python -m pip check
```

#### Decisiones de implementación

- Utilizar OpenAPI como fuente del contrato técnico.
- Ejecutar peticiones reales contra la aplicación mediante TestClient.
- Evitar almacenar respuestas estáticas en el inventario de ejemplos.
- Utilizar proveedores simulados para obtener resultados reproducibles.
- Normalizar únicamente los identificadores dinámicos de trazabilidad.
- Aislar temporalmente los registros generados durante las pruebas.
- Rechazar operaciones que no dispongan de ejemplos ejecutables.
- Mantener la documentación generada bajo control de versiones.
- Detectar modificaciones manuales mediante comparación documental.
- Ejecutar las mutaciones sobre copias independientes del proyecto.

#### Alcance y limitaciones

La referencia técnica documenta el comportamiento ejecutado
en condiciones controladas con proveedores simulados.

No certifica la calidad de las respuestas del modelo real
ni el comportamiento de los proveedores externos.

VyOps no dispone actualmente de rutas parametrizadas.
Por esta razón, la prueba académica de asociación de rutas
se adaptó a las operaciones municipales existentes.

La respuesta HTTP 503 de GET `/salud` presenta una estructura
diferente del contrato común de errores.

Esta diferencia se documentó explícitamente sin modificar
el comportamiento del servicio.

El comprobador garantiza la presencia de ejemplos por operación,
pero todavía no exige automáticamente un ejemplo por cada
estado HTTP declarado.

#### Estado de cierre de la lección

La implementación, las pruebas negativas, las pruebas unitarias
y la validación integral se encuentran aprobadas localmente.

### Leccion 2 - Prueba de transferencia tecnica

**Fecha:** 10 de diciembre de 2026.

**Estado tecnico:** transferencia tecnica en homelab completada y validada integralmente.

**Modalidad activa:** homelab.

Dos pasadas asistidas en un entorno Ubuntu independiente
del equipo habitual de desarrollo.

La modalidad independiente conserva los requisitos originales
de tiempo, preguntas al autor y autonomia del lector.

#### Objetivo

Comprobar que las instrucciones de instalacion, configuracion,
arranque y consumo de la API permiten reproducir el prototipo
en otro entorno operativo.

#### Resultados comparativos

| Indicador | Primera pasada | Segunda pasada |
|---|---:|---:|
| Python | 3.13.10 | 3.13.10 |
| Instalacion de dependencias | 101.168 s | 88.466 s |
| Primera respuesta fundamentada | 383 s | 437 s |
| Pruebas aprobadas | 545 | 552 |
| Pruebas omitidas | 3 | 3 |
| Subpruebas aprobadas | 227 | 227 |
| Escenarios aprobados | 4 | 4 |
| Escenarios parciales | 1 | 1 |
| Escenarios fallidos | 1 | 1 |
| Meta temporal de 30 minutos | Cumplida | Cumplida |
| Autonomia independiente | No evaluada | No evaluada |

La medicion temporal comienza con la clonacion del repositorio
y excluye la preparacion previa del interprete Python.

La segunda instalacion reutilizo la cache de dependencias.
La reduccion del tiempo no se atribuye a cambios del producto.

#### Observaciones de transferencia

| Clasificacion | Cantidad |
|---|---:|
| Observaciones totales | 10 |
| Observaciones resueltas | 6 |
| Observaciones declaradas | 4 |
| Observaciones pendientes | 0 |
| Limitaciones unicas | 2 |

Las observaciones T-01 a T-06 corresponden a mejoras de
documentacion y compatibilidad del entorno.

Las observaciones T-07 y T-09 corresponden a LIM-10:
pertinencia del documento recuperado.

Las observaciones T-08 y T-10 corresponden a LIM-11:
suficiencia del fragmento recuperado.

#### Validacion HTTP multiplataforma

| Entorno y cliente | Resultado |
|---|---:|
| Windows con Python | 10/10 |
| Ubuntu con Bash | 10/10 |
| Ubuntu con Python | 10/10 |
| HTTP 500 mediante excepciones controladas | 2/2 |

Las comprobaciones externas verificaron los estados HTTP
esperados y la estructura de las respuestas.

Las tareas funcionales de transferencia evaluaron ademas
la pertinencia y suficiencia del contenido recuperado.

Los escenarios HTTP 500 se comprobaron dentro del proceso
mediante excepciones controladas.

#### Archivos y trazabilidad

| Archivo | Proposito |
|---|---|
| `transferencia.py` | Registro estructurado de pasadas y observaciones. |
| `registrar_transferencia.py` | Generacion del registro documental. |
| `verificar_transferencia.py` | Verificacion de criterios de transferencia. |
| `docs/prueba_transferencia.md` | Registro generado de la actividad. |
| `docs/limitaciones.md` | Limitaciones y evidencias asociadas. |

Consultar el [registro de transferencia](docs/prueba_transferencia.md)
y las [limitaciones conocidas](docs/limitaciones.md).

#### Integridad y limpieza del entorno

Se conservaron 40 evidencias verificadas mediante SHA-256
y su manifiesto de integridad fuera del repositorio.

Los recursos temporales identificados durante la actividad
fueron eliminados del entorno Ubuntu.

No se modificaron los servicios productivos del servidor.

#### Alcance de la validacion

- Las dos pasadas utilizaron el recuperador simulado.
- No constituyen una certificacion del recuperador real con ChromaDB.
- LIM-10 y LIM-11 permanecen vigentes.
- El cumplimiento temporal por si solo no acredita TRA-2.
- La modalidad homelab exige diez criterios tecnicos adicionales.
- La modalidad independiente exige autonomia y cero preguntas al autor.
- La actividad CORE completara la trazabilidad con la matriz de riesgos.

#### Validacion historica previa a la adaptacion

Fecha de validacion: 2026-12-10.

| Comprobacion | Resultado |
|---|---|
| Pruebas globales aprobadas | 557 |
| Pruebas omitidas | 3 |
| Subpruebas aprobadas | 227 |
| Pruebas fallidas | 0 |
| Tiempo de ejecucion global | 13.32 s |
| Pruebas de transferencia | 5/5 |
| Mutaciones controladas | 5/5 |
| Archivos conservados durante las mutaciones | 7/7 |
| Referencia API vigente | PASS |
| Verificador README | 8/8 |
| Verificador de riesgos | 6/6 |
| Verificador de transferencia original | 5/6 |
| Integridad Git | PASS |

Huella historica anterior a la adaptacion: 3a78e1d0eac8.

##### Mutaciones controladas

| Mutacion | Regla | Resultado |
|---|---|---|
| Pregunta adicional | TRA-2 y TRA-3 | PASS |
| Observacion incoherente | TRA-3 | PASS |
| Correccion documental inexistente | TRA-4 | PASS |
| Producto sin referencia a limitacion | TRA-5 | PASS |
| Registro desactualizado | TRA-6 | PASS |

Las mutaciones se ejecutaron sobre copias aisladas en memoria.
Los datos y archivos originales conservaron su integridad.

##### Pruebas automatizadas

Archivo: `tests/parciales/test_transferencia.py`.

- `test_la_meta_exige_tiempo_y_cero_preguntas`.
- `test_las_preguntas_de_cada_pasada_coinciden`.
- `test_una_pregunta_de_mas_se_detecta`.
- `test_un_producto_sin_limitacion_no_pasa`.
- `test_la_huella_cambia_si_cambia_una_observacion`.

Resultado: 5 pruebas aprobadas en 0.07 segundos.

##### Cierre tecnico

La transferencia tecnica se considera completada mediante
la modalidad alternativa ejecutada por el autor en el homelab.

Las 40 evidencias verificadas corresponden al respaldo
acumulado de ambas pasadas, no exclusivamente a la segunda.

Estado de esta validacion historica: Completado.


#### Adaptacion metodologica de transferencia de VyOps

Fecha de validacion: 2026-12-10.

VyOps incorpora dos modalidades de transferencia:

| Modalidad | Criterio | Resultado |
|---|---|---|
| Independiente | Tiempo, cero preguntas y autonomia | No acreditada |
| Homelab | Diez criterios de transferencia tecnica | Aprobada |

La modalidad activa es homelab.

La adaptacion conserva las mediciones originales y no convierte
las preguntas no evaluadas en cero preguntas.

##### Criterios de aceptacion homelab

| ID | Criterio | Resultado |
|---|---|---|
| HT-01 | Dos entornos limpios | PASS |
| HT-02 | Instalaciones desde cero | PASS |
| HT-03 | Primera respuesta dentro de 30 minutos | PASS |
| HT-04 | Suite de pruebas aprobada | PASS |
| HT-05 | Reproducibilidad de escenarios | PASS |
| HT-06 | Correcciones documentales verificadas | PASS |
| HT-07 | Integridad del respaldo registrado | PASS |
| HT-08 | Limitaciones documentadas y trazables | PASS |
| HT-09 | Ausencia de observaciones pendientes | PASS |
| HT-10 | Limpieza y conservacion del entorno | PASS |

Resultado de los criterios homelab: 10/10.

##### Resultados de la adaptacion

| Indicador | Resultado |
|---|---|
| Verificador de transferencia adaptado | 6/6 |
| Criterios homelab | 10/10 |
| Pruebas originales de transferencia | 5/5 |
| Nuevas pruebas de transferencia | 15/15 |
| Total de pruebas de transferencia | 20/20 |
| Mutaciones originales | 5/5 |
| Mutaciones homelab | 10/10 |
| Mutaciones de huella | 4/4 |
| Mutaciones acumuladas | 19/19 |
| Archivos conservados en mutaciones homelab | 8/8 |
| Evidencias externas verificadas | 40/40 |
| Observaciones pendientes | 0 |
| Limitaciones unicas declaradas | 2 |
| Integridad Git | PASS |

Huella vigente del registro: ccc224c27aad.

##### Pruebas adicionales de transferencia

Archivo: `tests/parciales/test_transferencia.py`.

- `test_homelab_cumple_los_diez_criterios`.
- `test_homelab_rechaza_cada_criterio_incumplido`.
- `test_modalidad_homelab_aprueba_tra2`.
- `test_modalidad_independiente_rechaza_asistencia`.
- `test_modalidad_independiente_acepta_meta_original`.
- `test_modalidad_desconocida_es_rechazada`.

La prueba parametrizada de incumplimiento cubre los diez
criterios HT de manera individual.

Resultado acumulado: 20 pruebas aprobadas en 0.22 segundos.

##### Integridad del registro y las evidencias

El registro incorpora a su huella la modalidad activa,
las modalidades disponibles, los datos homelab y las
40 huellas SHA-256 de las evidencias externas.

El manifiesto final fue verificado fisicamente antes
de incorporar sus datos al registro.

SHA-256 del manifiesto:

dfb0c3f84f643c8d7ee65c84d57c92e664e0c136b79fdc4ed51b30cf56f15923

El respaldo contiene 40 archivos verificados y el
manifiesto final, con un total de 41 archivos.

El verificador del repositorio comprueba la coherencia
del registro, no recalcula los archivos externos.

##### Reproduccion de las comprobaciones

Desde la raiz del proyecto, con el entorno virtual activo:

```powershell
python registrar_transferencia.py --escribir
python verificar_transferencia.py
python -m pytest tests/parciales/test_transferencia.py -q
```

Consultar el [registro generado](docs/prueba_transferencia.md).

##### Alcance de la adaptacion

- La reproducibilidad no equivale a exito funcional.
- No se acredita autonomia de un lector independiente.
- No se certifica el comportamiento del recuperador real.
- No se certifica el estado actual del homelab.
- La huella del registro no constituye una firma digital.
- Las limitaciones LIM-10 y LIM-11 permanecen vigentes.

##### Validacion integral definitiva de la leccion 2

Fecha de validacion: 2026-12-10.

| Comprobacion | Resultado |
|---|---|
| Pruebas globales aprobadas | 572 |
| Pruebas omitidas | 3 |
| Subpruebas aprobadas | 227 |
| Pruebas fallidas | 0 |
| Tiempo de ejecucion global | 10.33 s |
| Pruebas de transferencia | 20/20 |
| Mutaciones controladas acumuladas | 19/19 |
| Verificador README | 8/8 |
| Verificador transferencia | 6/6 |
| Verificador riesgos | 6/6 |
| Criterios homelab | 10/10 |
| Referencia API vigente | PASS |
| Integridad de dependencias | PASS |
| Integridad Git | PASS |

Las tres pruebas omitidas corresponden a escenarios
que requieren GEMINI_API_KEY.

No se detectaron regresiones en la suite global.

Huella vigente del registro de transferencia: ccc224c27aad.

Huella vigente de la matriz de riesgos: 995b942e36c3.

##### Evolucion de las pruebas del proyecto

| Etapa | Pruebas aprobadas |
|---|---:|
| Bloque 42 | 502 |
| Bloque 43 | 530 |
| Bloque 44 | 537 |
| Bloque 45 - Leccion 1 | 545 |
| Segunda pasada de transferencia | 552 |
| Validacion original de transferencia | 557 |
| Validacion definitiva homelab | 572 |

##### Reproduccion de la validacion integral

```powershell
python generar_api_md.py --comprobar
python verificar_readme.py
python verificar_transferencia.py
python verificar_riesgos.py
python -m pytest tests/parciales/test_transferencia.py -q
python -m pytest -q -rs
python -m pip check
git diff --check
```

##### Estado de cierre

La transferencia tecnica en homelab cumple los diez
criterios de aceptacion definidos para VyOps.

Las dos pasadas, las correcciones documentales, las
evidencias y las limitaciones conservan su trazabilidad.

La modalidad independiente conserva sus requisitos
originales y no se considera acreditada.

Las limitaciones LIM-10 y LIM-11 permanecen vigentes
y seran incorporadas a la trazabilidad de la actividad CORE.

Estado tecnico de la leccion 2: Completado.


### Leccion 3 - CORE: decisiones y limitaciones

**Unidad:** 3.6.

**Estado tecnico:** Validado localmente.

#### Objetivo

Consolidar las decisiones tecnicas y las limitaciones
conocidas del prototipo, manteniendo su trazabilidad
con los riesgos, las evidencias y las pruebas automatizadas.

#### Documentos y verificadores

| Componente | Archivo |
|---|---|
| Registro de decisiones | [docs/decisiones.md](docs/decisiones.md) |
| Inventario de limitaciones | [docs/limitaciones.md](docs/limitaciones.md) |
| Matriz de riesgos | [docs/matriz_riesgos.md](docs/matriz_riesgos.md) |
| Verificador de decisiones | `verificar_decisiones.py` |
| Verificador de riesgos | `verificar_riesgos.py` |
| Regresiones de recuperacion | `tests/parciales/test_recuperar.py` |

#### Inventario consolidado

| Indicador | Cantidad |
|---|---:|
| Decisiones vigentes | 12 |
| Campos por decision | 6 |
| Limitaciones conocidas | 11 |
| Origenes de limitaciones | 13 |
| Riesgos registrados | 12 |
| Referencias de evidencia | 32 |
| Observaciones de producto de transferencia | 4 |
| Limitaciones unicas de transferencia | 2 |

#### Actualizacion de riesgos

Se amplio R12 para incorporar las observaciones T-07,
T-08, T-09 y T-10, asociadas a LIM-10 y LIM-11.

Se conservaron las puntuaciones inherentes y residuales,
las evidencias existentes y el estado de aceptacion
del riesgo dentro del alcance academico.

El verificador de riesgos incorpora las observaciones
de producto de transferencia como origen adicional
de limitaciones conocidas.

Huella anterior: 995b942e36c3.

Huella actual: bbbd5842ba6b.

#### Pruebas de regresion

Se incorporaron las siguientes pruebas:

- `test_limitacion_lim_10_documento_no_pertinente`.
- `test_limitacion_lim_11_contexto_insuficiente`.

Ambas utilizan el corpus existente, el recuperador
simulado y la generacion documental determinista.

Las pruebas comprueban la reproduccion de los hallazgos
y las fuentes citadas, no la correccion de los defectos.

Resultado: 8 pruebas de recuperacion aprobadas,
incluidas las 2 nuevas regresiones, en 1.52 segundos.

#### Evolucion de las verificaciones

| Etapa | Decisiones | Riesgos |
|---|---:|---:|
| Diagnostico inicial | 4/7 | 6/6 |
| Ampliacion de R12 | 5/7 | 4/6 |
| Incorporacion de transferencia | 5/7 | 5/6 |
| Regeneracion de la matriz | 5/7 | 6/6 |
| Regresiones de recuperacion | 5/7 | 6/6 |
| Decisiones incorporadas al README | 6/7 | 6/6 |
| Limitaciones incorporadas al README | 7/7 | 6/6 |

Las fallas intermedias fueron esperadas y permitieron
comprobar la deteccion de inconsistencias documentales.

#### Validacion documental

- Verificador de decisiones: 7/7.
- Verificador README: 8/8.
- Verificador de riesgos: 6/6 en su ultima ejecucion.
- Integridad Git: PASS.

#### Reproduccion de las comprobaciones

```powershell
python verificar_decisiones.py
python verificar_riesgos.py
python verificar_readme.py
python -m pytest tests/parciales/test_recuperar.py -q
```

#### Alcance

- Se conserva el comportamiento funcional del prototipo.
- No se modifican los algoritmos de recuperacion.
- No se modifican las puntuaciones de riesgo.
- Las regresiones no consumen la API de Gemini.
- La validacion real del proveedor se realiza por separado.
- La actividad CORE requiere completar las mutaciones,
  las pruebas automatizadas y la validacion integral.


#### Resultados de la validacion integral

Fecha de validacion: 11 de diciembre de 2026.

| Componente | Resultado |
|---|---|
| Verificador de decisiones | 7/7 - PASS |
| Verificador de riesgos | 6/6 - PASS |
| Verificador README | 8/8 - PASS |
| Verificador de transferencia | 6/6 - PASS |
| Total comprobaciones | 27/27 |
| Mutaciones detectadas | 6/6 |
| Archivos intactos durante mutaciones | 272/272 |
| Pruebas globales aprobadas | 581 |
| Pruebas omitidas | 3 |
| Subpruebas aprobadas | 227 |
| Pruebas fallidas | 0 |
| Tiempo de ejecucion global | 10.79 segundos |
| Dependencias | Sin conflictos |
| Integridad Git | PASS |

#### Pruebas de mutacion

| Caso | Defecto introducido | Regla detectada |
|---|---|---|
| M01 | D-03 sin costo | DEC-1 y DEC-2 |
| M02 | D-06 con alternativas insuficientes | DEC-2 |
| M03 | D-04 omitida del README | DEC-3 |
| M04 | MP-01 con limitacion no registrada | DEC-4 |
| M05 | LIM-03 asociada a R99 inexistente | DEC-5 |
| M06 | LIM-05 omitida del README | DEC-6 |

Las seis mutaciones fueron detectadas correctamente.
Se utilizaron copias temporales independientes.

Los 272 archivos originales seleccionados conservaron
sus huellas SHA-256. Las copias fueron eliminadas.

#### Pruebas automatizadas del CORE

Archivo: `tests/parciales/test_decisiones.py`.

- Lectura de decisiones y sus campos.
- Deteccion de decisiones sin costo.
- Lectura del inventario de limitaciones.
- Cobertura de los origenes declarados.
- Deteccion de limitaciones no registradas.
- Validacion de identificadores exactos.
- Trazabilidad de los origenes en los riesgos.

Resultado parcial: 7 pruebas aprobadas en 1.38 segundos.

La actividad incorpora 9 pruebas nuevas respecto
de la leccion anterior: 7 del verificador y 2
regresiones de recuperacion.

#### Estado y alcance de la validacion

La validacion tecnica local del CORE es satisfactoria.

La comprension documental por una persona independiente
permanece sin evaluar.

Las tres pruebas omitidas corresponden a la validacion
del proveedor real con GEMINI_API_KEY.

La validacion real de Gemini se realizara por separado
antes del Gate 3.

---

## Derechos de autor y propiedad intelectual

**Copyright © 2026 Ricardo Alarcón. Todos los derechos reservados.**

VyOps es un proyecto de desarrollo de software cuya autoría corresponde a Ricardo Alarcón.

El código fuente, la documentación y los materiales originales están protegidos por derechos de autor. Su publicación en GitHub no constituye una autorización general para copiarlos, modificarlos, distribuirlos o utilizarlos comercialmente.

Para más información, consulta el archivo [LICENSE](LICENSE).

Este proyecto se desarrolla en el contexto académico del programa SkillNest, sin perjuicio de las condiciones de propiedad intelectual aplicables al programa.
