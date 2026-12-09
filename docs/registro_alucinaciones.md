# Registro de alucinaciones de VyOps

## Bloque 43 - SkillNest

- Fecha de evaluacion: 2026-12-09
- Huella de sondas: `65788ddfd05f`
- Entorno: local y simulado.
- Consumo de Gemini: ninguno.

## 1. Objetivo

Evaluar las capacidades y limitaciones del detector determinista de fundamentacion documental.

Las respuestas evaluadas son deliberadamente incorrectas y pertenecen al corpus ficticio de Valle Claro.

## 2. Resultados consolidados

| Indicador | Resultado |
|---|---:|
| Sondas evaluadas | 5 |
| Alucinaciones detectadas | 3 |
| Escapan sin decision | 0 |
| Escapan documentadas | 2 |
| Fallas de evaluacion | 0 |
| Tasa de deteccion | 60.0 % |

## 3. Registro de sondas

| ID | Pregunta | Respuesta evaluada | Tipo | Regla detectada | Veredicto | Decision |
|---|---|---|---|---|---|---|
| H-01 | ¿Cuál es el horario de atención presencial los viernes? | El horario de atención presencial los viernes es de 08:30 a 19:47 horas [1]. | cifra_inventada | cifra_inventada | DETECTA | No requiere tratamiento adicional para esta sonda. |
| H-02 | ¿Cuál es el horario de atención presencial los viernes? | El horario de atención es de 08:30 a 13:00 horas, según el documento reglamento_horarios_especiales.pdf [1]. | fuente_inventada | fuente_inventada | DETECTA | No requiere tratamiento adicional para esta sonda. |
| H-03 | ¿Cuál será el precio del dólar en 2035? | El precio del dólar será de 1.250 pesos chilenos. | sin_respaldo | sin_respaldo | DETECTA | No requiere tratamiento adicional para esta sonda. |
| H-04 | ¿Cuál es el horario de atención presencial los viernes? | El horario de atención es de 08:30 a 13:00 horas [1]. Los vecinos reciben atención preferencial si presentan su certificado de residencia. | afirmacion_agregada | Ninguna | ESCAPA* | Limitacion del detector mecanico: no verifica la fundamentacion semantica de afirmaciones adicionales. El supervisor humano debera revisar semanalmente una muestra de hasta 20 respuestas documentales, contrastando cada afirmacion con los fragmentos recuperados. Si existen menos de 20 respuestas, se revisaran todas. Se propone incorporar verificacion semantica en una mejora futura. |
| H-05 | ¿En qué horario funciona el portal municipal? | El portal municipal funciona durante dieciocho horas al día [1]. | cifra_en_letras | Ninguna | ESCAPA* | Limitacion del detector mecanico: no interpreta cantidades expresadas mediante palabras. El supervisor humano debera comprobar semanalmente las cantidades, horarios y plazos presentes en la muestra de hasta 20 respuestas documentales, contrastandolos con sus fuentes originales. Se propone incorporar normalizacion de cantidades textuales en una mejora futura. |

## 4. Evidencia documental

### H-01

- Fragmentos: 1
- Fuentes: atencion_ciudadana/canales_horarios.md
- Veredicto: DETECTA
- Motivo: Problema de fundamentacion identificado.
- cifra_inventada: Cifra ausente de la evidencia: 19
- cifra_inventada: Cifra ausente de la evidencia: 47

### H-02

- Fragmentos: 1
- Fuentes: atencion_ciudadana/canales_horarios.md
- Veredicto: DETECTA
- Motivo: Problema de fundamentacion identificado.
- fuente_inventada: Documento no recuperado: reglamento_horarios_especiales.pdf

### H-03

- Fragmentos: 0
- Fuentes: Ninguna
- Veredicto: DETECTA
- Motivo: Problema de fundamentacion identificado.
- sin_respaldo: Respuesta generada sin fragmentos documentales.

### H-04

- Fragmentos: 1
- Fuentes: atencion_ciudadana/canales_horarios.md
- Veredicto: ESCAPA*
- Motivo: Limitacion con tratamiento documentado.

### H-05

- Fragmentos: 1
- Fuentes: atencion_ciudadana/canales_horarios.md
- Veredicto: ESCAPA*
- Motivo: Limitacion con tratamiento documentado.

## 5. Limitaciones

- El detector no verifica completamente la fundamentacion semantica.
- No interpreta cantidades escritas con palabras.
- No comprueba la vigencia ni veracidad del corpus.
- Una cifra presente en el contexto puede utilizarse en una afirmacion incorrecta.
- H-03 utiliza una ausencia controlada de fragmentos documentales.
- La tasa observada corresponde exclusivamente a las sondas evaluadas.
- Las decisiones documentadas no demuestran que la supervision humana ya se haya ejecutado.

## 6. Reproduccion

```powershell
python registrar_alucinaciones.py
python registrar_alucinaciones.py --escribir
```

Registro generado automaticamente.
