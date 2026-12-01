
from PIL import Image
from pathlib import Path
# la libreria Pillow sirve para abrir, crear y guardar imagenes
# se recibe la imagen y se saca ancho y alto. Se crea una imagen vacia y se guarda el resultado ahi, no modificando la original
def escala_grises(imagen):
    ancho, alto = imagen.size
    resultado = Image.new("RGB", (ancho, alto))
# load permite leer y escribir en pixeles
    pixeles = imagen.load()
    salida = resultado.load()
# aqui se recorren todos los pixeles fila por fila
    for y in range(alto):
        for x in range(ancho):
            r, g, b = pixeles[x, y]
# se sacan los 3 colores del pixel y se cambain a formula de grises
            gris = int(0.299*r + 0.587*g + 0.114*b)

            salida[x, y] = (gris, gris, gris)

    return resultado

# cada canal convierte 255 - valor para tener el contrario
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

# cada color nuevo es una mezcla con los 3 colores originales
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

# es la funcion que usan la secuencial y la paralela. Recibe la ruta de la foto y la carpeta donde guardar. Que las dos versiones usen la misma funcion es lo que hace justa la comparacion
def procesar_imagen(ruta_imagen, carpeta_salida):
    ruta_imagen = Path(ruta_imagen)
    carpeta_salida = Path(carpeta_salida)
# se crea la carpeta de salida si no existe y no marca error si ya estaba
    carpeta_salida.mkdir(parents=True, exist_ok=True)

    nombre = ruta_imagen.stem
# abre la foto y la pasa a 3 canales de color para evitar fallos con imagenes transparentes o en gris
    with Image.open(ruta_imagen) as original:
        imagen = original.convert("RGB")
# guarda el nombre de cada filtro con su funcion para aplicarlos en un solo ciclo
        filtros = {
            "grises": escala_grises,
            "negativo": negativo,
            "sepia": sepia
        }
# aplica los 3 filtros a la misma foto original uno por uno, guardando cada resultado en un PNG nuevo.
        for nombre_filtro, funcion in filtros.items():
            resultado = funcion(imagen)

            resultado.save(
                carpeta_salida / f"{nombre_filtro}_{nombre}.png"
            )

            resultado.close()
# libera la memoria cuando ya no se necesita, para que no se llene la RAM
        imagen.close()
