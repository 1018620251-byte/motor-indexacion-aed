import os
import time
from motor import MotorIndexacion

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATOS_DIR = os.path.join(BASE_DIR, "..", "datos")

def mostrar_menu():
    print("\n" + "="*60)
    print("   MOTOR DE INDEXACIÓN Y BÚSQUEDA DE GRANDES VOLÚMENES")
    print("="*60)
    print(" 1. [RF01] Cargar e indexar archivo CSV")
    print(" 2. [RF02] Búsqueda exacta por código")
    print(" 3. [RF03] Búsqueda por intervalo de códigos")
    print(" 4. [RF04] Búsqueda por prefijo de apellidos")
    print(" 5. [RF05] Recuperar Top K mejores puntajes")
    print(" 6. [RF06] Recuperación ordenada por código (Asc/Desc)")
    print(" 7. [RF07] Insertar nuevo registro")
    print(" 8. [RF08] Actualizar registro existente")
    print(" 9. [RF09] Eliminar registro por código")
    print("10. [RF10] Ver métricas e información de rendimiento")
    print(" 0. Salir")
    print("="*60)

def ejecutar_sistema():
    motor = MotorIndexacion()
    datos_cargados = False

    while True:
        mostrar_menu()
        opcion = input("Seleccione una opción: ").strip()

        if opcion == "0":
            print("Saliendo del sistema...")
            break

        elif opcion == "1":
            print("\nArchivos disponibles en /datos:")
            print("  a) personas_1k.csv    (1,000 registros - prueba rápida)")
            print("  b) personas_10k.csv   (10,000 registros)")
            print("  c) personas_100k.csv  (100,000 registros)")
            print("  d) personas_500k.csv  (500,000 registros)")
            print("  e) personas_1M.csv    (1,000,000 registros)")
            print("  f) Ruta personalizada")
            sub = input("Elija archivo (a-f): ").strip().lower()

            mapa_archivos = {
                "a": "personas_1k.csv",
                "b": "personas_10k.csv",
                "c": "personas_100k.csv",
                "d": "personas_500k.csv",
                "e": "personas_1M.csv"
            }

            if sub in mapa_archivos:
                ruta = os.path.join(DATOS_DIR, mapa_archivos[sub])
            elif sub == "f":
                ruta = input("Ingrese la ruta completa del CSV: ").strip()
            else:
                print("Opción no válida.")
                continue

            if not os.path.exists(ruta):
                print(f"Error: No se encontró el archivo en {ruta}")
                continue

            print("Cargando e indexando estructuras, por favor espere...")
            total = motor.cargar_csv(ruta)
            datos_cargados = True
            tiempos = motor.obtener_estadisticas()["tiempos_carga"]
            print(f"\n¡Éxito! {total:,} registros indexados en {tiempos['total']:.4f} s:")
            print(f"  - Lectura CSV:   {tiempos['lectura_csv']:.4f} s")
            print(f"  - Tabla Hash:    {tiempos['tabla_hash']:.4f} s")
            print(f"  - Árbol AVL:     {tiempos['arbol_avl']:.4f} s")
            print(f"  - Árbol Trie:    {tiempos['trie_apellidos']:.4f} s")
            print(f"  - Heap Puntajes: {tiempos['heap_puntajes']:.4f} s")

        elif not datos_cargados:
            print("\n[!] Primero debe cargar un archivo CSV (Opción 1).")

        elif opcion == "2":
            try:
                cod = int(input("Ingrese el código a buscar: "))
                t0 = time.perf_counter()
                persona = motor.buscar_por_codigo(cod)
                dt = (time.perf_counter() - t0) * 1000
                if persona:
                    print(f"\nEncontrado en {dt:.4f} ms:\n  {persona}")
                else:
                    print(f"\nNo existe ningún registro con el código {cod} ({dt:.4f} ms).")
            except ValueError:
                print("Ingrese un número entero válido.")

        elif opcion == "3":
            try:
                c1 = int(input("Código inicial: "))
                c2 = int(input("Código final: "))
                t0 = time.perf_counter()
                resultados = motor.buscar_por_rango(c1, c2)
                dt = (time.perf_counter() - t0) * 1000
                print(f"\nSe encontraron {len(resultados)} registros en {dt:.4f} ms:")
                for p in resultados[:20]:
                    print(" ", p)
                if len(resultados) > 20:
                    print(f"  ... (mostrando los primeros 20 de {len(resultados)})")
            except ValueError:
                print("Ingrese códigos numéricos válidos.")

        elif opcion == "4":
            prefijo = input("Ingrese el prefijo del apellido (ej. Gar): ").strip()
            t0 = time.perf_counter()
            resultados = motor.buscar_por_prefijo(prefijo)
            dt = (time.perf_counter() - t0) * 1000
            print(f"\nSe encontraron {len(resultados)} registros con prefijo '{prefijo}' en {dt:.4f} ms:")
            for p in resultados[:20]:
                print(" ", p)
            if len(resultados) > 20:
                print(f"  ... (mostrando los primeros 20 de {len(resultados)})")

        elif opcion == "5":
            try:
                k = int(input("¿Cuántos mejores puntajes desea ver (K)?: "))
                t0 = time.perf_counter()
                top = motor.obtener_top_k_puntajes(k)
                dt = (time.perf_counter() - t0) * 1000
                print(f"\nTop {len(top)} mejores puntajes (en {dt:.4f} ms):")
                for i, p in enumerate(top, 1):
                    print(f"  {i}. {p}")
            except ValueError:
                print("Ingrese un número entero válido.")

        elif opcion == "6":
            orden = input("¿Orden Ascendente (A) o Descendente (D)?: ").strip().upper()
            asc = (orden != "D")
            try:
                lim = int(input("¿Cuántos registros desea visualizar en pantalla? (ej. 15): "))
                t0 = time.perf_counter()
                lista = motor.obtener_ordenados(ascendente=asc, limite=lim)
                dt = (time.perf_counter() - t0) * 1000
                print(f"\nPrimeros {len(lista)} registros ({'Ascendente' if asc else 'Descendente'}) en {dt:.4f} ms:")
                for p in lista:
                    print(" ", p)
            except ValueError:
                print("Ingrese un número válido.")

        elif opcion == "7":
            try:
                cod = int(input("Nuevo Código único: "))
                nom = input("Nombres: ").strip()
                ape = input("Apellidos: ").strip()
                edad = int(input("Edad: "))
                ciu = input("Ciudad: ").strip()
                pun = int(input("Puntaje (0-1000): "))
                t0 = time.perf_counter()
                p = motor.insertar_registro(cod, nom, ape, edad, ciu, pun)
                dt = (time.perf_counter() - t0) * 1000
                print(f"\nRegistro insertado en todas las estructuras en {dt:.4f} ms:\n  {p}")
            except ValueError as e:
                print(f"\nError al insertar: {e}")

        elif opcion == "8":
            try:
                cod = int(input("Código de la persona a modificar: "))
                actual = motor.buscar_por_codigo(cod)
                if not actual:
                    print("Registro no encontrado.")
                    continue
                print(f"Registro actual: {actual}")
                print("(Presione ENTER para mantener el valor actual)")
                nom = input("Nuevos nombres: ").strip() or None
                ape = input("Nuevos apellidos: ").strip() or None
                edad_str = input("Nueva edad: ").strip()
                edad = int(edad_str) if edad_str else None
                ciu = input("Nueva ciudad: ").strip() or None
                pun_str = input("Nuevo puntaje (0-1000): ").strip()
                pun = int(pun_str) if pun_str else None

                t0 = time.perf_counter()
                motor.actualizar_registro(cod, nom, ape, edad, ciu, pun)
                dt = (time.perf_counter() - t0) * 1000
                print(f"\nRegistro actualizado y sincronizado en {dt:.4f} ms:\n  {motor.buscar_por_codigo(cod)}")
            except ValueError:
                print("Error: Edad y puntaje deben ser números enteros.")

        elif opcion == "9":
            try:
                cod = int(input("Código del registro a eliminar: "))
                t0 = time.perf_counter()
                eliminado = motor.eliminar_registro(cod)
                dt = (time.perf_counter() - t0) * 1000
                if eliminado:
                    print(f"\nRegistro {cod} eliminado de todas las estructuras en {dt:.4f} ms.")
                else:
                    print(f"\nNo se encontró el código {cod}.")
            except ValueError:
                print("Ingrese un código válido.")

        elif opcion == "10":
            stats = motor.obtener_estadisticas()
            print("\n--- MÉTRICAS Y ESTADO DE LAS ESTRUCTURAS (RF10) ---")
            print(f"  Registros en Tabla Hash: {stats['total_registros']:,}")
            print(f"  Nodos en Árbol AVL:      {stats['elementos_avl']:,} (Altura: {stats['altura_avl']})")
            print(f"  Registros en Trie:       {stats['elementos_trie']:,}")
            print(f"  Elementos en Heap:       {stats['elementos_heap']:,}")
            print(f"  Últimas comparaciones AVL:  {stats['ultimas_comparaciones_avl']}")
            print(f"  Últimas comparaciones Trie: {stats['ultimas_comparaciones_trie']}")
            print("  Tiempos de carga inicial:")
            for k, v in stats["tiempos_carga"].items():
                print(f"    * {k}: {v:.4f} s")
        else:
            print("Opción no válida.")

if __name__ == "__main__":
    ejecutar_sistema()