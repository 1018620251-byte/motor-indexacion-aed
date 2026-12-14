# Motor de Indexación y Búsqueda Eficiente de Grandes Volúmenes de Datos

Sistema desarrollado en Python para gestionar, indexar, consultar y actualizar grandes volúmenes de registros (hasta 1 000 000 de personas) sin utilizar estructuras integradas de alto nivel (`dict`, `set`, `heapq`, `sorted()`), implementando estructuras de datos propias desde cero.

## Arquitectura y Estructuras de Datos Implementadas

El motor sincroniza cuatro estructuras de datos distintas dentro de la clase controladora `MotorIndexacion`:

1. **Tabla Hash con Encadenamiento (`ChainHashMap`)**:
   - **Propósito:** Búsqueda exacta por código único (**RF02**) y verificación de duplicados en inserciones (**RF07**).
   - **Complejidad:** $O(1)$ promedio en búsqueda, inserción y eliminación.
2. **Árbol Binario de Búsqueda Balanceado (`ArbolAVL`)**:
   - **Propósito:** Búsqueda por intervalos de códigos (**RF03**) y recuperación ordenada ascendente/descendente mediante recorrido inorden (**RF06**).
   - **Complejidad:** $O(\log n)$ garantizado en búsqueda, inserción y eliminación; $O(\log n + k)$ en consultas por rango.
3. **Árbol de Prefijos (`TrieApellidos`)**:
   - **Propósito:** Búsqueda por prefijos de apellidos (**RF04**) implementada mediante nodos enlazados propios (sin diccionarios).
   - **Complejidad:** $O(L + R)$, donde $L$ es la longitud del prefijo y $R$ la cantidad de coincidencias.
4. **Cola de Prioridad Adaptable (`AdaptableHeapPriorityQueue`)**:
   - **Propósito:** Recuperación de los $K$ mejores puntajes (**RF05**) y actualización de puntajes en $O(\log n)$ directo mediante localizadores (`Locator`) (**RF08** y **RF09**).

## Estructura del Proyecto

```text
trabajos_python/
├── datos/
│   ├── personas_1k.csv               # Dataset reducido de prueba (1,000 registros)
│   └── resultados_experimentos.csv   # Métricas obtenidas en los escenarios E01-E05
├── estructuras/
│   ├── Arboles/                      # Tree, BinaryTree, LinkedBinaryTree, ArbolAVL, TrieApellidos
│   ├── cola_prioridad/               # PriorityQueueBase, PriorityQueue, HeapPriorityQueue, AdaptableHeapPriorityQueue
│   └── tabla_hash/                   # MapBase, HashMapBase, UnsortedTableMap, ChainHashMap
├── graficos/                         # Gráficos comparativos generados en la evaluación experimental
├── src/
│   ├── persona.py                    # Modelo de datos optimizado con __slots__
│   ├── generador_datos.py            # Generador de datasets CSV aleatorios sin códigos duplicados
│   ├── motor.py                      # Clase MotorIndexacion (integración y consistencia CRUD)
│   ├── main.py                       # Interfaz interactiva de consola (RF01 - RF10)
│   ├── test_motor.py                 # Pruebas unitarias de funcionamiento y consistencia
│   └── experimentos.py               # Benchmark automático (1k a 1M) y generación de gráficos
├── .gitignore
└── README.md