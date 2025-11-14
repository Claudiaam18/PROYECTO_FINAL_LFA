from Automaton import Automaton
from Grammar import Grammar

class Converter:
    """
    Clase para convertir entre representaciones:
    - Expresiones regulares ⇄ Autómatas finitos
    - Autómatas finitos ⇄ Gramáticas regulares
    - Gramáticas libres de contexto → Autómatas de pila (AP)

    Incluye un método central 'convert' para elegir dinámicamente
    la dirección de conversión según origen y destino.
    """

    # ============================================================
    # Helper para normalizar estados (frozenset → string)
    # ============================================================
    def normalize_state(self, st):
        if isinstance(st, frozenset):
            return "Q_" + "_".join(sorted(st))
        return str(st)

    # ============================================================
    # Método central: elegir conversión
    # ============================================================
    def convert(self, origen_tipo: str, destino_tipo: str, objeto):
        """
        Convierte entre representaciones según origen y destino.

        Args:
            origen_tipo: 'regex', 'afn', 'afd', 'grammar'
            destino_tipo: 'afn', 'afd', 'grammar', 'ap'
            objeto: el objeto de entrada (string o Automaton/Grammar)

        Returns:
            Objeto convertido (Automaton o Grammar)

        Ejemplos:
            afn = convert("regex", "afn", "ab*")
            afd = convert("afn", "afd", afn)
            gram = convert("afd", "grammar", afd)
            afn2 = convert("grammar", "afn", gram)
            ap = convert("grammar", "ap", gram)
        """
        key = (origen_tipo.lower(), destino_tipo.lower())

        if key == ("regex", "afn"):
            return self.regex_to_afn(objeto)
        if key == ("afn", "afd"):
            return self.afn_to_afd(objeto)
        if key == ("afd", "grammar"):
            return self.afd_to_grammar(objeto)
        if key == ("grammar", "afn"):
            return self.grammar_to_afn(objeto)
        if key == ("grammar", "ap"):
            return self.glc_to_ap(objeto)

        raise ValueError(f"Conversión {origen_tipo} → {destino_tipo} no soportada.")

    # ============================================================
    # A) REGEX → AFN  (Implementación tipo Thompson simplificada)
    # ============================================================
    def regex_to_afn(self, regex):
        def new_state():
            nonlocal state_id
            s = f"S{state_id}"
            state_id += 1
            return s

        def thompson(symbol):
            start = new_state()
            end = new_state()
            transitions = {(start, symbol): {end}}
            return (start, end, transitions)

        def concat(nfa1, nfa2):
            transitions = {**nfa1[2], **nfa2[2]}
            # unir con epsilon entre el final de nfa1 y el inicio de nfa2
            transitions.setdefault((nfa1[1], "ε"), set()).add(nfa2[0])
            return (nfa1[0], nfa2[1], transitions)

        def union(nfa1, nfa2):
            start = new_state()
            end = new_state()
            transitions = {**nfa1[2], **nfa2[2]}
            transitions.setdefault((start, "ε"), set()).update({nfa1[0], nfa2[0]})
            transitions.setdefault((nfa1[1], "ε"), set()).add(end)
            transitions.setdefault((nfa2[1], "ε"), set()).add(end)
            return (start, end, transitions)

        def star(nfa):
            start = new_state()
            end = new_state()
            transitions = {**nfa[2]}
            transitions.setdefault((start, "ε"), set()).update({nfa[0], end})
            transitions.setdefault((nfa[1], "ε"), set()).update({nfa[0], end})
            return (start, end, transitions)

        # Sanitizar y agregar concatenación explícita "."
        regex = regex.strip()
        output = ""
        for i in range(len(regex)):
            c = regex[i]
            output += c
            if i + 1 < len(regex):
                n = regex[i + 1]
                if (c.isalnum() or c == ")") and (n.isalnum() or n == "("):
                    output += "."
        regex_proc = output

        # Shunting-yard a postfix
        def precedence(op):
            return {"*": 3, ".": 2, "|": 1}.get(op, 0)

        postfix = ""
        stack = []
        for c in regex_proc:
            if c.isalnum():
                postfix += c
            elif c == "(":
                stack.append(c)
            elif c == ")":
                while stack and stack[-1] != "(":
                    postfix += stack.pop()
                if stack and stack[-1] == "(":
                    stack.pop()
            else:
                while stack and precedence(stack[-1]) >= precedence(c):
                    postfix += stack.pop()
                stack.append(c)
        while stack:
            postfix += stack.pop()

        # Construcción Thompson
        stack2 = []
        state_id = 0
        for c in postfix:
            if c.isalnum():
                stack2.append(thompson(c))
            elif c == ".":
                b = stack2.pop()
                a = stack2.pop()
                stack2.append(concat(a, b))
            elif c == "|":
                b = stack2.pop()
                a = stack2.pop()
                stack2.append(union(a, b))
            elif c == "*":
                a = stack2.pop()
                stack2.append(star(a))
            else:
                raise ValueError(f"Símbolo no soportado en regex: {c}")

        start, end, transitions = stack2.pop()

        auto = Automaton(
            states=set(),
            alphabet=set(),
            transitions={},
            start_state=start,
            accept_states={end},
            automaton_type="NFA"
        )

        # Cargar transiciones al Automaton
        for (q, a), ds in transitions.items():
            auto.add_state(q)
            if a != "ε":
                auto.alphabet.add(a)
            for d in ds:
                auto.add_transition(q, a, d)
                auto.add_state(d)

        return auto

    # ============================================================
    # B) AFN → AFD (algoritmo de subconjuntos con ε-clausura)
    # ============================================================
    def afn_to_afd(self, nfa):

        def e_closure(states):
            stack = list(states)
            closure = set(states)
            while stack:
                s = stack.pop()
                if (s, "ε") in nfa.transitions:
                    for nxt in nfa.transitions[(s, "ε")]:
                        if nxt not in closure:
                            closure.add(nxt)
                            stack.append(nxt)
            return closure

        def move(states, symbol):
            result = set()
            for s in states:
                if (s, symbol) in nfa.transitions:
                    result.update(nfa.transitions[(s, symbol)])
            return result

        start = frozenset(e_closure({nfa.start_state}))
        unmarked = [start]
        dfa_states = {start}
        dfa_trans = {}
        dfa_accept = set()

        while unmarked:
            T = unmarked.pop()
            for a in nfa.alphabet:
                # ignorar epsilon en AFD
                if a == "ε":
                    continue
                U = move(T, a)
                if U:
                    U_cl = frozenset(e_closure(U))
                    if U_cl not in dfa_states:
                        dfa_states.add(U_cl)
                        unmarked.append(U_cl)
                    dfa_trans[(T, a)] = U_cl

        # Estados de aceptación del AFD
        for s in dfa_states:
            if set(s) & set(nfa.accept_states):
                dfa_accept.add(s)

        # Normalizar nombres legibles
        new_states = {self.normalize_state(s) for s in dfa_states}
        new_start = self.normalize_state(start)
        new_accept = {self.normalize_state(s) for s in dfa_accept}

        afd = Automaton(
            states=new_states,
            alphabet={a for a in nfa.alphabet if a != "ε"},
            start_state=new_start,
            accept_states=new_accept,
            transitions={},
            automaton_type="AFD"
        )

        # Transiciones normalizadas
        for (s, a), d in dfa_trans.items():
            afd.add_transition(
                self.normalize_state(s),
                a,
                self.normalize_state(d)
            )

        return afd

    # ============================================================
    # C) AFD → GRAMÁTICA REGULAR (salida limpia, sin llaves)
    # ============================================================
    def afd_to_grammar(self, afd):
        g = Grammar()
        g.start_symbol = self.normalize_state(afd.start_state)

        # No terminales
        for s in afd.states:
            g.non_terminals.add(self.normalize_state(s))

        # Transiciones → Producciones
        # afd.transitions: clave (origen, símbolo) → destino (string normalizado)
        for (q, a), dest in afd.transitions.items():
            lhs = self.normalize_state(q)
            rhs = a + self.normalize_state(dest)
            g.add_production(lhs, rhs)
            # Si el destino es de aceptación, añadir producción a terminal solo
            if self.normalize_state(dest) in afd.accept_states:
                g.add_production(lhs, a)

        return g

    # ============================================================
    # D) GRAMÁTICA REGULAR → AFN
    # ============================================================
    def grammar_to_afn(self, grammar):
        auto = Automaton(
            states=set(),
            alphabet=set(),
            start_state=grammar.start_symbol,
            accept_states=set(),
            transitions={},
            automaton_type="NFA"
        )

        auto.states.add(grammar.start_symbol)
        final = "F"
        auto.add_state(final, is_accept=True)

        for A, rhs_list in grammar.productions.items():
            auto.add_state(A)
            for rhs in rhs_list:
                # ε como cadena vacía o "ε"
                if rhs == "" or rhs == "ε":
                    auto.add_transition(A, "ε", final)
                    continue
                # Terminal solo
                if len(rhs) == 1 and rhs.islower():
                    auto.add_transition(A, rhs, final)
                # Terminal + NoTerminal (derecha regular)
                elif len(rhs) >= 2 and rhs[0].islower():
                    t = rhs[0]
                    B = rhs[1:]
                    auto.add_state(B)
                    auto.add_transition(A, t, B)

                # Nota: se asume gramática regular (tipo 3)

        return auto

    # ============================================================
    # E) GLC → AP (Autómata de Pila básico de reconocimiento)
    # ============================================================
    def glc_to_ap(self, grammar):
        # Autómata de pila monoeestado 'q'
        ap = Automaton(
            states={"q"},
            alphabet=set(),  # alfabeto de entrada se puede llenar si se requiere
            start_state="q",
            accept_states=set(),
            transitions={},
            automaton_type="AP"
        )

        # Inicializar estructura de pila
        ap.stack_alphabet = set()
        ap.stack_transitions = {}

        # Cargar símbolo inicial sobre el marcador de fondo
        ap.stack_transitions[("q", "ε", "$")] = ("q", grammar.start_symbol + "$")

        # Reglas de expansión de pila: por cada producción A -> α, reemplazar A por α
        for A, rhs_list in grammar.productions.items():
            ap.stack_alphabet.add(A)
            for rhs in rhs_list:
                # ε como cadena vacía
                push_str = rhs if rhs != "ε" else ""
                ap.add_stack_transition("q", "ε", A, "q", push_str)

        # Aceptación por pila vacía (quedarse en q)
        ap.accept_states.add("q")
        return ap
