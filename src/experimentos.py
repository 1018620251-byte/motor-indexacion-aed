import os
import csv
import time
import tracemalloc
import matplotlib.pyplot as plt
from motor import MotorIndexacion
from persona import Persona

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATOS_DIR = os.path.join(BASE_DIR, "..", "datos")
GRAFICOS_DIR = os.path.join(BASE_DIR, "..", "graficos")
os.makedirs(GRAFICOS_DIR, exist_ok=True)

ESCENARIOS = [
    ("E01", 1000, "personas_1k.csv"),
    ("E02", 10000, "personas_10k.csv"),
    ("E03", 100000, "personas_100k.csv"),
    ("E04", 500000, "personas_500k.csv"),
    ("E05", 1000000, "personas_1M.csv"),
]

def cargar_lista_convencional(ruta_csv):
    lista = []
    with open(ruta_csv, mode='r', encoding='utf-8') as f:
        lector = csv.reader(f)
        next(lector, None)
        for fila in lector:
            if len(fila) == 6:
                lista.append(Persona(fila[0], fila[1], fila[2], fila[3], fila[4], fila[5]))
    return lista

def busqueda_secuencial_codigo(lista, codigo):
    for p in lista:
        if p.codigo == codigo:
            return p
    return None

def busqueda_secuencial_prefijo(lista, prefijo):
    pref = prefijo.lower()
    return [p for p in lista if p.apellidos.lower().startswith(pref)]

def top_k_convencional(lista, k):
    # Ordenamiento por selección parcial O(n*k) sin usar sort() de Python
    copia = list(lista)
    top = []
    for _ in range(min(k, len(copia))):
        idx_max = 0
        for i in range(1, len(copia)):
            if copia[i].puntaje > copia[idx_max].puntaje:
                idx_max = i
        top.append(copia.pop(idx_max))
    return top

def ejecutar_experimentos():
    resultados = []

    for nombre_esc, n, archivo in ESCENARIOS:
        ruta = os.path.join(DATOS_DIR, archivo)
        print(f"\nEjecutando {nombre_esc} ({n:,} registros)...")

        # Medir memoria y tiempo del Motor Indexado
        tracemalloc.start()
        motor = MotorIndexacion()
        motor.cargar_csv(ruta)
        _, pico_mem_motor = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        tiempos_carga = motor.obtener_estadisticas()["tiempos_carga"]

        # Cargar lista convencional para comparar
        lista_simple = cargar_lista_convencional(ruta)

        codigo_existente = 100000 + (n // 2)
        codigo_inexistente = 99999999

        # 1. Comparación Búsqueda Exacta (promedio de 100 consultas)
        t0 = time.perf_counter()
        for _ in range(100):
            motor.buscar_por_codigo(codigo_existente)
            motor.buscar_por_codigo(codigo_inexistente)
        t_hash_busq = ((time.perf_counter() - t0) / 200) * 1000  # ms

        t0 = time.perf_counter()
        for _ in range(10):  # 10 repeticiones porque en 1M es lento
            busqueda_secuencial_codigo(lista_simple, codigo_existente)
            busqueda_secuencial_codigo(lista_simple, codigo_inexistente)
        t_sec_busq = ((time.perf_counter() - t0) / 20) * 1000  # ms

        # 2. Comparación Búsqueda por Prefijo ("Gar")
        t0 = time.perf_counter()
        for _ in range(20):
            motor.buscar_por_prefijo("Gar")
        t_trie_pref = ((time.perf_counter() - t0) / 20) * 1000  # ms

        t0 = time.perf_counter()
        for _ in range(5):
            busqueda_secuencial_prefijo(lista_simple, "Gar")
        t_sec_pref = ((time.perf_counter() - t0) / 5) * 1000  # ms

        # 3. Comparación Top-10 Puntajes
        t0 = time.perf_counter()
        for _ in range(20):
            motor.obtener_top_k_puntajes(10)
        t_heap_top = ((time.perf_counter() - t0) / 20) * 1000  # ms

        t0 = time.perf_counter()
        top_k_convencional(lista_simple, 10)
        t_sec_top = (time.perf_counter() - t0) * 1000  # ms

        # 4. Tiempo de inserción y eliminación en el Motor
        t0 = time.perf_counter()
        motor.insertar_registro(8888888, "Test", "Prueba", 25, "Lima", 950)
        t_ins = (time.perf_counter() - t0) * 1000

        t0 = time.perf_counter()
        motor.eliminar_registro(8888888)
        t_del = (time.perf_counter() - t0) * 1000

        fila = {
            "Escenario": nombre_esc,
            "Registros": n,
            "Carga_Total_s": round(tiempos_carga["total"], 4),
            "Carga_Hash_s": round(tiempos_carga["tabla_hash"], 4),
            "Carga_AVL_s": round(tiempos_carga["arbol_avl"], 4),
            "Carga_Trie_s": round(tiempos_carga["trie_apellidos"], 4),
            "Carga_Heap_s": round(tiempos_carga["heap_puntajes"], 4),
            "Busq_Hash_ms": round(t_hash_busq, 5),
            "Busq_Secuencial_ms": round(t_sec_busq, 4),
            "Prefijo_Trie_ms": round(t_trie_pref, 4),
            "Prefijo_Secuencial_ms": round(t_sec_pref, 4),
            "Top10_Heap_ms": round(t_heap_top, 4),
            "Top10_Convencional_ms": round(t_sec_top, 4),
            "Insercion_ms": round(t_ins, 4),
            "Eliminacion_ms": round(t_del, 4),
            "Memoria_MB": round(pico_mem_motor / (1024 * 1024), 2)
        }
        resultados.append(fila)
        print(f"  -> Hash: {fila['Busq_Hash_ms']} ms vs Secuencial: {fila['Busq_Secuencial_ms']} ms | Memoria: {fila['Memoria_MB']} MB")

        # Liberar memoria explícitamente antes del siguiente escenario
        del motor
        del lista_simple

    # Guardar resultados en CSV
    ruta_salida = os.path.join(DATOS_DIR, "resultados_experimentos.csv")
    with open(ruta_salida, mode='w', newline='', encoding='utf-8') as f:
        escritor = csv.DictWriter(f, fieldnames=resultados[0].keys())
        escritor.writeheader()
        escritor.writerows(resultados)
    print(f"\nResultados guardados en: {ruta_salida}")

    generar_graficos(resultados)

def generar_graficos(resultados):
    ns = [r["Registros"] for r in resultados]

    # Gráfico 1: Tiempos de construcción por estructura
    plt.figure(figsize=(9, 5))
    plt.plot(ns, [r["Carga_Hash_s"] for r in resultados], marker='o', label="Tabla Hash")
    plt.plot(ns, [r["Carga_AVL_s"] for r in resultados], marker='s', label="Árbol AVL")
    plt.plot(ns, [r["Carga_Trie_s"] for r in resultados], marker='^', label="Árbol Trie")
    plt.plot(ns, [r["Carga_Heap_s"] for r in resultados], marker='d', label="Heap Adaptable")
    plt.title("Tiempo de Construcción de Estructuras según Volumen de Datos")
    plt.xlabel("Cantidad de Registros (N)")
    plt.ylabel("Tiempo (segundos)")
    plt.legend()
    plt.grid(True)
    plt.savefig(os.path.join(GRAFICOS_DIR, "1_tiempos_construccion.png"), dpi=300)
    plt.close()

    # Gráfico 2: Búsqueda Exacta (Hash vs Secuencial)
    plt.figure(figsize=(9, 5))
    plt.plot(ns, [r["Busq_Hash_ms"] for r in resultados], marker='o', label="ChainHashMap O(1)")
    plt.plot(ns, [r["Busq_Secuencial_ms"] for r in resultados], marker='x', label="Búsqueda Secuencial O(n)")
    plt.title("Búsqueda Exacta por Código: Tabla Hash vs Búsqueda Secuencial")
    plt.xlabel("Cantidad de Registros (N)")
    plt.ylabel("Tiempo promedio (ms)")
    plt.legend()
    plt.grid(True)
    plt.savefig(os.path.join(GRAFICOS_DIR, "2_busqueda_exacta.png"), dpi=300)
    plt.close()

    # Gráfico 3: Búsqueda por Prefijo y Top-10
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    ax1.plot(ns, [r["Prefijo_Trie_ms"] for r in resultados], marker='o', label="Trie O(L + R)")
    ax1.plot(ns, [r["Prefijo_Secuencial_ms"] for r in resultados], marker='x', label="Secuencial O(n)")
    ax1.set_title("Búsqueda por Prefijo ('Gar')")
    ax1.set_xlabel("Registros (N)")
    ax1.set_ylabel("Tiempo (ms)")
    ax1.legend()
    ax1.grid(True)

    ax2.plot(ns, [r["Top10_Heap_ms"] for r in resultados], marker='o', label="Heap Adaptable O(k log n)")
    ax2.plot(ns, [r["Top10_Convencional_ms"] for r in resultados], marker='x', label="Selección Lineal O(n*k)")
    ax2.set_title("Recuperación Top-10 Puntajes")
    ax2.set_xlabel("Registros (N)")
    ax2.set_ylabel("Tiempo (ms)")
    ax2.legend()
    ax2.grid(True)

    plt.tight_layout()
    plt.savefig(os.path.join(GRAFICOS_DIR, "3_comparacion_prefijo_topk.png"), dpi=300)
    plt.close()
    print(f"Gráficos guardados en la carpeta: {GRAFICOS_DIR}")

if __name__ == "__main__":
    ejecutar_experimentos()