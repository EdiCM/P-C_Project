
import subprocess
import sys
from pathlib import Path
# subprocess es para correr otros programas desde este, sys para saber que Python se esta usando y Path para armar rutas de carpetas sin problemas en Windows
RAIZ = Path(__file__).resolve().parent
# aqui se guarda la carpeta de main.py
DATASETS = {
    5: "5_Pictures_DataSet",
    10: "10_Pictures_DataSet",
    25: "25_Pictures_DataSet",
    50: "50_PicturesDataSet"
}
# relaciona cada cantidad de fotos con su carpeta, hay 5, 10, 25 y 50 fotos en 4 carpetas

def menu():
    while True: # repite el menu hasta que se elija la opcion 3
        print("\nProcesamiento de Imagenes para Redes Sociales")
        print("1. Prueba secuencial")
        print("2. Prueba paralela")
        print("3. Salir")

        opcion = input("\nSelecciona una opcion: ")

        if opcion == "3":
            print("Programa finalizado.")
            break
# si no escribes 1, 2 o 3 es invalido y se vuelve a mostrar el menu
        if opcion not in ("1", "2"):
            print("Opcion invalida.")
            continue

        print("\nCantidad de Imagenes disponibles")
        print("5, 10, 25 o 50 fotografias")
# esto se usa para evitar que se rompa por si meten letras en vez de numeros
        try:
            cantidad = int(input("Cantidad: "))
        except ValueError:
            print("Ingresa un numero valido.")
            continue
# debe ser una cantidad disponible
        if cantidad not in DATASETS:
            print("Cantidad no disponible.")
            continue
# se arma la ruta de carpeta de fotos que corresponde a la cantidad elegida
        entrada = RAIZ / "Testing_DataSet" / DATASETS[cantidad]
# escoge si se corre la secuencial o la paralela y donde se guardan las imagenes
        if opcion == "1":
            programa = RAIZ / "Seq_Code" / "secuencial.py"
            salida = RAIZ / "Resultados" / f"Seq_{cantidad}"
        else:
            programa = RAIZ / "Par_Code" / "paralelo.py"
            salida = RAIZ / "Resultados" / f"Par_{cantidad}"

        if not programa.is_file():
            print(f"No se encontro el programa: {programa.name}")
            continue
# comprueban que el programa y la carpeta de fotos existan antes de correr nada
        if not entrada.is_dir():
            print("No se encontro el dataset.")
            continue

        print("\nIniciando prueba...\n")
# se ejecuta el programa y se le pasan entradas, salidas, cantidades.
        resultado = subprocess.run([
            sys.executable,
            str(programa),
            str(entrada),
            str(salida),
            str(cantidad)
        ])
# si el programa termina bien vale 0, y si no avisa de un error
        if resultado.returncode == 0:
            print("\nPrueba finalizada.")
        else:
            print("\nOcurrio un error durante la prueba.")
# para que puedan volver al menu
        input("\nPresiona Enter para regresar al menu...")


if __name__ == "__main__":
    menu()
