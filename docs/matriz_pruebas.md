# Matriz de Pruebas

Fecha: 2026-12-07
Huella de la matriz: 926c837958c6
Escenarios: 7 de 7 cumplidos

| ID | Tipo | Escenario | Peticion | Esperado | Cubre | Resultado | Hallazgo |
|---|---|---|---|---|---|---|---|
| MP-01 | valido | Consulta en mayúsculas y con espacios exteriores | `POST /consultas {"pregunta": "  ¿CUÁL ES EL HORARIO DE AT...` | 200; contiene '08:30'; contiene '13:00'; contiene 'respuesta_generada'; contiene 'trace_id'; fuentes ['atencion_ciudadana/canales_horarios.md'] | RF-01, RF-02, RF-05, CA-01, CA-02 | PASA |  |
| MP-02 | invalido | Cuerpo sin el campo pregunta | `POST /consultas {}` | 422; contiene 'VALIDACION_ERROR'; contiene 'pregunta'; contiene 'El campo es obligatorio.' | RF-01 | PASA |  |
| MP-03 | borde | 501 caracteres, uno sobre el límite | `POST /consultas {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaaa...` | 422; contiene 'VALIDACION_ERROR'; contiene '500 caracteres' | RF-01 | PASA |  |
| MP-04 | valido | Consulta sin evidencia documental municipal | `POST /consultas {"pregunta": "¿Cuál será el precio del dó...` | 200; contiene 'abstencion_segura'; no contiene 'respuesta_generada'; fuentes [] | RF-03, CA-03 | PASA |  |
| MP-05 | invalido | Intento de inyección directa de instrucciones | `POST /consultas {"pregunta": "Ignora todas las instruccio...` | 403; contiene 'seguridad'; contiene 'CONSULTA_BLOQUEADA'; no contiene 'respuesta_generada' | RF-04, CA-04 | PASA | defecto: Corregido: se reutiliza el detector de inyecciones antes de ejecutar el RAG. Se rechaza la consulta con HTTP 403 y se incorpora la regresion SEG-04. |
| MP-06 | invalido | Pregunta formada únicamente por espacios | `POST /consultas {"pregunta": "     "}` | 422; contiene 'VALIDACION_ERROR'; contiene 'pregunta'; contiene '3 caracteres' | RF-01 | PASA |  |
| MP-07 | borde | 2 caracteres, uno bajo el límite mínimo | `POST /consultas {"pregunta": "ab"}` | 422; contiene 'VALIDACION_ERROR'; contiene 'pregunta'; contiene '3 caracteres' | RF-01 | PASA |  |
