class TrieApellidos:
    """Árbol de Prefijos (Trie) implementado sin dict/set para búsqueda por apellidos (RF04)."""

    class _NodoTrie:
        __slots__ = '_char', '_primer_hijo', '_siguiente_hermano', '_personas'

        def __init__(self, char=''):
            self._char = char
            self._primer_hijo = None       # Lista enlazada de hijos (evita usar dict)
            self._siguiente_hermano = None # Enlace al siguiente nodo hermano en el mismo nivel
            self._personas = []            # Lista de objetos Persona cuyos apellidos terminan aquí

    def __init__(self):
        self._root = self._NodoTrie()
        self._total_registros = 0
        self._comparaciones = 0

    def reset_comparaciones(self):
        self._comparaciones = 0

    @property
    def comparaciones(self):
        return self._comparaciones

    def __len__(self):
        return self._total_registros

    def _buscar_hijo(self, nodo, char):
        """Busca entre los hijos enlazados de 'nodo' el carácter 'char'."""
        actual = nodo._primer_hijo
        while actual is not None:
            self._comparaciones += 1
            if actual._char == char:
                return actual
            actual = actual._siguiente_hermano
        return None

    def _agregar_hijo(self, nodo, char):
        """Crea un nuevo nodo hijo para 'char' y lo enlaza al inicio de los hijos de 'nodo'."""
        nuevo = self._NodoTrie(char)
        nuevo._siguiente_hermano = nodo._primer_hijo
        nodo._primer_hijo = nuevo
        return nuevo

    def insertar(self, persona):
        """Inserta una persona indexándola por su apellido en minúsculas."""
        clave = persona.apellidos.strip().lower()
        actual = self._root
        for char in clave:
            hijo = self._buscar_hijo(actual, char)
            if hijo is None:
                hijo = self._agregar_hijo(actual, char)
            actual = hijo
        actual._personas.append(persona)
        self._total_registros += 1

    def buscar_prefijo(self, prefijo):
        """RF04: Devuelve todas las personas cuyo apellido comienza con 'prefijo'."""
        prefijo_limpio = prefijo.strip().lower()
        actual = self._root
        for char in prefijo_limpio:
            actual = self._buscar_hijo(actual, char)
            if actual is None:
                return []  # Ningún apellido empieza con ese prefijo

        resultados = []
        self._recolectar_subarbol(actual, resultados)
        return resultados

    def _recolectar_subarbol(self, nodo, resultados):
        """Recorre en profundidad el subárbol desde 'nodo' recolectando todas las personas."""
        if nodo._personas:
            resultados.extend(nodo._personas)
        hijo = nodo._primer_hijo
        while hijo is not None:
            self._recolectar_subarbol(hijo, resultados)
            hijo = hijo._siguiente_hermano

    def eliminar(self, persona):
        """Elimina una persona específica del nodo correspondiente a su apellido."""
        clave = persona.apellidos.strip().lower()
        actual = self._root
        for char in clave:
            actual = self._buscar_hijo(actual, char)
            if actual is None:
                return False

        # Buscar por código único dentro de la lista del nodo hoja
        for i in range(len(actual._personas)):
            if actual._personas[i].codigo == persona.codigo:
                actual._personas.pop(i)
                self._total_registros -= 1
                return True
        return False