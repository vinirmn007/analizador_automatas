"""
Módulo: nodo.py
Propósito: Define la estructura de un nodo del árbol de derivación sintáctica.
"""

class Nodo:
    """
    Nodo del árbol de derivación sintáctica.

    Attributes:
        valor (str): Etiqueta del nodo. Puede ser una producción o un terminal.
        hijos (list[Nodo]): Lista de sub-nodos que componen esta producción.
    """

    def __init__(self, valor, hijos=None):
        self.valor = valor
        self.hijos = hijos if hijos else []

    def __str__(self, nivel=0):
        ret = "  " * nivel + "|- " + self.valor + "\n"
        for hijo in self.hijos:
            ret += hijo.__str__(nivel + 1)
        return ret

    def to_dict(self):
        """
        Convierte el árbol a un diccionario anidado para visualización en el frontend.
        """
        return {
            "name": self.valor,
            "children": [hijo.to_dict() for hijo in self.hijos]
        }
