class Persona:
    """Representa el registro de una persona en el sistema."""
    __slots__ = '_codigo', '_nombres', '_apellidos', '_edad', '_ciudad', '_puntaje', '_locator_heap'

    def __init__(self, codigo, nombres, apellidos, edad, ciudad, puntaje):
        self._codigo = int(codigo)
        self._nombres = str(nombres)
        self._apellidos = str(apellidos)
        self._edad = int(edad)
        self._ciudad = str(ciudad)
        self._puntaje = int(puntaje)
        self._locator_heap = None  # Guardará la referencia directa en el AdaptableHeapPriorityQueue

    @property
    def codigo(self):
        return self._codigo

    @property
    def nombres(self):
        return self._nombres

    @nombres.setter
    def nombres(self, valor):
        self._nombres = str(valor)

    @property
    def apellidos(self):
        return self._apellidos

    @apellidos.setter
    def apellidos(self, valor):
        self._apellidos = str(valor)

    @property
    def edad(self):
        return self._edad

    @edad.setter
    def edad(self, valor):
        self._edad = int(valor)

    @property
    def ciudad(self):
        return self._ciudad

    @ciudad.setter
    def ciudad(self, valor):
        self._ciudad = str(valor)

    @property
    def puntaje(self):
        return self._puntaje

    @puntaje.setter
    def puntaje(self, valor):
        self._puntaje = int(valor)

    @property
    def locator_heap(self):
        return self._locator_heap

    @locator_heap.setter
    def locator_heap(self, loc):
        self._locator_heap = loc

    def __str__(self):
        return (f"[{self._codigo}] {self._nombres} {self._apellidos} | "
                f"Edad: {self._edad} | Ciudad: {self._ciudad} | Puntaje: {self._puntaje}")

    def __repr__(self):
        return f"Persona({self._codigo}, '{self._nombres}', '{self._apellidos}')"