"""
Módulo: token.py
Propósito: Define la estructura de un token léxico para el analizador de fórmulas lógicas.
"""

class Token:
    """
    Representa un token resultado del análisis léxico (tokenización).

    Atributos:
        tipo (str): Categoría gramatical del token.
                    Valores posibles: VARIABLE, OPERADOR_AND, OPERADOR_OR,
                    OPERADOR_NOT, PARENTESIS_IZQ, PARENTESIS_DER.
        valor (str): Texto original del lexema tal cual apareció en la entrada.
    """

    def __init__(self, tipo, valor):
        self.tipo = tipo
        self.valor = valor

    def to_dict(self):
        """
        Serializa el token a un diccionario para la respuesta JSON.
        """
        return {"tipo": self.tipo, "lexema": self.valor}

    def __repr__(self):
        return f"Token({self.tipo}, '{self.valor}')"
