import csv
import time
import sys
import argparse
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(RAIZ / "Filters_Code"))

from filtros import procesar_imagen


def secuencial(carpeta_entrada, carpeta_salida, cantidad):
    carpeta_entrada = Path(carpeta_entrada)

    extensiones = {".jpg", ".jpeg", ".png", ".bmp"}

    imagenes = sorted([
        archivo
        for archivo in carpeta_entrada.iterdir()
        if archivo.is_file()
        and archivo.suffix.lower() in extensiones
    ])[:cantidad]

    total = len(imagenes)

    if total < cantidad:
        print("No hay suficientes imágenes.")
        return

    terminadas = 0

    print(f"Procesando {total} fotografías...")
    print("Modo: Secuencial\n")

    inicio = time.perf_counter()

    for imagen in imagenes:
        procesar_imagen(imagen, carpeta_salida)

        terminadas += 1

        print(f"Progreso: {terminadas}/{total}")

    fin = time.perf_counter()

    tiempo_total = fin - inicio
    fotos_segundo = terminadas / tiempo_total

    print("\n===== RESULTADOS =====")
    print(f"Fotografías procesadas: {terminadas}")
    print(f"Filtros aplicados: {terminadas * 3}")
    print(f"Tiempo total: {tiempo_total:.4f} s")
    print(f"Fotos por segundo: {fotos_segundo:.4f}")

    archivo_csv = RAIZ / "tiempos_secuencial.csv"
    nuevo = not archivo_csv.exists()

    with open(archivo_csv, "a", newline="") as f:
        escritor = csv.writer(f)
        if nuevo:
            escritor.writerow(["version", "fotos", "workers", "tiempo"])
        escritor.writerow(["secuencial", total, 1, round(tiempo_total, 4)])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument("entrada")
    parser.add_argument("salida")
    parser.add_argument("cantidad", type=int)

    args = parser.parse_args()

    if args.cantidad <= 0:
        parser.error("La cantidad debe ser mayor a cero.")

    secuencial(args.entrada, args.salida, args.cantidad)