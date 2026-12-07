"""Muestra la respuesta del servicio a una peticion sin red.

Uso:
    python mirar.py GET /salud
    python mirar.py POST /consultas '{"pregunta": "Hola?"}'
"""

import json
import sys

from ejecutar_matriz import abrir_cliente


def main(argumentos):
    """Ejecuta una peticion individual y muestra su respuesta."""

    if len(argumentos) < 2:
        print(
            "Uso: python mirar.py METODO RUTA [JSON]"
        )
        return 2

    metodo = argumentos[0]
    ruta = argumentos[1]

    cuerpo = (
        json.loads(argumentos[2])
        if len(argumentos) > 2
        else None
    )

    with abrir_cliente() as cliente:
        respuesta = cliente.request(
            metodo,
            ruta,
            json=cuerpo,
        )

    print(f"HTTP {respuesta.status_code}")

    print(
        json.dumps(
            respuesta.json(),
            ensure_ascii=False,
            indent=2,
        )
    )

    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))