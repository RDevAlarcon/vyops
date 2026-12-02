# Registro de diagnósticos de integración — VyOps

## Diagnóstico 001 — Incumplimiento del contrato de recuperación documental

**Fecha:** 02-12-2026

**Actividad:** Bloque 39 — Diagnóstico en vivo de una interfaz que no calza.

**Estado:** Resuelto y verificado.

## 1. Síntoma

Al realizar una consulta documental desde la interfaz web o directamente desde la API, el servicio devolvía HTTP 500 con el código `ERROR_INTERNO`.

Los registros iniciales únicamente mostraban un mensaje genérico de error interno, sin identificar al componente responsable.

## 2. Localización

Se ejecutó el script `diagnostico.py` para inspeccionar individualmente las salidas de los componentes de la cadena RAG.

El recuperador devolvía una lista de diccionarios con las claves `fuente` y `contenido`.

El componente de filtrado de seguridad fallaba con una excepción `AttributeError` al intentar acceder a los atributos de un objeto `Document`.

Las pruebas parciales permitieron confirmar el problema:

- 5 pruebas fallidas.

- 13 pruebas aprobadas.

## 3. Causa

El componente productor `recuperar_documentos`, ubicado en `recuperacion.py`, incumplía su contrato de salida.

El defecto introducido intencionalmente transformaba los objetos `Document` en diccionarios.

Los componentes consumidores esperaban objetos `Document` con los atributos `page_content` y `metadata`, incluyendo una fuente documental válida.

El fallo se manifestaba en el consumidor, pero su origen estaba en el productor.

## 4. Corrección

Se restauró la implementación original de `recuperar_documentos`, conservando su contrato de salida mediante `return documentos`.

No fue necesario modificar los componentes consumidores.

Después de restaurar el productor, las 18 pruebas parciales existentes volvieron a aprobarse.

## 5. Prevención

Se implementaron guardias de contrato mediante Pydantic en `servicio/contratos.py`.

Las guardias verifican:

- Que los documentos recuperados sean instancias de `Document`.

- Que el contenido documental sea texto no vacío.

- Que los metadatos contengan una fuente válida.

- Que la respuesta textual generada sea de tipo `str`.

Se incorporó la excepción controlada `ContratoIncumplido`, cuyos mensajes identifican al componente responsable sin exponer los valores recibidos.

Al reproducir nuevamente el defecto, los registros internos mostraron:

```text

ContratoIncumplido: recuperar_documentos no cumple su contrato: 0: is_instance_of

```

La API mantuvo su respuesta pública genérica con HTTP 500.

Se incorporaron cinco pruebas automatizadas de contratos.

### Evidencia final

| Verificación | Resultado |
|---|---|
| Script de diagnóstico | 7 componentes correctos |
| Pruebas de contratos | 5/5 |
| Pruebas parciales | 23/23 |
| Suite completa | 457/457 |
| Subpruebas | 226/226 |
| Consulta mediante interfaz Docker | Correcta |
| Consulta directa a la API | HTTP 200 |
| Restauración del productor | Sin diferencias respecto al original |

La consulta de verificación devolvió la respuesta «La atención termina a las 13:00 [1].», acompañada de la fuente `atencion_ciudadana/canales_horarios.md`.

### Limitaciones de la verificación

Los proveedores externos fueron simulados, manteniendo la ejecución de los componentes reales de la cadena RAG.

La actividad verifica los contratos, la integración y el diagnóstico de errores, pero no certifica la conexión real con Gemini.

Los registros iniciales no proporcionaron una traza completa de la excepción. La localización del defecto se consiguió mediante el script de diagnóstico y las pruebas parciales.
