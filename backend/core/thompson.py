"""
Módulo: thompson.py
Propósito: Implementa la Construcción de Thompson para convertir la Expresión Regular
           de las fórmulas lógicas booleanas en un NFA (Autómata Finito No Determinista).

Expresión Regular del lenguaje de tokens:
    TOKEN = AND | OR | NOT | [A-C] | '(' | ')'

La construcción de Thompson se aplica sobre la regex que reconoce un TOKEN completo.
Para didáctica académica se construye el NFA combinado de todos los tokens del lenguaje.

Algoritmo de Thompson:
    - Cada símbolo atómico genera un sub-NFA de 2 estados (inicial → final con esa etiqueta).
    - Concatenación (·): conecta el estado final del primer NFA al inicial del segundo con ε.
    - Unión     (|): nuevo estado inicial con ε a ambos sub-NFAs; ambos finales con ε a nuevo final.
    - Kleene *  (*): nuevo estado inicial y final; ε del nuevo inicial al sub-NFA y al nuevo final;
                     ε del final del sub-NFA al nuevo final y de vuelta al inicial del sub-NFA.
"""

from __future__ import annotations
from typing import List, Dict, Optional


# ---------------------------------------------------------------------------
# Estructuras de datos del NFA
# ---------------------------------------------------------------------------

_state_counter = 0

def _new_state_id() -> int:
    global _state_counter
    _state_counter += 1
    return _state_counter


class Estado:
    """Representa un estado del NFA."""

    def __init__(self, label: Optional[str] = None):
        self.id: int = _new_state_id()
        self.label: str = label or f"q{self.id}"
        # transitions: dict símbolo → lista de estados destino ('' == ε)
        self.transitions: Dict[str, List["Estado"]] = {}

    def add_transition(self, symbol: str, dest: "Estado"):
        self.transitions.setdefault(symbol, []).append(dest)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "label": self.label,
            "transitions": {
                sym: [s.id for s in dests]
                for sym, dests in self.transitions.items()
            }
        }


class NFA:
    """
    NFA construido por Thompson.
    Siempre tiene exactamente un estado inicial y un estado final.
    """

    def __init__(self, start: Estado, accept: Estado, states: List[Estado]):
        self.start = start
        self.accept = accept
        self.states = states  # todos los estados del NFA (incluyendo start y accept)

    def to_dict(self) -> dict:
        return {
            "start": self.start.id,
            "accept": self.accept.id,
            "states": [s.to_dict() for s in self.states],
            "transitions": self._all_transitions()
        }

    def _all_transitions(self) -> List[dict]:
        """Devuelve todas las transiciones como lista de objetos para visualización."""
        edges = []
        for state in self.states:
            for symbol, dests in state.transitions.items():
                for dest in dests:
                    edges.append({
                        "from": state.id,
                        "from_label": state.label,
                        "to": dest.id,
                        "to_label": dest.label,
                        "symbol": symbol if symbol else "ε"
                    })
        return edges


# ---------------------------------------------------------------------------
# Primitivas de Thompson
# ---------------------------------------------------------------------------

def nfa_symbol(symbol: str) -> NFA:
    """
    Caso base: NFA que reconoce exactamente un símbolo.
    Crea dos estados: q_i --symbol--> q_f
    """
    qi = Estado(f"s{_new_state_id()}")
    qf = Estado(f"s{_new_state_id()}")
    qi.add_transition(symbol, qf)
    return NFA(qi, qf, [qi, qf])


def nfa_epsilon() -> NFA:
    """NFA que reconoce la cadena vacía ε."""
    qi = Estado(f"s{_new_state_id()}")
    qf = Estado(f"s{_new_state_id()}")
    qi.add_transition("", qf)
    return NFA(qi, qf, [qi, qf])


def nfa_concat(n1: NFA, n2: NFA) -> NFA:
    """
    Concatenación n1 · n2.
    Fusión del estado de aceptación de n1 con el estado inicial de n2.
    """
    # Copiar transiciones de n2.start a n1.accept
    for symbol, dests in n2.start.transitions.items():
        for dest in dests:
            n1.accept.add_transition(symbol, dest)

    # Redirigir cualquier transición que apunte a n2.start para que apunte a n1.accept
    for s in n2.states:
        for symbol, dests in list(s.transitions.items()):
            if n2.start in dests:
                s.transitions[symbol] = [n1.accept if d == n2.start else d for d in dests]

    # Filtrar el estado inicial de n2, que ahora está fusionado con n1.accept
    other_states = [s for s in n2.states if s != n2.start]
    all_states = n1.states + other_states

    # El nuevo estado de aceptación es n2.accept (o n1.accept si n2.accept era n2.start)
    new_accept = n1.accept if n2.accept == n2.start else n2.accept

    return NFA(n1.start, new_accept, all_states)


def nfa_union(n1: NFA, n2: NFA) -> NFA:
    """
    Unión n1 | n2.
    Nuevo estado inicial con ε a start de ambos; ambos accepts con ε a nuevo estado final.
    """
    qi = Estado(f"s{_new_state_id()}")
    qf = Estado(f"s{_new_state_id()}")

    qi.add_transition("", n1.start)
    qi.add_transition("", n2.start)
    n1.accept.add_transition("", qf)
    n2.accept.add_transition("", qf)

    all_states = [qi] + n1.states + n2.states + [qf]
    return NFA(qi, qf, all_states)


def nfa_kleene(n: NFA) -> NFA:
    """
    Kleene star n*.
    Nuevo qi y qf:
      qi --ε--> n.start
      qi --ε--> qf      (acepta cadena vacía)
      n.accept --ε--> n.start  (repetición)
      n.accept --ε--> qf
    """
    qi = Estado(f"s{_new_state_id()}")
    qf = Estado(f"s{_new_state_id()}")

    qi.add_transition("", n.start)
    qi.add_transition("", qf)
    n.accept.add_transition("", n.start)
    n.accept.add_transition("", qf)

    all_states = [qi] + n.states + [qf]
    return NFA(qi, qf, all_states)


def nfa_plus(n: NFA) -> NFA:
    """Kleene plus n+ = n · n*"""
    # Necesitamos una copia del NFA — simplificamos usando concat(n, kleene(n_copy))
    # En lugar de copiar, construimos n+ directamente:
    # qi --ε--> n.start; n.accept --ε--> n.start; n.accept --ε--> qf; qi no tiene vuelta directa a qf
    qi = Estado(f"s{_new_state_id()}")
    qf = Estado(f"s{_new_state_id()}")

    qi.add_transition("", n.start)
    n.accept.add_transition("", n.start)  # repetición
    n.accept.add_transition("", qf)       # salida

    all_states = [qi] + n.states + [qf]
    return NFA(qi, qf, all_states)


def nfa_optional(n: NFA) -> NFA:
    """n? = n | ε"""
    return nfa_union(n, nfa_epsilon())


# ---------------------------------------------------------------------------
# Construcción del NFA para el lenguaje de fórmulas lógicas
# ---------------------------------------------------------------------------

def _nfa_for_string(s: str) -> NFA:
    """
    Construye el NFA para una cadena literal s mediante concatenación de símbolos.
    Ej: 'AND' → nfa_symbol('A') · nfa_symbol('N') · nfa_symbol('D')
    """
    if not s:
        return nfa_epsilon()
    result = nfa_symbol(s[0])
    for ch in s[1:]:
        result = nfa_concat(result, nfa_symbol(ch))
    return result


def _nfa_for_variable() -> NFA:
    """
    NFA para el patrón [A-C]: A | B | C
    Simplificado a una transición múltiple directa entre dos estados.
    """
    qi = Estado(f"s{_new_state_id()}")
    qf = Estado(f"s{_new_state_id()}")
    qi.add_transition("A", qf)
    qi.add_transition("B", qf)
    qi.add_transition("C", qf)
    return NFA(qi, qf, [qi, qf])


def _nfa_for_whitespace() -> NFA:
    """
    NFA para espacios en blanco opcionales: (SPACE | TAB)*
    """
    space_nfa = nfa_union(nfa_symbol(" "), nfa_symbol("\t"))
    return nfa_kleene(space_nfa)


def nfa_multi_union(nfas: List[NFA]) -> NFA:
    """
    Realiza la unión de múltiples NFAs en uno solo.
    Crea un único estado inicial con ε-transiciones a los estados iniciales de todos los NFAs,
    y conecta todos los estados finales de los NFAs a un único estado de aceptación con ε-transiciones.
    """
    qi = Estado(f"s{_new_state_id()}")
    qf = Estado(f"s{_new_state_id()}")

    all_states = [qi]
    for n in nfas:
        qi.add_transition("", n.start)
        n.accept.add_transition("", qf)
        all_states.extend(n.states)
    all_states.append(qf)

    return NFA(qi, qf, all_states)


def reindex_nfa(nfa: NFA):
    """
    Re-indexa los estados del NFA realizando un recorrido BFS
    desde el estado inicial para que q0 sea siempre el estado inicial
    y el resto de estados tengan nombres correlativos q1, q2, etc.
    """
    visited = set()
    queue = [nfa.start]
    ordered_states = []

    while queue:
        current = queue.pop(0)
        if current not in visited:
            visited.add(current)
            ordered_states.append(current)
            
            # Agregar destinos de las transiciones.
            # Ordenamos las transiciones para procesar primero las transiciones epsilon
            # y luego las transiciones con símbolos en orden alfabético.
            sorted_symbols = sorted(current.transitions.keys(), key=lambda s: (s != '', s))
            for symbol in sorted_symbols:
                for dest in current.transitions[symbol]:
                    if dest not in visited and dest not in queue:
                        queue.append(dest)

    # Agregar cualquier estado huérfano
    for s in nfa.states:
        if s not in visited:
            ordered_states.append(s)

    # Re-asignar IDs y etiquetas
    for idx, s in enumerate(ordered_states):
        s.id = idx
        s.label = f"q{idx}"

    nfa.states = ordered_states


def construir_nfa_tokens() -> NFA:
    """
    Construye el NFA completo que reconoce cualquier token válido de la fórmula lógica.
    
    Expresión Regular del lenguaje de tokens:
        TOKEN := 'AND' | 'OR' | 'NOT' | [A-C] | '(' | ')'
    
    El NFA resultante es la unión de 6 sub-NFAs (uno por cada clase de token).
    
    Returns:
        NFA: Autómata finito no determinista completo por construcción de Thompson.
    """
    global _state_counter
    _state_counter = 0  # reset para IDs limpios en cada llamada

    # Sub-NFAs para cada tipo de token
    nfa_and    = _nfa_for_string("AND")
    nfa_or     = _nfa_for_string("OR")
    nfa_not    = _nfa_for_string("NOT")
    nfa_var    = _nfa_for_variable()
    nfa_paren_l = nfa_symbol("(")
    nfa_paren_r = nfa_symbol(")")

    # Unión multi-vía de todos los sub-NFAs
    nfa_all = nfa_multi_union([nfa_and, nfa_or, nfa_not, nfa_var, nfa_paren_l, nfa_paren_r])

    # Re-indexar los estados para que q0 sea el inicial y sean consecutivos q0, q1, ...
    reindex_nfa(nfa_all)

    return nfa_all


def simular_nfa(nfa: NFA, cadena: str) -> dict:
    """
    Simula la ejecución del NFA sobre la cadena dada usando el algoritmo de clausura-ε.
    
    Args:
        nfa (NFA): El autómata a simular.
        cadena (str): La cadena de entrada a reconocer.
    
    Returns:
        dict: Resultado de la simulación con estados visitados y si fue aceptada.
    """
    def epsilon_closure(states: set) -> set:
        """Calcula la ε-clausura de un conjunto de estados."""
        closure = set(states)
        stack = list(states)
        while stack:
            s = stack.pop()
            for dest in s.transitions.get("", []):
                if dest not in closure:
                    closure.add(dest)
                    stack.append(dest)
        return closure

    def move(states: set, symbol: str) -> set:
        """Calcula los estados alcanzables leyendo un símbolo desde un conjunto de estados."""
        result = set()
        for s in states:
            for dest in s.transitions.get(symbol, []):
                result.add(dest)
        return result

    # Estado inicial = ε-clausura del estado de inicio
    current = epsilon_closure({nfa.start})
    trace = [{"paso": 0, "simbolo": "ε", "estados": [s.label for s in current]}]

    for i, ch in enumerate(cadena):
        next_states = epsilon_closure(move(current, ch))
        trace.append({
            "paso": i + 1,
            "simbolo": ch,
            "estados": [s.label for s in next_states]
        })
        current = next_states

    accepted = nfa.accept in current

    return {
        "cadena": cadena,
        "aceptada": accepted,
        "traza": trace,
        "estado_final_activo": nfa.accept.label
    }


def generar_thompson_completo(expresion_tokens: list) -> dict:
    """
    Punto de entrada principal para la construcción de Thompson.
    
    Construye el NFA sobre el lenguaje de tokens de fórmulas lógicas y
    simula su reconocimiento sobre cada token de la expresión dada.
    
    Args:
        expresion_tokens (list): Lista de dicts con 'tipo' y 'lexema' de cada token.
    
    Returns:
        dict: NFA serializado + resultados de simulación por token.
    """
    nfa = construir_nfa_tokens()
    nfa_data = nfa.to_dict()

    # Simular el NFA sobre cada token de la expresión
    simulaciones = []
    for tok in expresion_tokens:
        lexema = tok["lexema"]
        sim_result = simular_nfa(nfa, lexema)
        simulaciones.append({
            "token": tok["tipo"],
            "lexema": lexema,
            **sim_result
        })

    # Calcular estadísticas del NFA
    estadisticas = {
        "total_estados": len(nfa_data["states"]),
        "total_transiciones": len(nfa_data["transitions"]),
        "estado_inicial": nfa.start.label,
        "estado_aceptacion": nfa.accept.label,
        "tokens_reconocidos": ["AND", "OR", "NOT", "[A-C]", "(", ")"],
        "regex_base": "AND | OR | NOT | [A-C] | '(' | ')'"
    }

    return {
        "nfa": nfa_data,
        "estadisticas": estadisticas,
        "simulaciones": simulaciones
    }
