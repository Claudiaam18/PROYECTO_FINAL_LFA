# GrammarParser.py
import re
from Grammar import Grammar

class GrammarParser:

    # Soporta → o ->
    ARROW_RE = re.compile(r'\s*(?:->|→)\s*')

    def _split_rhs(self, rhs_text):
        """
        Separa alternativas A -> aB | b | ε
        Devuelve lista limpia, sin espacios extra.
        """
        parts = [p.strip() for p in re.split(r'\s*\|\s*', rhs_text)]
        cleaned = []

        for p in parts:
            if p == "" or p.isspace():
                continue
            cleaned.append("" if p == "ε" else p)

        return cleaned

    def parse(self, text: str) -> Grammar:
        """
        Convierte un texto en un objeto Grammar.
        Valida:
          - Formato correcto
          - LHS es no terminal (mayúscula)
          - RHS contiene solo símbolos válidos
        """
        if not text.strip():
            raise ValueError("Gramática vacía.")

        g = Grammar()
        first_lhs = None

        for raw in text.splitlines():
            line = raw.strip()
            if not line or line.startswith("#"):
                continue

            # -----------------------------------
            # Validar formato A -> α
            # -----------------------------------
            parts = re.split(self.ARROW_RE, line)
            if len(parts) < 2:
                raise ValueError(f"Línea inválida (no contiene '->' o '→'): {line}")

            lhs = parts[0].strip()
            rhs_text = parts[1].strip()

            # -----------------------------------
            # Validar LHS
            # -----------------------------------
            if not lhs.isupper():
                raise ValueError(f"El lado izquierdo '{lhs}' no es un no terminal válido (debe ser mayúscula).")

            # Primer símbolo inicial
            if first_lhs is None:
                first_lhs = lhs
                g.start_symbol = lhs

            # Obtener alternativas del RHS
            rhs_list = self._split_rhs(rhs_text)

            if not rhs_list:
                raise ValueError(f"La producción '{line}' no contiene un RHS válido.")

            # -----------------------------------
            # Procesar RHS
            # -----------------------------------
            for rhs in rhs_list:

                # Validar símbolos del RHS
                for symbol in rhs:
                    if not symbol.isalpha():
                        raise ValueError(f"Símbolo inválido '{symbol}' en {line}")

                    # Terminal: minúscula
                    if symbol.islower():
                        g.terminals.add(symbol)

                    # No terminal: mayúscula
                    if symbol.isupper():
                        g.non_terminals.add(symbol)

                # Añadir producción
                g.add_production(lhs, rhs)

        # Garantizar que el símbolo inicial está en no terminales
        if g.start_symbol not in g.non_terminals:
            g.non_terminals.add(g.start_symbol)

        return g
