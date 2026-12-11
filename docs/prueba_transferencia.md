# Prueba de transferencia

Documento generado desde transferencia.py.
No editar manualmente.

Fecha: 2026-12-10
Lector: Autor de VyOps en homelab Ubuntu 24.04.5 LTS
Huella del registro: ccc224c27aad

## Meta y metodologia

- Tiempo maximo: 30 minutos.
- Preguntas al autor en modalidad independiente: 0.
- Modalidad activa: homelab.
- Modalidades disponibles: independiente y homelab.
- Homelab: metodologia tecnica adaptada a VyOps.
- Independiente: conserva los requisitos originales.
- La ejecucion asistida no acredita autonomia.
- No se realizo una transferencia humana independiente.
- Las mediciones ausentes no equivalen a cero.

## Pasadas

| Pasada | Fecha | Minutos | Preguntas al autor | Asistida | Independiente | Resultado |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-10 | 6.38 | No evaluadas | Si | No | Meta temporal cumplida; autonomia no evaluada |
| 2 | 2026-12-10 | 7.28 | No evaluadas | Si | No | Meta temporal cumplida; autonomia no evaluada |

## Criterios de transferencia tecnica en homelab

La modalidad homelab exige el cumplimiento de los diez criterios.
Su evaluacion se realiza mediante verificar_transferencia.py.

| ID | Criterio | Evidencia registrada |
| --- | --- | --- |
| HT-01 | Dos entornos limpios | [1, 2] |
| HT-02 | Instalaciones desde cero | [1, 2] |
| HT-03 | Primera respuesta en maximo 30 minutos | 383 segundos, 437 segundos |
| HT-04 | Suite de pruebas aprobada | 545 pruebas, 552 pruebas |
| HT-05 | Reproducibilidad de escenarios | Comparacion individual de las seis tareas |
| HT-06 | Correcciones documentales | T-01, T-02, T-03, T-04, T-05, T-06 |
| HT-07 | Integridad del respaldo registrado | 40 archivos verificados |
| HT-08 | Limitaciones trazables | LIM-10, LIM-11 |
| HT-09 | Observaciones sin pendientes | 0 pendientes |
| HT-10 | Limpieza del entorno | Registro de recursos, puertos y contenedores |

## Reproducibilidad de escenarios

| Escenario | Pasada 1 | Pasada 2 |
| --- | --- | --- |
| tarea1 | aprobado | aprobado |
| tarea2 | aprobado | aprobado |
| tarea3 | fallido | fallido |
| tarea4 | aprobado | aprobado |
| tarea5a | parcial | parcial |
| tarea5b | aprobado | aprobado |

La reproducibilidad no equivale a exito funcional.
Los resultados parciales y fallidos se conservan.

## Respaldo e integridad de evidencias

- Fecha de validacion: 2026-12-10.
- Manifiesto: SHA256SUMS_final.txt.
- SHA-256 del manifiesto: dfb0c3f84f643c8d7ee65c84d57c92e664e0c136b79fdc4ed51b30cf56f15923.
- Archivos verificados: 40.
- Archivos incorrectos: 0.
- Archivos totales: 41.

Las evidencias originales se conservan fuera del repositorio.
La verificacion del registro no recalcula los archivos externos.

| Archivo | SHA-256 registrado |
| --- | --- |
| SHA256SUMS_pasada1.txt | b29e87184a8621d0eb694054b23df1ecdb1da34bf2909b9eec6ded86e85edc8b |
| contenedores_antes.txt | 228f73b2ba3876ce43852348b1e4da1aaf75fb7fcfdd6f9eacf17488e8a73e2c |
| contenedores_antes_pasada2.txt | 228f73b2ba3876ce43852348b1e4da1aaf75fb7fcfdd6f9eacf17488e8a73e2c |
| contenedores_despues_pasada1.txt | 228f73b2ba3876ce43852348b1e4da1aaf75fb7fcfdd6f9eacf17488e8a73e2c |
| contenedores_despues_pasada2.txt | 228f73b2ba3876ce43852348b1e4da1aaf75fb7fcfdd6f9eacf17488e8a73e2c |
| disco_antes.txt | 9a2585da1a26dfc251a3b0d634f924716c2088da43242d0a39f6004f8881ac50 |
| disco_despues_pasada2.txt | 7d4403c07862b349a4378c4ada5aa3d15a2241f0e07b6555ecf6deb6753c3f12 |
| memoria_antes.txt | 98fe1430adea8eb404cda6f80fa4b6e865e9b221d9e17f21ffef91e0f9db6595 |
| memoria_despues_pasada2.txt | 3414e818eba033ff680674382cfb64642000a420e856f68f5be2fe153341f124 |
| pasada1.pid | ff89ddc2f569a9c1d538f5d2994b3c6d80ffb1537f2b23da514174c72dbf45d9 |
| pasada1_inicio.txt | f298466e9548d8fe44e1a9ae3c5bc8c13d73574efa770e48d87b7c553230580b |
| pasada1_primera_respuesta.txt | e5d6d13122553486ae63ab0eda52e2c143517bc879cffeaa2913689ed32c8077 |
| pasada1_servidor.log | 022e1078b83e755e94b721f06afc6ac0d49d0c51e59ac389d4d01f063da57caa |
| pasada1_tarea1.txt | da9972d91732fbf119635542b58d1645e65ba4ff19808f7246b8fa183aa0db3b |
| pasada1_tarea2.txt | 3ba953da7feddc94ee061c26259eab9d881af4c72fcb24bd4bb239c51dea688d |
| pasada1_tarea3.txt | 5904a54b666c2051b5fe857ceedd024a086f57dd7d887d76619527d4d62a541b |
| pasada1_tarea4.txt | a551164b7fbd1400d0fb453e0a103ec18e0ca7c5585afe3a7d4da59d4d4275af |
| pasada1_tarea5a.txt | 90d944d1632034d471b28c1cb0b07604541c8901f457b13644f5b3efc98a4265 |
| pasada1_tarea5b.txt | b0af30b0b964412e13295ee118ec8118c520a9f6fa7fb3836503b17a62b2c6e7 |
| pasada2.pid | bb6ee4b25e8fb52dc9618fdaa7092dab0b104855c6016225763af85ea866e1cb |
| pasada2_503.pid | f708c8f121f2f5d991e5e79585969ad5394d1e92df9a7f5fed533398a9b8d61f |
| pasada2_api.txt | e3a66ec25c1a10ef21a7e4f0432a56e0b117fbca97e5be8ae18567c9c3e55a93 |
| pasada2_ejemplos_503.txt | d4c9e77d1dd6f50344aa1ed2f1c9e4d69a1cdbad0cc9c697b3ef15dd5e1ed7fa |
| pasada2_ejemplos_http.txt | c8040651517844ae0a3f3c136ce9fa456fada39c90bf7f2ca59433a274a9bdc2 |
| pasada2_inicio.txt | ba96b432d00020cf617cb1c1e200b6efd49b869856ddb0118cade14aeed8dca0 |
| pasada2_primera_respuesta.txt | ea54bd1a05ab3ff48aa7d3488e90eadc865311a249e0d781849bb12a035fdd59 |
| pasada2_pytest.txt | fb9b62ba55e51f6eb73fc8e00cdd8ec891ab5794319b6c98ef07df2ebb257c86 |
| pasada2_pytest_exit.txt | 9a271f2a916b0b6ee6cecb2426f0b3206ef074578be55d9bc94f6f3fe3ab86aa |
| pasada2_readme.txt | 274e884b4d01121b45367ca822566e546d7e49dcfb7921b1f70c31e20c3fe6ca |
| pasada2_riesgos.txt | 6ac95862d4d253639fad2fd476e961ea5b6936730b0354d52cb60b0d47f3f9e3 |
| pasada2_servidor.log | 0d7f6335e38aae807dc1e5299b6db4b277e5c55da56539f0c5651daf4e0c5f7d |
| pasada2_servidor_503.log | 7f279c5ec321f3ad67d7e81d7f7b57d4c484dd70353bd0b19fdfb94d876634ca |
| pasada2_tarea1.txt | 4301c9c75f82a7cdba3272a15011dd10d9909035bd2f37ce5d35e33d17f7fe62 |
| pasada2_tarea2.txt | e635ad19720ad0d7df53ce9712499c42b4081980566ec9df9bc3b2516c431c1b |
| pasada2_tarea3.txt | 7fd330e400c2b333977bc293e8e624b1b0a0d1ab207e898a31e4e2e4da3c53c3 |
| pasada2_tarea4.txt | dbd7ce1ef1b2e56486915e4b68c4fb91a8a35bfb20a5257d7f98e763f6a498c3 |
| pasada2_tarea5a.txt | 6076d979a7713cca737fa3323cfa0ef554c32e91a0745fe8ffaaac300382fc90 |
| pasada2_tarea5b.txt | 952aa8be7125271dad2855d199c6e51b9a8cfa6596a3510c2b8296af838cbb46 |
| puertos_antes.txt | ea363c15ea486f35f98ea9f94e1213a56784eab97eff2ee36cbc53ec8b8462cc |
| puertos_despues_pasada2.txt | ea363c15ea486f35f98ea9f94e1213a56784eab97eff2ee36cbc53ec8b8462cc |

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
- Evidencias verificadas acumuladas hasta esta pasada: 15.

### Pasada 2

- Sistema: Ubuntu 24.04.5 LTS.
- Python: 3.13.10.
- Commit: `a0ad83fcbe28d93298a65e6edf7aedffb6d890ea`.
- Inicio: 2026-12-10T21:23:58-03:00.
- Primera respuesta: 2026-12-10T21:31:15-03:00.
- Tiempo: 437 segundos.
- Alcance: Desde clonacion; excluye preparacion de Python.
- Pruebas aprobadas: 552.
- Pruebas omitidas: 3.
- Subpruebas: 227.
- Escenarios aprobados: 4.
- Escenarios parciales: 1.
- Escenarios fallidos: 1.
- Evidencias verificadas acumuladas hasta esta pasada: 40.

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
| T-09 | 2 | tarea 3 | ejecucion_funcional | Se reprodujo la recuperacion de un documento de reclamos ante una consulta de cancelacion. | No | producto | Conservar LIM-10 y registrar su reproducibilidad en la segunda pasada. | declarada |
| T-10 | 2 | tarea 5A | ejecucion_funcional | Se reprodujo la recuperacion de la seccion de alcance en lugar de los requisitos generales. | No | producto | Conservar LIM-11 y registrar su reproducibilidad en la segunda pasada. | declarada |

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
| T-09 | No aplica | No aplica | LIM-10 | pasada2_tarea3.txt |
| T-10 | No aplica | No aplica | LIM-11 | pasada2_tarea5a.txt |

## Resumen

- Pasada 1: 6.38 min, preguntas: No evaluadas, Meta temporal cumplida; autonomia no evaluada
- Pasada 2: 7.28 min, preguntas: No evaluadas, Meta temporal cumplida; autonomia no evaluada
- 10 observaciones: 6 resueltas, 4 declaradas, 0 pendientes

## Alcance y limitaciones de la prueba

- El recuperador utilizado es simulado.
- Los resultados no certifican la calidad del RAG real.
- Una cita documental no garantiza pertinencia.
- Una fuente correcta no garantiza contexto suficiente.
- Los hallazgos de revision documental se distinguen de los fallos observados durante la ejecucion.
- No se acredita comprension por un lector independiente.
- La modalidad homelab corresponde a una adaptacion de VyOps.
- No se ha confirmado su aceptacion academica externa.
- La limpieza y el aislamiento son registros historicos.
- Las pruebas no certifican el estado actual del homelab.
- Las observaciones con pregunto=No no certifican ausencia de asistencia.
