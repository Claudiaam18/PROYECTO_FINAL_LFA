class Grammar:
    """
    Clase que representa una gramática formal.
    Contiene variables (no terminales), terminales, producciones y símbolo inicial.
    """

    def __init__(self, non_terminals=None, terminals=None, start_symbol="S"):
        # Conjunto de variables (no terminales)
        self.non_terminals = set(non_terminals) if non_terminals else set()
        # Conjunto de símbolos terminales
        self.terminals = set(terminals) if terminals else set()
        # Diccionario de producciones: { "S": ["aA", "b"], "A": ["a"] }
        self.productions = {}
        # Símbolo inicial
        self.start_symbol = start_symbol
        # Lista de errores de formato (opcional)
        self.errors = []

    def add_production(self, lhs: str, rhs: str):
        """
        Agrega una producción a la gramática.
        lhs: lado izquierdo (variable/no terminal)
        rhs: lado derecho (cadena de símbolos)
        """
        if lhs not in self.productions:
            self.productions[lhs] = []
        self.productions[lhs].append(rhs)

        # Añadir lhs como no terminal
        self.non_terminals.add(lhs)

        # Detectar terminales automáticamente
        for symbol in rhs:
            if symbol.islower():
                self.terminals.add(symbol)

    def get_productions(self, lhs: str):
        """
        Devuelve todas las producciones asociadas a un no terminal.
        """
        return self.productions.get(lhs, [])

    def has_errors(self) -> bool:
        """
        Indica si la gramática tiene errores de formato.
        """
        return len(self.errors) > 0

    def summary(self) -> str:
        """
        Devuelve un resumen textual de la gramática.
        """
        lines = [f"Gramática (símbolo inicial: {self.start_symbol})"]
        for lhs, rhs_list in self.productions.items():
            for rhs in rhs_list:
                lines.append(f"  {lhs} → {rhs}")
        if self.errors:
            lines.append("Errores detectados:")
            for e in self.errors:
                lines.append(f"  - {e}")
        return "\n".join(lines)

    def __str__(self):
        """
        Representación legible de la gramática.
        """
        return self.summary()
