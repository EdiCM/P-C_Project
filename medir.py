import os
import re
import sys
import csv
import time
import shutil
import argparse
import statistics
import subprocess
from pathlib import Path
# librerias para variables de entorno, borrar carpetas, promedio y desviacion, correr otros programas, guardar datos o leer terminales, entre otros
RAIZ = Path(__file__).resolve().parent
# la carpeta donde esta medir.py para armar todas las rutas desde ahi
DATASETS = {
    5: "5_Pictures_DataSet",
    10: "10_Pictures_DataSet",
    25: "25_Pictures_DataSet",
    50: "50_PicturesDataSet"
}
# relaciona cada cantidad de fotos con su carpeta.
SECUENCIAL = RAIZ / "Seq_Code" / "secuencial.py"
PARALELO = RAIZ / "Par_Code" / "paralelo.py"
BASE_SALIDA = RAIZ / "Resultados" / "Medicion"
ARCHIVO_MEDICIONES = RAIZ / "mediciones.csv"
ARCHIVO_RESUMEN = RAIZ / "resumen.csv"
PATRON = re.compile(r"Tiempo total:\s*([\d.]+)\s*s")
# la ruta de los dos programas, donde se guardan las fotos y los archivos de tiempos.
# PATRON busca en lo que imprime cada programa el texto, y de ahi saca el numero.
def leer_mediciones():
    filas = []
# lee mediciones.csv y devuelve las corridas que ya estan guardadas con numeros convertidos
    if ARCHIVO_MEDICIONES.exists():
        with open(ARCHIVO_MEDICIONES, newline="") as f:
            for fila in csv.DictReader(f):
                filas.append({
                    "version": fila["version"],
                    "fotos": int(fila["fotos"]),
                    "workers": int(fila["workers"]),
                    "corrida": int(fila["corrida"]),
                    "tiempo": float(fila["tiempo"])
                })

    return filas


def guardar_medicion(version, fotos, workers, corrida, tiempo):
    nuevo = not ARCHIVO_MEDICIONES.exists()

    with open(ARCHIVO_MEDICIONES, "a", newline="") as f:
        escritor = csv.writer(f)
        if nuevo:
            escritor.writerow(["version", "fotos", "workers",
                               "corrida", "tiempo"])
        escritor.writerow([version, fotos, workers, corrida, tiempo])

# se arma el comando paralelo o secuencial, se empieza limpio y se corre el programa capturando lo impreso, si falla regresa con error y si no saca el tiempo con el PATRON
def correr(version, fotos, workers):
    entrada = RAIZ / "Testing_DataSet" / DATASETS[fotos]

    if version == "secuencial":
        salida = BASE_SALIDA / f"Seq_{fotos}"
        comando = [sys.executable, str(SECUENCIAL),
                   str(entrada), str(salida), str(fotos)]
    else:
        salida = BASE_SALIDA / f"Par_{fotos}_{workers}"
        comando = [sys.executable, str(PARALELO),
                   str(entrada), str(salida), str(fotos), str(workers)]

    if salida.exists():
        shutil.rmtree(salida)

    entorno = dict(os.environ, PYTHONIOENCODING="utf-8")

    resultado = subprocess.run(comando, capture_output=True, text=True,
                               encoding="utf-8", errors="replace",
                               env=entorno)

    if resultado.returncode != 0:
        return None, resultado.stderr

    coincidencia = PATRON.search(resultado.stdout)

    if not coincidencia:
        return None, resultado.stdout + resultado.stderr

    archivos = len(list(salida.glob("*.png")))

    if archivos != fotos * 3:
        return None, f"Se esperaban {fotos * 3} imagenes y hay {archivos}"

    return float(coincidencia.group(1)), ""

# se agrupan las corridas por version, fotos y workers. Se toma el promedio secuencial como tiempo base, calculando promedio y desviacion estandar/fotos por segundo. El speedup y eficiencia son calculados y se guardan en resumen.csv
def hacer_resumen(filas):
    grupos = {}

    for fila in filas:
        clave = (fila["version"], fila["fotos"], fila["workers"])
        grupos.setdefault(clave, []).append(fila["tiempo"])

    base_secuencial = {}

    for (version, fotos, workers), tiempos in grupos.items():
        if version == "secuencial":
            base_secuencial[fotos] = statistics.mean(tiempos)
# ordena la tabla por numero de fotos con la secuencial primero y luego los workers de menor a mayor
    claves = sorted(grupos, key=lambda k: (k[1], k[0] != "secuencial", k[2]))

    print("\nResumen de testeo")
    print(f"{'version':<11}{'fotos':>6}{'workers':>8}"
          f"{'prom (s)':>10}{'speedup':>9}{'efic.':>8}")

    with open(ARCHIVO_RESUMEN, "w", newline="") as f:
        escritor = csv.writer(f)
        escritor.writerow(["version", "fotos", "workers", "corridas",
                           "tiempo_promedio", "desv_estandar",
                           "fotos_por_segundo", "speedup", "eficiencia"])

        for version, fotos, workers in claves:
            tiempos = grupos[(version, fotos, workers)]
            promedio = statistics.mean(tiempos)

            if len(tiempos) > 1:
                desviacion = statistics.stdev(tiempos)
            else:
                desviacion = 0.0

            if fotos in base_secuencial:
                speedup = base_secuencial[fotos] / promedio
                eficiencia = speedup / workers
            else:
                speedup = None
                eficiencia = None

            escritor.writerow([
                version, fotos, workers, len(tiempos),
                round(promedio, 4), round(desviacion, 4),
                round(fotos / promedio, 4),
                "" if speedup is None else round(speedup, 4),
                "" if eficiencia is None else round(eficiencia, 4)
            ])

            texto_speedup = "-" if speedup is None else f"{speedup:.2f}"
            texto_efic = "-" if eficiencia is None else f"{eficiencia:.2f}"

            print(f"{version:<11}{fotos:>6}{workers:>8}"
                  f"{promedio:>10.2f}{texto_speedup:>9}{texto_efic:>8}")

    print(f"\nGuardado en {ARCHIVO_RESUMEN.name}")

# permite agregar las repeticiones, tamaños y workers desde la terminal, por defecto son 3 repeticiones con tamaños 5, 10, 25 y 50 y workers 1, 2, 4 y 8
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repeticiones", type=int, default=3)
    parser.add_argument("--tamanos", type=int, nargs="+",
                        default=[5, 10, 25, 50])
    parser.add_argument("--workers", type=int, nargs="+",
                        default=[1, 2, 4, 8])
    args = parser.parse_args()

    for programa in (SECUENCIAL, PARALELO):
        if not programa.is_file():
            sys.exit(f"No se encontro {programa}")

    for fotos in args.tamanos:
        if fotos not in DATASETS:
            sys.exit(f"Tamano no disponible: {fotos}")
        if not (RAIZ / "Testing_DataSet" / DATASETS[fotos]).is_dir():
            sys.exit(f"No se encontro la carpeta de {fotos} fotos")
# la lista de todas las corridas, esta ordenada por repeticion
    combos = []

    for corrida in range(1, args.repeticiones + 1):
        for fotos in args.tamanos:
            combos.append(("secuencial", fotos, 1, corrida))
            for w in args.workers:
                combos.append(("paralelo", fotos, w, corrida))
# las corridas que ya estan en mediciones.csv
    hechas = {(f["version"], f["fotos"], f["workers"], f["corrida"])
              for f in leer_mediciones()}

    total = len(combos)
    pendientes = len([c for c in combos if c not in hechas])

    print(f"Corridas totales: {total}  |  pendientes: {pendientes}\n")

    inicio = time.time()
# salta las que ya estan hechas, muestra cual va, se corre y se guarda el tiempo
    try:
        for numero, combo in enumerate(combos, start=1):
            if combo in hechas:
                continue

            version, fotos, workers, corrida = combo

            if version == "secuencial":
                etiqueta = "secuencial"
            else:
                etiqueta = f"paralelo {workers} workers"

            print(f"[{numero}/{total}] {etiqueta} | {fotos} fotos | "
                  f"corrida {corrida} ... ", end="", flush=True)

            tiempo, error = correr(version, fotos, workers)

            if tiempo is None:
                print("ERROR")
                print(error[-800:])
                sys.exit(1)

            guardar_medicion(version, fotos, workers, corrida, tiempo)
            print(f"{tiempo:.2f} s")
# se puede interrumpir con Ctrl+C, lo medido queda guardado 
    except KeyboardInterrupt:
        print("\nInterrumpido. Lo medido hasta ahora quedo en mediciones.csv.")

    filas = leer_mediciones()
# genera el resumen y muestra cuantos minutos tardo cada sesion
    if filas:
        hacer_resumen(filas)

    minutos = (time.time() - inicio) / 60
    print(f"Tiempo de esta sesion: {minutos:.1f} min")


if __name__ == "__main__":
    main()