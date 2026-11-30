
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent

DATASETS = {
    5: "5_Pictures_DataSet",
    10: "10_Pictures_DataSet",
    20: "25_Pictures_DataSet",
    25: "25_Pictures_DataSet",
    50: "50_PicturesDataSet"
}


def menu():
    while True:
        print("\n===== PROCESAMIENTO DE IMAGENES =====")
        print("1. Prueba secuencial")
        print("2. Prueba paralela")
        print("3. Salir")

        opcion = input("\nSelecciona una opcion: ")

        if opcion == "3":
            print("Programa finalizado.")
            break

        if opcion not in ("1", "2"):
            print("Opcion invalida.")
            continue

        print("\n===== CANTIDAD DE IMAGENES =====")
        print("5, 10, 20, 25 o 50 fotografias")

        try:
            cantidad = int(input("Cantidad: "))
        except ValueError:
            print("Ingresa un numero valido.")
            continue

        if cantidad not in DATASETS:
            print("Cantidad no disponible.")
            continue

        entrada = RAIZ / "Testing_DataSet" / DATASETS[cantidad]

        if opcion == "1":
            programa = RAIZ / "Seq_Code" / "secuencial.py"
            salida = RAIZ / "Resultados" / f"Seq_{cantidad}"
        else:
            programa = RAIZ / "Par_Code" / "paralelo.py"
            salida = RAIZ / "Resultados" / f"Par_{cantidad}"

        if not programa.is_file():
            print(f"No se encontro el programa: {programa.name}")
            continue

        if not entrada.is_dir():
            print("No se encontro el dataset.")
            continue

        print("\nIniciando prueba...\n")

        resultado = subprocess.run([
            sys.executable,
            str(programa),
            str(entrada),
            str(salida),
            str(cantidad)
        ])

        if resultado.returncode == 0:
            print("\nPrueba finalizada.")
        else:
            print("\nOcurrio un error durante la prueba.")

        input("\nPresiona Enter para regresar al menu...")


if __name__ == "__main__":
    menu()
