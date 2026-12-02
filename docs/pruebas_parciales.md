# Plan de pruebas parciales — VyOps

## Bloque 39 — Actividad práctica

| Componente | Entrada | Salida | Doble | Archivo | Defecto introducido | Detectado |
|---|---|---|---|---|---|---|
| recuperar_documentos | Pregunta y límite k | Lista de objetos Document con contenido y fuente | Embeddings y ChromaDB simulados | tests/parciales/test_recuperar.py | D01: devolver una lista vacía | Sí |
| construir_prompt | Pregunta y documentos | Texto del prompt | Documentos escritos a mano | tests/parciales/test_prompt.py | D02: omitir el contexto documental | Sí |
| extraer_texto_respuesta | Respuesta del modelo | Texto de la respuesta | Modelo y respuesta simulados | tests/parciales/test_modelo.py | D03: devolver una lista en lugar de texto | Sí |
| empaquetar_respuesta | Resultado de la cadena RAG | Diccionario con respuesta, fuentes, estado y trace_id | Resultados RAG escritos a mano | tests/parciales/test_empaquetar.py | D04: conservar fuentes duplicadas | Sí |
| configuracion | Variables de entorno | Entorno como texto, clave como texto y estado como booleano | monkeypatch con valores ficticios | tests/parciales/test_config.py | D05: omitir la excepción por ausencia de clave | Sí |
| responder | Pregunta como texto | Diccionario con trace_id, respuesta, fuentes y estado | ejecutar_consulta simulado | tests/parciales/test_logica.py | D06: devolver campos internos | Sí |

## Resultados de la introducción de defectos

| Defecto | Pruebas fallidas | Pruebas aprobadas | Detectado | Código de salida |
|---|---:|---:|---|---:|
| D01 | 4 | 2 | Sí | 0 |
| D02 | 2 | 3 | Sí | 0 |
| D03 | 3 | 1 | Sí | 0 |
| D04 | 1 | 3 | Sí | 0 |
| D05 | 3 | 4 | Sí | 0 |
| D06 | 1 | 2 | Sí | 0 |
| D07 | 2 | 4 | Sí | 0 |

## Defecto adicional y mejora de las pruebas

Se introdujo el defecto D07 en recuperar_documentos,
sustituyendo el límite solicitado por un valor fijo k=1.

En la primera ejecución, las cuatro pruebas del recuperador
fueron aprobadas y el defecto no fue detectado.
El verificador devolvió el código de salida 1.

La causa fue que test_respeta_limite_recuperacion
comprobaba exclusivamente el valor k=1.

Se corrigió la prueba mediante parametrización con los
valores 1, 2 y 3, sin modificar el código productivo.

Al repetir la verificación, los casos k=2 y k=3 detectaron
el defecto. El verificador devolvió el código de salida 0.

También se repitió D01, que pasó de dos a cuatro pruebas
capaces de detectar el defecto.

## Reproducción de los defectos

Los siguientes comandos se ejecutan desde la raíz del
repositorio con el entorno virtual activado.

El verificador introduce las modificaciones exclusivamente
en una copia temporal del proyecto.

### D01 — Recuperación

```powershell
python verificar_defectos.py recuperacion.py "return documentos" "return []" tests/parciales/test_recuperar.py
```

### D02 — Prompt

```powershell
python verificar_defectos.py recuperacion.py "contexto = construir_contexto(documentos)" "contexto = str()" tests/parciales/test_prompt.py
```

### D03 — Modelo

```powershell
@'
import subprocess
import sys

sys.exit(subprocess.call([
    sys.executable,
    "verificar_defectos.py",
    "registro_rag.py",
    r'return "\n".join(textos)',
    "return textos",
    "tests/parciales/test_modelo.py",
]))
'@ | python -
```

### D04 — Empaquetado

```powershell
@'
import subprocess
import sys

sys.exit(subprocess.call([
    sys.executable,
    "verificar_defectos.py",
    "servicio_vyops_rag.py",
    'fuentes = sorted(set(resultado["fuentes"]))',
    'fuentes = sorted(resultado["fuentes"])',
    "tests/parciales/test_empaquetar.py",
]))
'@ | python -
```

### D05 — Configuración

```powershell
python verificar_defectos.py servicio/config.py "if not clave:" "if False:" tests/parciales/test_config.py
```

### D06 — Lógica

```powershell
@'
import subprocess
import sys

sys.exit(subprocess.call([
    sys.executable,
    "verificar_defectos.py",
    "servicio/logica.py",
    "resultado = ejecutar_consulta(pregunta)",
    "resultado = ejecutar_consulta(pregunta)\n        return resultado",
    "tests/parciales/test_logica.py",
]))
'@ | python -
```

### D07 — Límite de recuperación

```powershell
python verificar_defectos.py recuperacion.py "documentos = db.similarity_search(pregunta, k=k)" "documentos = db.similarity_search(pregunta, k=1)" tests/parciales/test_recuperar.py
```

## Resultado final

- Componentes evaluados: 6.
- Pruebas parciales aprobadas: 37 de 37.
- Defectos evaluados: 7.
- Defectos detectados inicialmente: 6 de 7.
- Defectos detectados tras la corrección: 7 de 7.
- Tasa final de detección sobre los defectos evaluados: 100 %.
- Tiempo de ejecución de las pruebas parciales: 2,45 segundos.
- Archivos productivos modificados: 0.

La tasa de detección corresponde exclusivamente a los
defectos introducidos durante esta actividad y no garantiza
la ausencia de otros defectos.