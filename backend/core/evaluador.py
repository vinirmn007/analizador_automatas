"""
Módulo: evaluador.py
Propósito: Evalúa un árbol sintáctico de expresiones lógicas con valores de variables (A, B, C).
           Genera valores aleatorios y registra detalladamente el orden de evaluación paso a paso.
"""

import random

class EvaluadorLógico:
    """
    Clase encargada de evaluar el árbol de derivación sintáctica.
    Registra el orden de evaluación e incluye soporte para valores aleatorios.
    """

    @staticmethod
    def generar_valores_aleatorios():
        """
        Genera valores booleanos aleatorios para las variables A, B y C.
        """
        return {
            'A': random.choice([True, False]),
            'B': random.choice([True, False]),
            'C': random.choice([True, False])
        }

    def __init__(self, arbol, valores_variables=None):
        self.arbol = arbol
        if valores_variables is None:
            self.valores = self.generar_valores_aleatorios()
        else:
            # Asegurar que todas las variables A, B, C tengan un valor booleano
            self.valores = {}
            for var in ['A', 'B', 'C']:
                self.valores[var] = valores_variables.get(var, random.choice([True, False]))
        self.pasos = []

    def evaluar(self):
        """
        Inicia el proceso de evaluación recursiva sobre el árbol sintáctico.

        Returns:
            dict: Contiene el resultado final, los valores de las variables y los pasos detallados.
        """
        self.pasos = []
        resultado_final, _ = self._evaluar_nodo(self.arbol)
        return {
            "resultado": resultado_final,
            "variables": self.valores,
            "pasos": self.pasos
        }

    def _evaluar_nodo(self, nodo):
        """
        Recorre el árbol de forma recursiva post-orden (bottom-up) para evaluar las expresiones.

        Args:
            nodo (Nodo): Nodo actual en el árbol.

        Returns:
            tuple: (resultado_booleano, representacion_string)
        """
        # Caso base: Nodo terminal (sin hijos)
        if not nodo.hijos:
            val = nodo.valor
            if val in self.valores:
                return self.valores[val], val
            return None, val

        # Identificar la regla de producción del nodo
        valor_regla = nodo.valor

        if valor_regla.startswith("Variable ->"):
            # Estructura: Variable -> A (hijo es el terminal 'A')
            var_name = nodo.hijos[0].valor
            var_val = self.valores.get(var_name, False)
            return var_val, var_name

        elif valor_regla == "Factor -> Variable":
            return self._evaluar_nodo(nodo.hijos[0])

        elif valor_regla == "Factor -> NOT Factor":
            # Estructura: Factor -> NOT Factor (hijos: [NOT, Factor_hijo])
            op = nodo.hijos[0].valor
            sub_val, sub_str = self._evaluar_nodo(nodo.hijos[1])
            res = not sub_val
            expr_str = f"NOT {sub_str}"
            expr_val_str = f"NOT {sub_val}"
            
            self.pasos.append({
                "paso": len(self.pasos) + 1,
                "operacion": op,
                "subexpresion": expr_str,
                "valores": expr_val_str,
                "resultado": res
            })
            return res, expr_str

        elif valor_regla == "Factor -> ( Exp )":
            # Estructura: Factor -> ( Exp ) (hijos: [(, Exp_hijo, )])
            sub_val, sub_str = self._evaluar_nodo(nodo.hijos[1])
            return sub_val, f"({sub_str})"

        elif valor_regla in ("Term -> Term AND Factor", "Exp -> Exp OR Term"):
            # Estructura: Term -> Term AND Factor (hijos: [Term, AND, Factor])
            #             Exp -> Exp OR Term (hijos: [Exp, OR, Term])
            left_val, left_str = self._evaluar_nodo(nodo.hijos[0])
            op = nodo.hijos[1].valor
            right_val, right_str = self._evaluar_nodo(nodo.hijos[2])

            if op == 'AND':
                res = left_val and right_val
            else:  # OR
                res = left_val or right_val

            expr_str = f"{left_str} {op} {right_str}"
            expr_val_str = f"{left_val} {op} {right_val}"
            
            self.pasos.append({
                "paso": len(self.pasos) + 1,
                "operacion": op,
                "subexpresion": expr_str,
                "valores": expr_val_str,
                "resultado": res
            })
            return res, expr_str

        elif valor_regla in ("Term -> Factor", "Exp -> Term"):
            # Simplificaciones (nodo con un solo hijo no terminal)
            return self._evaluar_nodo(nodo.hijos[0])

        else:
            # Fallback en caso de nodos intermedios imprevistos
            if len(nodo.hijos) == 1:
                return self._evaluar_nodo(nodo.hijos[0])
            raise Exception(f"Estructura sintáctica desconocida en evaluación: {valor_regla}")
