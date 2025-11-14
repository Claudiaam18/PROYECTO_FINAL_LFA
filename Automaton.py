class Automaton:
    """
    Clase que representa un autómata (AFD, NFA, AP, MT).
    Esta clase maneja estructuras de autómatas finitos y AP.
    Para MT se recomienda usar TuringMachine.py, pero se soporta transición básica.
    """

    def __init__(self, states=None, alphabet=None, start_state=None,
                 accept_states=None, transitions=None, automaton_type="AFD"):

        # Conjunto de estados
        self.states = set(states) if states else set()

        # Alfabeto del autómata FINITO (para MT se usa tape alphabet)
        self.alphabet = set(alphabet) if alphabet else set()

        # Estado inicial
        self.start_state = start_state

        # Estados de aceptación
        self.accept_states = set(accept_states) if accept_states else set()

        # Transiciones AFD/AFN: {(estado, simbolo): {siguientes}}
        self.transitions = transitions if transitions else {}

        # Tipo del autómata declarado por el usuario
        self.automaton_type = automaton_type.upper()

        # Estructuras extendidas según tipo
        self.stack_transitions = {}   # Para AP: {(q, a, X): (q', γ)}
        self.tm_transitions = {}      # Para MT: {(q, a): (q', b, movimiento)}
        self.stack_alphabet = set()   # Para AP
        self.tape_alphabet = set()    # Para MT

    # -------------------------------------------------------------
    # Métodos de construcción del autómata
    # -------------------------------------------------------------

    def add_state(self, state, is_accept=False):
        self.states.add(state)
        if is_accept:
            self.accept_states.add(state)

    def add_transition(self, state, symbol, next_state):
        """
        AFD / AFN: Manejo de múltiples destinos.
        """
        key = (state, symbol)

        if key not in self.transitions:
            self.transitions[key] = set()

        self.transitions[key].add(next_state)

        self.states.update([state, next_state])
        self.alphabet.add(symbol)

    def add_stack_transition(self, state, symbol, stack_top, next_state, new_stack):
        """
        AP: Manejo de pila.
        """
        key = (state, symbol, stack_top)
        self.stack_transitions[key] = (next_state, new_stack)

        self.states.update([state, next_state])
        self.alphabet.add(symbol)
        self.stack_alphabet.update([stack_top] + list(new_stack))

    def add_tm_transition(self, state, symbol, next_state, new_symbol, move):
        """
        MT: Transición formal con escritura y movimiento.
        move ∈ {"L", "R", "S"}
        """
        key = (state, symbol)
        self.tm_transitions[key] = (next_state, new_symbol, move)

        self.states.update([state, next_state])
        self.tape_alphabet.update([symbol, new_symbol])

    # -------------------------------------------------------------
    # Presentación de transiciones
    # -------------------------------------------------------------
    def get_transitions(self):
        """
        Devuelve transiciones legibles según el tipo de autómata.
        """

        if self.automaton_type in ["AFD", "NFA"]:
            return [
                f"{p} --{a}→ {q}"
                for (p, a), dests in self.transitions.items()
                for q in dests
            ]

        if self.automaton_type == "AP":
            return [
                f"{q}, {a}, {X} → {q2}, {gamma}"
                for (q, a, X), (q2, gamma) in self.stack_transitions.items()
            ]

        if self.automaton_type == "MT":
            return [
                f"{q}, {a} → {q2}, {b}, {mv}"
                for (q, a), (q2, b, mv) in self.tm_transitions.items()
            ]

        return []

    # -------------------------------------------------------------
    def summary(self):
        """
        Devuelve resumen del autómata.
        """
        lines = [
            f"Tipo: {self.automaton_type}",
            f"Estados: {sorted(self.states)}",
            f"Estado inicial: {self.start_state}",
            f"Estados de aceptación: {sorted(self.accept_states)}",
            f"Alfabeto: {sorted(self.alphabet)}",
            "Transiciones:"
        ]
        lines.extend(self.get_transitions())
        return "\n".join(lines)
