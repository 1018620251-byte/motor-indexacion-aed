import sys
import os
import csv
import time

# Configurar rutas para importar las estructuras sin errores desde cualquier carpeta
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ESTRUCTURAS_DIR = os.path.join(BASE_DIR, "..", "estructuras")
sys.path.append(os.path.join(ESTRUCTURAS_DIR, "Arboles"))
sys.path.append(os.path.join(ESTRUCTURAS_DIR, "tabla_hash"))
sys.path.append(os.path.join(ESTRUCTURAS_DIR, "cola_prioridad"))

from persona import Persona
from ChainHashMap import ChainHashMap
from ArbolAVL import ArbolAVL
from TrieApellidos import TrieApellidos
from AdaptableHeapPriorityQueue import AdaptableHeapPriorityQueue


class MotorIndexacion:
    """Integra las estructuras de datos y garantiza la consistencia en todas las operaciones."""

    def __init__(self):
        # 1. Tabla Hash: Búsqueda exacta por código O(1) promedio (RF02)
        self._tabla_hash = ChainHashMap(cap=1024)
        # 2. Árbol AVL: Búsqueda por rangos (RF03) y recorrido ordenado (RF06)
        self._arbol_avl = ArbolAVL()
        # 3. Árbol Trie: Búsqueda por prefijos de apellido (RF04)
        self._trie_apellidos = TrieApellidos()
        # 4. Cola de Prioridad Adaptable: Top K mejores puntajes (RF05) y actualización O(log n)
        self._heap_puntajes = AdaptableHeapPriorityQueue()

        # Métricas de rendimiento (RF01 y RF10)
        self._tiempos_carga = {
            "lectura_csv": 0.0,
            "tabla_hash": 0.0,
            "arbol_avl": 0.0,
            "trie_apellidos": 0.0,
            "heap_puntajes": 0.0,
            "total": 0.0
        }

    def __len__(self):
        return len(self._tabla_hash)

    # =========================================================================
    # RF01: Carga e indexación de datos
    # =========================================================================
    def cargar_csv(self, ruta_csv):
        """Lee el CSV y construye todas las estructuras midiendo los tiempos por separado."""
        t_inicio_total = time.perf_counter()

        # Reiniciar estructuras por si se carga un nuevo archivo
        self._tabla_hash = ChainHashMap(cap=1024)
        self._arbol_avl = ArbolAVL()
        self._trie_apellidos = TrieApellidos()
        self._heap_puntajes = AdaptableHeapPriorityQueue()

        # 1. Lectura del archivo CSV a objetos Persona
        t0 = time.perf_counter()
        personas = []
        with open(ruta_csv, mode='r', encoding='utf-8') as archivo:
            lector = csv.reader(archivo)
            next(lector, None)  # Saltar encabezado
            for fila in lector:
                if len(fila) == 6:
                    p = Persona(fila[0], fila[1], fila[2], fila[3], fila[4], fila[5])
                    personas.append(p)
        self._tiempos_carga["lectura_csv"] = time.perf_counter() - t0

        # 2. Poblar Tabla Hash
        t0 = time.perf_counter()
        for p in personas:
            self._tabla_hash[p.codigo] = p
        self._tiempos_carga["tabla_hash"] = time.perf_counter() - t0

        # 3. Poblar Árbol AVL
        t0 = time.perf_counter()
        for p in personas:
            self._arbol_avl.insertar(p)
        self._tiempos_carga["arbol_avl"] = time.perf_counter() - t0

        # 4. Poblar Árbol Trie
        t0 = time.perf_counter()
        for p in personas:
            self._trie_apellidos.insertar(p)
        self._tiempos_carga["trie_apellidos"] = time.perf_counter() - t0

        # 5. Poblar Cola de Prioridad Adaptable (clave negativa para simular Max-Heap)
        t0 = time.perf_counter()
        for p in personas:
            loc = self._heap_puntajes.add(-p.puntaje, p)
            p.locator_heap = loc
        self._tiempos_carga["heap_puntajes"] = time.perf_counter() - t0

        self._tiempos_carga["total"] = time.perf_counter() - t_inicio_total
        return len(personas)

    # =========================================================================
    # RF02: Búsqueda exacta por código
    # =========================================================================
    def buscar_por_codigo(self, codigo):
        """Localiza una persona por código usando la Tabla Hash en O(1) promedio."""
        try:
            return self._tabla_hash[int(codigo)]
        except KeyError:
            return None

    # =========================================================================
    # RF03: Búsqueda por intervalos de código
    # =========================================================================
    def buscar_por_rango(self, cod_inicio, cod_fin):
        """Recupera registros en [cod_inicio, cod_fin] usando el Árbol AVL."""
        self._arbol_avl.reset_comparaciones()
        return self._arbol_avl.buscar_rango(int(cod_inicio), int(cod_fin))

    # =========================================================================
    # RF04: Búsqueda por prefijos de apellido
    # =========================================================================
    def buscar_por_prefijo(self, prefijo):
        """Recupera registros cuyo apellido inicia con 'prefijo' usando el Trie."""
        self._trie_apellidos.reset_comparaciones()
        return self._trie_apellidos.buscar_prefijo(prefijo)

    # =========================================================================
    # RF05: Recuperación de los K mejores puntajes
    # =========================================================================
    def obtener_top_k_puntajes(self, k):
        """Recupera los K registros con mayor puntaje sin ordenar todo el arreglo."""
        k = min(int(k), len(self._heap_puntajes))
        if k <= 0:
            return []

        extraidos = []
        resultados = []

        # Extraemos los K mayores (mínimos negativos)
        for _ in range(k):
            clave_neg, persona = self._heap_puntajes.remove_min()
            extraidos.append((clave_neg, persona))
            resultados.append(persona)

        # Reinsertamos los K elementos para mantener el heap intacto y actualizamos sus locators
        for clave_neg, persona in extraidos:
            nuevo_loc = self._heap_puntajes.add(clave_neg, persona)
            persona.locator_heap = nuevo_loc

        return resultados

    # =========================================================================
    # RF06: Recuperación ordenada
    # =========================================================================
    def obtener_ordenados(self, ascendente=True, limite=None):
        """Devuelve registros ordenados por código aprovechando el recorrido inorden del AVL."""
        resultados = []
        for i, persona in enumerate(self._arbol_avl.recorrer_ordenado(ascendente=ascendente)):
            if limite is not None and i >= limite:
                break
            resultados.append(persona)
        return resultados

    # =========================================================================
    # RF07: Inserción de registros
    # =========================================================================
    def insertar_registro(self, codigo, nombres, apellidos, edad, ciudad, puntaje):
        """Inserta un nuevo registro verificando duplicados y sincronizando las 4 estructuras."""
        codigo = int(codigo)
        if self.buscar_por_codigo(codigo) is not None:
            raise ValueError(f"El código {codigo} ya existe en el sistema.")

        persona = Persona(codigo, nombres, apellidos, edad, ciudad, puntaje)

        self._tabla_hash[codigo] = persona
        self._arbol_avl.insertar(persona)
        self._trie_apellidos.insertar(persona)
        loc = self._heap_puntajes.add(-persona.puntaje, persona)
        persona.locator_heap = loc
        return persona

    # =========================================================================
    # RF08: Actualización de registros
    # =========================================================================
    def actualizar_registro(self, codigo, nombres=None, apellidos=None, edad=None, ciudad=None, puntaje=None):
        """Modifica los datos de una persona y actualiza las estructuras afectadas."""
        persona = self.buscar_por_codigo(codigo)
        if persona is None:
            return False

        # Si cambia el apellido, actualizar el Trie (eliminar clave vieja e insertar nueva)
        if apellidos is not None and apellidos.strip() != persona.apellidos:
            self._trie_apellidos.eliminar(persona)
            persona.apellidos = apellidos
            self._trie_apellidos.insertar(persona)

        if nombres is not None:
            persona.nombres = nombres
        if edad is not None:
            persona.edad = int(edad)
        if ciudad is not None:
            persona.ciudad = ciudad

        # Si cambia el puntaje, actualizar el Heap Adaptable en O(log n)
        if puntaje is not None and int(puntaje) != persona.puntaje:
            persona.puntaje = int(puntaje)
            self._heap_puntajes.update(persona.locator_heap, -persona.puntaje, persona)

        return True

    # =========================================================================
    # RF09: Eliminación de registros
    # =========================================================================
    def eliminar_registro(self, codigo):
        """Elimina un registro por código de todas las estructuras."""
        codigo = int(codigo)
        persona = self.buscar_por_codigo(codigo)
        if persona is None:
            return False

        del self._tabla_hash[codigo]
        self._arbol_avl.eliminar(codigo)
        self._trie_apellidos.eliminar(persona)
        self._heap_puntajes.remove(persona.locator_heap)
        persona.locator_heap = None
        return True

    # =========================================================================
    # RF10: Información de rendimiento
    # =========================================================================
    def obtener_estadisticas(self):
        """Devuelve un resumen del estado y tiempos de las estructuras."""
        return {
            "total_registros": len(self),
            "elementos_avl": len(self._arbol_avl),
            "altura_avl": self._arbol_avl.height() if not self._arbol_avl.is_empty() else 0,
            "elementos_trie": len(self._trie_apellidos),
            "elementos_heap": len(self._heap_puntajes),
            "tiempos_carga": self._tiempos_carga,
            "ultimas_comparaciones_avl": self._arbol_avl.comparaciones,
            "ultimas_comparaciones_trie": self._trie_apellidos.comparaciones
        }


# Prueba rápida de integración con el archivo de 1,000 registros
if __name__ == "__main__":
    motor = MotorIndexacion()
    ruta_1k = os.path.join(BASE_DIR, "..", "datos", "personas_1k.csv")
    
    total = motor.cargar_csv(ruta_1k)
    print(f"Cargados {total} registros.")
    print("Tiempos de carga:", motor.obtener_estadisticas()["tiempos_carga"])
    
    print("\n--- Prueba RF02 (Buscar código 100050) ---")
    print(motor.buscar_por_codigo(100050))
    
    print("\n--- Prueba RF03 (Rango 100010 a 100015) ---")
    for p in motor.buscar_por_rango(100010, 100015):
        print(p)
        
    print("\n--- Prueba RF04 (Prefijo 'Gar' - primeros 5) ---")
    res_prefijo = motor.buscar_por_prefijo("Gar")
    print(f"Total encontrados con 'Gar': {len(res_prefijo)}")
    for p in res_prefijo[:5]:
        print(p)
        
    print("\n--- Prueba RF05 (Top 5 mejores puntajes) ---")
    for p in motor.obtener_top_k_puntajes(5):
        print(p)