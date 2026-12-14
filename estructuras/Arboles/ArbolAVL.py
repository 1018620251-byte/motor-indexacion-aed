from LinkedBinaryTree import LinkedBinaryTree

class ArbolAVL(LinkedBinaryTree):
    """Árbol Binario de Búsqueda Balanceado (AVL) basado en LinkedBinaryTree."""

    class _NodoAVL(LinkedBinaryTree._Node):
        """Extiende _Node añadiendo el atributo de altura para el balanceo."""
        __slots__ = '_height'

        def __init__(self, element, parent=None, left=None, right=None):
            super().__init__(element, parent, left, right)
            self._height = 0

        def left_height(self):
            return self._left._height if self._left is not None else 0

        def right_height(self):
            return self._right._height if self._right is not None else 0

    def __init__(self):
        super().__init__()
        self._comparaciones = 0  # Para métricas de rendimiento (RF10)

    def reset_comparaciones(self):
        self._comparaciones = 0

    @property
    def comparaciones(self):
        return self._comparaciones

    # -------------------- Utilidades de altura y balanceo --------------------
    def _recompute_height(self, p):
        node = self._validate(p)
        node._height = 1 + max(node.left_height(), node.right_height())

    def _isbalanced(self, p):
        node = self._validate(p)
        return abs(node.left_height() - node.right_height()) <= 1

    def _tall_child(self, p, favorleft=False):
        node = self._validate(p)
        if node.left_height() + (1 if favorleft else 0) > node.right_height():
            return self.left(p)
        else:
            return self.right(p)

    def _tall_grandchild(self, p):
        child = self._tall_child(p)
        alignment = (child == self.left(p))
        return self._tall_child(child, alignment)

    def _relink(self, parent, child, make_left_child):
        """Reenlaza un nodo padre con su hijo."""
        if make_left_child:
            parent._left = child
        else:
            parent._right = child
        if child is not None:
            child._parent = parent

    def _rotate(self, p):
        """Rota la posición p por encima de su padre."""
        x = self._validate(p)
        y = x._parent
        z = y._parent
        if z is None:
            self._root = x
            x._parent = None
        else:
            self._relink(z, x, y == z._left)
        if x == y._left:
            self._relink(y, x._right, True)
            self._relink(x, y, False)
        else:
            self._relink(y, x._left, False)
            self._relink(x, y, True)

    def _restructure(self, x):
        """Realiza rotación simple o doble (trinode restructuring) en x."""
        y = self.parent(x)
        z = self.parent(y)
        if (x == self.right(y)) == (y == self.right(z)):
            self._rotate(y)
            return y
        else:
            self._rotate(x)
            self._rotate(x)
            return x

    def _rebalance(self, p):
        while p is not None:
            old_height = self._validate(p)._height
            if not self._isbalanced(p):
                p = self._restructure(self._tall_grandchild(p))
                self._recompute_height(self.left(p))
                self._recompute_height(self.right(p))
            self._recompute_height(p)
            if self._validate(p)._height == old_height:
                p = None
            else:
                p = self.parent(p)

    # -------------------- Operaciones BST + AVL --------------------
    def _subtree_search(self, p, codigo):
        """Busca la posición con el código dado o la última posición visitada."""
        self._comparaciones += 1
        elem = p.element()
        if codigo == elem.codigo:
            return p
        elif codigo < elem.codigo:
            if self.left(p) is not None:
                return self._subtree_search(self.left(p), codigo)
        else:
            if self.right(p) is not None:
                return self._subtree_search(self.right(p), codigo)
        return p

    def insertar(self, persona):
        """Inserta un objeto Persona ordenado por su código y balancea el árbol."""
        if self.is_empty():
            self._root = self._NodoAVL(persona)
            self._size = 1
            self._rebalance(self.root())
            return self.root()

        p = self._subtree_search(self.root(), persona.codigo)
        if persona.codigo == p.element().codigo:
            # Si ya existe, actualiza la referencia
            self._replace(p, persona)
            return p

        node = self._validate(p)
        nuevo_nodo = self._NodoAVL(persona, parent=node)
        if persona.codigo < p.element().codigo:
            node._left = nuevo_nodo
        else:
            node._right = nuevo_nodo
        self._size += 1
        nueva_pos = self._make_position(nuevo_nodo)
        self._rebalance(nueva_pos)
        return nueva_pos

    def buscar(self, codigo):
        """Devuelve el objeto Persona asociado al código, o None si no existe."""
        if self.is_empty():
            return None
        p = self._subtree_search(self.root(), codigo)
        if p.element().codigo == codigo:
            return p.element()
        return None

    def eliminar(self, codigo):
        """Elimina la persona con el código dado y rebalancea el árbol."""
        if self.is_empty():
            return False
        p = self._subtree_search(self.root(), codigo)
        if p.element().codigo != codigo:
            return False

        # Si tiene 2 hijos, reemplazar con el predecesor (máximo del subárbol izquierdo)
        if self.left(p) is not None and self.right(p) is not None:
            reemplazo = self.left(p)
            while self.right(reemplazo) is not None:
                reemplazo = self.right(reemplazo)
            self._replace(p, reemplazo.element())
            p = reemplazo

        padre = self.parent(p)
        self._delete(p)
        self._rebalance(padre)
        return True

    # -------------------- Consultas especiales (RF03 y RF06) --------------------
    def buscar_rango(self, cod_inicio, cod_fin):
        """RF03: Devuelve lista de Persona con cod_inicio <= codigo <= cod_fin."""
        resultados = []
        if not self.is_empty():
            self._rango_recursivo(self.root(), cod_inicio, cod_fin, resultados)
        return resultados

    def _rango_recursivo(self, p, cod_inicio, cod_fin, resultados):
        if p is None:
            return
        self._comparaciones += 1
        codigo = p.element().codigo
        if cod_inicio < codigo:
            self._rango_recursivo(self.left(p), cod_inicio, cod_fin, resultados)
        if cod_inicio <= codigo <= cod_fin:
            resultados.append(p.element())
        if cod_fin > codigo:
            self._rango_recursivo(self.right(p), cod_inicio, cod_fin, resultados)

    def recorrer_ordenado(self, ascendente=True):
        """RF06: Genera los objetos Persona en orden ascendente o descendente."""
        if not self.is_empty():
            if ascendente:
                for p in self.inorder():
                    yield p.element()
            else:
                yield from self._recorrido_inverso(self.root())

    def _recorrido_inverso(self, p):
        if self.right(p) is not None:
            yield from self._recorrido_inverso(self.right(p))
        yield p.element()
        if self.left(p) is not None:
            yield from self._recorrido_inverso(self.left(p))