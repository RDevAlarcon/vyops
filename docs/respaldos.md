# Componentes de respaldo

Este documento identifica los componentes de respaldo
utilizados temporalmente para permitir la integración
y ejecución completa de VyOps.

| Pieza incompleta | Respaldo | Mismo contrato | Cómo se activa | Cómo se ve | Condición de retiro |
|---|---|---|---|---|---|
| Modelo real de Gemini no disponible por falta de credenciales | ModeloRespaldo en servicio/respaldo.py | generar(prompt) devuelve texto y utiliza ABSTENCION_SIN_EVIDENCIA cuando no existe evidencia documental | MODELO=real y PERMITIR_RESPALDO=1 | /salud devuelve modelo_activo: respaldo | Configurar credenciales válidas y aprobar las tres pruebas del contrato del modelo real sin omisiones |

## Reglas de uso

- El respaldo requiere autorización explícita.
- El modelo activo debe ser visible mediante /salud.
- El uso del respaldo debe declararse en el registro de ejecución.
- El respaldo no constituye evidencia del funcionamiento del modelo real.
- El respaldo debe retirarse cuando se cumpla su condición de retiro.