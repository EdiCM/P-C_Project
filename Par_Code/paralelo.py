import sys
import csv
import time
import argparse
from pathlib import Path
from threading import Thread, Event
from multiprocessing import Process, Queue, Value, Lock

RAIZ = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(RAIZ / "Filters_Code"))

from filtros import procesar_imagen


def worker(cola, carpeta_salida, contador, candado):
    while True:
        ruta = cola.get()

        if ruta == "FIN":
            break

        procesar_imagen(ruta, carpeta_salida)

        with candado:
            contador.value += 1


def mostrar_progreso(contador, total, terminado):
    while not terminado.is_set():
        print(f"Progreso: {contador.value}/{total}", flush=True)
        terminado.wait(1)


def paralelo(carpeta_entrada, carpeta_salida, cantidad, num_workers):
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

    cola = Queue()

    for imagen in imagenes:
        cola.put(str(imagen))

    for i in range(num_workers):
        cola.put("FIN")

    contador = Value("i", 0, lock=False)
    candado = Lock()
    terminado = Event()

    print(f"Procesando {total} fotografías...")
    print(f"Modo: Paralelo ({num_workers} workers)\n")

    inicio = time.perf_counter()

    procesos = []
    for i in range(num_workers):
        p = Process(target=worker,
                    args=(cola, carpeta_salida, contador, candado))
        procesos.append(p)
        p.start()

    hilo = Thread(target=mostrar_progreso,
                  args=(contador, total, terminado))
    hilo.start()

    for p in procesos:
        p.join()

    terminado.set()
    hilo.join()

    fin = time.perf_counter()

    tiempo_total = fin - inicio
    fotos_segundo = contador.value / tiempo_total

    print("\n===== RESULTADOS =====")
    print(f"Fotografías procesadas: {contador.value}")
    print(f"Filtros aplicados: {contador.value * 3}")
    print(f"Workers: {num_workers}")
    print(f"Tiempo total: {tiempo_total:.4f} s")
    print(f"Fotos por segundo: {fotos_segundo:.4f}")

    archivo_csv = RAIZ / "tiempos_paralelo.csv"
    nuevo = not archivo_csv.exists()

    with open(archivo_csv, "a", newline="") as f:
        escritor = csv.writer(f)
        if nuevo:
            escritor.writerow(["version", "fotos", "workers", "tiempo"])
        escritor.writerow(["paralelo", total, num_workers,
                           round(tiempo_total, 4)])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument("entrada")
    parser.add_argument("salida")
    parser.add_argument("cantidad", type=int)
    parser.add_argument("workers", type=int, nargs="?", default=4)

    args = parser.parse_args()

    if args.cantidad <= 0:
        parser.error("La cantidad debe ser mayor a cero.")

    if args.workers <= 0:
        parser.error("Los workers deben ser mayor a cero.")

    paralelo(args.entrada, args.salida, args.cantidad, args.workers)