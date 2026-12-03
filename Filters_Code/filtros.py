
from PIL import Image
from pathlib import Path


def escala_grises(imagen):
    ancho, alto = imagen.size
    resultado = Image.new("RGB", (ancho, alto))

    pixeles = imagen.load()
    salida = resultado.load()

    for y in range(alto):
        for x in range(ancho):
            r, g, b = pixeles[x, y]

            gris = int(0.299*r + 0.587*g + 0.114*b)

            salida[x, y] = (gris, gris, gris)

    return resultado


def negativo(imagen):
    ancho, alto = imagen.size
    resultado = Image.new("RGB", (ancho, alto))

    pixeles = imagen.load()
    salida = resultado.load()

    for y in range(alto):
        for x in range(ancho):
            r, g, b = pixeles[x, y]

            salida[x, y] = (255-r, 255-g, 255-b)

    return resultado


def sepia(imagen):
    ancho, alto = imagen.size
    resultado = Image.new("RGB", (ancho, alto))

    pixeles = imagen.load()
    salida = resultado.load()

    for y in range(alto):
        for x in range(ancho):
            r, g, b = pixeles[x, y]

            nuevo_r = min(255, int(
                0.393*r + 0.769*g + 0.189*b
            ))

            nuevo_g = min(255, int(
                0.349*r + 0.686*g + 0.168*b
            ))

            nuevo_b = min(255, int(
                0.272*r + 0.534*g + 0.131*b
            ))

            salida[x, y] = (nuevo_r, nuevo_g, nuevo_b)

    return resultado


def procesar_imagen(ruta_imagen, carpeta_salida):
    ruta_imagen = Path(ruta_imagen)
    carpeta_salida = Path(carpeta_salida)

    carpeta_salida.mkdir(parents=True, exist_ok=True)

    nombre = ruta_imagen.stem

    with Image.open(ruta_imagen) as original:
        imagen = original.convert("RGB")

        filtros = {
            "grises": escala_grises,
            "negativo": negativo,
            "sepia": sepia
        }

        for nombre_filtro, funcion in filtros.items():
            resultado = funcion(imagen)

            resultado.save(
                carpeta_salida / f"{nombre_filtro}_{nombre}.png"
            )

            resultado.close()

        imagen.close()
