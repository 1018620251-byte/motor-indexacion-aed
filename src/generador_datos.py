import csv
import random
import time
import os

NOMBRES = [
    "Juan Carlos", "María Elena", "Pedro Luis", "Ana Lucía", "José Manuel",
    "Sofía Isabel", "Carlos Alberto", "Lucía Fernanda", "Miguel Ángel", "Valeria",
    "Diego Armando", "Camila", "Jorge Luis", "Gabriela", "Andrés Felipe",
    "Daniela", "Fernando", "Natalia", "Ricardo", "Paula Andrea"
]

APELLIDOS = [
    "García Torres", "Quispe López", "Mendoza Rojas", "García Flores", "Sánchez Pérez",
    "Garay Castro", "Garrido Díaz", "Huamán Vargas", "Ramírez Silva", "Chávez Morales",
    "Cruz Castillo", "Reyes Ortiz", "Gómez Romero", "Flores Medina", "Herrera Aguilar",
    "Gamarra Ruiz", "Galindo Soto", "Salazar Peña", "Paredes Ríos", "Cárdenas Vega"
]

CIUDADES = [
    "Andahuaylas", "Abancay", "Cusco", "Lima", "Arequipa",
    "Ayacucho", "Huancayo", "Trujillo", "Piura", "Puno"
]

def generar_csv(ruta_archivo, cantidad_registros):
    """Genera un archivo CSV con registros aleatorios y códigos únicos."""
    inicio = time.perf_counter()
    os.makedirs(os.path.dirname(ruta_archivo), exist_ok=True)
    
    codigos = list(range(100001, 100001 + cantidad_registros))
    random.shuffle(codigos)
    
    with open(ruta_archivo, mode='w', newline='', encoding='utf-8') as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(["Código", "Nombres", "Apellidos", "Edad", "Ciudad", "Puntaje"])
        
        for codigo in codigos:
            nombre = random.choice(NOMBRES)
            apellido = random.choice(APELLIDOS)
            edad = random.randint(18, 75)
            ciudad = random.choice(CIUDADES)
            puntaje = random.randint(0, 1000)
            
            escritor.writerow([codigo, nombre, apellido, edad, ciudad, puntaje])
            
    fin = time.perf_counter()
    print(f"Generado: {ruta_archivo} ({cantidad_registros} registros) en {fin - inicio:.2f} s")

if __name__ == "__main__":
    # Ruta absoluta relativa al script para evitar errores sin importar desde dónde ejecutes Spyder
    base_dir = os.path.dirname(os.path.abspath(__file__))
    carpeta_datos = os.path.join(base_dir, "..", "datos")
    
    # Generamos los 5 escenarios pedidos en el punto 7 del proyecto
    generar_csv(os.path.join(carpeta_datos, "personas_1k.csv"), 1000)
    generar_csv(os.path.join(carpeta_datos, "personas_10k.csv"), 10000)
    generar_csv(os.path.join(carpeta_datos, "personas_100k.csv"), 100000)
    generar_csv(os.path.join(carpeta_datos, "personas_500k.csv"), 500000)
    generar_csv(os.path.join(carpeta_datos, "personas_1M.csv"), 1000000)