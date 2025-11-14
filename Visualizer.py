# Visualizer.py
import os
from graphviz import Digraph

OUT_DIR = "out"
os.makedirs(OUT_DIR, exist_ok=True)


class Visualizer:
    """
    Clase para generar diagramas de:
    - Gramáticas
    - Autómatas (AFD, AFN, AP)
    - Máquinas de Turing
    - Árboles de derivación (opcional)
    """

    def __init__(self, output_format="png"):
        self.output_format = output_format


    # =====================================================================
    # 1) VISUALIZADOR DE GRAMÁTICAS
    # =====================================================================

    def draw_grammar(self, grammar, filename="grammar"):
        filepath = os.path.join(OUT_DIR, filename)

        dot = Digraph(comment="Grammar Diagram", format=self.output_format)
        dot.attr(rankdir="LR")

        # No terminales
        for nt in grammar.non_terminals:
            dot.node(nt, nt, shape="circle", style="filled", color="lightblue")

        # Producciones
        for lhs, rhs_list in grammar.productions.items():
            for rhs in rhs_list:
                label = rhs if rhs else "ε"
                prod_node = f"{lhs}->{label}"
                dot.node(prod_node, label, shape="box", style="filled", color="lightgreen")
                dot.edge(lhs, prod_node)

        dot.render(filepath, cleanup=True)
        return filepath + "." + self.output_format


    # =====================================================================
    # 2) FUNCIÓN UNIVERSAL — Normalizar transiciones
    # =====================================================================

    def normalize_transitions(self, automaton):
        """
        Convierte las transiciones del autómata a un formato estándar:
        {(q, p): [a, b, ...]}
        Permite agrupar automáticamente transiciones del mismo origen/destino.
        """

        transitions = {}

        for (src, symbol), dests in automaton.transitions.items():

            # Caso AFD: next_state = "q1"
            if isinstance(dests, str):
                dests = {dests}

            # Caso AFN: next_state = {"q1", "q2"}
            elif isinstance(dests, (set, list)):
                dests = set(dests)

            else:  # fallback
                dests = {str(dests)}

            for dst in dests:
                key = (src, dst)
                transitions.setdefault(key, []).append(symbol)

        return transitions


    # =====================================================================
    # 3) NUEVA FUNCIÓN UNIVERSAL — dibujar cualquier Autómata
    # =====================================================================

    def draw_automaton(self, automaton, filename="automaton", out_dir="out"):
        """
        Dibuja cualquier tipo de autómata:
        - AFD
        - AFN
        - AP
        - Autómatas con múltiples destinos
        """

        import graphviz
        os.makedirs(out_dir, exist_ok=True)

        filepath = os.path.join(out_dir, filename)
        dot = graphviz.Digraph(format=self.output_format)
        dot.attr(rankdir="LR")

        # -------------------------
        # Estado inicial
        # -------------------------
        if automaton.start_state:
            dot.node("start", shape="point")
            dot.edge("start", automaton.start_state)

        # -------------------------
        # Estados
        # -------------------------
        for st in automaton.states:
            shape = "doublecircle" if st in automaton.accept_states else "circle"
            dot.node(st, shape=shape)

        # -------------------------
        # TRANSICIONES UNIVERSALES
        # -------------------------
        transitions = self.normalize_transitions(automaton)

        for (src, dst), symbols in transitions.items():
            label = ", ".join(symbols)
            dot.edge(src, dst, label=label)

        # -------------------------
        # GUARDAR ARCHIVO
        # -------------------------
        dot.render(filepath, cleanup=True)
        return filepath + "." + self.output_format


    # =====================================================================
    # 4) COMPATIBILIDAD — dibujar_automata()
    # =====================================================================

    def dibujar_automata(
        self,
        states,
        alphabet,
        transitions,
        initial_state,
        accepting_states,
        out_dir="out",
        name_prefix="automaton"
    ):
        """
        Soporte LEGACY del proyecto.
        Recibe: transitions = {(src, dst): [symbols]}
        """

        os.makedirs(out_dir, exist_ok=True)
        filename = os.path.join(out_dir, name_prefix)

        dot = Digraph(comment="Automaton Diagram", format=self.output_format)
        dot.attr(rankdir="LR")

        dot.node("start", shape="point")
        dot.edge("start", initial_state)

        for s in states:
            shape = "doublecircle" if s in accepting_states else "circle"
            dot.node(s, shape=shape)

        for (src, dst), symbols in transitions.items():
            lbl = ", ".join(symbols)
            dot.edge(src, dst, label=lbl)

        dot.render(filename, cleanup=True)
        return filename + "." + self.output_format


    # =====================================================================
    # 5) MÁQUINA DE TURING
    # =====================================================================

    def draw_turing_machine(self, tm, filename="mt_diagram"):
        filepath = os.path.join(OUT_DIR, filename)

        dot = Digraph(comment="Turing Machine", format=self.output_format)
        dot.attr(rankdir="LR")

        dot.node("start", shape="point")
        dot.edge("start", tm.start_state)

        for s in tm.states:
            shape = "doublecircle" if s in tm.accept_states else "circle"
            dot.node(s, shape=shape)

        for (q, read), (q2, write, mv) in tm.transitions.items():
            lbl = f"{read}/{write},{mv}"
            dot.edge(q, q2, label=lbl)

        dot.render(filepath, cleanup=True)
        return filepath + "." + self.output_format


    # =====================================================================
    # 6) Árbol de Derivación
    # =====================================================================

    def draw_derivation_tree(self, root, edges, filename="derivation_tree"):
        filepath = os.path.join(OUT_DIR, filename)

        dot = Digraph(comment="Derivation Tree", format=self.output_format)
        dot.attr(rankdir="TB")

        dot.node(root, root, shape="box", style="filled", color="lightgreen")

        for parent, child in edges:
            dot.node(child, child, shape="box")
            dot.edge(parent, child)

        dot.render(filepath, cleanup=True)
        return filepath + "." + self.output_format
