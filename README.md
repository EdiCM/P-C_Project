# PixelFlow

Procesamiento paralelo de imágenes con filtros píxel por píxel.
Programación Paralela y Concurrente, CUCEI, Universidad de Guadalajara.

Integrantes: Edith Cabral Medina, Einar Falcón Sánchez,
Juan Diego Castro Mariscal y Ramiro Lara Romero.

## Qué hace
Lee las fotos de una carpeta, les aplica tres filtros (escala de grises,
negativo y sepia) y guarda tres PNG por foto. Hay dos versiones:
secuencial y paralela (procesos, cola, candado e hilo de progreso).

## Requisitos
Python 3 y Pillow:

    python -m pip install -r requirements.txt

## Estructura
- main.py: menú para probar cada versión
- medir.py: corre todas las pruebas y calcula speedup y eficiencia
- Filters_Code/filtros.py: los tres filtros (los usan las dos versiones)
- Seq_Code/secuencial.py: versión secuencial
- Par_Code/paralelo.py: versión paralela
- Testing_DataSet/: fotos de prueba (5, 10, 25 y 50)
- mediciones.csv y resumen.csv: resultados de las pruebas

## Cómo correrlo
Menú:

    python main.py

Cada versión directo (entrada, salida, cantidad y, en la paralela, workers):

    python Seq_Code/secuencial.py Testing_DataSet/10_Pictures_DataSet Resultados/Seq_10 10
    python Par_Code/paralelo.py Testing_DataSet/10_Pictures_DataSet Resultados/Par_10 10 4

Mediciones completas (60 corridas, más de una hora):

    python medir.py

Opciones: --tamanos, --repeticiones y --workers. Ejemplo de prueba rápida:

    python medir.py --tamanos 5 --repeticiones 1

## Dataset
DIV2K High Resolution Images (Kaggle), 90 fotos PNG de 2K en cuatro
carpetas. Uso académico; los derechos son de sus dueños originales.
