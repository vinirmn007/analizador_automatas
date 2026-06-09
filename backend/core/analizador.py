"""
Módulo: analizador.py
Propósito: Implementa el analizador léxico y sintáctico para expresiones lógicas complejas.
           Soporta operadores: AND, OR, NOT y paréntesis ().
           Variables restringidas a: A, B, C.
"""

import re
from models.nodo import Nodo
from models.token import Token

class AnalizadorSintactico:
    """
    Analizador léxico-sintáctico para expresiones lógicas booleanas con AND, OR, NOT y ().

    Mantiene un cursor (self.pos) para recorrer la lista de tokens.
    """

    def __init__(self, cadena):
        self.cadena_original = cadena
        self.tokens = []
        self.pos = 0
        self.tokenizar()

    def tokenizar(self):
        """
        Analiza léxicamente la cadena de entrada usando una expresión regular
        y clasifica cada token. Lanza una excepción si encuentra un carácter o palabra no permitidos.
        """
        # Regex para identificar tokens válidos y errores
        token_pattern = re.compile(
            r'(?P<AND>\bAND\b)|'
            r'(?P<OR>\bOR\b)|'
            r'(?P<NOT>\bNOT\b)|'
            r'(?P<VARIABLE>\b[A-C]\b)|'
            r'(?P<PARENTESIS_IZQ>\()|'
            r'(?P<PARENTESIS_DER>\))|'
            r'(?P<WS>\s+)|'
            r'(?P<ERROR_WORD>\b[a-zA-Z]+\b)|'
            r'(?P<ERROR_SYM>[^\s])',
            re.IGNORECASE
        )

        for match in token_pattern.finditer(self.cadena_original):
            kind = match.lastgroup
            value = match.group(kind)

            if kind == 'WS':
                continue
            elif kind == 'AND':
                self.tokens.append(Token('OPERADOR_AND', value.upper()))
            elif kind == 'OR':
                self.tokens.append(Token('OPERADOR_OR', value.upper()))
            elif kind == 'NOT':
                self.tokens.append(Token('OPERADOR_NOT', value.upper()))
            elif kind == 'VARIABLE':
                self.tokens.append(Token('VARIABLE', value.upper()))
            elif kind == 'PARENTESIS_IZQ':
                self.tokens.append(Token('PARENTESIS_IZQ', value))
            elif kind == 'PARENTESIS_DER':
                self.tokens.append(Token('PARENTESIS_DER', value))
            elif kind == 'ERROR_WORD':
                raise Exception(f"Error léxico: Palabra no permitida o variable fuera de rango (A-C): '{value}'")
            elif kind == 'ERROR_SYM':
                raise Exception(f"Error léxico: Carácter no permitido en fórmulas lógicas: '{value}'")

    def obtener_token_actual(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def obtener_tokens(self):
        return [t.to_dict() for t in self.tokens]

    def avanzar(self):
        self.pos += 1

    def analizar(self):
        """
        Inicia el análisis sintáctico.
        """
        if not self.tokens:
            raise Exception("Error de sintaxis: Expresión vacía")
        
        arbol = self.Exp()

        # Verificar que se consumieron todos los tokens
        if self.pos < len(self.tokens):
            resto = [t.valor for t in self.tokens[self.pos:]]
            raise Exception(f"Error de sintaxis: Símbolos inesperados al final -> {' '.join(resto)}")

        return arbol

    def Exp(self):
        """
        Exp -> Term { 'OR' Term }
        """
        nodo_izq = self.Term()
        token = self.obtener_token_actual()

        while token is not None and token.tipo == 'OPERADOR_OR':
            self.avanzar()  # Consumir 'OR'
            nodo_der = self.Term()
            if not nodo_izq.valor.startswith("Exp ->"):
                nodo_izq = Nodo("Exp -> Term", [nodo_izq])
            nodo_izq = Nodo("Exp -> Exp OR Term", [nodo_izq, Nodo(token.valor), nodo_der])
            token = self.obtener_token_actual()

        if not nodo_izq.valor.startswith("Exp ->"):
            return Nodo("Exp -> Term", [nodo_izq])
        return nodo_izq

    def Term(self):
        """
        Term -> Factor { 'AND' Factor }
        """
        nodo_izq = self.Factor()
        token = self.obtener_token_actual()

        while token is not None and token.tipo == 'OPERADOR_AND':
            self.avanzar()  # Consumir 'AND'
            nodo_der = self.Factor()
            if not nodo_izq.valor.startswith("Term ->"):
                nodo_izq = Nodo("Term -> Factor", [nodo_izq])
            nodo_izq = Nodo("Term -> Term AND Factor", [nodo_izq, Nodo(token.valor), nodo_der])
            token = self.obtener_token_actual()

        if not nodo_izq.valor.startswith("Term ->"):
            return Nodo("Term -> Factor", [nodo_izq])
        return nodo_izq

    def Factor(self):
        """
        Factor -> 'NOT' Factor | '(' Exp ')' | Variable
        """
        token = self.obtener_token_actual()

        if token is None:
            raise Exception("Error de sintaxis: Expresión incompleta, se esperaba un factor")

        if token.tipo == 'OPERADOR_NOT':
            self.avanzar()
            nodo_factor = self.Factor()
            return Nodo("Factor -> NOT Factor", [Nodo(token.valor), nodo_factor])

        elif token.tipo == 'PARENTESIS_IZQ':
            self.avanzar()
            nodo_exp = self.Exp()
            token_cierre = self.obtener_token_actual()

            if token_cierre is not None and token_cierre.tipo == 'PARENTESIS_DER':
                self.avanzar()
                return Nodo("Factor -> ( Exp )", [Nodo(token.valor), nodo_exp, Nodo(token_cierre.valor)])
            else:
                raise Exception("Error de sintaxis: Falta paréntesis de cierre ')'")

        elif token.tipo == 'VARIABLE':
            nodo_var = self.Variable()
            return Nodo("Factor -> Variable", [nodo_var])

        else:
            raise Exception(f"Error de sintaxis: Se esperaba Variable, 'NOT' o '(' pero se encontró '{token.valor}'")

    def Variable(self):
        """
        Variable -> 'A' | 'B' | 'C'
        """
        token = self.obtener_token_actual()
        if token is not None and token.tipo == 'VARIABLE':
            self.avanzar()
            return Nodo(f"Variable -> {token.valor}", [Nodo(token.valor)])
        raise Exception("Error de sintaxis: Se esperaba una variable (A, B o C)")

    def obtener_derivacion(self, raiz):
        """
        Genera la secuencia de pasos de la derivación más a la izquierda.
        """
        def symbol_name(nodo):
            if nodo.hijos:
                return nodo.valor.split(' -> ')[0]
            return nodo.valor

        forma = [raiz]
        pasos = [{"paso": 0, "produccion": "-", "forma": symbol_name(raiz)}]

        while True:
            idx = next((i for i, n in enumerate(forma) if n.hijos), None)
            if idx is None:
                break

            nodo = forma[idx]
            forma = forma[:idx] + nodo.hijos + forma[idx + 1:]

            pasos.append({
                "paso": len(pasos),
                "produccion": nodo.valor,
                "forma": " ".join(symbol_name(n) for n in forma)
            })

        return pasos
