# Diario de friccion del caso modelo

## Contexto del experimento

- Fecha: 9 de diciembre de 2026.
- Proyecto original: VyOps.
- Proyecto experimental: vyops-ajeno.
- Commit original: 0530244.
- Commit experimental: 9238c8c.
- Sistema operativo: Windows.
- Python: 3.13.10.
- README experimental: documentacion minima.
- Ejecucion sin credenciales reales del proveedor de IA.

Cada fila representa una dificultad observada durante
la instalacion, configuracion o ejecucion del proyecto.

| Nro | Que paso | Que faltaba | Seccion |
|---|---|---|---|
| 1 | El README minimo no indicaba la version de Python, los requisitos previos ni los puertos necesarios. | Requisitos del entorno antes de instalar. | Requisitos |
| 2 | El directorio contenia 95 entradas sin una guia de su organizacion. | Descripcion de las carpetas y archivos relevantes. | Estructura |
| 3 | Tras instalar requirements.txt, pytest fallo con No module named pytest. | Instrucciones para instalar las dependencias de desarrollo. | Instalacion |
| 4 | La instalacion manual de pytest incorporo la version 9.2.0 en lugar de la version fijada 9.1.1. | Diferencia entre requirements.txt y requirements-dev.txt. | Instalacion |
| 5 | Fue necesario consultar el Dockerfile para descubrir el comando de arranque sin Docker. | Comandos de arranque local y mediante contenedores. | Como arrancar |
| 6 | Fue necesario inspeccionar servidor_e2e.py y servidor_pruebas.py para distinguir sus mecanismos de simulacion. | Justificacion y alcance de cada modalidad de ejecucion. | Decisiones |
| 7 | Fue necesario consultar el HEALTHCHECK del Dockerfile para descubrir el endpoint /salud. | Procedimiento de comprobacion y resultados esperados. | Como comprobar |
| 8 | El servidor convencional respondio HTTP 200 en /salud, pero HTTP 500 en /consultas. El servidor E2E respondio correctamente. | Configuracion necesaria para ejecutar consultas sin credenciales reales. | Configuracion |
| 9 | Fue necesario listar archivos ocultos para descubrir .env.example y sus siete variables. | Plantilla de configuracion, secretos y valores predeterminados. | Configuracion |
| 10 | Fue necesario consultar fuera del dominio municipal para conocer el comportamiento sin evidencia documental. | Alcance del corpus y comportamiento de abstencion segura. | Limitaciones |
| 11 | Un intento adicional de arranque sobre 127.0.0.1:8000 produjo WinError 10048 y codigo de salida 3. | Diagnostico de puertos ocupados y cierre correcto de servidores. | Problemas frecuentes |

## Evidencias del experimento

- Instalacion de dependencias de desarrollo completada.
- Suite automatizada: 530 pruebas aprobadas, 3 omitidas
  y 227 subpruebas aprobadas.
- Consulta documental E2E: HTTP 200, respuesta generada,
  citacion y fuente documental.
- Consulta sin evidencia: HTTP 200, abstencion segura
  y lista de fuentes vacia.
- Archivo .env inexistente en el repositorio experimental.
- Conflicto de puerto reproducido con WinError 10048.
- Puerto 8000 liberado al finalizar.
- Repositorios original y experimental limpios al cierre.

## Observaciones y limites

La causa interna exacta del HTTP 500 observado durante
el arranque convencional no fue determinada.

El servidor E2E permite validar el flujo simulado,
pero no certifica la integracion real con Gemini
ni con ChromaDB.

Windows permitio inicialmente dos servidores escuchando
en 0.0.0.0:8000 y 127.0.0.1:8000. El conflicto se
reprodujo al intentar reutilizar 127.0.0.1:8000.

El experimento no modifico el codigo fuente del proyecto
original.

## Resultado

Se identificaron 11 fricciones distribuidas en 9 secciones
del README tecnico.

Estas fricciones constituyen la base para mejorar
la documentacion y verificar su cobertura.
