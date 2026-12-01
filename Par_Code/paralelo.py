import sys
import csv
import time
import argparse
from pathlib import Path
from threading import Thread, Event
from multiprocessing import Process, Queue, Value, Lock

RAIZ = Path(__file__).resolve().parent.parent
# igual que en la secuencial, se sube al nivel de FiltersCode
sys.path.insert(0, str(RAIZ / "Filters_Code"))

from filtros import procesar_imagen
# se usa la misma funcion que usa la secuencial para que la comparacion sea justa
# es lo que ejecuta cada proceso, se queda en un ciclo sacando rutas de la cola con get() y procesando cada foto. Si no hay nada en la cola, se espera a que llegue algo
def worker(cola, carpeta_salida, contador, candado):
    while True:
        ruta = cola.get()
# es la se;al para terminar, es el deadlock de los problemas potenciales
        if ruta == "FIN":
            break

        procesar_imagen(ruta, carpeta_salida)
# el contador es memoria compartida entre procesos. Sin el lock, dos workers podrian leer el mismo valor y se perderia una cuenta
        with candado:
            contador.value += 1

# solo imprime cuando el contador cambia, y al final deja el resultado completo
def mostrar_progreso(contador, total, terminado):
    ultimo = -1

    while not terminado.is_set():
        actual = contador.value

        if actual != ultimo:
            print(f"Progreso: {actual}/{total}", flush=True)
            ultimo = actual

        terminado.wait(0.5)

    if contador.value != ultimo:
        print(f"Progreso: {contador.value}/{total}", flush=True)

# igual que en secuencial, junta las fotos de la carpeta, las ordena y tomma las primeras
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
# es la comunicacion entre procesos, primero se meten las rutas de fotos y despues los "FIN"
    cola = Queue()

    for imagen in imagenes:
        cola.put(str(imagen))

    for i in range(num_workers):
        cola.put("FIN")
# es un entero compartido entre procesos
    contador = Value("i", 0, lock=False)
    candado = Lock()
    terminado = Event()

    print(f"Procesando {total} fotografías...")
    print(f"Modo: Paralelo ({num_workers} workers)\n")

    inicio = time.perf_counter()
# se crean los workers y los arranca, desde ahi trabajan al mismo tiempo cada uno en su propio nucleo
    procesos = []
    for i in range(num_workers):
        p = Process(target=worker,
                    args=(cola, carpeta_salida, contador, candado))
        procesos.append(p)
        p.start()
# arranca el hilo del progreso en el proceso prinicpal,, es el unico hilo del programa
    hilo = Thread(target=mostrar_progreso,
                  args=(contador, total, terminado))
    hilo.start()
# el programa principal espera a que todos los procesos terminen antes de detener el cronometro, despues se avisa al hilo para esperar a que cierre
    for p in procesos:
        p.join()

    terminado.set()
    hilo.join()

    fin = time.perf_counter()

    tiempo_total = fin - inicio
    fotos_segundo = contador.value / tiempo_total
# aqui se muestran fotos procesadas, filtros aplicados, workers, tiempo total y fotos por segundo
    print("\nResultados paralelos")
    print(f"Fotografías procesadas: {contador.value}")
    print(f"Filtros aplicados: {contador.value * 3}")
    print(f"Workers: {num_workers}")
    print(f"Tiempo total: {tiempo_total:.4f} s")
    print(f"Fotos por segundo: {fotos_segundo:.4f}")

    archivo_csv = RAIZ / "tiempos_paralelo.csv"
    nuevo = not archivo_csv.exists()
# guarda el tiempo en tiempos_paralelos.csv con las mismas columnas del secuencial
    with open(archivo_csv, "a", newline="") as f:
        escritor = csv.writer(f)
        if nuevo:
            escritor.writerow(["version", "fotos", "workers", "tiempo"])
        escritor.writerow(["paralelo", total, num_workers,
                           round(tiempo_total, 4)])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
# pide entrada, salida, cantidad y numero de workers opcionalmente.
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