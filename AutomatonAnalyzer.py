class AutomatonAnalyzer:

    def __init__(self, automaton):
        self.automaton = automaton
        self.explanation = []

    def log(self, msg):
        self.explanation.append(msg)

    # -------------------------------------------------------
    # DETECCIÓN DEL TIPO REAL DEL AUTÓMATA
    # -------------------------------------------------------
    def detect_automaton_type(self):

        # 1. Si tiene transiciones de MT → es MT
        if self.automaton.tm_transitions:
            self.log("Transiciones con escritura y movimiento detectadas → Máquina de Turing")
            return "MT"

        # 2. Si tiene transiciones con pila → es AP
        if self.automaton.stack_transitions:
            self.log("Transiciones con pila detectadas → Autómata con Pila")
            return "AP"

        # 3. Revisar si es AFN (no determinista)
        for (state, symbol), dests in self.automaton.transitions.items():
            if len(dests) > 1 or symbol == "ε":
                self.log("Transiciones múltiples o ε-transiciones detectadas → AFN")
                return "AFN"

        # 4. Si nada anterior → AFD
        self.log("Transiciones deterministas → AFD")
        return "AFD"

    # -------------------------------------------------------
    # CLASIFICACIÓN SEGÚN CHOMSKY
    # -------------------------------------------------------
    def classify_chomsky(self, auto_type):

        if auto_type in ["AFD", "AFN"]:
            self.log("Los autómatas finitos reconocen lenguajes regulares.")
            return 3, "Regular (Tipo 3)"

        if auto_type == "AP":
            self.log("Los autómatas de pila reconocen lenguajes libres de contexto.")
            return 2, "Libre de Contexto (Tipo 2)"

        if auto_type == "MT":
            self.log("Las MT reconocen los lenguajes recursivamente enumerables.")
            return 0, "Recursivamente enumerable (Tipo 0)"

        return None, "Desconocido"

    # -------------------------------------------------------
    # ANÁLISIS COMPLETO
    # -------------------------------------------------------
    def analyze(self):
        auto_type = self.detect_automaton_type()
        chomsky_type, name = self.classify_chomsky(auto_type)

        return {
            "automaton_type": auto_type,
            "type": chomsky_type,
            "name": name,
            "explanation": self.explanation
        }
