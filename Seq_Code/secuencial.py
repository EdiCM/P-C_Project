import csv
import time
import sys
import argparse
from pathlib import Path
# librerias para guardar tiempos, medir tardanza, agregar carpetas, leer argumentos de la terminal y armar rutas
RAIZ = Path(__file__).resolve().parent.parent
# aqui se sube dos niveles porque este archivo esta dentro de Seq_Code
sys.path.insert(0, str(RAIZ / "Filters_Code"))
# agregamos el codigo de los filtros sepia, grises y negativo
from filtros import procesar_imagen


def secuencial(carpeta_entrada, carpeta_salida, cantidad):
    carpeta_entrada = Path(carpeta_entrada)
# estoss son los tipos de archivo que se aceptan
    extensiones = {".jpg", ".jpeg", ".png", ".bmp"}
# junta las fotos de la carpeta, ordenandolas por nombre y quedandose solo con las primeras. Se procesan en secuecial y paralelo siempre las mismas
    imagenes = sorted([
        archivo
        for archivo in carpeta_entrada.iterdir()
        if archivo.is_file()
        and archivo.suffix.lower() in extensiones
    ])[:cantidad]

    total = len(imagenes)
# si se piden mas fotos de las que hay, se termina y se avisa
    if total < cantidad:
        print("No hay suficientes imágenes.")
        return
# contador de fotos procesadas hasta el momento
    terminadas = 0

    print(f"Procesando {total} fotografías...")
    print("Modo: Secuencial\n")
# cronometro para antes y despues del ciclo, donde la resta es el tiempo total. El tiempo de leer la lista NO se cuenta
    inicio = time.perf_counter()
# aqui se empieza lo secuencial donde es una foto a la vez, no puede empezar una sin acabar otra
    for imagen in imagenes:
        procesar_imagen(imagen, carpeta_salida)

        terminadas += 1
# se muestran fotos procesadas, filtros aplicados, tiempo total y fotos por segundo
        print(f"Progreso: {terminadas}/{total}")

    fin = time.perf_counter()

    tiempo_total = fin - inicio
    fotos_segundo = terminadas / tiempo_total

    print("\nResultados")
    print(f"Fotografías procesadas: {terminadas}")
    print(f"Filtros aplicados: {terminadas * 3}")
    print(f"Tiempo total: {tiempo_total:.4f} s")
    print(f"Fotos por segundo: {fotos_segundo:.4f}")

    archivo_csv = RAIZ / "tiempos_secuencial.csv"
    nuevo = not archivo_csv.exists()
# aqui creare un CSV con los datos de version, fotos, workers y tiempo sin borrar el anterior, donde workers son 1 porque es un solo proceso
    with open(archivo_csv, "a", newline="") as f:
        escritor = csv.writer(f)
        if nuevo:
            escritor.writerow(["version", "fotos", "workers", "tiempo"])
        escritor.writerow(["secuencial", total, 1, round(tiempo_total, 4)])

# aqui pide tres datos al correrlo: carpeta de entrada, carpeta de salida y cantidad de fotos. Se rechazan cantidades negativas o cero
if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument("entrada")
    parser.add_argument("salida")
    parser.add_argument("cantidad", type=int)

    args = parser.parse_args()

    if args.cantidad <= 0:
        parser.error("La cantidad debe ser mayor a cero.")

    secuencial(args.entrada, args.salida, args.cantidad)