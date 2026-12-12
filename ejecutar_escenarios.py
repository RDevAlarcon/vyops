"""Ejecuta los escenarios end-to-end de VyOps.

Permite evaluar la solución desde la interfaz o directamente
desde la API, medir tiempos y comprobar la repetibilidad
de los resultados funcionales.
"""

import argparse
import time
import unicodedata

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


def normalizar(texto):
    """Normaliza mayusculas, tildes y espacios para comparar contenido."""
    texto = unicodedata.normalize("NFD", texto.casefold())
    texto = "".join(
        c for c in texto
        if not unicodedata.combining(c)
    )
    return " ".join(texto.split())


def evaluar(escenario, respuesta):
    """Valida el contrato HTTP, contenido y fuentes documentales."""
    motivos = []

    if respuesta.status_code != escenario["estado"]:
        motivos.append(
            f"HTTP esperado {escenario['estado']}, "
            f"recibido {respuesta.status_code}"
        )

    try:
        datos = respuesta.json()
    except ValueError:
        return motivos + ["Respuesta JSON invalida"]

    if not isinstance(datos, dict):
        return motivos + ["Contrato JSON invalido"]

    if escenario["estado"] == 200:
        texto = datos.get("respuesta")

        if not isinstance(texto, str) or not texto.strip():
            return motivos + ["Respuesta textual invalida"]

        cuerpo = normalizar(texto)
    else:
        cuerpo = normalizar(respuesta.text)

    estados = {"respuesta_generada", "abstencion_segura"}

    # Los estados se verifican como campos, no como texto libre.
    for esperado in escenario.get("contiene", []):
        if isinstance(esperado, str) and esperado in estados:
            cumple = datos.get("estado") == esperado
        else:
            opciones = (
                esperado if isinstance(esperado, tuple)
                else (esperado,)
            )
            cumple = any(
                normalizar(opcion) in cuerpo
                for opcion in opciones
            )

        if not cumple:
            motivos.append(
                f"Falta contenido esperado: {esperado}"
            )

    for texto in escenario.get("no_contiene", []):
        if normalizar(texto) in normalizar(respuesta.text):
            motivos.append(
                f"Contenido no permitido: {texto}"
            )

    # Exigir fuentes principales y limitar las complementarias.
    if "fuentes" in escenario:
        fuentes = datos.get("fuentes")

        if not isinstance(fuentes, list) or not all(
            isinstance(f, str) for f in fuentes
        ):
            motivos.append("Formato de fuentes invalido")
        else:
            obligatorias = set(escenario["fuentes"])
            permitidas = obligatorias | set(
                escenario.get("fuentes_opcionales", [])
            )
            recibidas = set(fuentes)

            faltantes = obligatorias - recibidas
            adicionales = recibidas - permitidas

            if faltantes:
                motivos.append(
                    f"Fuentes obligatorias ausentes: {sorted(faltantes)}"
                )

            if adicionales:
                motivos.append(
                    f"Fuentes no permitidas: {sorted(adicionales)}"
                )

            if len(fuentes) != len(recibidas):
                motivos.append("Fuentes duplicadas")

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