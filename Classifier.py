# Classifier.py
from Grammar import Grammar

class GrammarClassifier:

    def __init__(self, grammar: Grammar):
        self.grammar = grammar
        self.explanation = []

    def log(self, msg):
        self.explanation.append(msg)

    def clear_log(self):
        self.explanation = []

    # ======================================================
    # TIPO 3 — GRAMÁTICA REGULAR (Derecha o Izquierda)
    # ======================================================

    def is_type_3(self):
        """
        A → aB | a | ε
        O izquierda:
        A → Ba | a | ε
        """
        for lhs, rhs_list in self.grammar.productions.items():

            if len(lhs) != 1 or not lhs.isupper():
                self.log(f"❌ LHS '{lhs}' no es un solo no terminal → NO es tipo 3.")
                return False

            for rhs in rhs_list:

                if rhs == "" or rhs == "ε":
                    continue

                # Regular derecha: aB
                if len(rhs) == 2 and rhs[0].islower() and rhs[1].isupper():
                    continue

                # Regular izquierda: Ba
                if len(rhs) == 2 and rhs[0].isupper() and rhs[1].islower():
                    continue

                # Solo terminal
                if len(rhs) == 1 and rhs.islower():
                    continue

                self.log(f"❌ Producción '{lhs} → {rhs}' no es regular.")
                return False

        self.log("✔ Todas las producciones son regulares (tipo 3).")
        return True

    # ======================================================
    # TIPO 2 — GLC (A → α)
    # ======================================================

    def is_type_2(self):
        """
        Tipo 2 requiere:
        - LHS un solo no terminal
        - RHS libre
        """
        for lhs in self.grammar.productions:

            if len(lhs) != 1 or not lhs.isupper():
                self.log(f"❌ '{lhs}' no es un no terminal único → NO es tipo 2.")
                return False

        self.log("✔ Forma correcta para ser GLC (tipo 2).")
        return True

    # ======================================================
    # TIPO 1 — SENSIBLE AL CONTEXTO
    # ======================================================

    def is_type_1(self):
        """
        |RHS| >= |LHS|, excepto posible S → ε
        """
        S = self.grammar.start_symbol

        # Detectar si S aparece en algún RHS
        S_in_rhs = any(
            S in rhs 
            for rhs_list in self.grammar.productions.values()
            for rhs in rhs_list
        )

        for lhs, rhs_list in self.grammar.productions.items():
            for rhs in rhs_list:

                # Permitir S → ε solo si S no aparece en RHS
                if lhs == S and (rhs == "" or rhs == "ε") and not S_in_rhs:
                    continue

                if len(rhs) < len(lhs):
                    self.log(f"❌ Regla sensible al contexto violada: {lhs} → {rhs}")
                    return False

        self.log("✔ Cumple reglas sensibles al contexto (tipo 1).")
        return True

    # ======================================================
    # CLASIFICACIÓN GENERAL
    # ======================================================

    def classify(self):

        # ----------------------------------------
        # Tipo 3
        # ----------------------------------------
        self.clear_log()
        if self.is_type_3():
            return {
                "type": 3,
                "name": "Tipo 3 — Regular",
                "explanation": self.explanation
            }

        # ----------------------------------------
        # Tipo 2
        # ----------------------------------------
        self.clear_log()
        if self.is_type_2():
            return {
                "type": 2,
                "name": "Tipo 2 — Libre de Contexto (GLC)",
                "explanation": self.explanation
            }

        # ----------------------------------------
        # Tipo 1
        # ----------------------------------------
        self.clear_log()
        if self.is_type_1():
            return {
                "type": 1,
                "name": "Tipo 1 — Sensible al Contexto",
                "explanation": self.explanation
            }

        # ----------------------------------------
        # Tipo 0
        # ----------------------------------------
        self.clear_log()
        self.log("⛔ La gramática no cumple tipos 3, 2 ni 1.")
        self.log("→ Es Tipo 0: Irrestricto.")

        return {
            "type": 0,
            "name": "Tipo 0 — Irrestricto",
            "explanation": self.explanation
        }
