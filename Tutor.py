# Tutor.py

import random
from Grammar import Grammar
from Classifier import GrammarClassifier
from Automaton import Automaton
from AutomatonAnalyzer import AutomatonAnalyzer

class Tutor:
    """
    Tutor pedagógico que evalúa al usuario con preguntas generadas
    automáticamente sobre la jerarquía de Chomsky.
    """

    def __init__(self):
        self.score = 0
        self.total_questions = 0

    # ------------------------------------------------------
    # GENERACIÓN DE EJERCICIOS
    # ------------------------------------------------------

    def generate_random_grammar(self, tipo):
        """
        Genera una gramática simple aleatoria del tipo solicitado.
        tipos: 0,1,2,3
        """
        g = Grammar()

        if tipo == 3:
            # Gramática Regular
            g.start_symbol = "S"
            g.add_production("S", "aA")
            g.add_production("A", "bA")
            g.add_production("A", "b")
            return g

        if tipo == 2:
            # GLC
            g.start_symbol = "S"
            g.add_production("S", "aSb")
            g.add_production("S", "ab")
            return g

        if tipo == 1:
            # Sensible al contexto
            g.start_symbol = "S"
            g.add_production("AB", "aBA")
            g.add_production("A", "aA")
            return g

        if tipo == 0:
            # Tipo 0 simple
            g.start_symbol = "S"
            g.add_production("S", "aSb")
            g.add_production("S", "abA")
            g.add_production("A", "bbS")
            return g

    def generate_random_automaton(self, tipo):
        """
        Genera un autómata aleatorio del tipo solicitado.
        tipos: 0 (MT), 2 (AP), 3 (AFD)
        """
        # Tipo 3 — AFD
        if tipo == 3:
            a = Automaton(automaton_type="AFD")
            a.add_transition("q0", "a", "q1")
            a.add_transition("q1", "b", "q2")
            a.add_state("q2", is_accept=True)
            a.start_state = "q0"
            return a

        # Tipo 2 — AP
        if tipo == 2:
            a = Automaton(automaton_type="AP")
            a.start_state = "q"
            a.add_stack_transition("q", "ε", "S", "q", "aSb")
            a.add_stack_transition("q", "ε", "S", "q", "ab")
            return a

        # Tipo 0 — MT
        if tipo == 0:
            a = Automaton(automaton_type="MT")
            a.add_tm_transition("q0", "a", "q1", "X", "R")
            a.add_tm_transition("q1", "b", "qf", "Y", "R")
            a.start_state = "q0"
            a.accept_states = {"qf"}
            return a

    # ------------------------------------------------------
    # PREGUNTA AL USUARIO
    # ------------------------------------------------------

    def ask_question(self):
        """
        Genera un ejercicio y espera respuesta del usuario.
        Retorna:
        - enunciado
        - respuesta_correcta
        - explicacion
        """
        self.total_questions += 1

        # Elegir tipo de problema
        problem_type = random.choice(["grammar", "automaton"])

        if problem_type == "grammar":
            tipo = random.choice([0, 1, 2, 3])
            g = self.generate_random_grammar(tipo)

            classifier = GrammarClassifier(g)
            result = classifier.classify()

            enun = "Clasifica la siguiente gramática:\n"
            for A, rhs_list in g.productions.items():
                for rhs in rhs_list:
                    enun += f"  {A} → {rhs}\n"

            return enun, result["type"], result["explanation"]

        else:
            tipo = random.choice([0, 2, 3])
            a = self.generate_random_automaton(tipo)
            analyzer = AutomatonAnalyzer(a)
            result = analyzer.analyze()

            enun = f"Clasifica el siguiente autómata ({a.automaton_type}):\n"
            for t in a.get_transitions():
                enun += f"  {t}\n"

            return enun, result["type"], result["explanation"]

    # ------------------------------------------------------
    # EVALUACIÓN
    # ------------------------------------------------------

    def evaluate(self, user_answer, correct_answer):
        """
        Compara respuesta del usuario con la correcta.
        """
        if str(user_answer).strip() == str(correct_answer):
            self.score += 1
            return True
        return False

    # ------------------------------------------------------
    # RESUMEN
    # ------------------------------------------------------

    def summary(self):
        return f"Puntaje: {self.score}/{self.total_questions}"
