"""Ejecuta los escenarios end-to-end de VyOps.

Permite evaluar la solución desde la interfaz o directamente
desde la API, medir tiempos y comprobar la repetibilidad
de los resultados funcionales.
"""

import argparse
import time

import httpx2

from escenarios import ESCENARIOS


DESTINOS = {
    "interfaz": "http://127.0.0.1:8080",
    "api": "http://127.0.0.1:8000",
}


def enviar(base, pregunta, destino):
    """Envía una consulta al servicio seleccionado."""

    if destino == "interfaz":
        return httpx2.get(
            f"{base}/preguntar",
            params={"texto": pregunta},
            timeout=10,
        )

    return httpx2.post(
        f"{base}/consultas",
        json={"pregunta": pregunta},
        timeout=10,
    )


def evaluar(escenario, respuesta):
    """Compara la respuesta con las expectativas del escenario."""

    motivos = []

    # Comprobar el código HTTP.
    if respuesta.status_code != escenario["estado"]:
        motivos.append(
            f"HTTP esperado {escenario['estado']}, "
            f"recibido {respuesta.status_code}"
        )

    # Comprobar los contenidos obligatorios.
    for texto in escenario.get("contiene", []):
        if texto not in respuesta.text:
            motivos.append(
                f"Falta contenido esperado: {texto}"
            )

    # Comprobar que no aparezcan contenidos prohibidos.
    for texto in escenario.get("no_contiene", []):
        if texto in respuesta.text:
            motivos.append(
                f"Contenido no permitido: {texto}"
            )

    # Comprobar las fuentes cuando estén especificadas.
    if "fuentes" in escenario:
        try:
            datos = respuesta.json()

            fuentes = (
                datos.get("fuentes")
                if isinstance(datos, dict)
                else None
            )

        except ValueError:
            fuentes = None

        if fuentes != escenario["fuentes"]:
            motivos.append(
                f"Fuentes esperadas: {escenario['fuentes']}; "
                f"recibidas: {fuentes}"
            )

    return motivos


def correr(destino="interfaz"):
    """Ejecuta todos los escenarios sin detenerse ante fallos."""

    resultados = []
    base = DESTINOS[destino]

    for escenario in ESCENARIOS:
        inicio = time.perf_counter()

        try:
            respuesta = enviar(
                base,
                escenario["pregunta"],
                destino,
            )

            estado = respuesta.status_code
            cuerpo = respuesta.text
            motivos = evaluar(escenario, respuesta)

        except httpx2.HTTPError as exc:
            estado = 0
            cuerpo = ""
            motivos = [
                f"sin respuesta: {type(exc).__name__}"
            ]

        duracion_ms = (
            time.perf_counter() - inicio
        ) * 1000

        resultados.append({
            "id": escenario["id"],
            "categoria": escenario["categoria"],
            "descripcion": escenario["descripcion"],
            "estado": estado,
            "ms": duracion_ms,
            "motivos": motivos,
            "cuerpo": cuerpo,
        })

    return resultados


def imprimir(resultados):
    """Presenta los resultados y devuelve si todos aprobaron."""

    aprobados = 0

    for resultado in resultados:
        aprobado = not resultado["motivos"]

        if aprobado:
            aprobados += 1

        estado = "PASA" if aprobado else "FALLA"

        print(
            f"{estado} | {resultado['id']} | "
            f"{resultado['categoria']} | "
            f"HTTP {resultado['estado']} | "
            f"{resultado['ms']:.2f} ms"
        )

        print(f"  {resultado['descripcion']}")

        for motivo in resultado["motivos"]:
            print(f"  - {motivo}")

    duracion_total = sum(
        resultado["ms"]
        for resultado in resultados
    ) / 1000

    print()
    print(
        f"RESULTADO: {aprobados} de "
        f"{len(resultados)} escenarios"
    )
    print(f"Duracion total: {duracion_total:.3f} segundos")

    return aprobados == len(resultados)


def firma(resultados):
    """Obtiene una firma funcional independiente de la latencia."""

    return [
        (
            resultado["id"],
            resultado["estado"],
            tuple(resultado["motivos"]),
        )
        for resultado in resultados
    ]


def main():
    """Procesa los argumentos y ejecuta la evaluación."""

    parser = argparse.ArgumentParser(
        description="Evaluacion end-to-end de VyOps."
    )

    parser.add_argument(
        "--destino",
        choices=DESTINOS.keys(),
        default="interfaz",
    )

    parser.add_argument(
        "--dos-veces",
        action="store_true",
        help="Comprueba la repetibilidad de los resultados.",
    )

    args = parser.parse_args()

    print("=== VYOPS - ESCENARIOS END-TO-END ===")
    print(f"Destino: {args.destino}")
    print()

    primera = correr(args.destino)
    aprobado = imprimir(primera)

    if args.dos_veces:
        print()
        print("=== SEGUNDA EJECUCION ===")

        segunda = correr(args.destino)
        segunda_aprobada = imprimir(segunda)

        repetible = firma(primera) == firma(segunda)

        print()
        print(
            "REPETIBILIDAD:",
            "PASA" if repetible else "FALLA",
        )

        aprobado = (
            aprobado
            and segunda_aprobada
            and repetible
        )

    return 0 if aprobado else 1


if __name__ == "__main__":
    raise SystemExit(main())